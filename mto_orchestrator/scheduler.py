"""Small dependency-aware, read-only scheduler with durable checkpoints."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import threading
import time
from typing import Callable

from .decisions import aggregate_decisions
from .efficiency import evaluate_efficiency
from .identity import can_move_between
from .schema import validate_document
from .store import MissionStore
from .workers import _base_result, run_worker


class TransientWorkerError(RuntimeError):
    """A fixture/worker failure explicitly eligible for bounded retry."""


def _declaration_fingerprint(connector: dict) -> str:
    fields = {key: connector.get(key) for key in
              ("server_identity", "environment_url", "environment_role", "legal_entities")}
    body = json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def validate_graph(worker_defs: list[dict]) -> None:
    ids = [worker["worker_id"] for worker in worker_defs]
    if len(ids) != len(set(ids)):
        raise ValueError("Worker IDs must be unique")
    known = set(ids)
    graph = {worker["worker_id"]: list(worker.get("dependencies", [])) for worker in worker_defs}
    for worker_id, deps in graph.items():
        unknown = set(deps) - known
        if unknown:
            raise ValueError(f"{worker_id} has unknown dependency(ies): {sorted(unknown)}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            raise ValueError("Worker dependency graph contains a cycle")
        if node in visited:
            return
        visiting.add(node)
        for dep in graph[node]:
            visit(dep)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)


def _persist_transition(store: MissionStore, state: dict, worker: dict, status: str,
                        detail: str) -> None:
    worker["status"] = status
    worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                  "state": status, "detail": detail})
    store.save_state(state)


def _synthesize_uneconomic(spec: dict, attempts: int) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "schema_version": 1,
        "worker_id": spec["worker_id"],
        "capability": spec["capability"],
        "lifecycle_status": "PARKED",
        "classification": "AUTOMATION NOT ECONOMIC",
        "summary": "Automation plus required user effort exceeds the configured manual-effort threshold; work was not run.",
        "evidence_references": [],
        "dependency_status": {"ready": True, "dependencies": spec.get("dependencies", [])},
        "decisions": [],
        "metrics": {"started_at": now, "finished_at": now, "runtime_seconds": 0.0,
                    "records_processed": 0, "actions_performed": 0, "retry_count": max(0, attempts - 1),
                    "evidence_count": 0, "efficiency": evaluate_efficiency(spec)},
        "checkpoint_reference": f"checkpoint:{spec['worker_id']}:efficiency-stop",
        "timestamp": now,
    }


def _apply_connector_updates(manifest: dict, result: dict) -> bool:
    changed = False
    for update in result.get("connector_verifications", []):
        connector = next((item for item in manifest.get("connectors", [])
                          if item.get("connector_id") == update.get("connector_id")), None)
        if connector is None:
            continue
        connector["verification"] = {
            "status": update.get("status"),
            "evidence": update.get("evidence", []),
            "verified_at": update.get("verified_at"),
            "configuration_fingerprint": update.get("configuration_fingerprint"),
            "mode": "FIXTURE" if update.get("fixture_only") else "LIVE",
        }
        connector["read_capability"]["verified"] = False if update.get("fixture_only") else update.get("status") == "VERIFIED"
        connector["write_capability"]["verified"] = False
        changed = True
    return changed


def _refresh_stale_connectors(store: MissionStore, manifest: dict, state: dict) -> bool:
    snapshots = state.setdefault("connector_snapshots", {})
    changed = False
    for connector in manifest.get("connectors", []):
        connector_id = connector["connector_id"]
        current = _declaration_fingerprint(connector)
        previous = snapshots.get(connector_id)
        if previous is not None and previous != current:
            connector["verification"] = {"status": "STALE", "evidence": [], "verified_at": None,
                                          "configuration_fingerprint": None, "mode": None}
            connector["read_capability"]["verified"] = False
            connector["write_capability"]["verified"] = False
            state["stale"].append({"type": "connector_identity_changed", "connector_id": connector_id,
                                   "previous_fingerprint": previous, "current_fingerprint": current})
            for worker in state["workers"]:
                if connector_id in worker.get("connector_requirements", []) and worker["status"] == "COMPLETE":
                    worker["status"] = "QUEUED"
                    worker["result_reference"] = None
                    worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                                  "state": "QUEUED", "detail": "connector identity changed; prior result stale"})
            changed = True
        snapshots[connector_id] = current
    if changed:
        store.save_mission(manifest)
        store.save_state(state)
    return changed


def _refresh_stale_evidence(store: MissionStore, state: dict,
                            current_fingerprints: dict[str, str] | None) -> bool:
    if current_fingerprints is None:
        return False
    snapshots = state.setdefault("evidence_snapshots", {})
    changed = False
    for evidence_ref, current in current_fingerprints.items():
        previous = snapshots.get(evidence_ref)
        if previous is not None and previous != current:
            state["stale"].append({"type": "evidence_fingerprint_changed", "evidence_reference": evidence_ref,
                                   "previous_fingerprint": previous, "current_fingerprint": current})
            for worker in state["workers"]:
                if evidence_ref in worker.get("spec", {}).get("evidence_requirements", []) and worker["status"] == "COMPLETE":
                    worker["status"] = "QUEUED"
                    worker["result_reference"] = None
                    worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                                  "state": "QUEUED", "detail": "required evidence fingerprint changed"})
            changed = True
        snapshots[evidence_ref] = current
    if changed:
        store.save_state(state)
    return changed


def _dependency_readiness(worker: dict, worker_lookup: dict) -> tuple[bool, str]:
    for dep_id in worker.get("dependencies", []):
        dep = worker_lookup[dep_id]
        if dep["status"] != "COMPLETE":
            return False, f"dependency {dep_id} is {dep['status']}"
    return True, "dependencies satisfied"


def _connector_readiness(worker: dict, mission: dict) -> tuple[bool, str]:
    if worker.get("worker_type") == "target_identity_assessment":
        return True, "identity worker is allowed to perform fixture verification"
    lookup = {item["connector_id"]: item for item in mission.get("connectors", [])}
    for connector_id in worker.get("connector_requirements", []):
        connector = lookup.get(connector_id)
        if connector is None:
            return False, f"required connector {connector_id} is undeclared"
        if connector.get("verification", {}).get("status") != "VERIFIED":
            return False, f"required connector {connector_id} is not verified"
        if connector.get("verification", {}).get("mode") == "FIXTURE":
            return False, f"required connector {connector_id} is fixture-verified only"
    return True, "connector requirements satisfied"


def _movement_readiness(spec: dict, mission: dict) -> tuple[bool, str]:
    if not spec.get("requires_cross_environment_movement", False):
        return True, "no cross-environment movement requested"
    connectors = {item["connector_id"]: item for item in mission.get("connectors", [])}
    source_id = spec.get("source_connector_id")
    target_id = spec.get("target_connector_id")
    if not source_id or not target_id or source_id not in connectors or target_id not in connectors:
        return False, "cross-environment source/target connector identities are not both declared"
    return can_move_between(connectors[source_id], connectors[target_id])


def run_mission(store: MissionStore, mission_id: str, fixture: dict | None = None,
                worker_definitions: list[dict] | None = None, max_workers: int | None = None,
                handler: Callable[[dict, dict, dict | None], dict] = run_worker,
                cancellation_event: threading.Event | None = None,
                cancellation_mode: str = "PAUSE", max_batches: int | None = None,
                current_evidence_fingerprints: dict[str, str] | None = None) -> dict:
    manifest = store.load_mission(mission_id)
    validate_document("mission", manifest)
    if manifest["mission"].get("project_id") == "UNRESOLVED":
        raise ValueError("Mission project identity is unresolved")
    if manifest["scope"].get("unresolved_scope") != "RESOLVED":
        raise ValueError("Mission scope authority/reference is unresolved; run is blocked")
    if manifest["scope"].get("approval_status") != "APPROVED":
        raise ValueError("Mission scope has not been explicitly approved; run is blocked")
    state = store.load_state(mission_id)
    if state["status"] == "CANCELLED":
        raise ValueError("Cancelled mission cannot be resumed")
    recovered_running = False
    for worker in state["workers"]:
        if worker["status"] == "RUNNING":
            worker["status"] = "QUEUED"
            worker["error"] = "recovered after process interruption; Phase 1 work is read-only"
            worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                          "state": "QUEUED", "detail": "recovered interrupted read-only worker"})
            recovered_running = True
    if recovered_running:
        store.save_state(state)

    specs = worker_definitions or [worker.get("spec", {}) for worker in state["workers"]]
    validate_graph(specs)
    spec_lookup = {spec["worker_id"]: spec for spec in specs}
    worker_lookup = {worker["worker_id"]: worker for worker in state["workers"]}
    if set(spec_lookup) != set(worker_lookup):
        raise ValueError("Persisted worker state does not match worker definitions")
    for spec in specs:
        if spec.get("mode") != "READ_ONLY" or spec.get("fixture_only") is not True:
            raise PermissionError("Phase 1 scheduler runs fixture-only read-only workers")
        if any(worker["status"] == "EXECUTING" for worker in state["workers"]):
            raise ValueError("Phase 1 workers cannot enter EXECUTING")

    batch_count = 0
    _refresh_stale_connectors(store, manifest, state)
    _refresh_stale_evidence(store, state, current_evidence_fingerprints)
    state["status"] = "ACTIVE"
    manifest["mission"]["status"] = "ACTIVE"
    store.save_mission(manifest)
    store.save_state(state)
    worker_limit = max_workers or manifest["parallel_execution"].get("max_workers", 2)
    if worker_limit < 1:
        raise ValueError("max_workers must be positive")
    retry_limit = manifest["parallel_execution"].get("max_retries", 2)

    while True:
        if cancellation_event and cancellation_event.is_set():
            mode = "CANCEL" if cancellation_mode.upper() == "CANCEL" else "PAUSE"
            state["cancellation"] = {"requested": True, "mode": mode, "requested_at": datetime.now(timezone.utc).isoformat()}
            for worker in state["workers"]:
                if worker["status"] in {"QUEUED", "READY_FOR_EXECUTION"}:
                    if mode == "CANCEL":
                        _persist_transition(store, state, worker, "CANCELLED", "mission cancellation requested")
                    else:
                        worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                                      "state": "QUEUED", "detail": "paused before execution"})
            state["status"] = "CANCELLED" if mode == "CANCEL" else "PAUSED"
            store.save_state(state)
            break

        ready: list[dict] = []
        for worker in state["workers"]:
            if worker["status"] not in {"QUEUED", "READY_FOR_EXECUTION", "WAITING_FOR_DEPENDENCY"}:
                continue
            ok, reason = _dependency_readiness(worker, worker_lookup)
            if not ok:
                worker["status"] = "WAITING_FOR_DEPENDENCY"
                worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                              "state": "WAITING_FOR_DEPENDENCY", "detail": reason})
                store.save_state(state)
                continue
            ok, reason = _connector_readiness(worker, manifest)
            if not ok:
                worker["status"] = "WAITING_FOR_DEPENDENCY"
                worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                              "state": "WAITING_FOR_DEPENDENCY", "detail": reason})
                store.save_state(state)
                continue
            ok, reason = _movement_readiness(spec_lookup[worker["worker_id"]], manifest)
            if not ok:
                worker["status"] = "WAITING_FOR_DEPENDENCY"
                worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                              "state": "WAITING_FOR_DEPENDENCY", "detail": reason})
                store.save_state(state)
                continue
            efficiency = evaluate_efficiency(spec_lookup[worker["worker_id"]])
            if efficiency["economic"] is False:
                result = _synthesize_uneconomic(spec_lookup[worker["worker_id"]], worker["attempts"] + 1)
                worker["attempts"] += 1
                result_path = store.save_result(mission_id, result, worker["attempts"])
                worker["result_reference"] = result_path.relative_to(store.mission_dir(mission_id)).as_posix()
                worker["finished_at"] = result["timestamp"]
                _persist_transition(store, state, worker, "PARKED", efficiency["reason"])
                state["efficiency_metrics"]["decision_count"] += 1
                continue
            worker["status"] = "READY_FOR_EXECUTION"
            worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                          "state": "READY_FOR_EXECUTION", "detail": reason})
            worker["status"] = "RUNNING"
            worker["attempts"] += 1
            worker["started_at"] = datetime.now(timezone.utc).isoformat()
            worker["checkpoints"].append({"at": worker["started_at"], "state": "RUNNING", "detail": "fixture read-only worker started"})
            store.save_state(state)
            ready.append(worker)

        if not ready:
            pending = [w for w in state["workers"] if w["status"] in {"QUEUED", "WAITING_FOR_DEPENDENCY", "WAITING_FOR_FINANSTANT", "READY_FOR_EXECUTION"}]
            if pending:
                state["status"] = "PAUSED"
            elif any(w["status"] == "FAILED" for w in state["workers"]):
                state["status"] = "FAILED"
            elif all(w["status"] in {"COMPLETE", "PARKED", "CANCELLED"} for w in state["workers"]):
                state["status"] = "COMPLETE"
            store.save_state(state)
            break

        with ThreadPoolExecutor(max_workers=min(worker_limit, len(ready)), thread_name_prefix="mto-readonly") as executor:
            futures = {executor.submit(handler, spec_lookup[w["worker_id"]], manifest, fixture): w for w in ready}
            for future in as_completed(futures):
                worker = futures[future]
                spec = spec_lookup[worker["worker_id"]]
                try:
                    result = future.result()
                    validate_document("worker-result", result)
                    for update in result.get("connector_verifications", []):
                        connector = next((c for c in manifest["connectors"] if c["connector_id"] == update["connector_id"]), None)
                        if connector:
                            connector["verification"] = {
                                "status": update["status"], "evidence": update.get("evidence", []),
                                "verified_at": update.get("verified_at"),
                                "configuration_fingerprint": update.get("configuration_fingerprint"),
                                "mode": "FIXTURE" if update.get("fixture_only") else "LIVE",
                            }
                            connector["read_capability"]["verified"] = False
                            connector["write_capability"]["verified"] = False
                            store.save_mission(manifest)
                    result_path = store.save_result(mission_id, result, worker["attempts"])
                    worker["result_reference"] = result_path.relative_to(store.mission_dir(mission_id)).as_posix()
                    worker["finished_at"] = result["timestamp"]
                    worker["error"] = None
                    state["efficiency_metrics"]["worker_runtime_seconds"] += float(result["metrics"].get("runtime_seconds", 0))
                    state["efficiency_metrics"]["record_count"] += int(result["metrics"].get("records_processed", 0))
                    state["efficiency_metrics"]["action_count"] += int(result["metrics"].get("actions_performed", 0))
                    state["efficiency_metrics"]["retry_count"] += int(result["metrics"].get("retry_count", 0))
                    state["efficiency_metrics"]["evidence_count"] += len(result.get("evidence_references", []))
                    state["efficiency_metrics"]["decision_count"] += len(result.get("decisions", []))
                    _persist_transition(store, state, worker, result["lifecycle_status"], result["summary"])
                except TransientWorkerError as exc:
                    if worker["attempts"] <= retry_limit:
                        worker["error"] = str(exc)
                        _persist_transition(store, state, worker, "QUEUED", "transient failure; bounded retry queued")
                    else:
                        _persist_failure(store, mission_id, state, worker, str(exc))
                except Exception as exc:
                    _persist_failure(store, mission_id, state, worker, f"{type(exc).__name__}: {exc}")
        batch_count += 1
        if max_batches is not None and batch_count >= max_batches:
            state["status"] = "PAUSED"
            state["cancellation"] = {"requested": True, "mode": "PAUSE",
                                      "requested_at": datetime.now(timezone.utc).isoformat()}
            store.save_state(state)
            break

    all_results = []
    for worker in state["workers"]:
        ref = worker.get("result_reference")
        if ref:
            all_results.append(store.load_result(mission_id, ref))
    decision_queue = aggregate_decisions(mission_id, all_results,
                                         int(manifest["human_decision_budget"]["max_per_checkpoint"]))
    store.save_decisions(decision_queue)
    state["pending_decisions"] = [item["decision_id"] for item in decision_queue["items"] + decision_queue.get("deferred_items", [])
                                   if item["status"] == "OPEN"]
    if state["pending_decisions"] and state["status"] == "COMPLETE":
        state["status"] = "PAUSED"
    manifest["mission"]["status"] = state["status"]
    store.save_mission(manifest)
    store.save_state(state)
    return state


def _persist_failure(store: MissionStore, mission_id: str, state: dict,
                     worker: dict, message: str) -> None:
    spec = worker.get("spec", {})
    now = datetime.now(timezone.utc).isoformat()
    result = {
        "schema_version": 1,
        "worker_id": worker["worker_id"], "capability": worker["capability"],
        "lifecycle_status": "FAILED",
        "classification": "EVIDENCE / INTERFACE GAP — BLOCKING",
        "summary": f"Worker failed: {message}", "evidence_references": [],
        "dependency_status": {"ready": True, "dependencies": worker.get("dependencies", [])},
        "decisions": [],
        "metrics": {"started_at": worker.get("started_at") or now, "finished_at": now,
                    "runtime_seconds": 0.0, "records_processed": 0, "actions_performed": 0,
                    "retry_count": max(0, worker["attempts"] - 1), "evidence_count": 0,
                    "failure_type": type(message).__name__},
        "checkpoint_reference": f"checkpoint:{worker['worker_id']}:failed",
        "timestamp": now,
    }
    result_path = store.save_result(mission_id, result, worker["attempts"])
    worker["result_reference"] = result_path.relative_to(store.mission_dir(mission_id)).as_posix()
    worker["finished_at"] = now
    worker["error"] = message
    _persist_transition(store, state, worker, "FAILED", message)
