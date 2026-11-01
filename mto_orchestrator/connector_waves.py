"""Durable, human-gated connector waves and bounded host-result imports.

This module does not invoke MCP. The active Super Agent host is responsible for
executing the generated batch; repository code validates identity and imports
one complete, read-only result package for that wave.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from .schema import validate_document
from .store import MissionStore, atomic_yaml, utc_now
from .yamlio import load_yaml


TERMINAL_WORKER_STATES = {"COMPLETE", "PARKED", "FAILED", "CANCELLED"}
WAVE_STATUSES = {"PLANNED", "WAITING_FOR_CONNECTOR", "READY", "RUNNING", "COMPLETE", "PARTIAL", "BLOCKED", "CANCELLED"}
PROHIBITED_ACTIONS = ("write", "create", "update", "delete", "execute", "import", "post")


def _normalized_url(value: str | None) -> str | None:
    if not value:
        return value
    parsed = urlsplit(value.strip())
    return urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path.rstrip("/"), parsed.query, ""))


def _fingerprint(identity: dict) -> str:
    body = json.dumps(identity, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def _declaration_fingerprint(connector: dict) -> str:
    return _fingerprint({key: connector.get(key) for key in
                         ("server_identity", "environment_url", "environment_role", "legal_entities")})


def _connector_for(manifest: dict, connector_id: str) -> dict:
    connector = next((row for row in manifest.get("connectors", [])
                      if row.get("connector_id") == connector_id), None)
    if connector:
        return connector
    if connector_id.lower() in {"azure_devops", "ado"} and manifest.get("azure_devops", {}).get("enabled"):
        ado = manifest["azure_devops"]
        return {"connector_id": connector_id, "server_identity": ado.get("organization"),
                "environment_url": ado.get("organization_url"), "environment_role": "AZURE_DEVOPS",
                "legal_entities": [], "read_only_required": True}
    raise ValueError(f"Wave connector {connector_id!r} is not declared in the mission")


def _worker_connector(spec: dict) -> str:
    connector_id = spec.get("connector_id")
    requirements = spec.get("connector_requirements", [])
    if connector_id:
        return str(connector_id)
    if len(requirements) != 1:
        raise ValueError(f"Worker {spec.get('worker_id')} must declare exactly one wave connector")
    return str(requirements[0])


def _worker_connector_ids(spec: dict, worker: dict) -> list[str]:
    requirements = list(spec.get("connector_requirements", []))
    connector_id = spec.get("connector_id")
    if connector_id and connector_id not in requirements:
        requirements.append(connector_id)
    for requirement in worker.get("connector_requirements", []):
        value = requirement.get("connector_id") if isinstance(requirement, dict) else requirement
        if value and value not in requirements:
            requirements.append(value)
    return requirements


def _record_stale_event(state: dict, event: dict) -> None:
    stale = state.setdefault("stale", [])
    key = (event.get("type"), event.get("worker_id"), event.get("connector_id"),
           event.get("previous_fingerprint"), event.get("current_fingerprint"))
    if not any((row.get("type"), row.get("worker_id"), row.get("connector_id"),
                row.get("previous_fingerprint"), row.get("current_fingerprint")) == key
               for row in stale):
        stale.append(event)


def _invalidate_changed_connector_workers(manifest: dict, state: dict,
                                          state_workers: dict[str, dict],
                                          spec_lookup: dict[str, dict]) -> None:
    """Retire completed connector evidence whose captured identity no longer matches."""
    waves = state.setdefault("connector_waves", [])
    for worker_id, worker in state_workers.items():
        if worker.get("status") != "COMPLETE" or not worker.get("result_reference"):
            continue
        spec = spec_lookup[worker_id]
        connector_ids = _worker_connector_ids(spec, worker)
        if not connector_ids:
            continue
        for connector_id in connector_ids:
            try:
                connector = _connector_for(manifest, connector_id)
            except ValueError:
                continue
            role = spec.get("required_role") or connector.get("environment_role")
            environment = spec.get("expected_environment") or connector.get("environment_url")
            entities = sorted(spec.get("expected_legal_entities") or connector.get("legal_entities", []))
            current_identity = {"server_identity": connector.get("server_identity"),
                                "environment_url": environment, "environment_role": role,
                                "legal_entities": entities}
            current_fingerprint = _fingerprint(current_identity)
            current_declaration = _declaration_fingerprint(connector)
            provenance = worker.get("connector_provenance")
            if provenance is None:
                # Backfill provenance from the immutable historical wave for pre-provenance results.
                historical = next((wave for wave in reversed(waves)
                                   if worker_id in wave.get("queued_worker_ids", []) and
                                   wave.get("connector_id") == connector_id), None)
                if historical:
                    provenance = {"connector_id": historical.get("connector_id"),
                                  "identity_fingerprint": historical.get("identity_fingerprint"),
                                  "declaration_fingerprint": historical.get("connector_declaration_fingerprint")}
            if not provenance or provenance.get("connector_id") != connector_id:
                continue
            previous_fingerprint = provenance.get("identity_fingerprint")
            previous_declaration = provenance.get("declaration_fingerprint")
            if previous_fingerprint == current_fingerprint and previous_declaration == current_declaration:
                continue
            worker["stale_result_reference"] = worker["result_reference"]
            worker["result_reference"] = None
            worker["status"] = "WAITING_FOR_CONNECTOR"
            worker["evidence_status"] = "STALE"
            worker.setdefault("connector_wait", {})
            worker["connector_wait"].update({"required_connector_id": connector_id,
                "required_role": role, "expected_environment_url": environment,
                "expected_legal_entities": entities, "reason": "Completed evidence is stale after connector fingerprint change",
                "priority": int(spec.get("priority", 0)), "readiness_at": utc_now(), "wave_id": None})
            worker["checkpoints"].append({"at": utc_now(), "state": "WAITING_FOR_CONNECTOR",
                "detail": f"prior connector evidence marked STALE; previous fingerprint {previous_fingerprint}; current fingerprint {current_fingerprint}"})
            for wave in waves:
                if worker_id in wave.get("queued_worker_ids", []) and wave.get("status") == "COMPLETE":
                    wave["evidence_status"] = "STALE"
                    wave["stale_at"] = utc_now()
                    wave["stale_worker_ids"] = sorted(set(wave.get("stale_worker_ids", []) + [worker_id]))
            _record_stale_event(state, {"type": "connector_wave_result_stale", "worker_id": worker_id,
                "connector_id": connector_id, "previous_fingerprint": previous_fingerprint,
                "current_fingerprint": current_fingerprint, "previous_declaration_fingerprint": previous_declaration,
                "current_declaration_fingerprint": current_declaration, "at": utc_now(),
                "result_reference": worker["stale_result_reference"]})
            # One changed connector invalidates this result; do not emit duplicate invalidations.
            break


def _dependencies_satisfied(spec: dict, lookup: dict[str, dict]) -> tuple[bool, list[str]]:
    blocked = [dep for dep in spec.get("dependencies", [])
               if dep not in lookup or lookup[dep].get("status") != "COMPLETE"]
    return not blocked, blocked


def plan_connector_waves(store: MissionStore, mission_id: str,
                         worker_specs: list[dict] | None = None,
                         exception_reasons: dict[str, str] | None = None) -> list[dict]:
    """Group dependency-ready, nonterminal workers by connector and identity."""
    manifest = store.load_mission(mission_id)
    state = store.load_state(mission_id)
    state_workers = {row["worker_id"]: row for row in state["workers"]}
    specs = worker_specs or [row.get("spec", {}) for row in state["workers"]]
    if not specs:
        return []
    spec_lookup = {spec["worker_id"]: spec for spec in specs}
    if len(spec_lookup) != len(specs) or set(spec_lookup) != set(state_workers):
        raise ValueError("Connector-wave worker definitions must uniquely match persisted workers")

    _invalidate_changed_connector_workers(manifest, state, state_workers, spec_lookup)

    groups: dict[tuple, list[tuple[dict, dict, dict]]] = {}
    excluded_by_group: dict[tuple, set[str]] = {}
    for spec in specs:
        worker = state_workers[spec["worker_id"]]
        if worker["status"] in TERMINAL_WORKER_STATES or worker["status"] in {"RUNNING", "EXECUTING", "READY_FOR_EXECUTION"}:
            continue
        if spec.get("connector_independent") is True:
            continue
        ready, blocked_dependencies = _dependencies_satisfied(spec, state_workers)
        if not ready:
            worker["status"] = "WAITING_FOR_DEPENDENCY"
            worker["checkpoints"].append({"at": utc_now(), "state": "WAITING_FOR_DEPENDENCY",
                                          "detail": "connector wave excluded until dependencies complete: " + ", ".join(blocked_dependencies)})
            continue
        connector_id = _worker_connector(spec)
        connector = _connector_for(manifest, connector_id)
        role = spec.get("required_role") or connector.get("environment_role")
        environment = spec.get("expected_environment") or connector.get("environment_url")
        legal_entities = sorted(spec.get("expected_legal_entities") or connector.get("legal_entities", []))
        if not role or not environment:
            raise ValueError(f"Worker {spec['worker_id']} has unresolved connector role/environment identity")
        identity = {"server_identity": connector.get("server_identity"),
                    "environment_url": environment, "environment_role": role,
                    "legal_entities": legal_entities}
        exception_reason = (exception_reasons or {}).get(spec["worker_id"]) or spec.get("wave_exception_reason")
        key = (connector_id, _fingerprint(identity), exception_reason)
        groups.setdefault(key, []).append((spec, worker, identity))
        excluded_by_group.setdefault(key, set())
        worker["status"] = "WAITING_FOR_CONNECTOR"
        worker["connector_wait"] = {"required_connector_id": connector_id, "required_role": role,
                                     "expected_environment_url": environment,
                                     "expected_legal_entities": legal_entities,
                                     "reason": spec.get("connector_wait_reason", "Eligible; waiting for verified active connector"),
                                     "priority": int(spec.get("priority", 0)), "readiness_at": utc_now(),
                                     "wave_id": None}
        worker["checkpoints"].append({"at": utc_now(), "state": "WAITING_FOR_CONNECTOR",
                                      "detail": f"queued for connector wave {connector_id}"})

    existing = {wave["wave_id"]: wave for wave in state.get("connector_waves", [])
                if wave.get("status") not in {"COMPLETE", "CANCELLED"}}
    new_waves = []
    for (connector_id, fingerprint, group_exception), members in groups.items():
        worker_ids = [spec["worker_id"] for spec, _, _ in members]
        identity = members[0][2]
        safe_connector = re.sub(r"[^A-Za-z0-9_-]", "-", connector_id)
        declaration_fingerprint = _declaration_fingerprint(_connector_for(manifest, connector_id))
        batch_fingerprint = hashlib.sha256(json.dumps(sorted(worker_ids), separators=(",", ":")).encode("utf-8")).hexdigest()[:8]
        wave_id = f"{mission_id}-{safe_connector}-{fingerprint[:8]}-{declaration_fingerprint[:8]}-{batch_fingerprint}"
        prior = existing.get(wave_id)
        if (prior and prior.get("status") == "WAITING_FOR_CONNECTOR" and
            prior.get("identity_fingerprint") == fingerprint and
            set(prior["queued_worker_ids"]) == set(worker_ids)):
            wave = prior
        else:
            worker_specs_by_id = {spec["worker_id"]: spec for spec, _, _ in members}
            priority = max(int(spec.get("priority", 0)) for spec, _, _ in members)
            blocker_value = sum(int(spec.get("blocker_removal_value", 0)) for spec, _, _ in members)
            readiness_value = sum(int(spec.get("target_readiness_impact", 0)) for spec, _, _ in members)
            auto_efforts = [spec.get("estimated_automated_effort") for spec, _, _ in members]
            automated = sum(float(value) for value in auto_efforts) if all(isinstance(value, (int, float)) for value in auto_efforts) else "NOT YET MEASURABLE"
            manual_efforts = [spec.get("estimated_manual_effort") for spec, _, _ in members]
            manual = sum(float(value) for value in manual_efforts) if all(isinstance(value, (int, float)) for value in manual_efforts) else "NOT YET MEASURABLE"
            human_efforts = [spec.get("estimated_human_effort") for spec, _, _ in members]
            human = sum(float(value) for value in human_efforts) if all(isinstance(value, (int, float)) for value in human_efforts) else "NOT YET MEASURABLE"
            capabilities = list(dict.fromkeys(str(spec.get("capability", spec["worker_id"])) for spec, _, _ in members))
            total_records = sum(int(spec.get("records_represented", spec.get("records_assessed", 0))) for spec, _, _ in members)
            wave = {"schema_version": 1, "wave_id": wave_id, "mission_id": mission_id,
                    "connector_id": connector_id, "expected_role": identity["environment_role"],
                    "expected_environment": identity["environment_url"],
                    "expected_legal_entities": identity["legal_entities"], "queued_worker_ids": worker_ids,
                    "dependency_status": {"eligible": True, "excluded_worker_ids": sorted(excluded_by_group[(connector_id, fingerprint, group_exception)])},
                    "total_records": total_records, "capabilities": capabilities,
                    "estimated_automated_effort": automated, "estimated_user_effort": "One connector activation and continue",
                    "estimated_manual_effort": manual, "estimated_user_effort_hours": human,
                    "priority": priority + min(len(members), 100) + blocker_value,
                    "blocker_removal_value": blocker_value, "target_readiness_impact": readiness_value,
                    "automation_value": sum(float(value) for value in manual_efforts) - sum(float(value) for value in auto_efforts)
                        if all(isinstance(value, (int, float)) for value in manual_efforts + auto_efforts) else 0,
                    "connector_switch_economy": len(members),
                    "staleness_hours": max((float(spec.get("staleness_hours", 0)) for spec, _, _ in members), default=0),
                    "exception_reason": group_exception,
                    "created_at": utc_now(), "readiness_at": None,
                    "status": "WAITING_FOR_CONNECTOR", "identity_fingerprint": fingerprint,
                    "connector_declaration_fingerprint": declaration_fingerprint,
                    "handoff_reference": None, "checkpoint_reference": None}
            if prior and prior.get("status") == "BLOCKED" and prior.get("identity_fingerprint") == fingerprint:
                wave["wave_id"] = prior["wave_id"]
                wave["created_at"] = prior["created_at"]
        validate_document("connector-wave", wave)
        for wid in worker_ids:
            state_workers[wid]["connector_wait"]["wave_id"] = wave_id
        new_waves.append(wave)

    new_worker_ids = {worker_id for wave in new_waves for worker_id in wave["queued_worker_ids"]}
    current_wave_ids = {wave["wave_id"] for wave in new_waves}
    for prior in state.get("connector_waves", []):
        if prior.get("status") not in {"PLANNED", "WAITING_FOR_CONNECTOR", "READY", "RUNNING"}:
            continue
        if prior.get("wave_id") in current_wave_ids:
            continue
        if not (set(prior.get("queued_worker_ids", [])) & new_worker_ids):
            continue
        if prior.get("status") == "COMPLETE":
            prior["evidence_status"] = "STALE"
            prior["stale_at"] = utc_now()
            prior["stale_worker_ids"] = sorted(set(prior.get("stale_worker_ids", [])) & new_worker_ids)
            continue
        prior["status"] = "BLOCKED"
        prior["exception_reason"] = "Superseded by changed connector identity/configuration fingerprint; history retained"
        prior["evidence_status"] = "STALE"
        prior["stale_at"] = utc_now()
        _record_stale_event(state, {"type": "connector_wave_plan_stale", "wave_id": prior["wave_id"],
            "connector_id": prior.get("connector_id"),
            "previous_fingerprint": prior.get("identity_fingerprint"),
            "current_fingerprint": next((wave.get("identity_fingerprint") for wave in new_waves
                                          if set(prior.get("queued_worker_ids", [])) & set(wave["queued_worker_ids"])), None),
            "previous_declaration_fingerprint": prior.get("connector_declaration_fingerprint"),
            "at": utc_now()})

    new_waves.sort(key=lambda wave: (
        -int(bool(wave.get("exception_reason"))), -len(wave["queued_worker_ids"]),
        -wave.get("blocker_removal_value", 0), -wave.get("target_readiness_impact", 0),
        -wave.get("automation_value", 0), -wave.get("connector_switch_economy", 0),
        -wave.get("staleness_hours", 0), -wave["priority"], wave["created_at"]))
    # Keep terminal history, replace only pending/nonterminal plans.
    state["connector_waves"] = state.get("connector_waves", []) + [
        wave for wave in new_waves if not any(old.get("wave_id") == wave.get("wave_id") for old in state.get("connector_waves", []))]
    state.setdefault("connector_wave_metrics", {"mcp_switches_requested": 0, "workers_batched": 0,
        "capabilities_assessed": 0, "records_assessed": 0, "elapsed_automated_runtime_seconds": 0.0,
        "user_interventions": 0, "retries": 0, "decisions_produced": 0, "gaps_produced": 0,
        "evidence_items": 0, "estimated_equivalent_manual_effort": 0.0})
    store.save_state(state)
    return new_waves


def next_waiting_wave(state: dict) -> dict | None:
    candidates = [wave for wave in state.get("connector_waves", [])
                  if wave.get("status") == "WAITING_FOR_CONNECTOR"]
    return max(candidates, key=lambda wave: (wave.get("priority", 0), len(wave.get("queued_worker_ids", []))), default=None)


def connector_action_text(wave: dict) -> str:
    capabilities = ", ".join(wave["capabilities"])
    entities = ", ".join(wave["expected_legal_entities"]) or "NOT APPLICABLE"
    return ("ACTION REQUIRED\n\nEnable connector:\n" + wave["connector_id"] +
            "\n\nExpected role:\n" + wave["expected_role"] +
            "\n\nExpected environment:\n" + wave["expected_environment"] +
            "\n\nExpected legal entity/entities:\n" + entities +
            f"\n\nQueued workers:\n{len(wave['queued_worker_ids'])}" +
            f"\n\nCapabilities:\n{capabilities}" +
            f"\n\nEstimated automated work:\n{wave['estimated_automated_effort']}" +
            "\n\nExpected user effort:\nOne connector activation and continue\n\nAfter enabling the connector, type:\n\ncontinue")


def _verify_identity(wave: dict, evidence: dict) -> str | None:
    if evidence.get("server_identity") is None:
        return "server identity evidence is missing"
    if _normalized_url(evidence.get("environment_url")) != _normalized_url(wave["expected_environment"]):
        return "environment URL does not match the requested wave"
    if evidence.get("environment_role") != wave["expected_role"]:
        return "environment role does not match the requested wave"
    if sorted(evidence.get("legal_entities", [])) != sorted(wave["expected_legal_entities"]):
        return "legal entity identity does not match the requested wave"
    if evidence.get("read_only") is not True:
        return "Phase 2 requires independently evidenced read-only access"
    if not evidence.get("captured_at") or not evidence.get("evidence_references"):
        return "identity evidence timestamp or evidence reference is missing"
    return None


def continue_wave(store: MissionStore, mission_id: str, identity_evidence: dict) -> dict:
    """Verify the active session and persist one host-executable batch handoff."""
    manifest = store.load_mission(mission_id)
    state = store.load_state(mission_id)
    wave = next_waiting_wave(state)
    if wave is None:
        raise ValueError("No WAITING_FOR_CONNECTOR wave is available")
    if identity_evidence.get("connector_id") != wave["connector_id"]:
        mismatch = "connector ID does not match the requested wave"
    else:
        mismatch = _verify_identity(wave, identity_evidence)
    if mismatch:
        wave["status"] = "BLOCKED"
        wave["exception_reason"] = "Connector mismatch: " + mismatch
        store.save_state(state)
        raise ValueError("CONNECTOR MISMATCH — " + mismatch + "; queued workers were preserved")

    connector = _connector_for(manifest, wave["connector_id"])
    expected_server = connector.get("server_identity")
    if _declaration_fingerprint(connector) != wave.get("connector_declaration_fingerprint"):
        wave["status"] = "BLOCKED"
        wave["exception_reason"] = "Connector declaration fingerprint is stale; re-plan the wave"
        store.save_state(state)
        raise ValueError("CONNECTOR MISMATCH — connector declaration fingerprint is stale; queued workers were preserved")
    if identity_evidence.get("server_identity") != expected_server:
        wave["status"] = "BLOCKED"
        wave["exception_reason"] = "Connector mismatch: server identity does not match declaration"
        store.save_state(state)
        raise ValueError("CONNECTOR MISMATCH — server identity does not match declaration; queued workers were preserved")
    actual_fingerprint = _fingerprint({"server_identity": identity_evidence["server_identity"],
        "environment_url": wave["expected_environment"], "environment_role": wave["expected_role"],
        "legal_entities": sorted(identity_evidence["legal_entities"])})
    if actual_fingerprint != wave["identity_fingerprint"]:
        wave["status"] = "BLOCKED"
        wave["exception_reason"] = "Connector fingerprint is stale; re-plan the wave"
        store.save_state(state)
        raise ValueError("CONNECTOR MISMATCH — connector fingerprint is stale; queued workers were preserved")

    wave["status"] = "READY"
    wave["readiness_at"] = utc_now()
    handoff_dir = store.mission_dir(mission_id) / "handoffs"
    handoff_path = handoff_dir / f"{wave['wave_id']}.yaml"
    worker_lookup = {row["worker_id"]: row for row in state["workers"]}
    batch_workers = []
    batch_workers = []
    worker_states = []
    for worker_id in wave["queued_worker_ids"]:
        worker_state = worker_lookup[worker_id]
        spec = worker_state.get("spec", {})
        if spec.get("mode", "READ_ONLY") != "READ_ONLY":
            raise PermissionError(f"Phase 2 wave rejects non-read-only worker: {worker_id}")
        if spec.get("read_execution_authorized") is not True or not spec.get("approved_scope_id"):
            raise PermissionError(f"Phase 2 handoff requires explicit approved read scope for worker: {worker_id}")
        actions = list(spec.get("permitted_actions", []))
        if any(any(token in str(action).lower() for token in PROHIBITED_ACTIONS) for action in actions):
            raise PermissionError(f"Phase 2 read-only contract rejects worker action(s): {worker_id}")
        batch_workers.append({"worker_id": worker_id, "worker_instructions": spec.get("worker_instructions", "Perform the bounded capability assessment."),
            "approved_scope_id": spec["approved_scope_id"],
            "scope_slice": spec.get("scope_slice", {"capability": worker_state.get("capability")}),
            "permitted_read_operations": actions, "prohibited_operations": list(PROHIBITED_ACTIONS),
            "expected_result_schema": spec.get("output_contract", "worker-result.schema.yaml"),
            "evidence_requirements": list(spec.get("evidence_requirements", [])),
            "stop_conditions": list(spec.get("stop_conditions", []))})
        worker_states.append(worker_state)
    handoff = {"contract_version": 1, "mission_id": mission_id, "wave_id": wave["wave_id"],
        "connector_id": wave["connector_id"], "verified_connector_expectations": {
            "server_identity": identity_evidence["server_identity"], "environment_url": wave["expected_environment"],
            "environment_role": wave["expected_role"], "legal_entities": wave["expected_legal_entities"],
                "read_only": True, "identity_fingerprint": actual_fingerprint,
                "identity_evidence": dict(identity_evidence)},
        "worker_ids": list(wave["queued_worker_ids"]), "workers": batch_workers,
        "phase": 2, "write_count_must_equal": 0, "generated_at": utc_now(),
        "host_execution_required": True,
        "result_persistence": "Import exactly one complete wave result package via import-wave-result."}
    atomic_yaml(handoff_path, handoff)
    for worker_state in worker_states:
        worker_state["status"] = "READY_FOR_EXECUTION"
        worker_state["checkpoints"].append({"at": utc_now(), "state": "READY_FOR_EXECUTION",
                                           "detail": f"released together in connector wave {wave['wave_id']}"})
    wave["status"] = "READY"
    wave["handoff_reference"] = handoff_path.relative_to(store.mission_dir(mission_id)).as_posix()
    state["connector_wave_metrics"]["mcp_switches_requested"] = int(state["connector_wave_metrics"].get("mcp_switches_requested", 0)) + 1
    state["connector_wave_metrics"]["workers_batched"] = int(state["connector_wave_metrics"].get("workers_batched", 0)) + len(batch_workers)
    state["connector_wave_metrics"]["user_interventions"] = int(state["connector_wave_metrics"].get("user_interventions", 0)) + 2
    store.save_state(state)
    return handoff


def import_wave_result(store: MissionStore, mission_id: str, package: dict) -> dict:
    """Validate and persist one complete host result package for a wave."""
    validate_document("wave-result", package)
    state = store.load_state(mission_id)
    wave = next((row for row in state.get("connector_waves", []) if row["wave_id"] == package["wave_id"]), None)
    if not wave:
        raise ValueError("Wave result references an unknown wave")
    if package["mission_id"] != mission_id or wave["mission_id"] != mission_id:
        raise ValueError("Wave result mission ID mismatch")
    if package["connector_id"] != wave["connector_id"]:
        raise ValueError("Wave result connector ID mismatch")
    if wave.get("status") not in {"READY", "RUNNING", "PARTIAL"}:
        raise ValueError("Wave is not released for host execution")
    identity_error = _verify_identity(wave, package["identity_evidence"])
    if package["identity_evidence"].get("connector_id") != wave["connector_id"] or identity_error:
        raise ValueError("Wave result connector identity evidence mismatch: " + (identity_error or "connector ID mismatch"))
    manifest = store.load_mission(mission_id)
    connector = _connector_for(manifest, wave["connector_id"])
    if package["identity_evidence"].get("server_identity") != connector.get("server_identity"):
        raise ValueError("Wave result server identity does not match the declared connector")
    if _declaration_fingerprint(connector) != wave.get("connector_declaration_fingerprint"):
        raise ValueError("Wave result connector declaration fingerprint is stale")
    package_identity = {"server_identity": package["identity_evidence"]["server_identity"],
                        "environment_url": wave["expected_environment"],
                        "environment_role": wave["expected_role"],
                        "legal_entities": sorted(package["identity_evidence"]["legal_entities"])}
    if _fingerprint(package_identity) != wave["identity_fingerprint"]:
        raise ValueError("Wave result connector fingerprint is stale")
    if package["write_count"] != 0:
        raise PermissionError("Phase 2 wave import rejects any nonzero write count")
    result_workers = package["workers"]
    ids = [row.get("worker_id") for row in result_workers]
    expected_ids = list(wave["queued_worker_ids"])
    if len(ids) != len(set(ids)) or set(ids) != set(expected_ids):
        raise ValueError("Wave result worker IDs must exactly match the queued wave worker IDs")
    evidence_refs = set(package["evidence_references"])
    if not evidence_refs:
        raise ValueError("Wave result package must include evidence references")
    for row in result_workers:
        result = row.get("result")
        validate_document("worker-result", result)
        if result.get("worker_id") != row["worker_id"]:
            raise ValueError("Result worker ID does not match its package entry")
        if result.get("metrics", {}).get("actions_performed", 0) != 0:
            raise PermissionError("Phase 2 worker result reports nonzero actions performed")
        try:
            datetime.fromisoformat(result["timestamp"].replace("Z", "+00:00"))
            datetime.fromisoformat(package["generated_at"].replace("Z", "+00:00"))
            datetime.fromisoformat(package["identity_evidence"]["captured_at"].replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            raise ValueError("Wave result timestamps must be ISO-8601") from None
        if not result.get("evidence_references") or not set(result["evidence_references"]).issubset(evidence_refs):
            raise ValueError(f"Worker {row['worker_id']} evidence references must be present in the wave package")

    verification_reference = package["identity_evidence"]["evidence_references"][0]
    verified_provenance = {
        "connector_id": wave["connector_id"],
        "identity_fingerprint": wave["identity_fingerprint"],
        "declaration_fingerprint": wave["connector_declaration_fingerprint"],
        "environment_url": wave["expected_environment"],
        "environment_role": wave["expected_role"],
        "legal_entities": list(wave["expected_legal_entities"]),
        "verification_timestamp": package["identity_evidence"]["captured_at"],
        "verification_reference": verification_reference,
        "environment_identity_evidence": {key: package["identity_evidence"].get(key)
            for key in ("server_identity", "environment_url", "environment_role", "legal_entities", "read_only")},
    }
    for row in result_workers:
        row["result"]["connector_provenance"] = dict(verified_provenance)
        validate_document("worker-result", row["result"])

    checkpoint_path = store.wave_checkpoint_path(mission_id, wave["wave_id"])
    if checkpoint_path.exists():
        previous = load_yaml(checkpoint_path)
        if previous != package:
            raise ValueError("Wave already has a different result checkpoint; refusing overwrite")
    else:
        atomic_yaml(checkpoint_path, package)
    worker_lookup = {row["worker_id"]: row for row in state["workers"]}
    for row in result_workers:
        result = row["result"]
        worker = worker_lookup[row["worker_id"]]
        attempt = max(1, worker.get("attempts", 0))
        if worker.get("stale_result_reference"):
            attempt = max(attempt, int(worker.get("attempts", 0)) + 1)
        result_path = store.save_result(mission_id, result, attempt)
        worker["attempts"] = attempt
        worker["result_reference"] = result_path.relative_to(store.mission_dir(mission_id)).as_posix()
        worker["status"] = result["lifecycle_status"]
        worker["connector_provenance"] = dict(verified_provenance)
        worker["evidence_status"] = "CURRENT"
        worker["stale_result_reference"] = None
        worker["finished_at"] = result["timestamp"]
        worker["checkpoints"].append({"at": utc_now(), "state": worker["status"],
                                      "detail": f"host wave result imported from {wave['wave_id']}"})
    wave["status"] = "COMPLETE" if all(row["result"]["lifecycle_status"] in {"COMPLETE", "PARKED"} for row in result_workers) else "PARTIAL"
    wave["checkpoint_reference"] = checkpoint_path.relative_to(store.mission_dir(mission_id)).as_posix()
    metrics = state["connector_wave_metrics"]
    metrics["capabilities_assessed"] = int(metrics.get("capabilities_assessed", 0)) + len(wave["capabilities"])
    metrics["records_assessed"] = int(metrics.get("records_assessed", 0)) + sum(int(row["result"]["metrics"].get("records_processed", 0)) for row in result_workers)
    metrics["elapsed_automated_runtime_seconds"] = float(metrics.get("elapsed_automated_runtime_seconds", 0)) + sum(float(row["result"]["metrics"].get("runtime_seconds", 0)) for row in result_workers)
    metrics["retries"] = int(metrics.get("retries", 0)) + sum(int(row["result"]["metrics"].get("retry_count", 0)) for row in result_workers)
    metrics["decisions_produced"] = int(metrics.get("decisions_produced", 0)) + sum(len(row["result"].get("decisions", [])) for row in result_workers)
    metrics["gaps_produced"] = int(metrics.get("gaps_produced", 0)) + sum(row["result"].get("classification") == "CLEAR CONFIGURATION GAP" for row in result_workers)
    metrics["evidence_items"] = int(metrics.get("evidence_items", 0)) + len(evidence_refs)
    if isinstance(wave.get("estimated_manual_effort"), (int, float)):
        metrics["estimated_equivalent_manual_effort"] = float(metrics.get("estimated_equivalent_manual_effort", 0)) + float(wave["estimated_manual_effort"])
    if isinstance(wave.get("estimated_user_effort_hours"), (int, float)):
        metrics["estimated_user_effort_hours"] = float(metrics.get("estimated_user_effort_hours", 0)) + float(wave["estimated_user_effort_hours"])
    store.save_state(state)
    return state


def load_wave_result(path: Path) -> dict:
    value = load_yaml(path)
    validate_document("wave-result", value)
    return value


def automation_economics(metrics: dict, capabilities: int) -> str | None:
    manual_value = metrics.get("estimated_equivalent_manual_effort")
    if not isinstance(manual_value, (int, float)) or not isinstance(metrics.get("estimated_user_effort_hours"), (int, float)):
        return None
    manual = float(manual_value)
    automated_hours = float(metrics.get("elapsed_automated_runtime_seconds", 0)) / 3600.0
    user_hours = float(metrics["estimated_user_effort_hours"])
    if capabilities > 0 and manual <= automated_hours + user_hours:
        return "AUTOMATION NOT ECONOMIC"
    return None