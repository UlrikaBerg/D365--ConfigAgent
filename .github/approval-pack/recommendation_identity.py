"""Resolve existing registered role-agents and create NEW recommendation metadata.

No historical author attribution, pack generation, normalization, or external I/O.
File reads are confined to the supplied repository. Project grants remain limited
by capability registry, scope and current human authorization.
"""
from datetime import datetime, timezone
import json
from pathlib import Path

from approval_provenance import ProvenanceError, authorization_class


def resolve_agent(repository: Path, trusted_policy: dict, recommender_id: str) -> dict:
    root = repository.resolve(strict=True)
    grant = trusted_policy.get("agent_authorizations", {}).get(recommender_id)
    if not isinstance(grant, dict) or grant.get("principal_type") != "AGENT":
        raise ProvenanceError("Project has no explicit Agent grant for recommender")
    reference = grant.get("identity_registry_reference")
    if not isinstance(reference, str) or not reference:
        raise ProvenanceError("Registered Agent identity reference required")
    registry_path = (root / reference).resolve(strict=True)
    if not registry_path.is_relative_to(root):
        raise ProvenanceError("Agent registry escapes repository")
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    identity = registry.get("agents", {}).get(recommender_id)
    if not isinstance(identity, dict) or identity.get("recommender_id") != recommender_id or identity.get("recommender_type") != "AGENT":
        raise ProvenanceError("Stable Agent identity cannot be resolved")
    definition_reference = identity.get("definition_reference")
    if not isinstance(definition_reference, str) or definition_reference != grant.get("governing_agent_reference"):
        raise ProvenanceError("Project/registry governing Agent references conflict")
    definition = (root / definition_reference).resolve(strict=True)
    governance = (root / identity["governance_reference"]).resolve(strict=True)
    if not definition.is_relative_to(root) or not governance.is_relative_to(root) or not definition.is_file() or not governance.is_file():
        raise ProvenanceError("Canonical Agent definition/governance missing or outside repository")
    if definition.stem.removesuffix(".agent") != recommender_id:
        raise ProvenanceError("Agent identity is not bound to its definition filename")
    if identity.get("recommender_role") not in grant.get("agent_roles", []):
        raise ProvenanceError("Project has not authorized the registered Agent role")
    for key in ("allowed_action_classes", "allowed_proposal_kinds"):
        allowed = grant.get(key)
        supported = identity["supported_action_classes" if key == "allowed_action_classes" else "permitted_proposal_kinds"]
        if not isinstance(allowed, list) or not allowed or not set(allowed).issubset(supported):
            raise ProvenanceError("Agent grant exceeds registered analysis/planning proposal bounds")
    for key in ("human_approval", "scope_change", "d365_execution", "azure_devops_execution", "build_state_change", "execution_authority"):
        if grant.get(key) is not False:
            raise ProvenanceError("Agent grant must explicitly deny " + key)
    return dict(identity)


def new_recommendation(repository: Path, trusted_policy: dict, recommender_id: str,
                       value, rationale: str, recommendation_reference: str, *, clock=None) -> dict:
    """Called by the identified Agent when creating a NEW recommendation, never backfill."""
    identity = resolve_agent(repository, trusted_policy, recommender_id)
    if not isinstance(recommendation_reference, str) or not recommendation_reference.strip():
        raise ProvenanceError("New recommendation/version reference required")
    now = (clock or (lambda: datetime.now(timezone.utc)))()
    if now.tzinfo is None or now.utcoffset() is None:
        raise ProvenanceError("Recommendation creation time must be timezone aware")
    timestamp = now.astimezone(timezone.utc).isoformat()
    return {"value": value, "rationale": rationale, "immutable": True,
            "recommender_id": recommender_id, "recommender_type": "AGENT",
            "recommender_role": identity["recommender_role"], "agent_role": identity["recommender_role"],
            "recommendation_created_at": timestamp, "recommended_at": timestamp,
            "recommendation_reference": recommendation_reference,
            "governing_agent_reference": identity["definition_reference"]}


def classify_new_decision(trusted_policy: dict, decision_id: str, domain: str) -> str:
    """Creation-time explicit project mapping. Does not mutate/classify historical packs."""
    model = trusted_policy.get("products_proposal_model", {})
    decision_class = model.get("decision_class_overrides", {}).get(decision_id)
    if decision_class is None:
        decision_class = model.get("decision_classes_by_domain", {}).get(domain)
    if not isinstance(decision_class, str) or not decision_class.strip():
        raise ProvenanceError("Unmapped decision domain; human classification required before READY")
    authorization_class(trusted_policy, decision_class)
    return decision_class