"""Atomic durable mission, state, result, and decision persistence."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile

from .schema import validate_document
from .manifest import _reject_secrets
from .yamlio import dump_yaml, load_yaml


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def atomic_yaml(path: Path, value: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = dump_yaml(value)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


class MissionStore:
    def __init__(self, root: Path):
        self.root = Path(root).resolve()

    def mission_dir(self, mission_id: str) -> Path:
        if not mission_id or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_" for ch in mission_id):
            raise ValueError("Mission ID contains unsupported path characters")
        return self.root / mission_id

    def mission_path(self, mission_id: str) -> Path:
        return self.mission_dir(mission_id) / "mission.yaml"

    def state_path(self, mission_id: str) -> Path:
        return self.mission_dir(mission_id) / "state.yaml"

    def results_dir(self, mission_id: str) -> Path:
        return self.mission_dir(mission_id) / "results"

    def decisions_path(self, mission_id: str) -> Path:
        return self.mission_dir(mission_id) / "decisions.yaml"

    def wave_checkpoint_path(self, mission_id: str, wave_id: str) -> Path:
        if not wave_id or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_" for ch in wave_id):
            raise ValueError("Wave ID contains unsupported path characters")
        return self.mission_dir(mission_id) / "wave-checkpoints" / f"{wave_id}.yaml"

    def handoff_path(self, mission_id: str, wave_id: str) -> Path:
        if not wave_id or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_" for ch in wave_id):
            raise ValueError("Wave ID contains unsupported path characters")
        return self.mission_dir(mission_id) / "handoffs" / f"{wave_id}.yaml"

    def save_mission(self, manifest: dict) -> Path:
        _reject_secrets(manifest)
        validate_document("mission", manifest)
        path = self.mission_path(manifest["mission"]["mission_id"])
        atomic_yaml(path, manifest)
        return path

    def load_mission(self, mission_id: str) -> dict:
        value = load_yaml(self.mission_path(mission_id))
        validate_document("mission", value)
        return value

    def save_state(self, state: dict) -> Path:
        state["state_version"] = int(state.get("state_version", 0)) + 1
        state["updated_at"] = utc_now()
        validate_document("orchestration-state", state)
        path = self.state_path(state["mission_id"])
        atomic_yaml(path, state)
        return path

    def load_state(self, mission_id: str) -> dict:
        value = load_yaml(self.state_path(mission_id))
        validate_document("orchestration-state", value)
        return value

    def save_result(self, mission_id: str, result: dict, attempt: int = 1) -> Path:
        validate_document("worker-result", result)
        path = self.results_dir(mission_id) / f"{result['worker_id']}-attempt-{attempt:02d}.yaml"
        atomic_yaml(path, result)
        return path

    def load_result(self, mission_id: str, result_reference: str) -> dict:
        path = (self.mission_dir(mission_id) / result_reference).resolve(strict=True)
        if not path.is_relative_to(self.mission_dir(mission_id).resolve()):
            raise ValueError("Result reference escapes mission directory")
        value = load_yaml(path)
        validate_document("worker-result", value)
        return value

    def save_decisions(self, queue: dict) -> Path:
        validate_document("decision-queue", queue)
        path = self.decisions_path(queue["mission_id"])
        atomic_yaml(path, queue)
        return path

    def load_decisions(self, mission_id: str) -> dict:
        value = load_yaml(self.decisions_path(mission_id))
        validate_document("decision-queue", value)
        return value

    def list_missions(self) -> list[dict]:
        rows = []
        if not self.root.exists():
            return rows
        for path in sorted(self.root.glob("*/mission.yaml")):
            try:
                mission = load_yaml(path)
                validate_document("mission", mission)
                state_path = path.parent / "state.yaml"
                state = load_yaml(state_path) if state_path.is_file() else None
                rows.append({"mission": mission["mission"], "state_status": state.get("status") if state else "NOT_STARTED"})
            except (OSError, ValueError, KeyError):
                continue
        return rows


def initial_state(manifest: dict, worker_definitions: list[dict]) -> dict:
    mission_id = manifest["mission"]["mission_id"]
    connector_lookup = {connector["connector_id"]: connector
                        for connector in manifest.get("connectors", [])}
    workers = []
    for spec in worker_definitions:
        connector_ids = list(spec.get("connector_requirements", []))
        if spec.get("connector_id") and spec["connector_id"] not in connector_ids:
            connector_ids.append(spec["connector_id"])
        workers.append({
            "worker_id": spec["worker_id"],
            "capability": spec["capability"],
            "worker_type": spec["worker_type"],
            "mode": "READ_ONLY",
            "dependencies": list(spec.get("dependencies", [])),
            "connector_requirements": connector_ids,
            "connector_requirement_details": [
                {"connector_id": connector_id,
                 "expected_role": spec.get("required_role") or connector_lookup.get(connector_id, {}).get("environment_role"),
                 "expected_environment": spec.get("expected_environment") or connector_lookup.get(connector_id, {}).get("environment_url"),
                 "expected_legal_entities": list(spec.get("expected_legal_entities") or
                     connector_lookup.get(connector_id, {}).get("legal_entities", []))}
                for connector_id in connector_ids],
            "connector_provenance": None,
            "evidence_status": None,
            "stale_result_reference": None,
            "permitted_actions": list(spec.get("permitted_actions", [])),
            "stop_conditions": list(spec.get("stop_conditions", [])),
            "status": "QUEUED",
            "attempts": 0,
            "checkpoints": [],
            "result_reference": None,
            "started_at": None,
            "finished_at": None,
            "error": None,
            "spec": spec,
        })
    now = utc_now()
    connector_snapshots = {}
    for connector in manifest.get("connectors", []):
        identity = {key: connector.get(key) for key in
                    ("server_identity", "environment_url", "environment_role", "legal_entities")}
        serialized = json.dumps(identity, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        connector_snapshots[connector["connector_id"]] = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
    return {
        "schema_version": 1,
        "mission_id": mission_id,
        "state_version": 0,
        "status": "ACTIVE",
        "dependency_graph": {
            "nodes": [worker["worker_id"] for worker in workers],
            "edges": [{"from": dep, "to": worker["worker_id"]}
                      for worker in workers for dep in worker["dependencies"]],
        },
        "workers": workers,
        "connector_waves": [],
        "capability_read_feasibility": {},
        "reference_workers_queued": [],
        "connector_wave_metrics": {"mcp_switches_requested": 0, "workers_batched": 0,
                       "capabilities_assessed": 0, "records_assessed": 0,
                       "elapsed_automated_runtime_seconds": 0.0,
                       "user_interventions": 0, "retries": 0,
                       "decisions_produced": 0, "gaps_produced": 0,
                       "evidence_items": 0,
                       "estimated_equivalent_manual_effort": 0.0,
                       "feasibility_workers_queued": 0,
                       "feasibility_workers_completed": 0,
                       "baseline_workers_created": 0,
                       "baseline_workers_completed": 0},
        "pending_decisions": [],
        "efficiency_metrics": {"worker_runtime_seconds": 0.0, "worker_count": len(workers),
                                "record_count": 0, "action_count": 0, "decision_count": 0,
                                "retry_count": 0, "evidence_count": 0},
        "cancellation": {"requested": False, "mode": "NONE", "requested_at": None},
        "stale": [],
        "connector_snapshots": connector_snapshots,
        "evidence_snapshots": {item["uri"]: item["fingerprint"]
                       for item in manifest.get("files_and_folders", [])
                       if item.get("fingerprint")},
        "created_at": now,
        "updated_at": now,
    }
