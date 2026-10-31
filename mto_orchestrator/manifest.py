"""Mission manifest construction and fail-closed readiness checks."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re
import uuid
from urllib.parse import urlsplit

from .intake import MISSION_LABELS
from .schema import validate_document


def _parts(value: str | None) -> list[str]:
    if not value or value.strip().upper() in {"NONE", "UNRESOLVED"}:
        return []
    return [part.strip() for part in re.split(r"[,;]", value) if part.strip()]


def _optional_text(value):
    if not isinstance(value, str) or not value.strip() or value.strip().upper() in {"NONE", "UNRESOLVED"}:
        return None
    return value.strip()


def _safe_reference(value: str, label: str, environment_url: bool = False) -> str:
    value = value.strip()
    parts = urlsplit(value)
    if parts.scheme.lower() in {"http", "https"}:
        if parts.username or parts.password or parts.query or parts.fragment:
            raise ValueError(f"{label} URL must not embed credentials, query tokens, or fragments; use a secret-free reference")
    if environment_url and parts.scheme and parts.scheme.lower() not in {"http", "https"}:
        raise ValueError(f"{label} must be an HTTP(S) environment URL")
    return value


_SECRET_KEY = re.compile(r"(?:password|passwd|secret|token|api[_-]?key|client[_-]?secret|authorization|bearer|personal[_-]?access[_-]?token)", re.IGNORECASE)
_INLINE_SECRET = re.compile(r"(?:password|passwd|secret|token|api[_-]?key|client[_-]?secret|authorization|bearer|pat)\s*[:=]\s*[^\s,;]+", re.IGNORECASE)


def _reject_secrets(value, path: str = "manifest") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if _SECRET_KEY.search(str(key)) and child not in (None, "", False):
                raise ValueError(f"{path}.{key}: secret-bearing fields cannot be persisted in a mission manifest")
            _reject_secrets(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_secrets(child, f"{path}[{index}]")
    elif isinstance(value, str):
        if _INLINE_SECRET.search(value):
            raise ValueError(f"{path}: text appears to contain a credential; use a secret-free reference")


def _effort(value: str | None):
    if value is None or value.strip().upper() == "UNRESOLVED":
        return {"value": None, "unit": "hours", "confidence": "UNRESOLVED"}
    try:
        number = float(value)
    except (TypeError, ValueError):
        return {"value": None, "unit": "hours", "confidence": "UNRESOLVED"}
    if number < 0:
        raise ValueError("Effort estimates cannot be negative")
    return {"value": number, "unit": "hours", "confidence": "USER_ESTIMATE"}


def _declared_connector(connector_id: str, role: str, answers: dict,
                        context: dict | None) -> dict:
    found = next((c for c in (context or {}).get("connectors", [])
                  if c.get("connector_id") == connector_id), None)
    if found:
        declared = dict(found)
        if role in {"SOURCE", "REFERENCE"}:
            declared["read_only_required"] = answers.get("source_read_only", "").lower() in {"yes", "y"}
        return declared
    prefix = "target" if role == "TARGET" else "source"
    url = answers.get(f"{prefix}_environment_url")
    if url and url.upper() != "UNRESOLVED":
        url = _safe_reference(url, f"{prefix} environment", environment_url=True)
    server = answers.get(f"{prefix}_server_identity")
    entity_key = "target_legal_entities" if role == "TARGET" else "source_legal_entities"
    return {
        "connector_id": connector_id,
        "server_identity": server if server and server.upper() != "UNRESOLVED" else None,
        "environment_url": url if url and url.upper() != "UNRESOLVED" else None,
        "environment_role": role,
        "legal_entities": _parts(answers.get(entity_key)),
        "read_capability": {"declared": bool(server and url), "verified": False},
        "write_capability": {"declared": False, "verified": False},
        "verification": {"status": "NOT_VERIFIED", "evidence": [], "verified_at": None,
                         "configuration_fingerprint": None},
        "declaration_consistency": "UNRESOLVED",
        "read_only_required": (answers.get("source_read_only", "").lower() in {"yes", "y"}
                               if role in {"SOURCE", "REFERENCE"} else None),
    }


def _mission_files(answers: dict) -> list[dict]:
    rows = [{"uri": _safe_reference(uri, "source file/folder"), "purpose": "mission source input",
             "authority": "EVIDENCE", "fingerprint": None}
            for uri in _parts(answers.get("source_files"))]
    approved_design = _optional_text(answers.get("approved_design_reference"))
    if approved_design:
        rows.append({"uri": _safe_reference(approved_design, "approved design reference"), "purpose": "approved design source",
                     "authority": "APPROVED_DESIGN", "fingerprint": None})
    return rows


def manifest_from_intake(intake: dict, trusted_context: dict | None = None,
                         store_root: Path | None = None) -> dict:
    validate_document("intake", intake)
    context = trusted_context or {}
    answers = intake.get("answers", {})
    selected = intake["selected_missions"]
    project_id = context.get("project_id") or answers.get("project_id")
    if not project_id or project_id.upper() == "UNRESOLVED":
        project_id = "UNRESOLVED"
    mission_id = "MTO-" + uuid.uuid4().hex[:12].upper()
    needs_target = bool(set(selected) & {"configure_environment", "demo_data", "company_copy", "compare_environments"})
    connectors: list[dict] = []
    if needs_target:
        target = next((c for c in context.get("connectors", []) if c.get("connector_id") == "target"), None)
        target_id = target.get("connector_id") if target else "target"
        connectors.append(_declared_connector(target_id, "TARGET", answers, context))
    source_needed = answers.get("source_needed", "no").lower() in {"yes", "y"}
    source_type = answers.get("source_type", "").lower()
    if source_needed and source_type in {"connector", "combination"}:
        source_id = answers.get("source_connector_id")
        if not source_id or source_id.upper() == "UNRESOLVED":
            available = [c.get("connector_id") for c in context.get("connectors", [])
                         if c.get("environment_role") in {"SOURCE", "REFERENCE"}]
            source_id = available[0] if len(available) == 1 else "source"
        source = next((c for c in context.get("connectors", []) if c.get("connector_id") == source_id), None)
        role = source.get("environment_role") if source else "SOURCE"
        connectors.append(_declared_connector(source_id, role, answers, context))

    state_root = Path(store_root) if store_root else Path(".orchestrator/missions")
    state_uri = (state_root / mission_id / "state.yaml").as_posix()
    scope_sources = _parts(answers.get("scope_sources"))
    scope_ref = answers.get("scope_reference")
    scope_resolved = bool(scope_sources and scope_ref and scope_ref.upper() != "UNRESOLVED")
    selected_labels = [MISSION_LABELS.get(item, item.replace("_", " ")) for item in selected]
    outcomes = [intake.get("free_text")] if intake.get("free_text") else selected_labels
    if answers.get("something_else_description"):
        outcomes = [answers["something_else_description"]]
    data_mode = answers.get("data_copy_mode", "none").upper().replace("-", "_")
    allowed_modes = {"AS_IS", "STRUCTURE_ONLY", "SELECTED", "TRANSFORM", "LOCALIZE", "ANONYMIZE", "SWEDISHIFY", "SYNTHETIC", "NONE"}
    if data_mode not in allowed_modes:
        data_mode = "NONE"
    ado = dict(context.get("azure_devops", {}))
    ado_enabled = "azure_devops" in selected
    if not ado_enabled:
        ado = {}
    else:
        customization_answer = answers.get("process_customization", "").lower()
        customization_selected = True if customization_answer in {"yes", "y"} else False if customization_answer in {"no", "n"} else None
        if customization_selected is True:
            preflight_answer = answers.get("ado_permission_preflight", "").upper()
            preflight = preflight_answer if preflight_answer in {"PASSED", "FAILED"} else "PENDING"
        else:
            preflight = "NOT_REQUIRED" if customization_selected is False else "PENDING"
        ado = {
            "enabled": True,
            "organization": ado.get("organization") or _optional_text(answers.get("ado_organization_url")),
            "organization_url": _optional_text(answers.get("ado_organization_url")),
            "project": ado.get("project") or _optional_text(answers.get("ado_project")),
            "area_paths": _parts(answers.get("ado_area_path")),
            "bpc_reference": _optional_text(answers.get("ado_existing_bpc")),
            "deliverable_sources": _parts(answers.get("ado_existing_deliverables")) + _parts(answers.get("ado_scope_source")),
            "permitted_actions": _parts(answers.get("ado_permitted_actions")),
            "process_customization": {
                "selected": customization_selected,
                "permission_preflight": preflight,
            },
        }
    destructive = answers.get("destructive_policy", "prohibited").lower()
    destructive = "EXPLICIT_APPROVAL" if destructive == "explicit_approval" else "PROHIBITED"
    collision = answers.get("collision_policy", "stop_on_conflict").upper()
    if collision not in {"SKIP_IDENTICAL", "STOP_ON_CONFLICT", "APPROVED_REPLACE_ONLY"}:
        collision = "STOP_ON_CONFLICT"

    manifest = {
        "schema_version": 1,
        "mission": {
            "mission_id": mission_id,
            "name": " / ".join(selected_labels) or "Unresolved mission",
            "project_id": project_id,
            "selected_missions": selected,
            "outcomes": outcomes,
            "status": "DRAFT",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "created_by": None,
            "requested_target_boundary": ({"request_write_authorization": "REQUEST_WRITE_AUTHORIZATION",
                                           "read_only": "READ_ONLY"}.get(answers.get("target_access_request"), "UNRESOLVED")
                                          if needs_target else None),
        },
        "connectors": connectors,
        "azure_devops": {
            "enabled": False, "organization": None, "organization_url": None, "project": None,
            "area_paths": [], "bpc_reference": None, "deliverable_sources": [],
            "permitted_actions": [], "process_customization": {"selected": False, "permission_preflight": "NOT_REQUIRED"},
        } if not ado_enabled else ado,
        "scope": {
            "authority": "HUMAN",
            "sources": [{"type": item, "reference": scope_ref, "precedence": index + 1} for index, item in enumerate(scope_sources)],
            "direct_finanstant_decisions": [],
            "unresolved_scope": "RESOLVED" if scope_resolved else "MANUAL_REVIEW",
            "approval_status": "APPROVED" if scope_resolved and answers.get("scope_approval", "").lower() == "approved" else "UNRESOLVED",
        },
        "unresolved_values": sorted(key for key, value in answers.items()
                                     if isinstance(value, str) and value.strip().upper() == "UNRESOLVED"),
        "files_and_folders": _mission_files(answers),
        "legal_entities": {
            "target": sorted({entity for c in connectors if c["environment_role"] == "TARGET" for entity in c.get("legal_entities", [])}),
            "source": sorted({entity for c in connectors if c["environment_role"] in {"SOURCE", "REFERENCE"} for entity in c.get("legal_entities", [])}),
        },
        "data_policy": {
            "copy_mode": data_mode,
            "recipes": _parts(answers.get("data_recipe")),
            "included_domains": _parts(answers.get("data_included_domains")),
            "excluded_domains": _parts(answers.get("data_excluded_domains")),
            "transactions_allowed": False,
        },
        "decision_authority": {
            "agent_may_derive": _parts(answers.get("agent_may_derive")),
            "agent_may_recommend": _parts(answers.get("agent_may_recommend")),
            "human_approval_required": _parts(answers.get("human_approval_required")) or ["scope", "material design", "destructive changes"],
            "destructive_change": destructive,
            "collision_policy": collision,
        },
        "permitted_actions": [],
        "required_approvals": _parts(answers.get("approval_requirements")),
        "operating_rules": {
            "optional_setup_without_scenario": "SCENARIO NOT INSTANTIATED",
            "unreadable_form_without_required_setting": "NON-BLOCKING",
            "source_is_golden_copy": False,
            "write_call_is_completion": False,
        },
        "parallel_execution": {"enabled": True, "max_workers": 2, "concurrency_groups": ["read_only_parallel", "writes_serialized"], "max_retries": 2},
        "human_decision_budget": {"max_per_checkpoint": 5, "aggregate_by_capability": True},
        "efficiency": {
            "manual_effort_estimate": _effort(answers.get("manual_effort")),
            "automated_effort_estimate": _effort(answers.get("automated_effort")),
            "human_intervention_estimate": _effort(answers.get("human_effort")),
            "materiality_threshold": answers.get("efficiency_threshold", "UNRESOLVED"),
            "stop_result": "AUTOMATION NOT ECONOMIC",
        },
        "resume": {"state_uri": state_uri, "last_checkpoint": None, "state_version": 1, "resumable": True},
    }
    _reject_secrets(manifest)
    validate_document("mission", manifest)
    return manifest


def validate_mission_readiness(manifest: dict) -> list[str]:
    """Return unresolved execution prerequisites without discarding a draft."""
    validate_document("mission", manifest)
    _reject_secrets(manifest)
    issues: list[str] = []
    issues.extend(f"{key} is explicitly unresolved" for key in manifest.get("unresolved_values", []))
    if manifest["mission"].get("project_id") == "UNRESOLVED":
        issues.append("project_id is unresolved")
    if manifest["scope"].get("unresolved_scope") != "RESOLVED":
        issues.append("approved scope authority/reference is unresolved")
    if manifest["scope"].get("approval_status") != "APPROVED":
        issues.append("scope source has not been explicitly marked approved by its authorized owner")
    for connector in manifest.get("connectors", []):
        if not connector.get("server_identity") or not connector.get("environment_url") or not connector.get("legal_entities"):
            issues.append(f"connector {connector.get('connector_id')} has unresolved identity/entity")
        if connector.get("verification", {}).get("status") != "VERIFIED":
            issues.append(f"connector {connector.get('connector_id')} is not independently verified")
    return issues
