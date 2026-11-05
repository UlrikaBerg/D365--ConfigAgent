"""Scope-driven, read-only production wave planning from persisted mission state.

This planner never creates a connector wave or performs environment access. It
builds a preview and deterministic capability-sized worker definitions from an
active project's approved scope, target declaration, dependencies, and durable
completion/decision state.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import re
from pathlib import Path
from typing import Any

from .context import load_trusted_context
from .store import MissionStore
from .yamlio import load_yaml


@dataclass(frozen=True)
class CapabilityWork:
    capability_id: str
    display_name: str
    scope_status: str
    scope_mapping: str
    scope_authority: str
    connector_role: str
    connector_id: str | None
    legal_entities: tuple[str, ...]
    dependencies: tuple[str, ...]
    worker_type: str
    target_read_feasibility: str
    reference_connector_requirement: str | None
    priority_class: str
    completion_state_reference: str | None
    parallelism_group: str
    scope_item: dict[str, Any]


def _worker_id(scope_id: str) -> str:
    safe = re.sub(r"[^a-z0-9-]+", "-", scope_id.lower()).strip("-")
    return f"target-assessment-{safe}"


def build_capability_catalogue(scope_items: list[dict], mission: dict,
                               target_connector_id: str = "dynamics365") -> list[CapabilityWork]:
    """Derive capability definitions from approved-scope rows, not module guesses."""
    connector = next((row for row in mission.get("connectors", [])
                      if row.get("connector_id") == target_connector_id), None)
    connector_ok = bool(connector and connector.get("environment_role") == "TARGET" and
                        connector.get("environment_url") and connector.get("legal_entities"))
    rows = []
    for item in scope_items:
        capability_id = item.get("capability_id", item.get("scope_id", ""))
        scope_state = item.get("scope_state", item.get("status", "UNKNOWN"))
        legal_entities = tuple(([item["legal_entity"]] if item.get("legal_entity") else None) or
                       (connector or {}).get("legal_entities", []))
        evidence = item.get("evidence_references", [])
        target_evidence = any(str(ref).startswith("EV-TGT-") for ref in evidence)
        has_scope = scope_state in {"IN", "LATER", "OUT", "UNKNOWN", "IN_SCOPE", "FUTURE", "OUT_OF_SCOPE"}
        feasibility = item.get("target_read_feasibility")
        if feasibility in {"ESTABLISHED", "NOT_ESTABLISHED"}:
            feasible = feasibility
        else:
            feasible = "ESTABLISHED" if connector_ok and target_evidence and has_scope else "NOT_ESTABLISHED"
        source_evidence = any(str(ref).startswith("EV-SRC-") for ref in evidence)
        rows.append(CapabilityWork(
            capability_id=str(capability_id),
            display_name=str(item.get("display_name", item.get("title", capability_id or "Unlabelled capability"))),
            scope_status={"IN": "IN_SCOPE", "LATER": "FUTURE", "OUT": "OUT_OF_SCOPE"}.get(str(scope_state), str(scope_state)),
            scope_mapping=str(item.get("scope_mapping", capability_id)),
            scope_authority=str(item.get("scope_authority", "UNKNOWN")),
            connector_role="TARGET", connector_id=target_connector_id if connector_ok else None,
            legal_entities=legal_entities, dependencies=tuple(item.get("dependencies", [])),
            worker_type="target_baseline_assessment", target_read_feasibility=feasible,
            reference_connector_requirement="OPTIONAL_AFTER_TARGET_GAP" if source_evidence else None,
            priority_class=str(item.get("priority_class") or ("FOUNDATION" if not item.get("dependencies") else "DEPENDENT")),
            completion_state_reference=None, parallelism_group="target-read-only",
            scope_item=item))
    return rows


def _completion_index(state: dict) -> dict[str, list[dict]]:
    by_scope: dict[str, list[dict]] = {}
    for worker in state.get("workers", []):
        spec = worker.get("spec", {})
        scope_id = spec.get("approved_scope_id")
        if scope_id and spec.get("worker_type") != "target_read_feasibility_assessment":
            by_scope.setdefault(scope_id, []).append(worker)
    return by_scope


def _open_decision_scope_ids(state: dict, decisions: dict | None) -> set[str]:
    if not decisions:
        return set()
    worker_scope = {worker["worker_id"]: worker.get("spec", {}).get("approved_scope_id")
                    for worker in state.get("workers", [])}
    scope_ids = set()
    for decision in decisions.get("items", []) + decisions.get("deferred_items", []):
        if decision.get("status") != "OPEN":
            continue
        for worker_id in decision.get("affected_worker_ids", []):
            scope_id = worker_scope.get(worker_id)
            if scope_id:
                scope_ids.add(scope_id)
    return scope_ids


def _status_for_scope(workers: list[dict]) -> tuple[str | None, dict | None]:
    if not workers:
        return None, None
    # A stale result is not completion; a current completed result takes precedence.
    current = [row for row in workers if row.get("status") == "COMPLETE" and row.get("evidence_status") != "STALE"]
    if current:
        return "COMPLETE", current[-1]
    states = {row.get("status") for row in workers}
    if "WAITING_FOR_FINANSTANT" in states:
        return "WAITING_FOR_FINANSTANT", workers[-1]
    if any(row.get("evidence_status") == "STALE" for row in workers):
        return "STALE", workers[-1]
    if "COMPLETE" in states:
        return "COMPLETE", workers[-1]
    return str(workers[-1].get("status", "QUEUED")), workers[-1]


def worker_spec_for(capability: CapabilityWork, connector: dict) -> dict:
    """Build one generic read-only worker definition without enumerating records."""
    scope = capability.scope_item
    return {
        "worker_id": _worker_id(capability.capability_id),
        "worker_type": capability.worker_type,
        "capability": capability.display_name,
        "mode": "READ_ONLY", "fixture_only": False,
        "connector_id": capability.connector_id,
        "required_role": capability.connector_role,
        "expected_environment": connector.get("environment_url"),
        "expected_legal_entities": list(capability.legal_entities),
        "dependencies": [],
        "approved_scope_id": capability.capability_id,
        "read_execution_authorized": True,
        "priority": 90 if capability.priority_class.upper() in {"HIGH", "BLOCKER", "TIME_SENSITIVE"} else
                50 if capability.priority_class == "FOUNDATION" else 40,
        "scope_slice": {"scope_id": capability.capability_id,
                "scope_authority": capability.scope_authority,
                        "design_intent": scope.get("design_intent", ""),
                        "validation_readback": scope.get("validation_readback", ""),
                        "evidence_references": list(scope.get("evidence_references", [])),
                        "legal_entities": list(capability.legal_entities),
                        "max_configuration_records": 25,
                        "transactions": False},
        "worker_instructions": (
            f"Perform a bounded read-only baseline assessment for approved capability {capability.capability_id}. "
            f"Assess only the scope intent: {scope.get('design_intent', '')} "
            "Use target evidence only; do not infer defects from reference differences. "
            "Optional setup without an approved active scenario is SCENARIO NOT INSTANTIATED. "
            "An unreadable form alone is not blocking; block only if a specific required setting is unreadable. "
            "Do not inspect transactions, expand into ADO record-level work, or write."
        ),
        "permitted_actions": ["d365.read_target_configuration"],
        "stop_conditions": ["identity mismatch", "scope cannot be bounded", "specific required setting unreadable", "any write/action requested"],
        "output_contract": "worker-result.schema.yaml",
        "evidence_requirements": ["verified connector identity", "bounded read criteria", "read trace and result count"],
        "reference_connector_requirement": capability.reference_connector_requirement,
        "records_represented": min(25, max(1, len(scope.get("evidence_references", [])))),
    }


class TargetContextError(ValueError):
    """Fail closed with a machine-readable planning blocker, never a default company."""

    def __init__(self, reason: str, message: str):
        super().__init__(message)
        self.result = {"status": "BLOCKED", "reason": reason, "message": message}


def _configured_target_entities(connector: dict, capability: dict | None = None) -> list[str]:
    entities = connector.get("legal_entities")
    if not isinstance(entities, list) or not entities or any(
            not isinstance(entity, str) or not entity.strip() or entity != entity.strip()
            for entity in entities):
        raise TargetContextError("MISSING_TARGET_LEGAL_ENTITY",
                                 "Mission TARGET connector must declare nonempty legal_entities.")
    required = (capability or {}).get("legal_entity_requirement")
    if required and required not in entities:
        raise TargetContextError("TARGET_LEGAL_ENTITY_MISMATCH",
                                 "Capability legal entity is not declared by the mission TARGET connector.")
    return [required] if required else list(entities)


def _blocked_feasibility_plan(state: dict, error: TargetContextError) -> dict:
    return {"mission_id": state["mission_id"], "status": "BLOCKED",
            "blockers": [error.result], "worker_specs": [], "workers_selected": 0,
            "selected_capabilities": [], "expected_connector_switches": 0,
            "expected_user_actions": 0, "preview_only": True}


def feasibility_worker_spec(capability: dict, connector: dict) -> dict:
    """Build a bounded read-feasibility worker; proceed immediately to baseline if feasible."""
    capability_id = capability["capability_id"]
    display = capability["display_name"]
    domain = capability["functional_domain"]
    entities = _configured_target_entities(connector, capability)
    entity_context = ", ".join(entities)
    instructions = (
        f"For approved capability {capability_id} ({display}) in {domain}, first discover whether a safe, bounded, "
        f"read-only target surface in legal entities [{entity_context}] can support future baseline assessment. Identify at most three relevant "
        "D365 entities/forms and metadata; test only exact bounded filters and at most ten configuration/reference "
        "rows total. Do not inspect transactions, personnel/identity details, bulk populations, all configuration, "
        "reference/source environments, ADO, or write. Report feasibility as ESTABLISHED, PARTIAL, or NOT_ESTABLISHED, the "
        "surface, bounded-filter method, entity scope, sufficiency, and next-step readiness. If feasibility is "
        "ESTABLISHED and the bounded evidence is already sufficient, immediately run the corresponding bounded "
        "TARGET baseline assessment in this same active connector session; classify it using the seven Production "
        "Mode results. If the surface is insufficient or unavailable, stop without inferring configuration absence. "
        "Do not create a Finanstant decision from feasibility discovery alone. Optional setup without an approved "
        "active scenario is SCENARIO NOT INSTANTIATED. A form being unreadable is not blocking unless a specific "
        "required setting is proven necessary and unreadable."
    )
    safe_id = re.sub(r"[^a-z0-9-]+", "-", capability_id.lower()).strip("-")
    baseline_worker_id = f"target-baseline-{safe_id}"
    baseline_instructions = (
        f"This is the same-session bounded baseline step for {capability_id} ({display}). "
        f"Use only the configured target legal entities [{entity_context}]. "
        "Run only after the parent feasibility result is ESTABLISHED and the exact read surface/filter is proven. "
        "Inspect only the already discovered bounded configuration surface and return the standard Production "
        "Mode classification, evidence, optional-scenario disposition, and only genuine capability decisions. "
        "No transactions, broad inventory, record-level review, or writes."
    )
    return {
        "worker_id": f"target-feasibility-{safe_id}",
        "worker_type": "target_read_feasibility_assessment",
        "capability": display,
        "mode": "READ_ONLY", "fixture_only": False,
        "connector_id": connector["connector_id"], "required_role": "TARGET",
        "expected_environment": connector["environment_url"],
        "expected_legal_entities": entities,
        "dependencies": [], "approved_scope_id": capability_id,
        "read_execution_authorized": True,
        "priority": 60 if capability.get("priority_class") == "HIGH" else 45,
        "scope_slice": {"capability_id": capability_id, "functional_domain": domain,
                        "design_intent": capability.get("design_intent", ""),
                        "evidence_references": capability.get("evidence_references", []),
                        "max_surfaces": 3, "max_configuration_rows": 10,
                        "transactions": False, "write": False},
        "worker_instructions": instructions,
        "permitted_actions": ["d365.read_target_configuration"],
        "stop_conditions": ["connector identity mismatch", "retrieval cannot be bounded", "privacy-sensitive records required", "any transaction or write required"],
        "output_contract": "worker-result.schema.yaml",
        "evidence_requirements": ["verified connector identity", "surface and metadata references", "filter criteria", "read trace and result count"],
        "records_represented": min(10, max(1, len(capability.get("evidence_references", [])))),
        "read_feasibility_worker": True,
        "same_session_baseline_if_established": True,
        "same_session_baseline_worker": {"worker_id": baseline_worker_id,
            "worker_type": "target_baseline_assessment", "instructions": baseline_instructions,
            "mode": "READ_ONLY", "permitted_actions": ["d365.read_target_configuration"],
            "depends_on_feasibility_worker": f"target-feasibility-{safe_id}"},
    }


def select_read_feasibility_wave(mission: dict, state: dict, catalogue_doc: dict,
                                 decisions: dict | None = None, limit: int = 12) -> dict:
    """Select an autonomous, breadth-balanced batch of approved IN feasibility work."""
    if limit < 1:
        raise ValueError("Feasibility wave limit must be positive")
    capabilities = catalogue_doc.get("capabilities", [])
    target = next((row for row in mission.get("connectors", [])
                   if row.get("environment_role") == "TARGET" and row.get("connector_id") == "dynamics365"), None)
    if not target:
        raise ValueError("Persisted mission has no declared dynamics365 TARGET connector")
    try:
        _configured_target_entities(target)
    except TargetContextError as error:
        return _blocked_feasibility_plan(state, error)
    completion = _completion_index(state)
    open_decisions = _open_decision_scope_ids(state, decisions)
    feasibility_state = state.get("capability_read_feasibility", {})
    existing_workers = {row["worker_id"]: row for row in state.get("workers", [])}
    completed, excluded, candidates = [], [], []
    for capability in capabilities:
        capability_id = capability["capability_id"]
        if capability.get("scope_state") == "LATER":
            excluded.append({"capability_id": capability_id, "reason": "LATER_NOT_REQUESTED"})
            continue
        if capability.get("scope_state") == "OUT":
            excluded.append({"capability_id": capability_id, "reason": "OUT_OF_SCOPE"})
            continue
        if capability.get("scope_state") != "IN":
            excluded.append({"capability_id": capability_id, "reason": "UNKNOWN_SCOPE"})
            continue
        if capability.get("preserved_completion") is True:
            completed.append(capability_id)
            excluded.append({"capability_id": capability_id, "reason": "PRESERVED_COMPLETED_CAPABILITY"})
            continue
        status, _ = _status_for_scope(completion.get(capability_id, []))
        if status == "COMPLETE":
            completed.append(capability_id)
            excluded.append({"capability_id": capability_id, "reason": "COMPLETED_CURRENT_EVIDENCE"})
            continue
        if status == "STALE":
            excluded.append({"capability_id": capability_id, "reason": "STALE_RESULT_REQUIRES_REASSESSMENT_FLOW"})
            continue
        if feasibility_state.get(capability_id, {}).get("status") in {"ESTABLISHED", "PARTIAL", "NOT_ESTABLISHED"}:
            excluded.append({"capability_id": capability_id, "reason": "FEASIBILITY_ALREADY_ASSESSED"})
            continue
        if capability.get("target_read_feasibility") != "NOT_ESTABLISHED":
            excluded.append({"capability_id": capability_id, "reason": "NOT_A_FEASIBILITY_CANDIDATE"})
            continue
        decision_dependencies = set(capability.get("decision_dependencies", [])) | set(capability.get("dependencies", []))
        decision_blockers = sorted(decision_dependencies & open_decisions)
        if decision_blockers:
            excluded.append({"capability_id": capability_id, "reason": "WAITING_FOR_FINANSTANT",
                             "decision_dependencies": decision_blockers})
            continue
        if capability.get("connector_role") != "TARGET" or (
            capability.get("legal_entity_requirement") and
            capability["legal_entity_requirement"] not in target["legal_entities"]):
            excluded.append({"capability_id": capability_id, "reason": "UNSUPPORTED_TARGET_CONNECTOR_OR_ENTITY"})
            continue
        worker_id = f"target-feasibility-{re.sub(r'[^a-z0-9-]+', '-', capability_id.lower()).strip('-')}"
        if worker_id in existing_workers:
            excluded.append({"capability_id": capability_id, "reason": "FEASIBILITY_WORKER_ALREADY_QUEUED"})
            continue
        candidates.append(capability)

    # Round-robin domains for breadth; catalogue order is stable within each domain.
    by_domain: dict[str, list[dict]] = {}
    for capability in candidates:
        by_domain.setdefault(capability["functional_domain"], []).append(capability)
    domain_order = list(by_domain)
    balanced = []
    while any(by_domain.values()):
        for domain in domain_order:
            if by_domain[domain]:
                balanced.append(by_domain[domain].pop(0))
    selected = balanced[:limit]
    deferred = [{"capability_id": row["capability_id"], "reason": "FEASIBILITY_WAVE_SIZE_LIMIT"}
                for row in balanced[limit:]]
    specs = [feasibility_worker_spec(row, target) for row in selected]
    return {"mission_id": state["mission_id"], "connector_id": target["connector_id"],
            "expected_role": "TARGET", "expected_environment": target["environment_url"],
            "expected_legal_entities": list(target["legal_entities"]),
            "in_capabilities_total": sum(row.get("scope_state") == "IN" for row in capabilities),
            "completed_capabilities_excluded": completed,
            "waiting_for_finanstant_excluded": [row for row in excluded if row["reason"] == "WAITING_FOR_FINANSTANT"],
            "excluded": excluded + deferred, "eligible_capabilities": candidates,
            "selected_capabilities": selected, "worker_specs": specs,
            "workers_selected": len(specs), "workers_deferred": deferred,
            "expected_connector_switches": 1 if specs else 0,
            "expected_user_actions": 2 if specs else 0,
            "workers_per_connector_switch": len(specs) if specs else 0,
            "pending_decisions_not_blocking": len(open_decisions),
            "preview_only": True}


def prepare_read_feasibility_wave(repository_root: Path, store: MissionStore,
                                 mission_id: str, limit: int = 12) -> dict:
    """Persist one human-gated TARGET feasibility wave; never access a connector."""
    from .connector_waves import plan_connector_waves
    from .store import initial_state

    root = Path(repository_root).resolve(strict=True)
    context = load_trusted_context(root)
    manifest = store.load_mission(mission_id)
    if manifest["mission"]["project_id"] != context["project_id"]:
        raise ValueError("Mission project does not match the active project")
    project_manifest = load_yaml(root / context["manifest_path"])
    if project_manifest.get("project", {}).get("id") != manifest["mission"]["project_id"]:
        raise ValueError("Active project ID does not match its project manifest")
    state = store.load_state(mission_id)
    target = next((row for row in manifest.get("connectors", [])
                   if row.get("environment_role") == "TARGET" and row.get("connector_id") == "dynamics365"), {})
    try:
        entities = _configured_target_entities(target)
        project_entities = {row.get("id") for row in project_manifest.get("legal_entities", {}).get("copies", [])}
        project_entities.add(project_manifest.get("legal_entities", {}).get("base", {}).get("id"))
        project_entities.add(project_manifest.get("environments", {}).get("target", {}).get("base_legal_entity"))
        project_entities.discard(None)
        if not project_entities:
            raise TargetContextError("MISSING_PROJECT_TARGET_LEGAL_ENTITY",
                                     "Active project must declare target legal entities before preparing a gate.")
        if not set(entities).issubset(project_entities):
            raise TargetContextError("TARGET_PROJECT_LEGAL_ENTITY_MISMATCH",
                                     "Mission TARGET legal entities do not match the active project declaration.")
        if not target.get("environment_url"):
            raise TargetContextError("MISSING_TARGET_ENVIRONMENT",
                                     "Mission TARGET connector must declare its environment URL.")
    except TargetContextError as error:
        return {"plan": _blocked_feasibility_plan(state, error), "waves": [], "gate": None}
    catalogue_ref = manifest.get("scope", {}).get("capability_catalogue_reference")
    if not catalogue_ref:
        raise ValueError("Mission does not declare its approved capability catalogue")
    catalogue_path = (root / catalogue_ref).resolve(strict=True)
    if not catalogue_path.is_relative_to(root):
        raise ValueError("Capability catalogue path escapes the repository")
    catalogue_doc = load_yaml(catalogue_path)
    decisions = store.load_decisions(mission_id) if store.decisions_path(mission_id).is_file() else None
    plan = select_read_feasibility_wave(manifest, state, catalogue_doc, decisions, limit)
    if not plan["worker_specs"]:
        return {"plan": plan, "waves": [], "gate": None}

    nonterminal = {"QUEUED", "WAITING_FOR_CONNECTOR", "RUNNING", "READY_FOR_EXECUTION", "EXECUTING"}
    pending_target_workers = [row["worker_id"] for row in state["workers"]
        if row.get("status") in nonterminal and ("dynamics365" in row.get("connector_requirements", []) or
            row.get("spec", {}).get("connector_id") == "dynamics365" or
            "dynamics365" in row.get("spec", {}).get("connector_requirements", []))]
    if pending_target_workers:
        raise ValueError("Cannot create a second TARGET gate while connector workers are pending: " +
                         ", ".join(pending_target_workers))

    planned_ids = {row["worker_id"] for row in plan["worker_specs"]}
    new_workers = initial_state(manifest, plan["worker_specs"])["workers"]
    if planned_ids & {row["worker_id"] for row in state["workers"]}:
        raise ValueError("Selected feasibility worker IDs already exist in mission state")
    state["workers"].extend(new_workers)
    state["dependency_graph"]["nodes"].extend(row["worker_id"] for row in new_workers)
    state["efficiency_metrics"]["worker_count"] = len(state["workers"])
    state.setdefault("capability_catalogue_snapshot", [])
    previous_snapshot = {row.get("capability_id"): row for row in state["capability_catalogue_snapshot"]}
    state["capability_catalogue_snapshot"] = [
        {"capability_id": row["capability_id"], "scope_state": row["scope_state"],
         "target_read_feasibility": state.get("capability_read_feasibility", {}).get(
             row["capability_id"], {}).get("status", row["target_read_feasibility"]),
         **({"feasibility_result_reference": previous_snapshot[row["capability_id"]].get("feasibility_result_reference")}
            if row["capability_id"] in previous_snapshot and previous_snapshot[row["capability_id"]].get("feasibility_result_reference") else {})}
        for row in catalogue_doc.get("capabilities", [])]
    metrics = state.setdefault("connector_wave_metrics", {})
    metrics.setdefault("feasibility_workers_queued", 0)
    metrics["feasibility_workers_queued"] += len(new_workers)
    state["status"] = "ACTIVE"
    manifest["mission"]["status"] = "ACTIVE"
    store.save_mission(manifest)
    store.save_state(state)

    all_specs = [row.get("spec", {}) for row in store.load_state(mission_id)["workers"]]
    waves = plan_connector_waves(store, mission_id, all_specs)
    if len(waves) != 1 or set(waves[0]["queued_worker_ids"]) != planned_ids:
        raise ValueError("Feasibility preparation did not produce exactly one wave containing all selected workers")
    gate = {
        "title": "ACTION REQUIRED",
        "enable": "dynamics365",
        "expected": f"{plan['expected_role']} / {plan['expected_environment']} / {', '.join(plan['expected_legal_entities'])}",
        "feasibility_workers_queued": len(plan["worker_specs"]),
        "capabilities": [f"{row['capability_id']} — {row['display_name']}" for row in plan["selected_capabilities"]],
        "expected_user_effort": "One connector activation + continue",
        "instruction": "Type continue when enabled.",
        "wave_id": waves[0]["wave_id"],
    }
    return {"plan": plan, "waves": waves, "gate": gate}


def plan_production_target_wave(mission: dict, state: dict, scope_items: list[dict],
                                decisions: dict | None = None, preferred_size: int = 8,
                                minimum_economic_size: int = 4) -> dict:
    """Plan a pure local preview, excluding completed and blocked capabilities."""
    if mission.get("mission", {}).get("mission_id") != state.get("mission_id"):
        raise ValueError("Mission and orchestration state IDs do not match")
    if not 1 <= preferred_size <= 8:
        raise ValueError("Preferred target-wave size must be from 1 through 8")
    connectors = mission.get("connectors", [])
    target = next((row for row in connectors if row.get("environment_role") == "TARGET"), None)
    if not target:
        raise ValueError("Mission does not declare a TARGET connector")
    catalogue = build_capability_catalogue(scope_items, mission, target["connector_id"])
    dynamic_feasibility = state.get("capability_read_feasibility", {})
    dynamic_snapshot = {row.get("capability_id"): row.get("target_read_feasibility")
                        for row in state.get("capability_catalogue_snapshot", [])}
    catalogue = [replace(row, target_read_feasibility=dynamic_feasibility.get(row.capability_id, {}).get(
        "status", dynamic_snapshot.get(row.capability_id, row.target_read_feasibility))) for row in catalogue]
    by_id = {row.capability_id: row for row in catalogue}
    completions = _completion_index(state)
    open_decisions = _open_decision_scope_ids(state, decisions)
    completed_ids: set[str] = set()
    stale_ids: set[str] = set()
    current_status: dict[str, str] = {}
    for scope_id, workers in completions.items():
        status, _ = _status_for_scope(workers)
        if status == "COMPLETE":
            completed_ids.add(scope_id)
        elif status == "STALE":
            stale_ids.add(scope_id)
        elif status:
            current_status[scope_id] = status
    for capability in catalogue:
        if capability.scope_item.get("preserved_completion") is True:
            completed_ids.add(capability.capability_id)
    catalogue = [replace(row, completion_state_reference=next(
        (worker["worker_id"] for worker in reversed(completions.get(row.capability_id, []))
         if worker.get("status") == "COMPLETE"), None)) for row in catalogue]
    for row in catalogue:
        if row.scope_item.get("preserved_completion") is True:
            completed_ids.add(row.capability_id)

    considered = [row for row in catalogue if row.scope_status == "IN_SCOPE"]
    excluded: list[dict] = []
    eligible: list[CapabilityWork] = []
    for capability in catalogue:
        if capability.scope_status == "OUT_OF_SCOPE":
            excluded.append({"capability_id": capability.capability_id, "reason": "OUT_OF_SCOPE"})
            continue
        if capability.scope_status == "FUTURE":
            excluded.append({"capability_id": capability.capability_id, "reason": "LATER_NOT_REQUESTED"})
            continue
        if capability.scope_status != "IN_SCOPE":
            excluded.append({"capability_id": capability.capability_id, "reason": "UNKNOWN_SCOPE"})
            continue
        if capability.capability_id in completed_ids:
            excluded.append({"capability_id": capability.capability_id, "reason": "COMPLETED_CURRENT_EVIDENCE"})
            continue
        blockers = []
        dependencies = list(dict.fromkeys(list(capability.dependencies) +
                          list(capability.scope_item.get("decision_dependencies", []))))
        for dependency in dependencies:
            dependency_capability = by_id.get(dependency)
            if dependency_capability and dependency_capability.scope_item.get("dependency_status") == "NOT_ESTABLISHED":
                # Preserve the uncertainty without inventing a sequence or blocking the approved capability.
                continue
            if dependency in open_decisions:
                blockers.append({"dependency": dependency, "reason": "WAITING_FOR_FINANSTANT"})
            elif dependency in completed_ids:
                continue
            elif dependency in stale_ids:
                blockers.append({"dependency": dependency, "reason": "STALE_DEPENDENCY_REQUIRES_REASSESSMENT"})
            else:
                blockers.append({"dependency": dependency,
                                 "reason": "DEPENDENCY_" + current_status.get(dependency, "NOT_COMPLETED")})
        if blockers:
            excluded.append({"capability_id": capability.capability_id,
                             "reason": "BLOCKED_DEPENDENCY", "blockers": blockers})
            continue
        if capability.target_read_feasibility not in {"ESTABLISHED", "BOUNDED_TARGET_READ_CANDIDATE"}:
            excluded.append({"capability_id": capability.capability_id, "reason": "TARGET_READ_FEASIBILITY_NOT_ESTABLISHED"})
            continue
        eligible.append(capability)

    # Stable order follows the approved scope sequence; no module/task expansion is invented.
    selected = eligible[:preferred_size]
    deferred = [{"capability_id": row.capability_id, "reason": "PREFERRED_WAVE_SIZE_LIMIT"}
                for row in eligible[preferred_size:]]
    no_other_work_unblocks_without_selected = False
    exception_reason = None
    if len(selected) == 1 and selected[0].priority_class.upper() in {"HIGH", "BLOCKER", "TIME_SENSITIVE"}:
        exception_reason = "Explicit high-priority capability exception permits a smaller connector wave."
    if len(selected) == 1 and exception_reason is None:
        selected_id = selected[0].capability_id
        no_other_work_unblocks_without_selected = any(
            selected_id in capability.dependencies for capability in catalogue
            if capability.scope_status == "IN_SCOPE" and capability.capability_id not in completed_ids)
    if len(selected) < minimum_economic_size and selected and no_other_work_unblocks_without_selected and exception_reason is None:
        exception_reason = "Only eligible predecessor; completing this capability is required before dependent IN_SCOPE work can become eligible."
    should_gate = bool(selected) and (len(selected) >= minimum_economic_size or exception_reason is not None)
    underfilled = bool(len(selected) < minimum_economic_size and len(eligible) < minimum_economic_size)
    if selected and len(selected) < minimum_economic_size and not exception_reason:
        underfilled_reason = "Eligible same-connector work is below minimum economic batch size; wait rather than request an activation."
    elif underfilled:
        underfilled_reason = exception_reason or "No additional independent IN_SCOPE TARGET capabilities are eligible under current scope/dependency state."
    else:
        underfilled_reason = None

    decision_blocked = [row for row in excluded if any(blocker["reason"] == "WAITING_FOR_FINANSTANT"
                                                       for blocker in row.get("blockers", []))]
    status_counts = {"WAITING_FOR_FINANSTANT": len(decision_blocked),
                     "WAITING_FOR_DEPENDENCY": sum(row["reason"] == "BLOCKED_DEPENDENCY" and
                                                    not any(blocker["reason"] == "WAITING_FOR_FINANSTANT"
                                                            for blocker in row.get("blockers", []))
                                                    for row in excluded)}
    return {
        "mission_id": state["mission_id"], "connector_id": target["connector_id"],
        "expected_role": target.get("environment_role"), "expected_environment": target.get("environment_url"),
        "expected_legal_entities": list(target.get("legal_entities", [])),
        "catalogue": catalogue, "considered_in_scope": [row.capability_id for row in considered],
        "completed_exclusions": [row for row in excluded if row["reason"] == "COMPLETED_CURRENT_EVIDENCE"],
        "excluded": excluded + deferred, "eligible_capabilities": eligible, "selected_capabilities": selected,
        "selected_worker_specs": [worker_spec_for(row, target) for row in selected],
        "waiting_for_finanstant_dependencies": sorted(open_decisions),
        "pending_decisions_not_blocking": len(open_decisions),
        "decision_blocked_capabilities": [row["capability_id"] for row in decision_blocked],
        "dependency_summary": status_counts,
        "eligible_worker_count": len(eligible), "selected_worker_count": len(selected),
        "workers_deferred": deferred, "estimated_user_actions": 2 if should_gate else 0,
        "workers_per_connector_switch": len(selected) if should_gate else 0,
        "should_create_connector_gate": should_gate,
        "underfilled": underfilled, "underfilled_reason": underfilled_reason,
        "exception_reason": exception_reason,
        "preview_only": True,
    }


def load_mission_plan(repository_root: Path, store: MissionStore, mission_id: str) -> dict:
    """Resolve scope from the active project's manifest; do not modify mission state."""
    root = Path(repository_root).resolve(strict=True)
    context = load_trusted_context(root)
    manifest = store.load_mission(mission_id)
    if manifest["mission"]["project_id"] != context["project_id"]:
        raise ValueError("Mission project does not match the active project")
    project_manifest = load_yaml(root / context["manifest_path"])
    catalogue_ref = manifest.get("scope", {}).get("capability_catalogue_reference")
    scope_path = catalogue_ref or project_manifest.get("project_files", {}).get("approved_scope")
    if not scope_path:
        raise ValueError("Mission or active project manifest does not declare a scope/capability catalogue")
    scope_file = (root / scope_path).resolve(strict=True) if catalogue_ref else (Path(context["manifest_path"]).parent / scope_path).resolve(strict=True)
    if not scope_file.is_relative_to(root):
        raise ValueError("Approved scope path escapes repository")
    scope_doc = load_yaml(scope_file)
    state = store.load_state(mission_id)
    decisions = store.load_decisions(mission_id) if store.decisions_path(mission_id).is_file() else None
    items = scope_doc.get("capabilities", scope_doc.get("scope", {}).get("items", []))
    return plan_production_target_wave(manifest, state, items, decisions)


def render_preview(plan: dict) -> str:
    lines = ["# NEXT TARGET WAVE PREVIEW", "", "- Mode: Preview only; no workers released",
        f"- Connector: {plan['connector_id']}", f"- Expected: {plan['expected_role']} / {', '.join(plan['expected_legal_entities'])}",
        f"- Eligible workers: {plan['eligible_worker_count']}", f"- Workers selected: {plan['selected_worker_count']}"]
    if plan["selected_capabilities"]:
        lines.extend(["", "## Capabilities"])
        lines.extend(f"- {row.display_name} ({row.capability_id})" for row in plan["selected_capabilities"])
    lines.extend(["", f"- Completed work excluded: {len(plan['completed_exclusions'])}",
                  f"- Blocked/noneligible capabilities: {len(plan['excluded'])}",
                  f"- Open decisions: {plan['pending_decisions_not_blocking']}",
                  f"- Capabilities waiting on Finanstant decision: {len(plan['decision_blocked_capabilities'])}",
                  f"- Expected user actions: {plan['estimated_user_actions']}",
                  f"- Workers per connector switch: {plan['workers_per_connector_switch']}"])
    if plan["underfilled"]:
        lines.extend(["", f"**WAVE UNDERFILLED — {plan['underfilled_reason']}**"])
    if plan["exception_reason"]:
        lines.extend(["", f"- Small-wave exception: {plan['exception_reason']}"])
    if plan["excluded"]:
        lines.extend(["", "## Exclusion reasons"])
        for item in plan["excluded"]:
            detail = item["reason"]
            if item.get("blockers"):
                detail += ": " + "; ".join(f"{blocker['dependency']}={blocker['reason']}" for blocker in item["blockers"])
            lines.append(f"- {item['capability_id']}: {detail}")
    return "\n".join(lines) + "\n"
