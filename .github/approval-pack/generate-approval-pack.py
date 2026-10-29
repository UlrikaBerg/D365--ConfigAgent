#!/usr/bin/env python3
"""Create and reconcile an immutable, complete Human Approval Pack.

Input is UTF-8 JSON. Workbook creation is delegated exclusively to the
Excel-COM-backed generate-approval-workbook.py generator.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from local_yaml import dump_mapping, load_mapping
from approval_provenance import validate_provenance
from recommendation_identity import resolve_agent

CANONICAL_DECISION_SCHEMA_VERSION = 2
GENERATOR_NAME = "generate-approval-workbook.py"
REVIEW_MODES = {"EXCEPTIONS_ONLY", "DECISIONS_AND_EVIDENCE", "OKULAR_BESIKTNING"}
DECISION_STATES = {"PROPOSED", "PENDING_REVIEW", "APPROVED", "APPROVED_WITH_CHANGE", "REJECTED", "DEFERRED", "EVIDENCE_REQUESTED", "MANUAL_REVIEW"}
REVIEWER_DECISIONS = {"APPROVE", "APPROVE_WITH_CHANGE", "REJECT", "DEFER", "REQUEST_EVIDENCE"}
EVIDENCE_STATUSES = {"AVAILABLE", "PARTIAL", "UNAVAILABLE"}
REQUIRED_TABS = [
    "START HERE", "Decision Summary", "Approval Queue", "Domain Details",
    "Prerequisites", "Exceptions and Risks", "Evidence Index", "Full Mapping Detail",
]


class PackError(RuntimeError):
    """Controlled complete-pack generation failure."""


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8", errors="strict")


def _read_document(path: Path) -> dict[str, Any]:
    if path.suffix.lower() == ".json":
        value = json.loads(path.read_text(encoding="utf-8", errors="strict"))
    elif path.suffix.lower() in {".yaml", ".yml"}:
        try:
            value = load_mapping(path)
        except (ValueError, OSError) as exc:
            raise PackError(f"Invalid YAML input: {exc}") from exc
    else:
        raise PackError("Structured input must have an explicit .json, .yaml or .yml extension")
    if not isinstance(value, dict):
        raise PackError("Structured input root must be a mapping")
    return value


def _resolve_project(project_root: Path) -> dict[str, Any]:
    root = project_root.resolve(strict=True)
    active_path = root / "active-project.yaml"
    if not active_path.is_file():
        raise PackError(f"Active project file not found: {active_path}")
    active = load_mapping(active_path)
    section = active.get("active_project", {})
    active_id, manifest_ref = section.get("id"), section.get("manifest")
    if not isinstance(active_id, str) or not active_id or not isinstance(manifest_ref, str) or not manifest_ref:
        raise PackError("Active project id and manifest reference must be non-empty strings")
    manifest_path = (root / manifest_ref).resolve(strict=True)
    if not manifest_path.is_relative_to(root) or not manifest_path.is_file():
        raise PackError("Active project manifest path is invalid or escapes the repository root")
    manifest = load_mapping(manifest_path)
    manifest_id = manifest.get("project", {}).get("id")
    if manifest_id != active_id:
        raise PackError(f"Active project identity mismatch: active_project.id={active_id!r}, manifest project.id={manifest_id!r}")
    policy = manifest.get("approval_policy", {})
    if policy.get("enabled") is not True:
        raise PackError("Active project's approval_policy.enabled must be true")
    trusted_policy = {**policy, "project_id": active_id,
                      "authority_source": manifest_path.relative_to(root).as_posix() + "#approval_policy"}
    for recommender_id, grant in policy.get("agent_authorizations", {}).items():
        if grant.get("identity_registry_reference"):
            resolve_agent(root, trusted_policy, recommender_id)
    project_dir = manifest_path.parent.resolve()

    def output_dir(name: str) -> Path:
        value = policy.get("paths", {}).get(name)
        if not isinstance(value, str) or not value.strip():
            raise PackError(f"Approval output path {name!r} is not authorized")
        candidate = (project_dir / value).resolve()
        if not candidate.is_relative_to(project_dir):
            raise PackError(f"Approval path {name!r} escapes the active project directory")
        return candidate

    return {
        "root": root, "active_id": active_id, "manifest_path": manifest_path,
        "products_dir": output_dir("approval_pack_products"),
        "decisions_dir": output_dir("approval_decision_output"),
        "evidence_dir": output_dir("approval_evidence"),
        "exceptions_dir": output_dir("approval_exceptions"),
        "trusted_policy": trusted_policy,
    }


def _validate_input(data: dict[str, Any], project_id: str) -> dict[str, Any]:
    pack = data.get("pack")
    if not isinstance(pack, dict):
        raise PackError("Input must contain pack mapping")
    pack_id, version = pack.get("pack_id"), pack.get("pack_version")
    if not isinstance(pack_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", pack_id):
        raise PackError("pack.pack_id must be a safe filename component")
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise PackError("pack.pack_version must be a positive immutable version")
    if pack.get("project_id") != project_id:
        raise PackError("pack.project_id does not match the active project")
    if pack.get("review_mode") not in REVIEW_MODES or pack.get("status") != "READY_FOR_REVIEW":
        raise PackError("A supported review_mode and status READY_FOR_REVIEW are required")
    for flag in ("execution_authority", "creates_scope", "workbook_is_execution_authority"):
        if pack.get(flag, False) is not False:
            raise PackError(f"pack.{flag} must be false; approval packs do not authorize execution or scope")
    supersedes = pack.get("supersedes_pack_version")
    if supersedes is not None and (isinstance(supersedes, bool) or not isinstance(supersedes, int) or supersedes >= version):
        raise PackError("supersedes_pack_version must be lower than this version or null")

    decisions = data.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        raise PackError("decisions must be a non-empty list")
    decision_ids: list[str] = []
    normalized: list[dict[str, Any]] = []
    for index, item in enumerate(decisions, 1):
        if not isinstance(item, dict):
            raise PackError(f"decisions[{index}] must be a mapping")
        decision_id = item.get("decision_id")
        if not isinstance(decision_id, str) or not decision_id.strip() or decision_id in decision_ids:
            raise PackError(f"decisions[{index}] has missing or duplicate decision_id")
        decision_ids.append(decision_id)
        if item.get("state") not in DECISION_STATES:
            raise PackError(f"{decision_id}: invalid decision state")
        recommendation, human = item.get("agent_recommendation"), item.get("human_decision")
        if not isinstance(recommendation, dict) or not isinstance(human, dict):
            raise PackError(f"{decision_id}: recommendation and human_decision mappings are required")
        choice = human.get("reviewer_decision", human.get("choice"))
        if choice not in (None, "") and choice not in REVIEWER_DECISIONS:
            raise PackError(f"{decision_id}: unsupported reviewer decision {choice!r}")
        summary = item.get("evidence_summary")
        if not isinstance(summary, dict) or not {"summary", "status", "evidence_refs"}.issubset(summary):
            raise PackError(f"{decision_id}: structured evidence_summary is required")
        if summary["summary"] is not None and not isinstance(summary["summary"], str):
            raise PackError(f"{decision_id}: evidence summary must be string or null")
        if summary["status"] not in EVIDENCE_STATUSES:
            raise PackError(f"{decision_id}: invalid evidence summary status")
        if not isinstance(summary["evidence_refs"], list) or any(not isinstance(ref, str) for ref in summary["evidence_refs"]):
            raise PackError(f"{decision_id}: evidence_refs must be a list of strings")
        if summary.get("caveat") is not None and not isinstance(summary["caveat"], str):
            raise PackError(f"{decision_id}: evidence caveat must be string or null")
        record = dict(item)
        record["agent_recommendation"] = dict(recommendation)
        record["agent_recommendation"].setdefault("immutable", True)
        record["human_decision"] = dict(human)
        record["human_decision"].setdefault("reviewer_decision", choice)
        history = item.get("decision_history", [])
        if not isinstance(history, list):
            raise PackError(f"{decision_id}: decision_history must be a list")
        record["decision_history"] = list(history)
        normalized.append(record)

    evidence = data.get("evidence")
    if not isinstance(evidence, list) or any(not isinstance(row, dict) for row in evidence):
        raise PackError("evidence must be a list of evidence-index mappings")
    evidence_ids = [row.get("evidence_id") for row in evidence]
    if any(not isinstance(eid, str) or not eid for eid in evidence_ids) or len(set(evidence_ids)) != len(evidence_ids):
        raise PackError("Evidence index must have unique non-empty evidence_id values")
    evidence_set = set(evidence_ids)
    refs = {ref for item in normalized for ref in item["evidence_summary"]["evidence_refs"]}
    if not refs.issubset(evidence_set):
        raise PackError(f"Evidence references absent from index: {sorted(refs - evidence_set)}")
    optional_lists = {}
    for name in ("prerequisites", "exceptions", "full_mapping_detail", "domain_tabs"):
        value = data.get(name, [])
        if not isinstance(value, list):
            raise PackError(f"{name} must be a list")
        optional_lists[name] = value
    source, index_meta = data.get("source", {}), data.get("evidence_index_metadata", {})
    if not isinstance(source, dict) or not isinstance(index_meta, dict):
        raise PackError("source and evidence_index_metadata must be mappings")
    return {"pack": dict(pack), "decisions": normalized, "decision_ids": decision_ids,
            "evidence": evidence, "source": source, "evidence_index_metadata": index_meta, **optional_lists}


def _safe_version_filename(pack_id: str, kind: str, version: int, extension: str) -> str:
    return f"{pack_id}-{kind}-v{version}.{extension}"


def _write_new(path: Path, content: bytes, created: list[Path]) -> None:
    if path.exists():
        raise PackError(f"Immutable output already exists; refusing overwrite: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        created.append(path)
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())


def _validate_workbook_result(result: Any, pack: dict[str, Any], path: Path) -> dict[str, Any]:
    if not isinstance(result, dict):
        raise PackError("Workbook generator result must be a JSON mapping")
    if result.get("pack_version") != pack["pack_version"]:
        raise PackError("Workbook generator reported a different pack version")
    if Path(result.get("output_path", "")).resolve() != path.resolve():
        raise PackError("Workbook generator reported a different output path")
    expected = "PASS: Excel normal-open and exact Unicode/readback validation"
    if result.get("validation_status") != expected:
        raise PackError("Workbook generator did not report complete Excel validation")
    acceptance = result.get("model_acceptance", {})
    fields = ["override_value", "reviewer_comment", "deferral_reason", "evidence_request"]
    if (pack.get("reviewer_model") != "SESSION_V1" or acceptance.get("reviewer_model") != "SESSION_V1"
            or acceptance.get("queue_custom_fields") != fields or acceptance.get("queue_custom_rule_count") != 4
            or any(acceptance.get(key) is not True for key in ("all_custom_ranges_reconciled", "five_separate_reviewer_choices", "review_session_bound", "fresh_instance_validation"))
            or acceptance.get("normalization_timestamp_in_workbook_required") is not False):
        raise PackError("SESSION_V1 acceptance requires four exact row rules, bound session, five separate choices and fresh-instance validation")
    sheets = result.get("sheets_created")
    if not isinstance(sheets, list) or any(name not in sheets for name in REQUIRED_TABS):
        raise PackError("Workbook generator result is missing required workbook tabs")
    if not path.is_file() or path.stat().st_size <= 0:
        raise PackError("Workbook is not physically present and non-empty")
    return result


def _reconcile(decisions_doc: dict[str, Any], evidence_doc: dict[str, Any], workbook_input: dict[str, Any]) -> None:
    pack = decisions_doc["pack"]
    if (evidence_doc.get("pack_id"), evidence_doc.get("pack_version")) != (pack["pack_id"], pack["pack_version"]):
        raise PackError("Pack identity/version mismatch between decisions and evidence index")
    if (workbook_input["pack"].get("pack_id"), workbook_input["pack"].get("pack_version")) != (pack["pack_id"], pack["pack_version"]):
        raise PackError("Workbook input pack identity/version mismatch")
    decision_ids = [item["decision_id"] for item in decisions_doc["decisions"]]
    if decision_ids != [item["decision_id"] for item in workbook_input["decisions"]]:
        raise PackError("Decision IDs differ between decisions YAML and workbook input")
    evidence_ids = {row["evidence_id"] for row in evidence_doc["records"]}
    references = {ref for item in decisions_doc["decisions"] for ref in item["evidence_summary"]["evidence_refs"]}
    if not references.issubset(evidence_ids):
        raise PackError(f"Evidence references unresolved: {sorted(references - evidence_ids)}")


def generate_pack(input_path: Path, project_root: Path, *, timeout_seconds: int = 240) -> dict[str, Any]:
    stage = "01_PROJECT_RESOLVE"
    result: dict[str, Any] = {
        "status": "PACK_FAILED", "pack_id": None, "pack_version": None,
        "current_stage": stage, "last_completed_stage": None,
        "workbook_path": None, "decisions_path": None, "evidence_index_path": None,
        "workbook_exists": False, "decisions_exists": False, "evidence_index_exists": False,
        "version_consistent": False, "decision_ids_consistent": False,
        "evidence_refs_consistent": False, "excel_validation": None,
        "unicode_validation": None, "error_type": None, "error_message": None,
        "diagnostic_log": None,
    }
    created: list[Path] = []
    temp_staging: Path | None = None
    lock_path: Path | None = None
    lock_owned = False
    diagnostic_path: Path | None = None
    try:
        project = _resolve_project(project_root)
        result["last_completed_stage"] = stage
        stage = "02_INPUT_RESOLVE"
        data = _read_document(input_path)
        if not isinstance(data.get("pack"), dict):
            raise PackError("Input must contain pack mapping")
        raw_pack = data["pack"]
        pack_id, version = raw_pack.get("pack_id"), raw_pack.get("pack_version")
        if not isinstance(pack_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", pack_id):
            raise PackError("pack.pack_id must be a safe filename component")
        if isinstance(version, bool) or not isinstance(version, int) or version < 1:
            raise PackError("pack.pack_version must be a positive integer")
        result.update({"pack_id": pack_id, "pack_version": version})
        stage = "03_PATH_RESOLVE"
        paths = {
            "workbook": project["products_dir"] / _safe_version_filename(pack_id, "approval-workbook", version, "xlsx"),
            "decisions": project["decisions_dir"] / _safe_version_filename(pack_id, "approval-decisions", version, "yaml"),
            "evidence": project["evidence_dir"] / _safe_version_filename(pack_id, "evidence-index", version, "yaml"),
        }
        result.update({"workbook_path": str(paths["workbook"]), "decisions_path": str(paths["decisions"]), "evidence_index_path": str(paths["evidence"])})
        diagnostic_path = project["exceptions_dir"] / f"{pack_id}-v{version}-orchestration-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-{uuid.uuid4().hex[:8]}.json"
        result["diagnostic_log"] = str(diagnostic_path)
        stage = "04_INPUT_VALIDATE"
        normalized = _validate_input(data, project["active_id"])
        # Never accept workbook/input-supplied grants as project authority.
        validate_provenance(data, project["trusted_policy"])
        if len({str(p.resolve()) for p in paths.values()}) != 3:
            raise PackError("Resolved artifact paths are not distinct")
        existing = [str(p) for p in paths.values() if p.exists()]
        if existing:
            raise PackError(f"Immutable version artifact already exists; refusing overwrite: {existing}")

        result["last_completed_stage"] = stage
        stage = "05_PREPARE_ARTIFACTS"
        pack = dict(normalized["pack"])
        pack.update({"project_id": project["active_id"], "status": "READY_FOR_REVIEW", "execution_authority": False, "creates_scope": False, "workbook_is_execution_authority": False})
        decisions_doc = {
            "schema_version": CANONICAL_DECISION_SCHEMA_VERSION, "pack": pack,
            "project": {"project_id": project["active_id"], "manifest_reference": project["manifest_path"].relative_to(project["root"]).as_posix()},
            "source": normalized["source"], "decision_state_values": sorted(DECISION_STATES),
            "reviewer_decision_values": sorted(REVIEWER_DECISIONS), "blank_decision_behavior": "UNRESOLVED",
            "decisions": normalized["decisions"],
        }
        index_meta = normalized["evidence_index_metadata"]
        evidence_doc = {
            "schema_version": 1, "pack_id": pack_id, "pack_version": version,
            "project_id": project["active_id"], "review_mode": pack["review_mode"],
            "full_evidence_retention_required": True,
            "index_status": index_meta.get("index_status", "PARTIAL_REFERENCES_ONLY"),
            "previous_index_reference": index_meta.get("previous_index_reference"),
            "retention_note": index_meta.get("retention_note", "Evidence is limited to supplied references; no evidence is fabricated by the orchestrator."),
            "records": normalized["evidence"],
        }
        decisions_bytes, evidence_bytes = dump_mapping(decisions_doc), dump_mapping(evidence_doc)
        workbook_input = {
            "pack": pack, "decisions": normalized["decisions"], "evidence": normalized["evidence"],
            **{name: normalized[name] for name in ("prerequisites", "exceptions", "full_mapping_detail", "domain_tabs")},
        }
        temp_staging = Path(tempfile.mkdtemp(prefix="approval-pack-stage-"))
        workbook_input_path = temp_staging / "workbook-input.json"
        workbook_input_path.write_bytes(_json_bytes(workbook_input))
        for name, content, expected in (("decisions", decisions_bytes, decisions_doc),
                                        ("evidence", evidence_bytes, evidence_doc)):
            staged_yaml = temp_staging / f"{name}.yaml"
            staged_yaml.write_bytes(content)
            if load_mapping(staged_yaml) != expected:
                raise PackError("Artifact YAML serialization round-trip failed")
        if [item["decision_id"] for item in workbook_input["decisions"]] != normalized["decision_ids"]:
            raise PackError("Decision ID order mismatch in workbook input")

        stage = "06_VERSION_LOCK"
        lock_path = paths["workbook"].with_name(f".{pack_id}-v{version}.approval-pack.lock")
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with lock_path.open("xb") as stream:
                lock_owned = True
                stream.write(f"pid={os.getpid()}\n".encode("ascii"))
        except FileExistsError as exc:
            raise PackError(f"Another orchestration run holds immutable-version lock: {lock_path}") from exc
        if any(path.exists() for path in paths.values()):
            raise PackError("Immutable version artifacts appeared during preflight; refusing to overwrite")

        result["last_completed_stage"] = stage
        stage = "07_WORKBOOK_GENERATE"
        generator = Path(__file__).with_name(GENERATOR_NAME).resolve(strict=True)
        try:
            process = subprocess.run(
                [sys.executable, str(generator), "--input", str(workbook_input_path), "--output", str(paths["workbook"])],
                capture_output=True, text=True, encoding="utf-8", errors="strict", timeout=timeout_seconds, check=False,
            )
        finally:
            if paths["workbook"].is_file() and paths["workbook"] not in created:
                created.append(paths["workbook"])
        if process.returncode != 0:
            raise PackError(f"Workbook generator failed with exit {process.returncode}: {process.stdout}\n{process.stderr}")
        try:
            workbook_result = json.loads(process.stdout)
        except json.JSONDecodeError as exc:
            raise PackError("Workbook generator did not return machine-readable JSON") from exc
        wb = _validate_workbook_result(workbook_result, pack, paths["workbook"])
        result["excel_validation"] = wb["validation_status"]
        result["unicode_validation"] = wb["validation_status"]
        result["model_acceptance"] = wb["model_acceptance"]

        result["last_completed_stage"] = stage
        stage = "08_COMPANION_ARTIFACTS_WRITE"
        _write_new(paths["decisions"], decisions_bytes, created)
        _write_new(paths["evidence"], evidence_bytes, created)
        result["last_completed_stage"] = stage
        stage = "09_PHYSICAL_EXISTENCE"
        for name, path in paths.items():
            if not path.is_file() or path.stat().st_size <= 0:
                raise PackError(f"Artifact missing or empty after generation: {name} ({path})")
        result.update({"workbook_exists": True, "decisions_exists": True, "evidence_index_exists": True})

        result["last_completed_stage"] = stage
        stage = "10_RECONCILIATION"
        decisions_readback = load_mapping(paths["decisions"])
        evidence_readback = load_mapping(paths["evidence"])
        _reconcile(decisions_readback, evidence_readback, workbook_input)
        result.update({"version_consistent": True, "decision_ids_consistent": True, "evidence_refs_consistent": True})
        if decisions_readback != decisions_doc or evidence_readback != evidence_doc:
            raise PackError("Artifact readback differs from staged decision/evidence content")

        stage = "11_FINAL_READY_GATE"
        for path in paths.values():
            if not path.is_file() or path.stat().st_size <= 0:
                raise PackError(f"Final PACK_READY gate failed: {path}")
        final_dec = load_mapping(paths["decisions"])
        final_index = load_mapping(paths["evidence"])
        if final_dec["pack"].get("status") != "READY_FOR_REVIEW" or final_dec["pack"].get("pack_id") != pack_id or final_index.get("pack_id") != pack_id:
            raise PackError("Final pack status or identity check failed")
        result.update({"status": "PACK_READY", "current_stage": None, "last_completed_stage": stage})
        return result
    except Exception as exc:
        result.update({"status": "PACK_FAILED", "error_type": type(exc).__name__, "error_message": str(exc), "current_stage": stage})
        for path in reversed(created):
            try:
                path.unlink(missing_ok=True)
            except OSError as cleanup_error:
                result["error_message"] += f"; cleanup failed for {path}: {cleanup_error}"
        for key, path_key in (("workbook_exists", "workbook_path"), ("decisions_exists", "decisions_path"), ("evidence_index_exists", "evidence_index_path")):
            value = result.get(path_key)
            result[key] = bool(value and Path(value).is_file())
        if diagnostic_path:
            try:
                diagnostic_path.parent.mkdir(parents=True, exist_ok=True)
                diagnostic_path.write_bytes(_json_bytes(result))
            except OSError as diagnostic_error:
                result["error_message"] += f"; diagnostic write failed: {diagnostic_error}"
        return result
    finally:
        if lock_path and lock_owned:
            try:
                lock_path.unlink(missing_ok=True)
            except OSError:
                pass
        if temp_staging and temp_staging.exists():
            shutil.rmtree(temp_staging, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[2], help="Repository root containing active-project.yaml")
    parser.add_argument("--input", type=Path, required=True, help="UTF-8 JSON structured decisions/evidence input")
    parser.add_argument("--timeout", type=int, default=240, help="Workbook generator timeout in seconds")
    args = parser.parse_args(argv)
    result = generate_pack(args.input, args.project_root, timeout_seconds=args.timeout)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PACK_READY" else 2


if __name__ == "__main__":
    raise SystemExit(main())