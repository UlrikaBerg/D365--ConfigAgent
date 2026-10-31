"""Deterministic local-fixture workers; no MCP or network access."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import time

from .identity import FixtureConnectorVerifier
from .store import utc_now
from .yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
MTO_FIXTURE = ROOT / "mto_orchestrator" / "fixtures" / "mto_demo_phase1.yaml"


def read_mto_fixture() -> dict:
    fixture = load_yaml(MTO_FIXTURE)
    if fixture.get("fixture_only") is not True or fixture.get("rules", {}).get("no_live_import") is not True:
        raise ValueError("MTO migration fixture must remain explicitly fixture-only")
    return fixture


def demo_worker_definitions() -> list[dict]:
    return [
        {
            "worker_id": "target-identity-demo",
            "worker_type": "target_identity_assessment",
            "capability": "Target identity verification (fixture demo)",
            "mode": "READ_ONLY",
            "dependencies": [],
            "connector_requirements": ["target"],
            "permitted_actions": ["fixture.verify_connector_identity"],
            "stop_conditions": ["declared and observed connector identity differ"],
            "output_contract": "worker-result.schema.yaml",
            "fixture_only": True,
            "estimated_manual_effort": 1.0,
            "estimated_automated_effort": 0.1,
            "estimated_human_effort": 0.1,
            "materiality_threshold": 1.2,
        },
        {
            "worker_id": "ado-scope-summary-demo",
            "worker_type": "ado_scope_summary",
            "capability": "ADO scope summary (local fixture; no ADO calls)",
            "mode": "READ_ONLY",
            "dependencies": [],
            "connector_requirements": [],
            "permitted_actions": ["fixture.read_mto_migration_summary"],
            "stop_conditions": ["fixture invalid or not marked fixture-only"],
            "output_contract": "worker-result.schema.yaml",
            "fixture_only": True,
            "estimated_manual_effort": 2.0,
            "estimated_automated_effort": 0.1,
            "estimated_human_effort": 0.1,
            "materiality_threshold": 1.2,
        },
        {
            "worker_id": "mto-evidence-integrity-demo",
            "worker_type": "mto_evidence_integrity",
            "capability": "MTO migration fixture integrity (local only)",
            "mode": "READ_ONLY",
            "dependencies": ["target-identity-demo", "ado-scope-summary-demo"],
            "connector_requirements": [],
            "permitted_actions": ["fixture.validate_mto_migration_summary"],
            "stop_conditions": ["MTO fixture counts do not reconcile"],
            "output_contract": "worker-result.schema.yaml",
            "fixture_only": True,
            "estimated_manual_effort": 1.0,
            "estimated_automated_effort": 0.1,
            "estimated_human_effort": 0.1,
            "materiality_threshold": 1.2,
        },
    ]


def default_worker_definitions(mission: dict) -> list[dict]:
    """Generic local-only Phase 1 lanes for newly created missions."""
    return [
        {
            "worker_id": "mission-scope-validation",
            "worker_type": "mission_scope_validation",
            "capability": "Mission scope provenance integrity",
            "mode": "READ_ONLY", "dependencies": [], "connector_requirements": [],
            "permitted_actions": ["local.validate_mission_scope"],
            "stop_conditions": ["scope authority or reference is unresolved"],
            "output_contract": "worker-result.schema.yaml", "fixture_only": True,
            "estimated_manual_effort": 0.5, "estimated_automated_effort": 0.05,
            "estimated_human_effort": 0.05, "materiality_threshold": 1.2,
        },
        {
            "worker_id": "connector-declaration-assessment",
            "worker_type": "connector_declaration_assessment",
            "capability": "Connector declaration and verification state",
            "mode": "READ_ONLY", "dependencies": [],
            "connector_requirements": [c["connector_id"] for c in mission.get("connectors", [])],
            "permitted_actions": ["local.inspect_connector_declarations"],
            "stop_conditions": ["required connector identity is unresolved"],
            "output_contract": "worker-result.schema.yaml", "fixture_only": True,
            "estimated_manual_effort": 0.5, "estimated_automated_effort": 0.05,
            "estimated_human_effort": 0.05, "materiality_threshold": 1.2,
        },
    ]


def _base_result(spec: dict, started: str, started_clock: float, classification: str,
                 summary: str, decisions: list | None = None, evidence: list | None = None,
                 dependency_status: dict | None = None) -> dict:
    finished = time.monotonic()
    lifecycle = {
        "AUTOMATION NOT ECONOMIC": "PARKED",
        "SCENARIO NOT INSTANTIATED": "PARKED",
        "FINANSTANT DECISION REQUIRED": "WAITING_FOR_FINANSTANT",
        "EVIDENCE / INTERFACE GAP — BLOCKING": "FAILED",
    }.get(classification, "COMPLETE")
    return {
        "schema_version": 1,
        "worker_id": spec["worker_id"],
        "capability": spec["capability"],
        "lifecycle_status": lifecycle,
        "classification": classification,
        "summary": summary,
        "evidence_references": evidence or [],
        "dependency_status": dependency_status or {"ready": True, "dependencies": spec.get("dependencies", [])},
        "decisions": decisions or [],
        "metrics": {
            "started_at": started,
            "finished_at": datetime.now(timezone.utc).isoformat(),
            "runtime_seconds": round(finished - started_clock, 6),
            "records_processed": 0,
            "actions_performed": 0,
            "retry_count": 0,
            "evidence_count": len(evidence or []),
            "fixture_only": True,
        },
        "checkpoint_reference": f"checkpoint:{spec['worker_id']}:complete",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def run_target_identity_worker(spec: dict, mission: dict, fixture: dict,
                               observed_override: dict | None = None,
                               started_at: str | None = None, started_clock: float | None = None) -> dict:
    started_at = started_at or datetime.now(timezone.utc).isoformat()
    started_clock = started_clock if started_clock is not None else time.monotonic()
    time.sleep(0.03)  # Make fixture-lane overlap observable in the local demonstration.
    connector_id = spec["connector_requirements"][0]
    connector = next((row for row in mission.get("connectors", []) if row["connector_id"] == connector_id), None)
    fixture_connector = fixture.get("connector_fixture", {})
    if connector is None:
        return _base_result(spec, started_at, started_clock, "EVIDENCE / INTERFACE GAP — BLOCKING",
                            f"Required declared connector {connector_id!r} is missing.",
                            evidence=["fixture:connector-declaration-missing"])
    declared = {field: connector.get(field) for field in
                ("server_identity", "environment_url", "environment_role", "legal_entities")}
    observed = observed_override or fixture_connector.get("observed", {})
    verification = FixtureConnectorVerifier().verify(declared, observed)
    result = _base_result(
        spec, started_at, started_clock,
        "BASELINE ACCEPTABLE" if verification["status"] == "VERIFIED" else "EVIDENCE / INTERFACE GAP — BLOCKING",
        "Fixture connector identity matches declared target." if verification["status"] == "VERIFIED"
        else "Fixture connector identity does not match the declared target.",
        evidence=["fixture:mto-demo-phase1.yaml#connector_fixture"],
    )
    result["connector_verifications"] = [{"connector_id": connector_id, **verification}]
    result["metrics"]["records_processed"] = 1
    return result


def run_ado_scope_summary_worker(spec: dict, fixture: dict,
                                 started_at: str | None = None, started_clock: float | None = None) -> dict:
    started_at = started_at or datetime.now(timezone.utc).isoformat()
    started_clock = started_clock if started_clock is not None else time.monotonic()
    time.sleep(0.03)  # Make fixture-lane overlap observable in the local demonstration.
    if fixture.get("fixture_only") is not True:
        raise ValueError("ADO scope summary worker accepts local fixtures only")
    scope = fixture["scope"]
    gl = fixture["remaining_general_ledger"]
    decision = {
        "capability": "Fiscal books / local fiscal integration",
        "dedupe_key": "fiscal-books-applicability",
        "question": "Do local requirements make fiscal-book or fiscal-integration capability applicable to MTO1?",
        "affected_record_count": int(gl["finanstant_decision_records"]),
        "evidence_references": ["fixture:mto-demo-phase1.yaml#scope"],
        "recommendation": "Confirm jurisdiction and compliance obligation before selecting setup.",
        "consequence": "Determines whether local fiscal-book configuration is needed.",
        "priority": 20,
        "status": "OPEN",
    }
    summary = (
        f"Fixture summary: GL scope {scope['gl_deliverables']['in_scope']} IN / "
        f"{scope['gl_deliverables']['later']} LATER; Block A has "
        f"{fixture['block_a']['assessable_items_validated']} assessable items validated and "
        f"{fixture['block_a']['d365_configuration_changes_required']} changes required. "
        f"No live ADO reads were made."
    )
    result = _base_result(spec, started_at, started_clock, "BASELINE ACCEPTABLE", summary,
                          decisions=[decision], evidence=["fixture:mto-demo-phase1.yaml#scope",
                                                          "fixture:mto-demo-phase1.yaml#block_a"])
    result["metrics"]["records_processed"] = int(scope["gl_deliverables"]["total"])
    return result


def run_worker(spec: dict, mission: dict, fixture: dict | None) -> dict:
    if spec.get("mode") != "READ_ONLY" or spec.get("fixture_only") is not True:
        raise PermissionError("Phase 1 permits only explicitly fixture-only read-only workers")
    started_at = datetime.now(timezone.utc).isoformat()
    started_clock = time.monotonic()
    if spec["worker_type"] == "target_identity_assessment":
        if fixture is None:
            empty_fixture = {"connector_fixture": {"observed": {}}}
            return run_target_identity_worker(spec, mission, empty_fixture,
                                              observed_override={}, started_at=started_at,
                                              started_clock=started_clock)
        return run_target_identity_worker(spec, mission, fixture, started_at=started_at, started_clock=started_clock)
    if spec["worker_type"] == "ado_scope_summary":
        if fixture is None:
            raise ValueError("ADO scope summary demonstration requires a local fixture")
        return run_ado_scope_summary_worker(spec, fixture, started_at=started_at, started_clock=started_clock)
    if spec["worker_type"] == "mto_evidence_integrity":
        if fixture is None:
            raise ValueError("MTO evidence integrity demonstration requires a local fixture")
        return run_mto_evidence_integrity_worker(spec, fixture, started_at, started_clock)
    if spec["worker_type"] == "mission_scope_validation":
        scope_ok = mission.get("scope", {}).get("authority") == "HUMAN" and bool(mission.get("scope", {}).get("sources"))
        return _base_result(spec, started_at, started_clock,
                            "BASELINE ACCEPTABLE" if scope_ok else "EVIDENCE / INTERFACE GAP — BLOCKING",
                            "Mission records human scope authority and at least one source." if scope_ok
                            else "Mission scope provenance is unresolved.",
                            evidence=["mission.yaml#scope"])
    if spec["worker_type"] == "connector_declaration_assessment":
        required = spec.get("connector_requirements", [])
        lookup = {item["connector_id"]: item for item in mission.get("connectors", [])}
        unresolved = [cid for cid in required if cid not in lookup or
                      not lookup[cid].get("server_identity") or not lookup[cid].get("environment_url") or
                      not lookup[cid].get("legal_entities")]
        unverified = [cid for cid in required if cid in lookup and
                      lookup[cid].get("verification", {}).get("status") != "VERIFIED"]
        ready = not unresolved and not unverified
        summary = "Connector declarations are complete and independently verified." if ready else (
            f"Connector declarations are unresolved: {unresolved}; not independently verified: {unverified}. "
            "Phase 1 performs no live connector calls.")
        return _base_result(spec, started_at, started_clock,
                            "BASELINE ACCEPTABLE" if ready else "EVIDENCE / INTERFACE GAP — BLOCKING",
                            summary, evidence=["mission.yaml#connectors"])
    raise ValueError(f"Unknown Phase 1 fixture worker type: {spec['worker_type']}")


def run_mto_evidence_integrity_worker(spec: dict, fixture: dict,
                                      started_at: str, started_clock: float) -> dict:
    scope = fixture["scope"]["gl_deliverables"]
    block_a = fixture["block_a"]
    remainder = fixture["remaining_general_ledger"]
    valid = (scope["total"] == scope["in_scope"] + scope["later"] and
             block_a["assessable_items_validated"] + len(block_a["non_blocking_evidence_gaps"]) == 8 and
             remainder["assessed_items"] == sum(remainder[key] for key in (
                 "baseline_acceptable", "scenario_not_instantiated", "clear_configuration_gap",
                 "finanstant_decision_records", "non_blocking_evidence_gaps")))
    return _base_result(spec, started_at, started_clock,
                        "BASELINE ACCEPTABLE" if valid else "EVIDENCE / INTERFACE GAP — BLOCKING",
                        "Local MTO migration summary counts reconcile; no GL discovery or live ADO reads performed." if valid
                        else "Local MTO migration summary counts do not reconcile.",
                        evidence=["fixture:mto-demo-phase1.yaml#scope",
                                  "fixture:mto-demo-phase1.yaml#block_a",
                                  "fixture:mto-demo-phase1.yaml#remaining_general_ledger"])
