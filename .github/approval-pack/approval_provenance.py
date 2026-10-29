"""Pure SESSION_V1 generation gate; no I/O or identity authentication.

``trusted_policy`` must come from the caller's actual manifest resolution, never
from workbook data or an embedded policy projection. A dictionary cannot prove
its own origin. Omitting it checks structure only, not project authorization.
Generation requires blank human inputs; normalization validates a projection with
those inputs removed so existing human decisions and history can be retained.
"""
from __future__ import annotations

from datetime import datetime


class ProvenanceError(ValueError):
    """Missing, inconsistent, or unauthorized recommendation provenance."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ProvenanceError(message)


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _strings(value: object) -> bool:
    return (isinstance(value, list) and bool(value)
            and all(_text(v) and v != "*" for v in value)
            and len(value) == len(set(value)))


def _blank(value: object) -> bool:
    if isinstance(value, dict):
        return all(_blank(v) for v in value.values())
    return value is None or value == ""


def _human(grant: object, label: str) -> None:
    _require(isinstance(grant, dict), f"{label}: explicit human grant required")
    _require(grant.get("principal_type") == "HUMAN", f"{label}: principal_type HUMAN required")
    # Legacy project metadata may coexist, but is never an active grant source.
    if "reviewer_type" in grant:
        _require(grant["reviewer_type"] == grant["principal_type"], f"{label}: conflicting reviewer_type and principal_type")
    _require(_text(grant.get("display_name")), f"{label}: display_name required")
    _require(_strings(grant.get("decision_classes")), f"{label}: explicit distinct decision_classes required")


def authorization_class(policy: dict, decision_class: str) -> str:
    """Use explicit project-owned class mappings only; never infer during review."""
    mappings = policy.get("decision_class_authorizations", {})
    _require(isinstance(mappings, dict), "Invalid project decision_class_authorizations")
    resolved = mappings.get(decision_class, decision_class)
    _require(_text(resolved) and resolved != "*", "Invalid project decision-class grant binding")
    return resolved


def validate_provenance(data: dict, trusted_policy: dict | None = None) -> None:
    """Validate generation provenance, returning None or raising ProvenanceError.

    Input is ``{pack, decisions, evidence}``, where evidence is a list of records.
    All decisions (including unselected ones) are checked. Inputs are never changed.
    Structural validation is not authorization; a supplied trusted policy checks
    project enablement, session metadata, human class grants and agent role grants.
    """
    _require(isinstance(data, dict), "Provenance data must be an object")
    pack = data.get("pack")
    _require(isinstance(pack, dict), "Pack required")
    _require(pack.get("reviewer_model") == "SESSION_V1", "Legacy reviewer model prohibited; SESSION_V1 required")
    _require(pack.get("execution_authority") is False and pack.get("creates_scope") is False,
             "Approval must not confer execution authority or scope")
    _require(_text(pack.get("project_id")), "Project identity required")
    session = pack.get("review_session")
    _require(isinstance(session, dict), "Bound canonical review session required")
    for key in ("session_id", "reviewer_id", "display_name", "authority_source"):
        _require(_text(session.get(key)), f"Review session {key} required")
    _require(session.get("reviewer_type") == "HUMAN" and session.get("session_status") == "BOUND",
             "Review session must be BOUND to a HUMAN")
    reviewer = session["reviewer_id"]
    grant = None
    agents = None
    if trusted_policy is not None:
        _require(isinstance(trusted_policy, dict), "Trusted manifest policy must be an object")
        _require(trusted_policy.get("project_id") == pack["project_id"] and trusted_policy.get("enabled") is True,
                 "Trusted project policy mismatch or disabled")
        _require(_text(trusted_policy.get("authority_source"))
                 and session["authority_source"] == trusted_policy["authority_source"], "Trusted authority_source mismatch")
        reviewers = trusted_policy.get("reviewer_authorizations")
        _require(isinstance(reviewers, dict) and bool(reviewers), "Trusted reviewer_authorizations required")
        for identity, authorization in reviewers.items():
            _require(_text(identity), "Stable reviewer ID required")
            _human(authorization, identity)
        grant = reviewers.get(reviewer)
        _human(grant, reviewer)
        _require(session["display_name"] == grant["display_name"], "Trusted reviewer display_name mismatch")
        agents = trusted_policy.get("agent_authorizations")
        _require(isinstance(agents, dict) and bool(agents), "Trusted agent_authorizations required")
        for identity, authorization in agents.items():
            _require(_text(identity) and isinstance(authorization, dict)
                     and authorization.get("principal_type") == "AGENT"
                     and _strings(authorization.get("agent_roles")), "Explicit AGENT identities and role grants required")
        _require(not set(reviewers).intersection(agents), "Agent identities cannot hold human reviewer grants")
    evidence = data.get("evidence")
    _require(isinstance(evidence, list), "Evidence record list required")
    evidence_ids = set()
    for record in evidence:
        _require(isinstance(record, dict) and _text(record.get("evidence_id")), "Stable evidence_id required")
        identity = record["evidence_id"]
        _require(identity not in evidence_ids, "Duplicate evidence_id")
        evidence_ids.add(identity)
    decisions = data.get("decisions")
    _require(isinstance(decisions, list), "Decision list required")
    decision_ids = set()
    for decision in decisions:
        _require(isinstance(decision, dict) and _text(decision.get("decision_id")), "Stable decision_id required")
        did = decision["decision_id"]
        _require(did not in decision_ids, "Duplicate decision_id")
        decision_ids.add(did)
        decision_class = decision.get("decision_class")
        _require(_text(decision_class) and decision_class != "*", f"{did}: explicit decision_class required")
        if grant is not None:
            _require(authorization_class(trusted_policy, decision_class) in grant["decision_classes"], f"{did}: reviewer not authorized for decision class")
        recommendation = decision.get("agent_recommendation")
        _require(isinstance(recommendation, dict), f"{did}: agent_recommendation required")
        _require(recommendation.get("immutable") is True, f"{did}: immutable recommendation required")
        for key in ("recommender_id", "agent_role", "recommended_at", "recommendation_reference"):
            _require(_text(recommendation.get(key)), f"{did}: {key} required")
        for alias, original in (("recommender_role", "agent_role"), ("recommendation_created_at", "recommended_at")):
            if alias in recommendation:
                _require(recommendation[alias] == recommendation[original], f"{did}: conflicting recommendation provenance aliases")
        _require(recommendation.get("recommender_type") == "AGENT", f"{did}: AGENT recommender required")
        recommender = recommendation["recommender_id"]
        _require(recommender != reviewer, f"{did}: agent self-approval prohibited")
        try:
            timestamp = datetime.fromisoformat(recommendation["recommended_at"].replace("Z", "+00:00"))
        except ValueError as exc:
            raise ProvenanceError(f"{did}: recommended_at must be timezone-aware ISO datetime") from exc
        _require("T" in recommendation["recommended_at"] and timestamp.tzinfo is not None
                 and timestamp.utcoffset() is not None, f"{did}: recommended_at must be timezone-aware ISO datetime")
        if agents is not None:
            authorization = agents.get(recommender)
            _require(isinstance(authorization, dict) and recommendation["agent_role"] in authorization["agent_roles"],
                     f"{did}: recommender identity/role not authorized")
            if authorization.get("governing_agent_reference"):
                _require(recommendation.get("governing_agent_reference") == authorization["governing_agent_reference"],
                         f"{did}: governing Agent reference mismatch or missing")
            if authorization.get("identity_registry_reference"):
                for key in ("recommender_role", "recommendation_created_at", "governing_agent_reference"):
                    _require(_text(recommendation.get(key)), f"{did}: registered recommendation {key} required")
        _require(_blank(decision.get("human_decision")), f"{did}: generation human fields must be blank")
        for key in ("reviewer_decision", "override_value", "reviewer_comment", "deferral_reason", "dependency_reference",
                    "evidence_request", "reviewer", "reviewer_identity", "reviewed_timestamp", "normalized_at"):
            _require(_blank(decision.get(key)), f"{did}: generation {key} must be blank")
        summary = decision.get("evidence_summary")
        _require(isinstance(summary, dict) and summary.get("status") in ("AVAILABLE", "PARTIAL", "UNAVAILABLE"),
                 f"{did}: invalid evidence summary status")
        refs = summary.get("evidence_refs")
        _require(isinstance(refs, list) and all(_text(ref) for ref in refs), f"{did}: evidence_refs must be IDs")
        _require(len(refs) == len(set(refs)) and set(refs).issubset(evidence_ids), f"{did}: evidence references unresolved or duplicated")
        _require(summary["status"] != "AVAILABLE" or bool(refs), f"{did}: AVAILABLE evidence requires references")