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
        if scope_id:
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
