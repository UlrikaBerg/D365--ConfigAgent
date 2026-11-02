"""Fail-closed contracts for human-approved Phase 3 D365 action batches.

This module validates and persists packages/results only. It never invokes MCP,
D365, DMF, or UX automation; the Super Agent host remains the only executor.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any

from .schema import validate_document
from .store import MissionStore, atomic_yaml, utc_now
from .yamlio import load_yaml

UX_AUTOMATION_DEFAULT = "PROHIBITED"
OUTCOMES = {
    "NO CHANGE REQUIRED",
    "CREATE SUCCESS",
    "UPDATE SUCCESS",
    "COLLISION — FINANSTANT REQUIRED",
    "WRITE REJECTED — CONTRACT LEARNING REQUIRED",
    "READBACK MISMATCH",
    "READBACK FAILED",
    "NOT FOUND AFTER CREATE",
    "AUTOMATION NOT ECONOMIC",
    "BLOCKED — TECHNICAL EXECUTION PATH",
}
SUCCESS_OUTCOMES = {"NO CHANGE REQUIRED", "CREATE SUCCESS", "UPDATE SUCCESS"}
EXECUTABLE_PATHS = {"ODATA", "DMF", "OTHER_PROGRAMMATIC"}


class Phase3ContractError(ValueError):
    """The proposed batch or host result violates a Phase 3 safety contract."""


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def identity_fingerprint(identity: dict) -> str:
    """Match the mission connector identity fingerprint convention."""
    canonical = {
        "connector_id": identity.get("connector_id"),
        "server_identity": identity.get("server_identity"),
        "environment_url": identity.get("environment_url"),
        "environment_role": identity.get("environment_role"),
        "legal_entities": sorted(identity.get("legal_entities", [])),
    }
    return _digest(canonical)


def package_fingerprint(package: dict) -> str:
    content = {key: value for key, value in package.items() if key != "package_sha256"}
    return _digest(content)


def idempotency_key(mission_id: str, scope_id: str, action: dict) -> str:
    material = {
        "mission_id": mission_id,
        "scope_id": scope_id,
        "entity_set": action["entity_set"],
        "operation": action["operation"],
        "natural_key": action["natural_key"],
        "payload": action["payload"],
    }
    return _digest(material)


def build_action_batch(*, mission_id: str, batch_id: str, scope_id: str,
                       capability: str, target: dict, execution_path: str,
                       mechanism_status: str, mechanism_evidence: list[str],
                       actions: list[dict], prerequisites: list[dict],
                       readback_strategy: dict, economics: dict, recovery: dict,
                       ux_exception_approval: dict | None = None,
                       created_at: str | None = None) -> dict:
    """Build an immutable, package-fingerprinted CREATE/UPDATE wave proposal.

    This is planning only. A package is refused unless mechanism support and all
    prerequisites are established. Approval is a separate, one-per-batch record.
    """
    path = execution_path.upper()
    ux_automation = UX_AUTOMATION_DEFAULT
    if path == "UX":
        if (not isinstance(ux_exception_approval, dict)
                or ux_exception_approval.get("status") != "APPROVED"
                or not ux_exception_approval.get("approval_reference")
                or not ux_exception_approval.get("approved_action_ids")):
            raise Phase3ContractError("UX automation is prohibited by default; explicit exceptional Finanstant approval is required")
        ux_automation = "EXCEPTION_APPROVED"
    elif path not in EXECUTABLE_PATHS:
        raise Phase3ContractError(f"Unsupported Phase 3 execution path: {execution_path}")
    if mechanism_status != "SUPPORTED" or not mechanism_evidence:
        raise Phase3ContractError("Entity-specific supported execution mechanism is not proven")
    if any(str(action.get("operation", "")).upper() in {"DELETE", "TRANSACTION"} for action in actions):
        raise Phase3ContractError("DELETE and transaction actions are not supported in Phase 3")
    if not actions:
        raise Phase3ContractError("Action batch must contain at least one action")
    if any(item.get("status") != "SATISFIED" for item in prerequisites):
        raise Phase3ContractError("Unresolved prerequisites prevent action-package creation")
    satisfied_scope_ids = {item.get("scope_id") for item in prerequisites
                           if item.get("status") == "SATISFIED" and item.get("scope_id")}
    if not isinstance(recovery, dict) or not recovery.get("non_destructive_plan"):
        raise Phase3ContractError("A documented non-destructive recovery plan is required")

    prepared_actions = []
    seen_keys: set[str] = set()
    seen_action_ids: set[str] = set()
    for original in actions:
        action = dict(original)
        if action.get("operation") not in {"CREATE", "UPDATE"}:
            raise Phase3ContractError("Phase 3 supports only non-destructive CREATE and UPDATE actions")
        if (not action.get("entity_set") or not isinstance(action.get("natural_key"), dict)
            or not action["natural_key"] or not isinstance(action.get("payload"), dict)
            or not action["payload"]):
            raise Phase3ContractError("Each action needs entity_set, natural_key, and exact payload")
        if not action.get("entity_type") or action.get("scope_disposition") not in {"IN_SCOPE", "ALREADY_SATISFIED"}:
            raise Phase3ContractError("Each action requires entity type and explicit in-scope/satisfied disposition")
        if action.get("scope_disposition") == "IN_SCOPE" and scope_id not in satisfied_scope_ids:
            raise Phase3ContractError("IN_SCOPE action requires a satisfied prerequisite bound to the approved scope")
        if any(action["payload"].get(key) != value for key, value in action["natural_key"].items()):
            raise Phase3ContractError("Payload must contain every natural-key field with the exact key value")
        if action["operation"] == "UPDATE":
            baseline = action.get("expected_before")
            if not isinstance(baseline, dict) or not baseline or any(
                    baseline.get(key) != value for key, value in action["natural_key"].items()):
                raise Phase3ContractError("UPDATE requires a non-empty expected-before baseline matching its natural key")
        key_digest = _digest({"entity_set": action["entity_set"], "natural_key": action["natural_key"]})
        if key_digest in seen_keys:
            raise Phase3ContractError("Duplicate natural key in one coherent batch")
        seen_keys.add(key_digest)
        action["action_id"] = action.get("action_id") or f"{action['entity_set']}:{key_digest[:12]}"
        if not isinstance(action["action_id"], str) or not action["action_id"] or action["action_id"] in seen_action_ids:
            raise Phase3ContractError("Action IDs must be unique non-empty strings")
        seen_action_ids.add(action["action_id"])
        action["idempotency_key"] = idempotency_key(mission_id, scope_id, action)
        action.setdefault("dependencies", [])
        action.setdefault("expected_before", None)
        if not action.get("readback_fields"):
            action["readback_fields"] = list(action["payload"].keys())
        if (not isinstance(action["dependencies"], list)
            or len(set(action["dependencies"])) != len(action["dependencies"])
            or any(dep not in seen_action_ids - {action["action_id"]} for dep in action["dependencies"])):
            raise Phase3ContractError("Action dependencies must reference earlier actions in the coherent batch")
        if not set(action["natural_key"]).union(action["payload"]).issubset(set(action["readback_fields"])):
            raise Phase3ContractError("Readback fields must cover all natural-key and approved-payload fields")
        prepared_actions.append(action)

    target_identity = {key: target.get(key) for key in
                       ("connector_id", "server_identity", "environment_url", "environment_role", "legal_entities")}
    if not all(target_identity.values()):
        raise Phase3ContractError("Target connector identity is incomplete")
    fp = identity_fingerprint(target_identity)
    if target.get("identity_fingerprint") != fp:
        raise Phase3ContractError("Target identity fingerprint does not match declared identity")
    if economics.get("classification") not in {"AUTOMATION ECONOMIC", "AUTOMATION NOT ECONOMIC", "NOT YET MEASURABLE"}:
        raise Phase3ContractError("Economics classification is required")

    package = {
        "schema_version": 1,
        "mission_id": mission_id,
        "batch_id": batch_id,
        "scope_id": scope_id,
        "capability": capability,
        "target": {**target_identity, "identity_fingerprint": fp},
        "execution_path": path,
        "mechanism_status": mechanism_status,
        "mechanism_evidence": list(mechanism_evidence),
        "ux_automation": ux_automation,
        "ux_exception_approval": ux_exception_approval if path == "UX" else None,
        "approval_policy": {"approval_count": 1, "approval_binding": "package_sha256 + target_identity_fingerprint"},
        "collision_policy": {"IDENTICAL": "NO CHANGE REQUIRED", "CONFLICT": "STOP FOR FINANSTANT", "UNVERIFIABLE": "STOP", "ABSENT": "ELIGIBLE AFTER ONE WAVE APPROVAL"},
        "prerequisites": prerequisites,
        "actions": prepared_actions,
        "readback_strategy": readback_strategy,
        "recovery": recovery,
        "economics": economics,
        "created_at": created_at or utc_now(),
    }
    package["package_sha256"] = package_fingerprint(package)
    validate_document("phase3-action-batch", package)
    return package


def _validate_package(package: dict) -> None:
    validate_document("phase3-action-batch", package)
    if package.get("execution_path") == "UX":
        ux_approval = package.get("ux_exception_approval") or {}
        if (package.get("ux_automation") != "EXCEPTION_APPROVED"
                or not ux_approval.get("approval_reference")
                or not ux_approval.get("approved_action_ids")
            or not isinstance(ux_approval.get("approved_action_ids"), list)
                or set(ux_approval.get("approved_action_ids", [])) !=
                    {action.get("action_id") for action in package.get("actions", [])}):
            raise Phase3ContractError("UX automation lacks explicit exceptional Finanstant approval")
    elif package.get("ux_automation") != UX_AUTOMATION_DEFAULT:
        raise Phase3ContractError("UX automation must remain prohibited by default")
    if not package.get("recovery", {}).get("non_destructive_plan"):
        raise Phase3ContractError("Action package recovery plan is missing")
    if package.get("package_sha256") != package_fingerprint(package):
        raise Phase3ContractError("Action package fingerprint mismatch")
    if package.get("target", {}).get("identity_fingerprint") != identity_fingerprint(package["target"]):
        raise Phase3ContractError("Package target identity fingerprint mismatch")


def preflight_batch(package: dict, observed_identity: dict, observations: list[dict], *,
                    captured_at: str | None = None) -> dict:
    """Evaluate exact collision reads for every action in a batch."""
    _validate_package(package)
    if observed_identity.get("identity_fingerprint") != package["target"]["identity_fingerprint"]:
        raise Phase3ContractError("Preflight target identity is stale or mismatched")
    if identity_fingerprint(observed_identity) != package["target"]["identity_fingerprint"]:
        raise Phase3ContractError("Observed target connector identity does not match the package")
    by_id = {row.get("action_id"): row for row in observations}
    expected_ids = {row["action_id"] for row in package["actions"]}
    if len(by_id) != len(observations) or set(by_id) != expected_ids:
        raise Phase3ContractError("Preflight must contain exactly one bounded collision result per action")

    evaluated = []
    for action in package["actions"]:
        observation = by_id[action["action_id"]]
        state = observation.get("read_status")
        record = observation.get("record")
        if state == "UNVERIFIABLE":
            classification = "UNVERIFIABLE"
        elif state == "ABSENT":
            if record is not None:
                raise Phase3ContractError("ABSENT collision result must not include a record")
            classification = "ABSENT" if action["operation"] == "CREATE" else "CONFLICT"
        elif state == "FOUND" and isinstance(record, dict):
            if any(record.get(key) != value for key, value in action["natural_key"].items()):
                classification = "CONFLICT"
            elif action["operation"] == "CREATE":
                required_fields = set(action["natural_key"]) | set(action["payload"])
                if not required_fields.issubset(record):
                    classification = "UNVERIFIABLE"
                else:
                    classification = "IDENTICAL" if all(record.get(key) == value for key, value in action["payload"].items()) else "CONFLICT"
            else:
                expected_before = action.get("expected_before")
                required_fields = set(action["natural_key"]) | (set(expected_before) if isinstance(expected_before, dict) else set())
                if not isinstance(expected_before, dict) or not required_fields.issubset(record):
                    classification = "UNVERIFIABLE"
                else:
                    classification = "UPDATE BASELINE MATCHED" if all(record.get(k) == v for k, v in expected_before.items()) else "CONFLICT"
        else:
            raise Phase3ContractError("Preflight read_status must be ABSENT, FOUND, or UNVERIFIABLE")
        evaluated.append({"action_id": action["action_id"], "classification": classification,
                          "natural_key": action["natural_key"], "observed_record": record,
                          "evidence_references": list(observation.get("evidence_references", []))})
    operation_by_id = {action["action_id"]: action["operation"] for action in package["actions"]}
    eligible = [row["action_id"] for row in evaluated
                if (row["classification"] == "ABSENT" and operation_by_id[row["action_id"]] == "CREATE")
                or row["classification"] == "UPDATE BASELINE MATCHED"]
    exceptions = [row for row in evaluated if row["classification"] in {"CONFLICT", "UNVERIFIABLE"}]
    result = {
        "schema_version": 1,
        "mission_id": package["mission_id"],
        "batch_id": package["batch_id"],
        "package_sha256": package["package_sha256"],
        "target_identity_fingerprint": package["target"]["identity_fingerprint"],
        "captured_at": captured_at or utc_now(),
        "actions": evaluated,
        "eligible_action_ids": eligible,
        "exception_action_ids": [row["action_id"] for row in exceptions],
        "approval_count_required": 1 if eligible else 0,
    }
    result["preflight_sha256"] = _digest(result)
    validate_document("phase3-preflight-result", result)
    return result


def validate_batch_approval(package: dict, preflight: dict, approval: dict, *,
                            now: datetime | None = None, max_preflight_age: timedelta = timedelta(minutes=15)) -> None:
    """Require one approval bound to this exact package, preflight and target."""
    _validate_package(package)
    validate_document("phase3-batch-approval", approval)
    _validate_preflight_binding(package, preflight, now=now, max_preflight_age=max_preflight_age)
    if approval.get("decision") != "APPROVE" or approval.get("approval_count") != 1:
        raise Phase3ContractError("Exactly one explicit approval is required per coherent batch")
    if approval.get("mission_id") != package["mission_id"] or approval.get("batch_id") != package["batch_id"]:
        raise Phase3ContractError("Approval mission/batch binding mismatch")
    if approval.get("package_sha256") != package["package_sha256"]:
        raise Phase3ContractError("Approval does not bind the immutable package fingerprint")
    if approval.get("preflight_sha256") != preflight.get("preflight_sha256"):
        raise Phase3ContractError("Approval does not bind the fresh collision preflight")
    if approval.get("target_identity_fingerprint") != package["target"]["identity_fingerprint"]:
        raise Phase3ContractError("Approval target identity mismatch")
    if sorted(approval.get("approved_action_ids", [])) != sorted(preflight.get("eligible_action_ids", [])):
        raise Phase3ContractError("Approval must cover exactly the collision-eligible batch actions")
    if len(approval.get("approved_action_ids", [])) != len(set(approval.get("approved_action_ids", []))):
        raise Phase3ContractError("Approval action IDs cannot contain duplicates")
    if bool(approval.get("approved_action_ids")) != (preflight.get("approval_count_required") == 1):
        raise Phase3ContractError("Approval count does not match eligible actions")


def _validate_preflight_binding(package: dict, preflight: dict, *, now: datetime | None = None,
                                max_preflight_age: timedelta = timedelta(minutes=15)) -> None:
    if preflight.get("package_sha256") != package["package_sha256"]:
        raise Phase3ContractError("Preflight belongs to a different action package")
    preflight_body = {key: value for key, value in preflight.items() if key != "preflight_sha256"}
    if preflight.get("preflight_sha256") != _digest(preflight_body):
        raise Phase3ContractError("Preflight result fingerprint mismatch")
    if preflight.get("target_identity_fingerprint") != package["target"]["identity_fingerprint"]:
        raise Phase3ContractError("Preflight target fingerprint differs from package")
    expected_ids = {action["action_id"] for action in package["actions"]}
    evaluated = preflight.get("actions", [])
    if len(evaluated) != len(expected_ids) or {row.get("action_id") for row in evaluated} != expected_ids:
        raise Phase3ContractError("Preflight action rows do not exactly match the immutable package")
    operation_by_id = {action["action_id"]: action["operation"] for action in package["actions"]}
    eligible = {row["action_id"] for row in evaluated
                if (row.get("classification") == "ABSENT" and operation_by_id[row["action_id"]] == "CREATE")
                or row.get("classification") == "UPDATE BASELINE MATCHED"}
    exceptions = {row["action_id"] for row in evaluated
                  if row.get("classification") in {"CONFLICT", "UNVERIFIABLE"}}
    if set(preflight.get("eligible_action_ids", [])) != eligible or set(preflight.get("exception_action_ids", [])) != exceptions:
        raise Phase3ContractError("Preflight eligibility/exception IDs do not reconcile to its collision rows")
    if preflight.get("approval_count_required") != (1 if eligible else 0):
        raise Phase3ContractError("Preflight approval count does not reconcile to eligible actions")
    try:
        captured_at = datetime.fromisoformat(preflight["captured_at"].replace("Z", "+00:00"))
    except (ValueError, KeyError, AttributeError):
        raise Phase3ContractError("Preflight timestamp is invalid") from None
    current_time = now or datetime.now(timezone.utc)
    if captured_at.tzinfo is None or current_time - captured_at > max_preflight_age or captured_at > current_time:
        raise Phase3ContractError("Collision preflight is stale or future-dated; repeat exact collision checks")


def _readback_outcome(action: dict, response: dict, readback: dict | None) -> tuple[str, int, int]:
    status = response.get("response_status")
    if int(response.get("attempt_count", 0)) != 1 or int(response.get("retry_count", 0)) != 0:
        raise Phase3ContractError("Mutation retries are prohibited; each action may be attempted once")
    if response.get("attempted_payload") != action["payload"]:
        raise Phase3ContractError("Attempted payload differs from the approved immutable package")
    if status == "REJECTED":
        if not isinstance(response.get("error"), dict) or not response["error"].get("message"):
            raise Phase3ContractError("Rejected writes must preserve authoritative error details")
        return "WRITE REJECTED — CONTRACT LEARNING REQUIRED", 0, 0
    if status == "AMBIGUOUS":
        if readback is None or readback.get("status") in {"FAILED", "UNVERIFIABLE"}:
            return "READBACK FAILED", 0, 0
        if readback.get("status") == "NOT_FOUND":
            return "BLOCKED — TECHNICAL EXECUTION PATH", 0, 0
        actual = readback.get("record")
        if readback.get("status") != "FOUND" or not isinstance(actual, dict):
            return "READBACK FAILED", 0, 0
        required_fields = set(action["readback_fields"]) | set(action["natural_key"]) | set(action["payload"])
        if not required_fields.issubset(actual):
            return "READBACK FAILED", 0, 0
        if any(actual.get(key) != value for key, value in action["natural_key"].items()) or \
                any(actual.get(key) != value for key, value in action["payload"].items()):
            return "READBACK MISMATCH", 1, 1
        return ("CREATE SUCCESS" if action["operation"] == "CREATE" else "UPDATE SUCCESS"), 1, 1
    if status != "SUCCEEDED":
        raise Phase3ContractError("response_status must be SUCCEEDED, REJECTED, or AMBIGUOUS")
    if readback is None or readback.get("status") in {"FAILED", "UNVERIFIABLE"}:
        return "READBACK FAILED", 1, 1
    if readback.get("status") == "NOT_FOUND":
        return "NOT FOUND AFTER CREATE", 1, 1
    actual = readback.get("record")
    if readback.get("status") != "FOUND" or not isinstance(actual, dict):
        return "READBACK FAILED", 1, 1
    required_fields = set(action["readback_fields"]) | set(action["natural_key"]) | set(action["payload"])
    if not required_fields.issubset(actual):
        return "READBACK FAILED", 1, 1
    if any(actual.get(key) != value for key, value in action["natural_key"].items()):
        return "READBACK MISMATCH", 1, 1
    if any(actual.get(key) != value for key, value in action["payload"].items()):
        return "READBACK MISMATCH", 1, 1
    return ("CREATE SUCCESS" if action["operation"] == "CREATE" else "UPDATE SUCCESS"), 1, 1


def reconcile_batch(package: dict, preflight: dict, approval: dict | None, *, current_identity: dict,
                    responses: list[dict], readbacks: list[dict],
                    economics: dict | None = None) -> dict:
    """Validate host-executed results; do not execute or retry mutations."""
    _validate_package(package)
    _validate_preflight_binding(package, preflight)
    if current_identity.get("identity_fingerprint") != package["target"]["identity_fingerprint"] or identity_fingerprint(current_identity) != package["target"]["identity_fingerprint"]:
        raise Phase3ContractError("Target identity became stale before execution-result acceptance")
    eligible_ids = set(preflight.get("eligible_action_ids", []))
    economics_state = economics or package["economics"]
    if economics_state.get("classification") == "AUTOMATION NOT ECONOMIC":
        return uneconomic_batch_result(package, economics_state)
    if eligible_ids:
        if approval is None:
            raise Phase3ContractError("One wave approval is required for executable actions")
        validate_batch_approval(package, preflight, approval)
    elif approval is not None:
        raise Phase3ContractError("No-change/blocked preflight cannot consume an execution approval")
    response_by_id = {row.get("action_id"): row for row in responses}
    readback_by_id = {row.get("action_id"): row for row in readbacks}
    if len(response_by_id) != len(responses) or set(response_by_id) != eligible_ids:
        raise Phase3ContractError("Execution results must exactly match approved eligible actions")
    if len(readback_by_id) != len(readbacks) or not set(readback_by_id).issubset(set(response_by_id)):
        raise Phase3ContractError("Readback results must be unique and relate to attempted actions")

    collision_by_id = {row["action_id"]: row for row in preflight["actions"]}
    action_by_id = {row["action_id"]: row for row in package["actions"]}
    outcomes = []
    for action_id, collision in collision_by_id.items():
        action = action_by_id[action_id]
        if collision["classification"] == "IDENTICAL":
            outcome, writes, affected = "NO CHANGE REQUIRED", 0, 0
            response = None
            readback = {"status": "PRECHECK_IDENTICAL", "record": collision.get("observed_record")}
        elif collision["classification"] in {"CONFLICT", "UNVERIFIABLE"}:
            outcome, writes, affected = "COLLISION — FINANSTANT REQUIRED", 0, 0
            response = None
            readback = None
        elif action_id not in response_by_id:
            outcome, writes, affected = "COLLISION — FINANSTANT REQUIRED", 0, 0
            response = None
            readback = None
        else:
            response = response_by_id[action_id]
            readback = readback_by_id.get(action_id)
            outcome, writes, affected = _readback_outcome(action, response, readback)
        outcomes.append({
            "action_id": action_id,
            "operation": action["operation"],
            "entity_set": action["entity_set"],
            "natural_key": action["natural_key"],
            "approved_payload": action["payload"],
            "attempted_payload": response.get("attempted_payload") if response else None,
            "target_identity": package["target"],
            "collision_result": collision["classification"],
            "response": response,
            "readback": readback,
            "reconciliation": outcome,
            "write_count": writes,
            "affected_records": affected,
            "approval_reference": approval["approval_reference"] if approval else None,
            "evidence_references": sorted(set((response or {}).get("evidence_references", []) + (readback or {}).get("evidence_references", []))),
        })
    successful = [item for item in outcomes if item["reconciliation"] in SUCCESS_OUTCOMES]
    exceptions = [item for item in outcomes if item["reconciliation"] not in SUCCESS_OUTCOMES]
    batch_status = "COMPLETE" if not exceptions else ("PARTIAL" if successful else "BLOCKED")
    economic_status = (economics or package["economics"]).get("classification")
    if economic_status == "AUTOMATION NOT ECONOMIC":
        batch_status = "BLOCKED"
    result = {
        "schema_version": 1,
        "mission_id": package["mission_id"],
        "batch_id": package["batch_id"],
        "package_sha256": package["package_sha256"],
        "target_identity_fingerprint": package["target"]["identity_fingerprint"],
        "approval_reference": approval["approval_reference"] if approval else None,
        "approval_count": 1 if approval else 0,
        "status": batch_status,
        "outcomes": outcomes,
        "exceptions": exceptions,
        "exception_only_escalations": [item["action_id"] for item in exceptions],
        "attempted_writes": len(response_by_id),
        "write_count": sum(item["write_count"] for item in outcomes),
        "affected_records": sum(item["affected_records"] for item in outcomes),
        "retry_count": sum(int((item["response"] or {}).get("retry_count", 0)) for item in outcomes),
        "unknown_write_outcome_action_ids": [item["action_id"] for item in outcomes
            if (item.get("response") or {}).get("response_status") == "AMBIGUOUS"
            and item["reconciliation"] in {"READBACK FAILED", "BLOCKED — TECHNICAL EXECUTION PATH"}],
        "economics": {"classification": economic_status, "evidence": (economics or package["economics"]).get("evidence", [])},
        "ux_automation": package["ux_automation"],
        "completed_at": utc_now(),
    }
    validate_document("phase3-execution-result", result)
    if result.get("ux_automation") != package.get("ux_automation"):
        raise Phase3ContractError("Execution result UX disposition differs from the immutable action package")
    outcome_ids = [row.get("action_id") for row in result["outcomes"]]
    expected_ids = {action["action_id"] for action in package["actions"]}
    if len(outcome_ids) != len(set(outcome_ids)) or set(outcome_ids) != expected_ids:
        raise Phase3ContractError("Execution result outcomes must exactly cover each package action once")
    expected_exceptions = {row["action_id"] for row in result["outcomes"]
                           if row["reconciliation"] not in SUCCESS_OUTCOMES}
    if set(result["exception_only_escalations"]) != expected_exceptions:
        raise Phase3ContractError("Exception-only escalations do not match failed/conflicting outcomes")
    if result["write_count"] != sum(row["write_count"] for row in result["outcomes"]):
        raise Phase3ContractError("Batch write_count does not reconcile to action results")
    if result["affected_records"] != sum(row["affected_records"] for row in result["outcomes"]):
        raise Phase3ContractError("Batch affected_records does not reconcile to action results")
    if result["retry_count"] != 0:
        raise Phase3ContractError("Retry count must remain zero")
    return result


def classify_economics(*, automated_effort: float | None, human_effort: float | None,
                       likely_expert_manual_effort: float | None, ux_automation: bool = False) -> dict:
    if ux_automation:
        raise Phase3ContractError("UX automation is prohibited by default")
    values = (automated_effort, human_effort, likely_expert_manual_effort)
    if any(value is None for value in values):
        return {"classification": "NOT YET MEASURABLE", "evidence": []}
    if any(float(value) < 0 for value in values):
        raise Phase3ContractError("Effort estimates cannot be negative")
    classification = "AUTOMATION NOT ECONOMIC" if float(automated_effort) + float(human_effort) > float(likely_expert_manual_effort) else "AUTOMATION ECONOMIC"
    return {"classification": classification, "evidence": ["Compared measured automated effort plus human overhead with measured likely expert manual effort."]}


def uneconomic_batch_result(package: dict, economics: dict) -> dict:
    """Record an uneconomic proposal as blocked, with zero approvals and writes."""
    _validate_package(package)
    if economics.get("classification") != "AUTOMATION NOT ECONOMIC":
        raise Phase3ContractError("Uneconomic disposition requires AUTOMATION NOT ECONOMIC")
    outcomes = [{
        "action_id": action["action_id"],
        "operation": action["operation"],
        "entity_set": action["entity_set"],
        "natural_key": action["natural_key"],
        "attempted_payload": None,
        "approved_payload": action["payload"],
        "target_identity": package["target"],
        "collision_result": "NOT_EXECUTED",
        "response": None,
        "readback": None,
        "reconciliation": "AUTOMATION NOT ECONOMIC",
        "write_count": 0,
        "affected_records": 0,
        "approval_reference": None,
        "evidence_references": list(economics.get("evidence", [])),
    } for action in package["actions"]]
    result = {
        "schema_version": 1,
        "mission_id": package["mission_id"],
        "batch_id": package["batch_id"],
        "package_sha256": package["package_sha256"],
        "target_identity_fingerprint": package["target"]["identity_fingerprint"],
        "approval_reference": None,
        "approval_count": 0,
        "status": "BLOCKED",
        "outcomes": outcomes,
        "exceptions": outcomes,
        "exception_only_escalations": [row["action_id"] for row in outcomes],
        "attempted_writes": 0,
        "write_count": 0,
        "affected_records": 0,
        "retry_count": 0,
        "economics": economics,
        "ux_automation": package["ux_automation"],
        "completed_at": utc_now(),
    }
    validate_document("phase3-execution-result", result)
    outcome_ids = [row.get("action_id") for row in result.get("outcomes", [])]
    expected_ids = {action["action_id"] for action in package["actions"]}
    if len(outcome_ids) != len(set(outcome_ids)) or set(outcome_ids) != expected_ids:
        raise Phase3ContractError("Execution result outcomes must exactly cover each package action once")
    expected_exceptions = {row.get("action_id") for row in result.get("outcomes", [])
                           if row.get("reconciliation") not in SUCCESS_OUTCOMES}
    if set(result.get("exception_only_escalations", [])) != expected_exceptions:
        raise Phase3ContractError("Exception-only escalations do not match failed/conflicting outcomes")
    if result.get("write_count") != sum(row.get("write_count", 0) for row in result["outcomes"]):
        raise Phase3ContractError("Batch write_count does not reconcile to action results")
    if result.get("affected_records") != sum(row.get("affected_records", 0) for row in result["outcomes"]):
        raise Phase3ContractError("Batch affected_records does not reconcile to action results")
    if result.get("retry_count") != 0:
        raise Phase3ContractError("Retry count must remain zero")
    return result


def persist_phase3_batch(store: MissionStore, mission_id: str, package: dict, *,
                         preflight: dict | None = None, approval: dict | None = None,
                         result: dict | None = None) -> dict:
    """Persist append-only Phase 3 artifacts and summary without touching Phase 2 counters/workers."""
    _validate_package(package)
    if package["mission_id"] != mission_id:
        raise Phase3ContractError("Package mission ID mismatch")
    state = store.load_state(mission_id)
    state.setdefault("write_count", 0)
    batch_id = package["batch_id"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", batch_id):
        raise Phase3ContractError("Batch ID contains unsupported path characters")
    batch_dir = store.mission_dir(mission_id) / "phase3-batches" / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)
    existing_package_path = batch_dir / "action-package.yaml"
    if existing_package_path.exists():
        existing_package = load_yaml(existing_package_path)
        if existing_package.get("package_sha256") != package["package_sha256"]:
            raise Phase3ContractError("Batch ID already belongs to a different immutable package")
    artifacts = [("action-package.yaml", package, "phase3-action-batch")]
    if preflight is not None:
        validate_document("phase3-preflight-result", preflight)
        _validate_preflight_binding(package, preflight)
        artifacts.append(("preflight.yaml", preflight, "phase3-preflight-result"))
    if approval is not None:
        validate_document("phase3-batch-approval", approval)
        if preflight is None:
            raise Phase3ContractError("Approval cannot be persisted without its preflight")
        validate_batch_approval(package, preflight, approval)
        artifacts.append(("approval.yaml", approval, "phase3-batch-approval"))
    if result is not None:
        validate_document("phase3-execution-result", result)
        if preflight is None:
            raise Phase3ContractError("Execution result cannot be persisted without collision preflight")
        if (result.get("mission_id") != mission_id or result.get("batch_id") != batch_id
                or result.get("package_sha256") != package["package_sha256"]
                or result.get("target_identity_fingerprint") != package["target"]["identity_fingerprint"]):
            raise Phase3ContractError("Execution result binding does not match the persisted package")
        if result.get("approval_reference") != (approval.get("approval_reference") if approval else None):
            raise Phase3ContractError("Execution result approval reference differs from persisted batch approval")
        if result.get("approval_count") != (1 if approval else 0):
            raise Phase3ContractError("Execution result approval count differs from persisted batch approval")
        if preflight.get("eligible_action_ids"):
            validate_batch_approval(package, preflight, approval)
        elif approval is not None:
            raise Phase3ContractError("No-change/blocked preflight cannot persist an approval")
        outcome_ids = [row.get("action_id") for row in result.get("outcomes", [])]
        expected_ids = {action["action_id"] for action in package["actions"]}
        if len(outcome_ids) != len(set(outcome_ids)) or set(outcome_ids) != expected_ids:
            raise Phase3ContractError("Persisted execution outcomes must cover each package action once")
        expected_exceptions = {row.get("action_id") for row in result["outcomes"]
                               if row.get("reconciliation") not in SUCCESS_OUTCOMES}
        if set(result.get("exception_only_escalations", [])) != expected_exceptions:
            raise Phase3ContractError("Persisted exception escalation list does not reconcile")
        if (result.get("write_count") != sum(row.get("write_count", 0) for row in result["outcomes"])
                or result.get("affected_records") != sum(row.get("affected_records", 0) for row in result["outcomes"])
                or result.get("retry_count") != 0):
            raise Phase3ContractError("Persisted batch write accounting does not reconcile or retries are nonzero")
        if result.get("economics") != package.get("economics"):
            raise Phase3ContractError("Persisted result economics differ from the immutable action package")
        existing_result_path = batch_dir / "execution-result.yaml"
        if existing_result_path.exists():
            existing_result = json.loads(json.dumps(load_yaml(existing_result_path), ensure_ascii=False, sort_keys=True))
            supplied_result = json.loads(json.dumps(result, ensure_ascii=False, sort_keys=True))
            if existing_result != supplied_result:
                raise Phase3ContractError(f"Refusing to overwrite conflicting historical Phase 3 artifact: {existing_result_path.name}")
        if any(row.get("approval_reference") != (approval.get("approval_reference") if approval else None)
               for row in result["outcomes"]):
            raise Phase3ContractError("Action result approval references differ from the bound batch approval")
        if preflight.get("eligible_action_ids") and approval is None:
            raise Phase3ContractError("Executable Phase 3 result requires its bound batch approval")
        expected_result = reconcile_batch(
            package,
            preflight,
            approval,
            current_identity=package["target"],
            responses=[row["response"] for row in result["outcomes"] if row.get("response") is not None],
            readbacks=[row["readback"] for row in result["outcomes"]
                       if row.get("response") is not None and row.get("readback") is not None],
        )
        expected_body = {key: value for key, value in expected_result.items() if key != "completed_at"}
        supplied_body = {key: value for key, value in result.items() if key != "completed_at"}
        if canonical_json(supplied_body) != canonical_json(expected_body):
            differing_fields = sorted(key for key in set(supplied_body) | set(expected_body)
                                      if supplied_body.get(key) != expected_body.get(key))
            raise Phase3ContractError("Persisted execution result does not reconcile to package, preflight, approval, response, and readback evidence: "
                                      + ", ".join(differing_fields))
        artifacts.append(("execution-result.yaml", result, "phase3-execution-result"))
    for filename, artifact, _schema in artifacts:
        path = batch_dir / filename
        if path.exists():
            existing = json.loads(json.dumps(load_yaml(path), ensure_ascii=False, sort_keys=True))
            current = json.loads(json.dumps(artifact, ensure_ascii=False, sort_keys=True))
            if existing != current:
                raise Phase3ContractError(f"Refusing to overwrite conflicting historical Phase 3 artifact: {path.name}")
        else:
            atomic_yaml(path, artifact)

    phase3 = state.setdefault("phase3_execution", {"schema_version": 1, "ux_automation": UX_AUTOMATION_DEFAULT, "batches": [], "aggregate": {"batch_count": 0, "attempted_writes": 0, "write_count": 0, "affected_records": 0, "retry_count": 0}})
    summary = next((row for row in phase3["batches"] if row["batch_id"] == batch_id), None)
    status = "RESULT_RECORDED" if result else "APPROVAL_RECORDED" if approval else "PREFLIGHT_RECORDED" if preflight else "PACKAGE_PREPARED"
    entry = {
        "batch_id": batch_id,
        "package_sha256": package["package_sha256"],
        "scope_id": package["scope_id"],
        "capability": package["capability"],
        "target_identity_fingerprint": package["target"]["identity_fingerprint"],
        "ux_automation": package["ux_automation"],
        "status": status,
        "lifecycle_status": result["status"] if result else status,
        "package_reference": f"phase3-batches/{batch_id}/action-package.yaml",
        "preflight_reference": f"phase3-batches/{batch_id}/preflight.yaml" if preflight else None,
        "approval_reference": approval.get("approval_reference") if approval else None,
        "execution_result_reference": f"phase3-batches/{batch_id}/execution-result.yaml" if result else None,
        "write_count": result["write_count"] if result else 0,
        "attempted_writes": result["attempted_writes"] if result else 0,
        "affected_records": result["affected_records"] if result else 0,
        "retry_count": result["retry_count"] if result else 0,
        "exception_action_ids": result["exception_only_escalations"] if result else [],
    }
    if summary is None:
        phase3["batches"].append(entry)
    else:
        if summary["package_sha256"] != package["package_sha256"]:
            raise Phase3ContractError("Batch ID already belongs to a different immutable package")
        lifecycle_rank = {"PACKAGE_PREPARED": 0, "PREFLIGHT_RECORDED": 1,
                          "APPROVAL_RECORDED": 2, "RESULT_RECORDED": 3}
        previous_rank = lifecycle_rank.get(summary.get("status"), -1)
        next_rank = lifecycle_rank.get(status, -1)
        if next_rank < previous_rank:
            raise Phase3ContractError("Phase 3 batch lifecycle cannot move backwards")
        if summary.get("status") == "RESULT_RECORDED" and status == "RESULT_RECORDED" and result is None:
            raise Phase3ContractError("A recorded execution result cannot be removed")
        summary.update(entry)
    phase3["aggregate"] = {
        "batch_count": len(phase3["batches"]),
        "attempted_writes": sum(row.get("attempted_writes", 0) for row in phase3["batches"]),
        "write_count": sum(row.get("write_count", 0) for row in phase3["batches"]),
        "affected_records": sum(row.get("affected_records", 0) for row in phase3["batches"]),
        "retry_count": sum(row.get("retry_count", 0) for row in phase3["batches"]),
    }
    phase3["ux_automation"] = ("EXCEPTION_APPROVED"
                                if any(row.get("ux_automation") == "EXCEPTION_APPROVED"
                                       for row in phase3["batches"])
                                else UX_AUTOMATION_DEFAULT)
    validate_document("phase3-execution-state", phase3)
    store.save_state(state)
    return phase3
