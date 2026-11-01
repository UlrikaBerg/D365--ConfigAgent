"""Bounded Phase 2 live-worker contracts; handlers execute only in the host."""
from __future__ import annotations


READ_ONLY_PROHIBITIONS = ["write", "create", "update", "delete", "transaction", "action execution"]


def ado_capability_inventory_worker(module_id: str, capability_ids: list[str],
                                    connector_id: str = "azure_devops",
                                    approved_scope_id: str | None = None,
                                    read_execution_authorized: bool = False) -> dict:
    if not module_id or not capability_ids:
        raise ValueError("ADO inventory requires a bounded module and at least one capability ID")
    return {
        "worker_id": f"ado-capability-inventory-{module_id.lower().replace(' ', '-')}",
        "worker_type": "ado_capability_inventory", "capability": f"ADO capability inventory: {module_id}",
        "mode": "READ_ONLY", "fixture_only": False, "connector_id": connector_id,
        "approved_scope_id": approved_scope_id, "read_execution_authorized": read_execution_authorized,
        "required_role": "AZURE_DEVOPS", "dependencies": [], "priority": 30,
        "records_represented": len(capability_ids),
        "scope_slice": {"module_id": module_id, "approved_capability_ids": list(capability_ids),
                        "aggregate_configuration_records": True, "full_catalogue": False},
        "worker_instructions": "Retrieve only the named module/capability work packages and aggregate Configuration records beneath each capability; do not create one worker per record.",
        "permitted_actions": ["ado.read_approved_capability_work_items", "ado.read_linked_configuration_records"],
        "prohibited_operations": READ_ONLY_PROHIBITIONS,
        "output_contract": "worker-result.schema.yaml", "stop_conditions": ["scope mapping ambiguous", "requested IDs outside approved scope", "unbounded/full catalogue would be required"],
    }


def target_baseline_worker(capability_id: str, scope_slice: dict,
                           connector_id: str = "target", approved_scope_id: str | None = None,
                           read_execution_authorized: bool = False) -> dict:
    if not capability_id or not scope_slice:
        raise ValueError("Target baseline worker requires a capability ID and bounded scope slice")
    return {
        "worker_id": f"target-baseline-{capability_id.lower().replace('_', '-')}",
        "worker_type": "target_baseline_assessment", "capability": capability_id,
        "mode": "READ_ONLY", "fixture_only": False, "connector_id": connector_id,
        "approved_scope_id": approved_scope_id, "read_execution_authorized": read_execution_authorized,
        "required_role": "TARGET", "dependencies": [], "priority": 50,
        "scope_slice": dict(scope_slice), "worker_instructions": "Assess only required approved settings and an active approved scenario; classify optional setup with no approved scenario as SCENARIO NOT INSTANTIATED. An unreadable form is not a blocker unless a specific required setting is unreadable.",
        "permitted_actions": ["d365.read_approved_capability_settings"],
        "prohibited_operations": READ_ONLY_PROHIBITIONS,
        "output_contract": "worker-result.schema.yaml",
        "stop_conditions": ["identity mismatch", "required setting unreadable", "scope ambiguity", "any write/action is requested"],
    }


def reference_comparison_worker(target_worker_id: str, target_result: dict,
                                capability_id: str, scope_slice: dict,
                                connector_id: str = "reference", approved_scope_id: str | None = None,
                                read_execution_authorized: bool = False) -> dict | None:
    """Create a reference comparison only when target findings justify it."""
    useful = target_result.get("classification") in {
        "CLEAR CONFIGURATION GAP", "EVIDENCE / INTERFACE GAP — BLOCKING",
        "EVIDENCE / INTERFACE GAP — NON-BLOCKING"}
    if not useful:
        return None
    return {
        "worker_id": f"reference-compare-{capability_id.lower().replace('_', '-')}",
        "worker_type": "reference_comparison", "capability": capability_id,
        "mode": "READ_ONLY", "fixture_only": False, "connector_id": connector_id,
        "approved_scope_id": approved_scope_id, "read_execution_authorized": read_execution_authorized,
        "required_role": "REFERENCE", "dependencies": [target_worker_id], "priority": 20,
        "scope_slice": dict(scope_slice), "worker_instructions": "Compare only materially relevant target gaps. The reference is contextual evidence, never a golden copy; target differences alone are not defects.",
        "permitted_actions": ["d365.read_approved_reference_settings"],
        "prohibited_operations": READ_ONLY_PROHIBITIONS,
        "output_contract": "worker-result.schema.yaml",
        "stop_conditions": ["target finding does not establish material comparison value", "identity mismatch", "any write/action is requested"],
    }


def decision_aggregator_spec(worker_ids: list[str]) -> dict:
    return {
        "worker_id": "decision-aggregator", "worker_type": "decision_aggregator",
        "capability": "Capability-level decision aggregation", "mode": "READ_ONLY",
        "fixture_only": True, "connector_independent": True, "connector_requirements": [],
        "dependencies": list(worker_ids), "priority": 10,
        "worker_instructions": "Aggregate relevant worker findings into at most five capability-level decisions; never create record-level review queues.",
        "permitted_actions": ["local.aggregate_capability_decisions"],
        "prohibited_operations": READ_ONLY_PROHIBITIONS,
        "output_contract": "decision-queue.schema.yaml", "stop_conditions": ["source results are incomplete"],
    }
