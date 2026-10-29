"""Pure session-review normalization. No filesystem, Excel, D365 or ADO writes.

The caller supplies trusted active-project policy and a verified identity assertion
from an authorized human/identity provider, NEVER from editable workbook cells.
It must validate workbook identity, protected content and original submission hash
before calling this function. Returned planning records are not execution tokens.
"""
from __future__ import annotations

import copy
import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Callable

from approval_provenance import ProvenanceError, authorization_class, validate_provenance

CHOICES = {"APPROVE": "APPROVED", "APPROVE_WITH_CHANGE": "APPROVED_WITH_CHANGE",
           "REJECT": "REJECTED", "DEFER": "DEFERRED", "REQUEST_EVIDENCE": "EVIDENCE_REQUESTED"}
INPUT_FIELDS = {"reviewer_decision", "override_value", "reviewer_comment", "deferral_reason",
                "dependency_reference", "evidence_request"}


class NormalizationError(ValueError):
    """Invalid or unauthorized submission; canonical input is never mutated."""


def fingerprint(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise NormalizationError(message)


def build_review_session(project_policy: dict, pack: dict, session_id: str,
                         authorization_policy_reference: str, *, reviewer_id: str) -> dict:
    """Bind exactly one policy-authorized human; never authenticate that human."""
    _require(project_policy.get("project_id") == pack.get("project_id") and project_policy.get("enabled") is True,
             "Trusted project policy must match pack before building a review session")
    _require(isinstance(session_id, str) and bool(session_id.strip()) and isinstance(authorization_policy_reference, str)
             and bool(authorization_policy_reference.strip()), "Session ID and authorization policy provenance are required")
    _require(isinstance(reviewer_id, str) and bool(reviewer_id.strip()), "Explicit reviewer_id required")
    grants = project_policy.get("reviewer_authorizations")
    grant = grants.get(reviewer_id) if isinstance(grants, dict) else None
    _require(isinstance(grant, dict), "Unknown reviewer_id")
    session = {"session_id": session_id, "reviewer_id": reviewer_id,
               "display_name": grant.get("display_name"), "reviewer_type": "HUMAN",
               "authority_source": project_policy.get("authority_source"), "session_status": "BOUND",
               "reviewer_choices": [reviewer_id], "authorization_policy_reference": authorization_policy_reference}
    try:
        validate_provenance({"pack": {**pack, "review_session": session}, "decisions": [], "evidence": []}, project_policy)
    except ProvenanceError as exc:
        raise NormalizationError(str(exc)) from exc
    return session


def normalize_review_session(canonical: dict, submission: dict, project_policy: dict,
                             identity_assertion: dict, evidence_index: dict, *,
                             clock: Callable[[], datetime] | None = None) -> dict:
    """Validate atomically and return a copy with append-only history.

    `normalized_at` is the successful normalization processing time, not an Excel
    interaction timestamp. Blank choices leave records byte-for-byte equivalent.
    `project_policy` is a trusted projection of the active project's approval_policy
    plus its project_id, not a workbook-supplied policy or reviewer dropdown.
    """
    # Validate all canonical provenance first, including unselected decisions.
    # Existing human inputs are legitimate prior state, not generation inputs.
    # Evidence authority comes only from the separately bound index, never a
    # workbook's embedded evidence/policy projection.
    try:
        _require(isinstance(canonical, dict) and isinstance(canonical.get("decisions"), list)
                 and all(isinstance(d, dict) for d in canonical["decisions"])
                 and isinstance(evidence_index, dict) and isinstance(project_policy, dict),
                 "Canonical decisions, evidence index and trusted manifest policy required")
        version = canonical.get("schema_version")
        if type(version) is int and version == 1:
            raise NormalizationError("Legacy canonical schema_version 1 requires explicit migration; normalization prohibited")
        _require(type(version) is int and version == 2,
                 "Canonical decision schema_version must explicitly be integer 2")
        human_fields = INPUT_FIELDS | {"human_decision", "reviewer", "reviewer_identity", "reviewed_timestamp", "normalized_at"}
        validate_provenance({"pack": canonical.get("pack"),
                             "decisions": [{k: v for k, v in d.items() if k not in human_fields}
                                           for d in canonical["decisions"]],
                             "evidence": evidence_index.get("records")}, project_policy)
    except ProvenanceError as exc:
        raise NormalizationError(str(exc)) from exc
    pack = canonical["pack"]
    session = pack.get("review_session", {})
    project_id = pack.get("project_id")
    _require(pack.get("reviewer_model") == "SESSION_V1", "Legacy workbook requires an explicit migration; never reinterpret row metadata")
    _require(pack.get("execution_authority") is False and pack.get("creates_scope") is False,
             "Approval must not confer execution authority or scope")
    _require(project_policy.get("project_id") == project_id and project_policy.get("enabled") is True,
             "Trusted active-project identity/policy mismatch")
    for field in ("pack_id", "pack_version", "project_id"):
        _require(submission.get(field) == pack.get(field), f"Submission {field} mismatch")
        _require(identity_assertion.get(field) == pack.get(field), f"Identity assertion {field} mismatch")
    session_id = session.get("session_id")
    _require(isinstance(session_id, str) and bool(session_id.strip()), "Missing canonical review session")
    _require(submission.get("session_id") == session_id == identity_assertion.get("session_id"), "Session binding mismatch")
    reviewer = session["reviewer_id"]
    for field in ("reviewer_id", "reviewer_identity"):
        _require(field not in submission or submission[field] == reviewer, "Submission reviewer differs from bound session")
        _require(field not in identity_assertion or identity_assertion[field] == reviewer, "Identity assertion reviewer mismatch")
    _require(identity_assertion.get("verified") is True
             and identity_assertion.get("reviewer_id", identity_assertion.get("reviewer_identity")) == reviewer
             and isinstance(identity_assertion.get("provenance_reference"), str)
             and bool(identity_assertion["provenance_reference"].strip()), "Verified identity provenance is required; selection is not authentication")
    grant = project_policy.get("reviewer_authorizations", {}).get(reviewer)
    _require(isinstance(grant, dict), "Unknown or unauthorized human reviewer")
    classes = grant.get("decision_classes")
    _require(isinstance(classes, list) and bool(classes) and all(isinstance(v, str) and v.strip() and v != "*" for v in classes),
             "Explicit decision-class grants required; wildcard grants prohibited")
    _require(evidence_index.get("pack_id") == pack.get("pack_id") and evidence_index.get("pack_version") == pack.get("pack_version")
             and evidence_index.get("project_id") == project_id, "Evidence index identity/version mismatch")
    evidence_ids = [r["evidence_id"] for r in evidence_index["records"]]
    _require(len(evidence_ids) == len(set(evidence_ids)), "Duplicate evidence IDs")
    records = {d["decision_id"]: d for d in canonical["decisions"]}
    _require(len(records) == len(canonical["decisions"]), "Duplicate canonical decision IDs")
    choices = submission.get("decisions")
    _require(isinstance(choices, dict) and set(choices) == set(records), "Submission must reconcile every decision ID, including blanks")
    _require(isinstance(submission.get("workbook_sha256"), str) and len(submission["workbook_sha256"]) == 64
             and all(c in "0123456789abcdef" for c in submission["workbook_sha256"]), "Validated submitted-workbook SHA256 required")
    event_id = fingerprint({"submission": submission, "reviewer": reviewer,
                            "identity_provenance": identity_assertion["provenance_reference"]})
    selected = []
    for did, inputs in choices.items():
        _require(isinstance(inputs, dict) and set(inputs).issubset(INPUT_FIELDS), f"{did}: unsupported row input; identity/time belong to session/normalizer")
        _require(all(v is None or isinstance(v, str) for v in inputs.values()), f"{did}: reviewer inputs must be text or null")
        choice = inputs.get("reviewer_decision")
        if choice in (None, ""):
            _require(all(v in (None, "") for v in inputs.values()), f"{did}: incomplete row with blank decision remains unresolved")
            continue
        _require(choice in CHOICES, f"{did}: invalid reviewer choice")
        for owner in (project_policy, grant):
            allowed = owner.get("allowed_reviewer_decisions")
            if allowed is not None:
                _require(isinstance(allowed, list) and bool(allowed) and all(v in CHOICES for v in allowed)
                         and choice in allowed, f"{did}: reviewer choice not authorized by project/reviewer policy")
        decision = records[did]
        _require(isinstance(decision.get("decision_class"), str) and authorization_class(project_policy, decision["decision_class"]) in classes, f"{did}: reviewer not authorized for decision class")
        refs = decision["evidence_summary"]["evidence_refs"]
        _require(isinstance(refs, list) and set(refs).issubset(evidence_ids), f"{did}: evidence references unresolved")
        # An evidence reference is not proof of complete underlying evidence.
        # Project policy can require AVAILABLE for selected decision classes.
        if decision["decision_class"] in project_policy.get("requires_available_evidence_classes", []):
            _require(decision["evidence_summary"].get("status") == "AVAILABLE", f"{did}: project requires available evidence")
        present = lambda name: isinstance(inputs.get(name), str) and bool(inputs[name].strip())
        if choice == "APPROVE":
            _require(inputs.get("override_value") in (None, ""), f"{did}: APPROVE prohibits override")
            proposed = decision.get("proposed_value", decision["agent_recommendation"].get("value"))
            _require(proposed is not None and proposed != "", f"{did}: unresolved proposed value requires explicit change/deferral/evidence, not APPROVE")
        for field in {"APPROVE_WITH_CHANGE": ["override_value", "reviewer_comment"], "REJECT": ["reviewer_comment"],
                      "REQUEST_EVIDENCE": ["evidence_request"]}.get(choice, []):
            _require(present(field), f"{did}: {choice} requires {field}")
        if choice == "DEFER":
            _require(present("deferral_reason") or present("dependency_reference") or bool(decision.get("dependency_ids")),
                     f"{did}: DEFER requires reason or dependency")
        history = decision.get("decision_history")
        _require(isinstance(history, list), f"{did}: invalid append-only history")
        selected.append((did, inputs))
    replay = bool(selected) and all(any(e.get("event_id") == event_id for e in records[did]["decision_history"]) for did, _ in selected)
    _require(replay or submission.get("canonical_sha256") == fingerprint(canonical), "Canonical snapshot/protected input binding mismatch")
    result = copy.deepcopy(canonical)
    if replay or not selected:
        return {"record": result, "normalized_count": 0, "idempotent_replay": replay}
    now = (clock or (lambda: datetime.now(timezone.utc)))()
    _require(isinstance(now, datetime) and now.tzinfo is not None and now.utcoffset() is not None, "Normalization clock must return timezone-aware time")
    normalized_at = now.astimezone(timezone.utc).isoformat()
    output = {d["decision_id"]: d for d in result["decisions"]}
    for did, inputs in selected:
        decision = output[did]
        previous = copy.deepcopy(decision.get("human_decision", {}))
        previous_state = decision["state"]
        choice = inputs["reviewer_decision"]
        approved = (decision.get("proposed_value", decision["agent_recommendation"].get("value")) if choice == "APPROVE"
                    else inputs["override_value"] if choice == "APPROVE_WITH_CHANGE" else None)
        # Previous inputs belong to history, not to the current reviewer's submission.
        fresh_inputs = {name: None for name in INPUT_FIELDS}
        fresh_inputs.update(copy.deepcopy(inputs))
        decision["human_decision"] = {**fresh_inputs, "choice": choice, "reviewer_decision": choice,
            "approved_value": approved, "reviewer_identity": reviewer, "normalized_at": normalized_at,
            "review_session_id": session_id, "identity_provenance_reference": identity_assertion["provenance_reference"]}
        decision["state"] = CHOICES[choice]
        decision["decision_history"].append({"event_id": event_id, "event_type": "HUMAN_DECISION_NORMALIZED",
            "previous_state": previous_state, "new_state": decision["state"], "previous_human_decision": previous,
            "human_decision": copy.deepcopy(decision["human_decision"]), "original_agent_recommendation": copy.deepcopy(decision["agent_recommendation"]),
            "original_proposed_value": copy.deepcopy(decision.get("proposed_value")), "evidence_refs": copy.deepcopy(decision["evidence_summary"]["evidence_refs"]),
            "submitted_workbook_sha256": submission["workbook_sha256"], "review_session_id": session_id,
            "normalized_at": normalized_at, "timestamp_semantics": "normalization_processing_time_not_Excel_interaction_time"})
    return {"record": result, "normalized_count": len(selected), "idempotent_replay": False}