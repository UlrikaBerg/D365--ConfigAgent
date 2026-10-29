#!/usr/bin/env python3
"""Generate Human Approval Pack workbooks through the installed Excel Object Model.

Input is UTF-8 JSON. Workbook creation, formatting, validation, protection, save,
normal open/readback, and round-trip tests are performed through Microsoft Excel
COM automation. This tool never writes or patches OOXML package parts directly.
"""

from __future__ import annotations

import argparse
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from approval_provenance import validate_provenance

REVIEWER_DECISIONS = [
    "APPROVE",
    "APPROVE_WITH_CHANGE",
    "REJECT",
    "DEFER",
    "REQUEST_EVIDENCE",
]
REQUIRED_TABS = [
    "START HERE",
    "Decision Summary",
    "Approval Queue",
    "Domain Details",
    "Prerequisites",
    "Exceptions and Risks",
    "Evidence Index",
    "Full Mapping Detail",
]
QUEUE_COLUMNS = [
    "decision_id",
    "domain",
    "subject",
    "decision",
    "machine_state",
    "agent_recommendation",
    "rationale",
    "evidence_summary",
    "risk",
    "dependency",
    "reviewer_decision",
    "override_value",
    "reviewer_comment",
    "reviewer",
    "reviewed_timestamp",
]
CUSTOM_FIELDS_BY_MODEL = {
    "SESSION_V1": ["override_value", "reviewer_comment", "deferral_reason", "evidence_request"],
    "ROW_V1": ["reviewer", "reviewed_timestamp", "override_value", "reviewer_comment", "deferral_reason", "evidence_request"],
}

UNICODE_ROUND_TRIP_STRINGS = [
    "\u00e5 \u00e4 \u00f6 \u00c5 \u00c4 \u00d6",
    "Fellowmind ergonomiskt tangentbord",
    "Fellowmind b\u00e5gformad mus",
    "Fellowmind aktiv h\u00f6gtalare",
    "Svart",
    "Vit",
    "Bl\u00e5",
    "Gr\u00f6n",
    "Lila",
    "R\u00f6d",
]

# Excel constants used by the supported Excel COM Object Model.
XL_VALIDATE_LIST = 3
XL_VALIDATE_CUSTOM = 7
XL_ALERT_STOP = 1
XL_CELL_VALUE = 1
XL_EQUAL = 3
XL_OPENXML_WORKBOOK = 51
XL_NORMAL_LOAD = 0
ACCEPTANCE_STAGES = [
    "01_START", "02_EXCEL_CREATE", "03_WORKBOOK_CREATE", "04_SHEET_CREATE",
    "05_UNICODE_WRITE", "06_DROPDOWN_CREATE", "06_CUSTOM_VALIDATIONS", "07_PROTECTION_APPLY", "08_SAVE",
    "09_CLOSE_FIRST_INSTANCE", "10_REOPEN", "11_UNICODE_READBACK",
    "12_DROPDOWN_VERIFY", "12_CUSTOM_VALIDATIONS_VERIFY", "13_PROTECTION_VERIFY", "14_FINAL_CLOSE",
    "15_CLEANUP", "16_PASS",
]


class GenerationError(RuntimeError):
    """Raised when input, workbook creation, or Excel readback validation fails."""


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    return str(value)


def _records(value: Any, label: str) -> list[dict[str, Any]]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise GenerationError(f"{label} must be a list of objects")
    return value


def _validate_sheet_name(name: str, used: set[str]) -> None:
    if not isinstance(name, str) or not name.strip():
        raise GenerationError("Worksheet names must be non-empty strings")
    if len(name) > 31 or any(ch in name for ch in "[]:*?/\\") or name.startswith("'") or name.endswith("'"):
        raise GenerationError(f"Invalid Excel worksheet name: {name!r}")
    if name.casefold() in used:
        raise GenerationError(f"Duplicate worksheet name (case-insensitive): {name}")
    used.add(name.casefold())


def _cell_address(column: int, row: int) -> str:
    result = ""
    while column:
        column, remainder = divmod(column - 1, 26)
        result = chr(65 + remainder) + result
    return f"{result}{row}"


def _formula_for_reviewer_rules(columns: list[str], first_row: int) -> str | None:
    index = {name: i + 1 for i, name in enumerate(columns)}

    def ref(name: str) -> str:
        return f"{_cell_address(index[name], first_row)}" if name in index else '""'

    decision = ref("reviewer_decision")
    reviewer = ref("reviewer")
    reviewed = ref("reviewed_timestamp")
    override = ref("override_value")
    comment = ref("reviewer_comment")
    dependency = ref("dependency")
    deferral = ref("deferral_reason")
    evidence = ref("evidence_request")
    clauses = [
        f'{decision}=""',
        f'AND({decision}="APPROVE",{reviewer}<>"",{reviewed}<>"",{override}="")',
        f'AND({decision}="APPROVE_WITH_CHANGE",{override}<>"",{comment}<>"",{reviewer}<>"",{reviewed}<>"")',
        f'AND({decision}="REJECT",{comment}<>"",{reviewer}<>"",{reviewed}<>"")',
        f'AND({decision}="DEFER",OR({deferral}<>"",{dependency}<>""),{reviewer}<>"",{reviewed}<>"")',
        f'AND({decision}="REQUEST_EVIDENCE",{evidence}<>"",{reviewer}<>"",{reviewed}<>"")',
    ]
    formula = "=OR(" + ",".join(clauses) + ")"
    if len(formula) > 255:
        raise GenerationError("Reviewer validation formula exceeds Excel's supported formula length")
    return formula


def _reviewer_field_formulas(columns: list[str], first_row: int) -> dict[str, str]:
    """Return per-cell custom validation formulas so the reviewer dropdown remains intact."""
    index = {name: i + 1 for i, name in enumerate(columns)}
    if "reviewer_decision" not in index:
        return {}
    decision = f"${_cell_address(index['reviewer_decision'], 1)[:-1]}{first_row}"

    def field(name: str) -> str | None:
        col = index.get(name)
        return f"${_cell_address(col, 1)[:-1]}{first_row}" if col else None

    formulas: dict[str, str] = {}
    for name in ("reviewer", "reviewed_timestamp"):
        ref = field(name)
        if ref:
            formulas[name] = f'=OR({decision}="",{ref}<>"")'
    override = field("override_value")
    if override:
        formulas["override_value"] = f'=OR({decision}<>"APPROVE_WITH_CHANGE",{override}<>"")'
    comment = field("reviewer_comment")
    if comment:
        formulas["reviewer_comment"] = (
            f'=OR(AND({decision}<>"APPROVE_WITH_CHANGE",{decision}<>"REJECT"),{comment}<>"")'
        )
    deferral = field("deferral_reason")
    dependency = field("dependency")
    if deferral or dependency:
        available = [ref for ref in (deferral, dependency) if ref]
        formulas["deferral_reason" if deferral else "dependency"] = (
            f'=OR({decision}<>"DEFER",OR(' + ",".join(f'{ref}<>""' for ref in available) + "))"
        )
    evidence_request = field("evidence_request")
    if evidence_request:
        formulas["evidence_request"] = f'=OR({decision}<>"REQUEST_EVIDENCE",{evidence_request}<>"")'
    if any(len(formula) > 255 for formula in formulas.values()):
        raise GenerationError("Reviewer field validation formula exceeds Excel's supported formula length")
    return formulas


def _build_workbook_payload(pack: dict[str, Any]) -> dict[str, Any]:
    validate_provenance(pack)
    meta = pack.get("pack")
    if not isinstance(meta, dict):
        raise GenerationError("Input must contain a pack object")
    for key in ("pack_id", "pack_version", "project_id", "review_mode", "status"):
        if meta.get(key) in (None, ""):
            raise GenerationError(f"pack.{key} is required")
    if meta.get("execution_authority") is not False:
        raise GenerationError("pack.execution_authority must be false")
    reviewer_model = meta.get("reviewer_model", "SESSION_V1")
    if reviewer_model not in {"SESSION_V1", "ROW_V1"}:
        raise GenerationError("Unsupported pack.reviewer_model")
    session_mode = reviewer_model == "SESSION_V1"
    session = meta.get("review_session", {})
    if session_mode:
        if not isinstance(session, dict) or not isinstance(session.get("session_id"), str) or not session["session_id"].strip():
            raise GenerationError("SESSION_V1 requires pack.review_session.session_id")
        reviewer_choices = [session["reviewer_id"]]
        if not isinstance(reviewer_choices, list) or not reviewer_choices or any(not isinstance(v, str) or not v.strip() for v in reviewer_choices) or len(set(reviewer_choices)) != len(reviewer_choices):
            raise GenerationError("SESSION_V1 requires distinct project-policy reviewer_choices; no identity is inferred")
        if not session.get("authority_source"):
            raise GenerationError("SESSION_V1 requires authorization_policy_reference; dropdown selection alone is not authorization")

    decisions = _records(pack.get("decisions", []), "decisions")
    decision_ids = [str(d.get("decision_id", "")).strip() for d in decisions]
    if any(not value for value in decision_ids):
        raise GenerationError("Every decision needs a non-empty decision_id")
    if len(decision_ids) != len(set(decision_ids)):
        raise GenerationError("Duplicate decision_id values are not allowed")
    for decision, decision_id in zip(decisions, decision_ids):
        evidence_summary = decision.get("evidence_summary")
        if not isinstance(evidence_summary, Mapping):
            received_type = type(evidence_summary).__name__
            expected = "mapping {summary: string|null, status: AVAILABLE|PARTIAL|UNAVAILABLE, evidence_refs: list, caveat?: string|null}"
            raise GenerationError(
                f"decision_id {decision_id}: evidence_summary received {received_type}; expected {expected}"
            )
        missing_fields = {"summary", "status", "evidence_refs"} - set(evidence_summary)
        if missing_fields:
            raise GenerationError(
                f"decision_id {decision_id}: evidence_summary mapping is missing required fields {sorted(missing_fields)}; "
                "expected {summary, status, evidence_refs}; caveat is optional"
            )
        summary_value = evidence_summary.get("summary")
        if summary_value is not None and not isinstance(summary_value, str):
            raise GenerationError(
                f"decision_id {decision_id}: evidence_summary.summary received {type(summary_value).__name__}; expected string or null"
            )
        status_value = evidence_summary.get("status")
        if not isinstance(status_value, str) or status_value not in {"AVAILABLE", "PARTIAL", "UNAVAILABLE"}:
            raise GenerationError(
                f"decision_id {decision_id}: evidence_summary.status received {type(status_value).__name__} ({status_value!r}); expected AVAILABLE, PARTIAL, or UNAVAILABLE"
            )
        evidence_refs = evidence_summary.get("evidence_refs")
        if not isinstance(evidence_refs, list):
            raise GenerationError(
                f"decision_id {decision_id}: evidence_summary.evidence_refs received {type(evidence_refs).__name__}; expected list"
            )
        if any(not isinstance(reference, str) for reference in evidence_refs):
            bad_type = type(next(reference for reference in evidence_refs if not isinstance(reference, str))).__name__
            raise GenerationError(
                f"decision_id {decision_id}: evidence_summary.evidence_refs must contain only reference strings; found {bad_type}"
            )
        caveat = evidence_summary.get("caveat")
        if caveat is not None and not isinstance(caveat, str):
            raise GenerationError(
                f"decision_id {decision_id}: evidence_summary.caveat received {type(caveat).__name__}; expected string or null when supplied"
            )

    used_names: set[str] = set()
    sheet_specs: list[dict[str, Any]] = []

    def add_sheet(
        name: str,
        columns: list[str],
        rows: list[dict[str, Any]],
        *,
        editable_fields: list[str] | None = None,
        dropdowns: dict[str, list[str]] | None = None,
        title: str | None = None,
        note: str | None = None,
        editable_cells: list[str] | None = None,
        dropdown_ranges: dict[str, list[str]] | None = None,
    ) -> None:
        if session_mode:
            # Identity is supplied once; processing timestamps are never human row inputs.
            removed = {"reviewer", "reviewer_identity", "reviewed_timestamp", "reviewed_at", "normalized_at"}
            columns = [c for c in columns if c not in removed]
            rows = [{k: v for k, v in row.items() if k not in removed} for row in rows]
            editable_fields = [c for c in (editable_fields or []) if c not in removed]
            dropdowns = {k: v for k, v in (dropdowns or {}).items() if k not in removed}
            if name != "Approval Queue":
                # Secondary views are drill-down evidence, never competing decision surfaces.
                editable_fields = []
                editable_cells = []
                dropdowns = {}
                dropdown_ranges = {}
        _validate_sheet_name(name, used_names)
        if len(columns) != len(set(columns)):
            raise GenerationError(f"Duplicate column names in worksheet {name}")
        editable = set(editable_fields or [])
        if not editable.issubset(columns):
            raise GenerationError(f"Editable fields are not columns in {name}: {sorted(editable - set(columns))}")
        validations = dropdowns or {}
        if not set(validations).issubset(columns):
            raise GenerationError(f"Dropdown fields are not columns in {name}")
        for field, values in validations.items():
            if not isinstance(values, list) or not values or any(not isinstance(v, str) for v in values):
                raise GenerationError(f"Dropdown values for {name}.{field} must be a non-empty list of strings")
            if sum(len(value) for value in values) + len(values) - 1 > 250:
                raise GenerationError(f"Dropdown values for {name}.{field} exceed Excel's list-source limit")
        normalized_rows = []
        for row_number, row in enumerate(rows, start=1):
            extra_fields = set(row) - set(columns)
            if extra_fields:
                raise GenerationError(f"Unmapped fields in {name} row {row_number}: {sorted(extra_fields)}")
            normalized_rows.append({column: _text(row.get(column)) for column in columns})
        reviewer_field_formulas = {}
        if "reviewer_decision" in columns and (not session_mode or name == "Approval Queue"):
            # One title row plus an optional note row precedes the column header.
            first_data_row = 2 + bool(title or name) + bool(note)
            reviewer_field_formulas = _reviewer_field_formulas(columns, int(first_data_row))
        if name == "Approval Queue":
            expected_fields = CUSTOM_FIELDS_BY_MODEL[reviewer_model]
            if list(reviewer_field_formulas) != expected_fields:
                raise GenerationError(f"{reviewer_model} Approval Queue requires exactly these custom fields: {expected_fields}")
        sheet_specs.append(
            {
                "name": name,
                "columns": columns,
                "rows": normalized_rows,
                "editable_fields": sorted(editable),
                "editable_cells": editable_cells or [],
                "dropdown_ranges": dropdown_ranges or {},
                "dropdowns": validations,
                "reviewer_field_formulas": reviewer_field_formulas,
                "reviewer_model": reviewer_model,
                "title": title or name,
                "note": note or "",
                "acceptance_test": False,
            }
        )

    # START HERE is generated from pack metadata and framework instructions.
    start_rows = [
        {"topic": "Pack", "details": str(meta["pack_id"])},
        {"topic": "Version", "details": str(meta["pack_version"])},
        {"topic": "Project", "details": str(meta["project_id"])},
        {"topic": "Review mode", "details": str(meta["review_mode"])},
        {"topic": "Pack status", "details": str(meta["status"])},
        {"topic": "Execution authority", "details": "FALSE"},
        {"topic": "Blank decision", "details": "UNRESOLVED; blank is never approval."},
        {"topic": "Integrity", "details": "Unicode is written natively and verified by exact Excel readback."},
        {"topic": "Compatibility", "details": "Workbook is reopened by Microsoft Excel in normal-load mode before generation succeeds."},
        {"topic": "Visual semantics", "details": "Color/style is presentation only and never approval authority."},
    ]
    if session_mode:
        start_rows.extend([
            {"topic": "Review session ID", "details": session["session_id"]},
            {"topic": "Bound reviewer identity", "details": session["reviewer_id"]},
            {"topic": "Timestamp semantics", "details": "normalized_at is assigned on successful normalization, not Excel interaction time."},
            {"topic": "Reviewer authority", "details": "Selection is an assertion, not authentication. Project grants and identity provenance are revalidated before normalization."},
            {"topic": "Reviewer display name", "details": session["display_name"]},
            {"topic": "Reviewer type", "details": session["reviewer_type"]},
            {"topic": "Authority source", "details": session["authority_source"]},
            {"topic": "Review session status", "details": session["session_status"]},
        ])
    add_sheet("START HERE", ["topic", "details"], start_rows, title="Human Approval Pack — " + str(meta["pack_id"]),
              editable_cells=[], dropdown_ranges={})

    summary_rows = [
        {"metric": "Pack ID", "value": meta["pack_id"]},
        {"metric": "Pack version", "value": meta["pack_version"]},
        {"metric": "Project", "value": meta["project_id"]},
        {"metric": "Review mode", "value": meta["review_mode"]},
        {"metric": "Pack status", "value": meta["status"]},
        {"metric": "Execution authority", "value": "FALSE"},
        {"metric": "Decision count", "value": len(decisions)},
        {"metric": "Unresolved decisions", "value": sum(1 for d in decisions if not d.get("human_decision", {}).get("reviewer_decision"))},
    ]
    add_sheet("Decision Summary", ["metric", "value"], summary_rows)

    queue_rows: list[dict[str, Any]] = []
    for decision in decisions:
        # A new session never implicitly reattributes prior reviewers' submitted inputs.
        human = {} if session_mode else (decision.get("human_decision") or {})
        rec = decision.get("agent_recommendation") or {}
        evidence = decision["evidence_summary"]
        queue_rows.append(
            {
                "decision_id": decision.get("decision_id"),
                "domain": decision.get("domain"),
                "subject": decision.get("subject"),
                "decision": decision.get("decision_question", decision.get("question")),
                "machine_state": decision.get("state"),
                "agent_recommendation": rec.get("value"),
                "rationale": rec.get("rationale"),
                "evidence_summary": evidence["summary"],
                "risk": (decision.get("risk") or {}).get("description", decision.get("risk", "")),
                "dependency": decision.get("dependency_ids", decision.get("dependency_reference", "")),
                "reviewer_decision": human.get("reviewer_decision", human.get("choice")),
                "override_value": human.get("override_value"),
                "reviewer_comment": human.get("reviewer_comment", human.get("comments")),
                "reviewer": human.get("reviewer_identity"),
                "reviewed_timestamp": human.get("reviewed_timestamp"),
                "deferral_reason": human.get("deferral_reason"),
                "evidence_request": human.get("evidence_request"),
            }
        )
    queue_columns = QUEUE_COLUMNS + ["deferral_reason", "evidence_request"]
    queue_columns.extend(["evidence_status", "evidence_caveat"])
    for row, decision in zip(queue_rows, decisions):
        row["evidence_status"] = decision["evidence_summary"]["status"]
        row["evidence_caveat"] = decision["evidence_summary"].get("caveat")
    if session_mode:
        queue_columns.extend(["decision_class", "proposed_value"])
        for row, decision in zip(queue_rows, decisions):
            value = decision.get("decision_class")
            if not isinstance(value, str) or not value.strip():
                raise GenerationError(f"{decision['decision_id']}: SESSION_V1 requires an explicit decision_class")
            row["decision_class"] = value
            row["proposed_value"] = decision.get("proposed_value", decision["agent_recommendation"].get("value"))
    editable_queue = [
        "reviewer_decision", "override_value", "reviewer_comment", "reviewer",
        "reviewed_timestamp", "deferral_reason", "evidence_request",
    ]
    add_sheet(
        "Approval Queue", queue_columns, queue_rows,
        editable_fields=editable_queue,
        dropdowns={"reviewer_decision": REVIEWER_DECISIONS},
        note="Blank reviewer decisions remain unresolved. All generated evidence and recommendations are protected.",
    )

    detail_columns = [
        "decision_id", "domain", "subject", "decision_question", "source_value",
        "proposed_target_value", "approved_target_value", "agent_recommendation",
        "machine_state", "evidence_references", "evidence_status", "evidence_caveat",
    ]
    detail_rows = []
    for decision in decisions:
        human = decision.get("human_decision") or {}
        rec = decision.get("agent_recommendation") or {}
        detail_rows.append(
            {
                "decision_id": decision.get("decision_id"),
                "domain": decision.get("domain"),
                "subject": decision.get("subject"),
                "decision_question": decision.get("decision_question", decision.get("question")),
                "source_value": decision.get("source_value", decision.get("source_unit", "")),
                "proposed_target_value": decision.get("proposed_target_value", decision.get("proposed_target_unit", decision.get("proposed_value", ""))),
                "approved_target_value": human.get("approved_value", human.get("approved_target_value", human.get("approved_target_unit", ""))),
                "agent_recommendation": rec.get("value"),
                "machine_state": decision.get("state"),
                "evidence_references": decision.get("evidence_summary", {}).get("evidence_refs", []),
                "evidence_status": decision["evidence_summary"]["status"],
                "evidence_caveat": decision["evidence_summary"].get("caveat"),
            }
        )
    add_sheet(
        "Domain Details", detail_columns, detail_rows,
        editable_fields=[] if session_mode else ["approved_target_value"],
        title="Domain Details",
        note="Read-only drill-down. Enter all human choices, overrides and comments in Approval Queue only.",
    )

    standard_specs = [
        ("Prerequisites", "prerequisites", ["decision_id", "subject", "observed_fact", "machine_state", "reviewer_decision", "override_value", "reviewer_comment", "reviewer", "reviewed_timestamp", "deferral_reason", "evidence_request"], ["reviewer_decision", "override_value", "reviewer_comment", "reviewer", "reviewed_timestamp", "deferral_reason", "evidence_request"]),
        ("Exceptions and Risks", "exceptions", ["exception_id", "condition", "severity", "status", "linked_decision_ids", "evidence_reference", "reviewer_decision", "reviewer_comment", "reviewer", "reviewed_timestamp"], ["reviewer_decision", "reviewer_comment", "reviewer", "reviewed_timestamp"]),
        ("Evidence Index", "evidence", ["evidence_id", "evidence_type", "tier", "description", "provenance", "artifact_reference", "artifact_status", "related_decision_ids"], []),
        ("Full Mapping Detail", "full_mapping_detail", ["mapping_id", "source_value", "transformation", "proposed_target_value", "approved_target_value", "expected_target_state", "readback", "reconciliation", "provenance", "evidence_references", "reviewer_decision", "reviewer_comment", "reviewer", "reviewed_timestamp"], ["approved_target_value", "reviewer_decision", "reviewer_comment", "reviewer", "reviewed_timestamp"]),
    ]
    for name, key, default_columns, editable in standard_specs:
        rows = _records(pack.get(key, []), key)
        columns = list(rows[0].keys()) if rows else default_columns
        if name == "Evidence Index":
            # Keep stable evidence columns, appending any caller-supplied fields.
            columns = default_columns + [c for c in columns if c not in default_columns]
        dropdowns = {"reviewer_decision": REVIEWER_DECISIONS} if "reviewer_decision" in columns else {}
        add_sheet(name, columns, rows, editable_fields=[c for c in editable if c in columns], dropdowns=dropdowns)

    extra_tabs = pack.get("domain_tabs", [])
    if not isinstance(extra_tabs, list):
        raise GenerationError("domain_tabs must be a list")
    for tab in extra_tabs:
        if not isinstance(tab, dict):
            raise GenerationError("Each domain tab must be an object")
        columns = tab.get("columns")
        if not isinstance(columns, list) or any(not isinstance(c, str) for c in columns):
            raise GenerationError("Each domain tab needs a string columns list")
        add_sheet(
            tab.get("name"), columns, _records(tab.get("rows", []), f"domain_tabs.{tab.get('name')}.rows"),
            editable_fields=tab.get("editable_fields", []),
            dropdowns=tab.get("dropdowns", {}),
            title=tab.get("title"), note=tab.get("note"),
        )

    return {"pack": meta, "sheets": sheet_specs, "reviewer_decisions": REVIEWER_DECISIONS}


def _build_acceptance_test_payload() -> dict[str, Any]:
    """Return fixed, non-business test data for the isolated generator acceptance mode."""
    _validate_sheet_name("Unicode Test", set())
    columns = QUEUE_COLUMNS + ["deferral_reason", "evidence_request"]
    decision = {column: "" for column in columns}
    decision.update({"decision_id": "CUSTOM-ACCEPTANCE-001", "machine_state": "PENDING_REVIEW"})
    rows = [
        {"source_text": value, "reviewer_decision": ""}
        for value in UNICODE_ROUND_TRIP_STRINGS
    ]
    payload = {
        "acceptance_test": True,
        "reviewer_decisions": REVIEWER_DECISIONS,
        "acceptance_values": UNICODE_ROUND_TRIP_STRINGS,
        "sheets": [
            {
                "name": "Unicode Test",
                "columns": ["source_text", "reviewer_decision"],
                "rows": rows,
                "direct_grid": True,
                "editable_fields": [],
                "editable_cells": ["B1"],
                "dropdowns": {},
                "dropdown_ranges": {"B1": REVIEWER_DECISIONS},
                "reviewer_field_formulas": {},
                "title": "",
                "note": "",
                "acceptance_test": True,
            },
            {
                "name": "Approval Queue",
                "columns": columns,
                "rows": [decision],
                "editable_fields": [
                    "reviewer_decision", "override_value", "reviewer_comment", "reviewer",
                    "reviewed_timestamp", "deferral_reason", "evidence_request",
                ],
                "dropdowns": {"reviewer_decision": REVIEWER_DECISIONS},
                "reviewer_field_formulas": _reviewer_field_formulas(columns, 4),
                "title": "Approval Queue — synthetic custom-validation acceptance",
                "note": "Blank reviewer decisions remain unresolved; this test never authorizes execution.",
                "acceptance_test": False,
            },
        ],
    }
    session_pack = {
        "schema_version": 2,
        "evidence": [],
        "pack": {"pack_id": "SESSION-ACCEPTANCE", "pack_version": 1, "project_id": "SYNTHETIC",
                "review_mode": "DECISIONS_AND_EVIDENCE", "status": "READY_FOR_REVIEW", "execution_authority": False,
                 "creates_scope": False,
                "reviewer_model": "SESSION_V1", "review_session": {"session_id": "synthetic-session",
                 "reviewer_id": "test-reviewer-a", "display_name": "Synthetic Reviewer", "reviewer_type": "HUMAN",
                 "authority_source": "synthetic-policy", "session_status": "BOUND"}},
        "decisions": [{"decision_id": "SESSION-DECISION-001", "decision_class": "synthetic_brand", "state": "PENDING_REVIEW",
                                             "agent_recommendation": {"value": "Synthetic brand", "immutable": True,
                                                 "recommender_id": "synthetic-agent", "recommender_type": "AGENT", "agent_role": "Test Architect",
                                                 "recommended_at": "2030-01-01T00:00:00Z", "recommendation_reference": "synthetic-rec-v1"}, "human_decision": {},
                       "evidence_summary": {"summary": "Synthetic only", "status": "UNAVAILABLE", "evidence_refs": []}}],
    }
    session_sheets = _build_workbook_payload(session_pack)["sheets"]
    for spec in session_sheets:
        if spec["name"] == "START HERE":
            payload["sheets"].append(spec)
        elif spec["name"] == "Approval Queue":
            spec["name"] = "Session Approval Queue"
            payload["sheets"].append(spec)
            if {"reviewer", "reviewed_timestamp", "normalized_at"}.intersection(spec["columns"]):
                raise GenerationError("Session acceptance must not contain manual row metadata")
    payload["expected_custom_validation_count"] = sum(len(s["reviewer_field_formulas"]) for s in payload["sheets"])
    return payload


POWERSHELL_WRITER = r'''
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$script:DiagnosticPath = $args[3]
$script:CurrentStage = ''
$script:LastCompletedStage = ''
$script:CurrentValidation = $null
$script:LastSuccessfulValidation = $null
$script:SuccessfulValidations = New-Object System.Collections.ArrayList
$script:ExcelProcessId = 0
$script:LastClosedExcelProcessId = 0
$ProgressPreference = 'SilentlyContinue'
$InformationPreference = 'SilentlyContinue'
$WarningPreference = 'SilentlyContinue'
$inputPath = $args[0]
$outputPath = $args[1]
$mode = $args[2]
$data = Get-Content -LiteralPath $inputPath -Raw -Encoding UTF8 | ConvertFrom-Json
$app = $null
$book = $null
$probe = $null
$createdOutput = $false
function WriteDiagnostic([string]$line) {
    $stamp = [DateTime]::UtcNow.ToString('o')
    $record = "$stamp $line"
    [Console]::Out.WriteLine($record)
    [Console]::Out.Flush()
    Add-Content -LiteralPath $script:DiagnosticPath -Value $record -Encoding UTF8
}
function StartStage([string]$id,[string]$description) {
    $script:CurrentStage = $id
    WriteDiagnostic ("STAGE_START|$id|$description")
}
function CompleteStage([string]$id,[string]$description) {
    $script:LastCompletedStage = $id
    WriteDiagnostic ("STAGE_SUCCESS|$id|$description")
}
function LogExcelProcess($excelApplication) {
    if (-not ('ApprovalExcelWindow' -as [type])) {
        Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class ApprovalExcelWindow { [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint processId); }' -ErrorAction Stop
    }
    [uint32]$excelProcessId = 0
    [void][ApprovalExcelWindow]::GetWindowThreadProcessId([IntPtr]$excelApplication.Hwnd,[ref]$excelProcessId)
    if ($excelProcessId -eq 0) { throw 'Excel PID unavailable; fresh-instance verification cannot proceed.' }
    $script:ExcelProcessId = [int]$excelProcessId
    WriteDiagnostic ("EXCEL_PID|$excelProcessId")
}
function StopExcelInstance([string]$phase) {
    if ($null -eq $script:app -or $script:ExcelProcessId -eq 0) { throw 'No tracked Excel instance to close.' }
    $process = [Diagnostics.Process]::GetProcessById($script:ExcelProcessId)
    try {
        foreach ($openBook in @($script:readback,$script:probe,$script:book)) {
            if ($null -ne $openBook) { $openBook.Close($false) }
        }
        $script:app.Quit()
        # Release script-scope roots as well as transient RCWs left by worksheet COM calls.
        $roots = @(Get-Variable -Scope Script | Where-Object { $null -ne $_.Value -and [Runtime.InteropServices.Marshal]::IsComObject($_.Value) })
        $released = New-Object 'System.Collections.Generic.HashSet[int]'
        foreach ($root in $roots) {
            if ($released.Add([Runtime.CompilerServices.RuntimeHelpers]::GetHashCode($root.Value))) {
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($root.Value)
            }
            $root.Value = $null
        }
        $openBook=$null; $roots=$null; $root=$null
        [GC]::Collect(); [GC]::WaitForPendingFinalizers(); [GC]::Collect()
        $exited = $process.WaitForExit(5000)
        WriteDiagnostic ('EXCEL_INSTANCE_CLOSED|' + (ConvertTo-Json -Compress -InputObject ([ordered]@{phase=$phase;pid=$script:ExcelProcessId;process_exited=$exited})))
        if (-not $exited) { throw "Excel process $($script:ExcelProcessId) did not exit after COM release." }
        $script:LastClosedExcelProcessId = $script:ExcelProcessId
        $script:ExcelProcessId = 0
    } finally { $process.Dispose() }
}
function OpenFreshWorkbook {
    if ($script:LastClosedExcelProcessId -eq 0 -or $null -ne $script:app) { throw 'Generation Excel must exit before fresh-instance readback.' }
    $handle = [IO.File]::Open($outputPath,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::None)
    try { WriteDiagnostic ('EXCLUSIVE_FILE_ACCESS_OK|' + $outputPath) } finally { $handle.Dispose() }
    $script:app = New-Object -ComObject Excel.Application
    $script:app.Visible = $false
    LogExcelProcess $script:app
    if ($script:ExcelProcessId -eq $script:LastClosedExcelProcessId) { throw 'Readback Excel is not a fresh process.' }
    $script:app.DisplayAlerts = $true
    WriteDiagnostic ('FRESH_REOPEN_START|' + (ConvertTo-Json -Compress -InputObject ([ordered]@{generation_pid=$script:LastClosedExcelProcessId;readback_pid=$script:ExcelProcessId;method='Workbooks.Open(full_path)';path=$outputPath;optional_parameters='NONE'})))
    $script:readback = $script:app.Workbooks.Open([string]$outputPath)
    if ([bool]$script:readback.RepairMode) { throw 'Excel reports RepairMode; repaired workbooks are never accepted.' }
    $script:app.DisplayAlerts = $false
    WriteDiagnostic 'FRESH_REOPEN_SUCCESS|normal open; RepairMode=false'
}
function ColName([int]$n) {
  $s = ''
  while ($n -gt 0) { $r = ($n - 1) % 26; $s = [char](65 + $r) + $s; $n = [math]::Floor(($n - 1) / 26) }
  return $s
}
function RGB([int]$r,[int]$g,[int]$b) { return [long]($r + 256*$g + 65536*$b) }
function GetProp($obj,[string]$name) {
  if ($null -eq $obj) { return $null }
  $p = $obj.PSObject.Properties[$name]
  if ($null -eq $p) { return $null }
  return $p.Value
}
function TextValue($v) {
  if ($null -eq $v) { return '' }
  if ($v -is [string]) { return $v }
  if ($v -is [bool]) { if ($v) { return 'TRUE' } else { return 'FALSE' } }
  if ($v -is [System.Collections.IDictionary] -or $v -is [array] -or $v -is [pscustomobject]) { return ConvertTo-Json -InputObject $v -Depth 50 -Compress }
  return [string]$v
}
function ApplyCellStyle($cell,[string]$style) {
  $cell.WrapText = $true
  $cell.VerticalAlignment = -4160
  switch ($style) {
    'header' { $cell.Interior.Color = (RGB 31 78 121); $cell.Font.Color = (RGB 255 255 255); $cell.Font.Bold = $true }
    'title' { $cell.Font.Bold = $true; $cell.Font.Size = 16; $cell.Font.Color = (RGB 23 54 93) }
    'fact' { $cell.Interior.Color = (RGB 221 235 247) }
    'recommendation' { $cell.Interior.Color = (RGB 226 240 217) }
    'input' { $cell.Interior.Color = (RGB 255 242 204); $cell.Locked = $false }
    'warning' { $cell.Interior.Color = (RGB 252 228 214) }
    'approved' { $cell.Interior.Color = (RGB 198 224 180) }
    'rejected' { $cell.Interior.Color = (RGB 244 204 204) }
    default { $cell.Interior.Color = (RGB 255 255 255) }
  }
}
function WriteCell($cell,$value,[string]$style) {
  ApplyCellStyle $cell $style
  $cell.NumberFormat = '@'
  $text = TextValue $value
  if ($text.Length -gt 32767) { throw 'Cell text exceeds Excel limit (32767 characters)' }
  # Value2 receives a native .NET Unicode string. No ASCII encoding/transliteration.
  $cell.Value2 = $text
  if ([string]$cell.Value2 -cne $text) { throw "Immediate cell text mismatch at $($cell.Address())" }
}
function ComCall([scriptblock]$action) {
    $saved = $ErrorActionPreference
    $ErrorActionPreference = 'Stop'
    try { $null = & $action } finally { $ErrorActionPreference = $saved }
}
function ExcelSetting([scriptblock]$read) {
    try { return (& $read) } catch { return "UNAVAILABLE: $($_.Exception.Message)" }
}
function ExcelEnvironment {
    return [ordered]@{
        version = (ExcelSetting { [string]$app.Version })
        build = (ExcelSetting { [string]$app.Build })
        language_install = (ExcelSetting { $app.LanguageSettings.LanguageID(1) })
        language_ui = (ExcelSetting { $app.LanguageSettings.LanguageID(2) })
        language_help = (ExcelSetting { $app.LanguageSettings.LanguageID(3) })
        language_execution = (ExcelSetting { $app.LanguageSettings.LanguageID(4) })
        language_ui_previous = (ExcelSetting { $app.LanguageSettings.LanguageID(5) })
        country_code = (ExcelSetting { $app.International(1) })
        country_setting = (ExcelSetting { $app.International(2) })
        non_english_functions = (ExcelSetting { $app.International(34) })
        reference_style = (ExcelSetting { $app.ReferenceStyle })
        list_separator = (ExcelSetting { $app.International(5) })
        decimal_separator = (ExcelSetting { $app.DecimalSeparator })
        international_decimal_separator = (ExcelSetting { $app.International(3) })
        thousands_separator = (ExcelSetting { $app.ThousandsSeparator })
        use_system_separators = (ExcelSetting { $app.UseSystemSeparators })
    }
}
function ValidationSucceeded($context) {
    $script:LastSuccessfulValidation = $context
    [void]$script:SuccessfulValidations.Add($context)
    WriteDiagnostic ('VALIDATION_SUCCESS|' + (ConvertTo-Json -InputObject $context -Compress -Depth 8))
    $script:CurrentValidation = $null
}
function AddInlineListValidation($ws,$range,[string]$field,$options) {
    $values = @($options)
    $separator = [string]$app.International(5)
    $context = [ordered]@{
        worksheet=[string]$ws.Name; field=$field; range=[string]$range.Address($false,$false)
        validation_type=3; alert_style=1; operator=1
        logical_options=$values; detected_list_separator=$separator; formula1=$null
    }
    $script:CurrentValidation = $context
    if ($separator.Length -ne 1 -or $values.Count -eq 0) { throw 'Inline list requires a reported single-character Excel separator and nonempty options.' }
    foreach ($option in $values) {
        if ($option -isnot [string] -or [string]::IsNullOrWhiteSpace($option) -or $option.Contains($separator) -or $option.Contains("`r") -or $option.Contains("`n")) {
            throw 'Inline option cannot be blank or contain the Excel list separator or a newline; no silent conversion is allowed.'
        }
    }
    $formula = $values -join $separator
    $context.formula1 = $formula
    if ($formula.Length -gt 250) { throw 'Localized inline list exceeds the supported list-source length.' }
    ComCall { $range.Validation.Delete() }
    WriteDiagnostic ('LIST_VALIDATION_START|' + (ConvertTo-Json -Compress -Depth 8 -InputObject $context))
    ComCall { $range.Validation.Add(3,1,1,$formula) }
    $range.Validation.IgnoreBlank = $true
    $range.Validation.InCellDropdown = $true
    $range.Validation.ShowError = $true
    $range.Validation.ErrorTitle = 'Invalid selection'
    $range.Validation.ErrorMessage = 'Select one of the controlled values.'
    ValidationSucceeded $context
}
function VerifyInlineLists($workbook) {
    foreach ($entry in $script:SuccessfulValidations) {
        if ($entry.validation_type -ne 3) { continue }
        $script:CurrentValidation = $entry
        $separator = [string]$app.International(5)
        $validation = $workbook.Worksheets.Item([string]$entry.worksheet).Range([string]$entry.range).Validation
        $actualType = [int]$validation.Type
        $actualFormula = [string]$validation.Formula1
        $choices = @($actualFormula.Split([string[]]@($separator),[StringSplitOptions]::None))
        $expected = @($entry.logical_options)
        $matched = $actualType -eq 3 -and $separator -ceq [string]$entry.detected_list_separator -and $actualFormula -ceq [string]$entry.formula1 -and $choices.Count -eq $expected.Count -and [bool]$validation.InCellDropdown
        for ($i=0; $i -lt $expected.Count -and $matched; $i++) { $matched = $choices[$i] -ceq [string]$expected[$i] }
        $readback = [ordered]@{worksheet=$entry.worksheet;field=$entry.field;range=$entry.range;validation_type=$actualType;detected_list_separator=$separator;formula1=$entry.formula1;persisted_formula1=$actualFormula;logical_options=$expected;persisted_choices=$choices;choice_count=$choices.Count;joined_string_is_single_choice=($expected.Count -gt 1 -and $choices.Count -eq 1);matched=$matched}
        WriteDiagnostic ('LIST_VALIDATION_READBACK|' + (ConvertTo-Json -Compress -Depth 8 -InputObject $readback))
        if (-not $matched) { throw "Persisted inline list choices mismatch: $($entry.worksheet)!$($entry.range)" }
        $script:CurrentValidation = $null
    }
}
function AddCustomReviewerValidation($ws,$range,[string]$field,[string]$formula) {
    $address = [string]$range.Address($false,$false)
    if ($address -notmatch ':') { $address = "$address`:$address" }
    $context = [ordered]@{
        worksheet = [string]$ws.Name; field = $field
        range = $address
        validation_type = 7; alert_style = 1; operator = 'OMITTED (Type.Missing)'
        invariant_formula = $formula; localized_formula = $null; formula1 = $null
        excel = (ExcelEnvironment)
    }
    $script:CurrentValidation = $context
    # Excel alone translates invariant A1 syntax. The disposable sheet is never saved.
    $scratchSheet=$null; $scratchCell=$null
    try {
        $scratchSheet = $ws.Parent.Worksheets.Add()
        $scratchCell = $scratchSheet.Range('A1')
        $scratchCell.Formula = $formula
        $localized = [string]$scratchCell.FormulaLocal
        if ([string]::IsNullOrWhiteSpace($localized) -or -not $localized.StartsWith('=')) { throw 'Excel did not return a local formula.' }
        $context.localized_formula = $localized
        $context.formula1 = $localized
        WriteDiagnostic ('CUSTOM_FORMULA_LOCALIZED|' + (ConvertTo-Json -InputObject $context -Compress -Depth 8))
    } finally {
        if ($null -ne $scratchSheet) {
            $alerts = $app.DisplayAlerts
            try { $app.DisplayAlerts=$false; $scratchSheet.Delete() } finally { $app.DisplayAlerts=$alerts }
        }
        if ($null -ne $scratchCell) { [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($scratchCell) }
        if ($null -ne $scratchSheet) { [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($scratchSheet) }
        $scratchCell=$null; $scratchSheet=$null
    }
    ComCall { $range.Validation.Delete() }
    # No string substitutions, function-name guesses, regional constants, or retries.
    WriteDiagnostic ('CUSTOM_VALIDATION_START|' + (ConvertTo-Json -InputObject $context -Compress -Depth 8))
    ComCall { $range.Validation.Add(7,1,[Type]::Missing,$localized) }
    ValidationSucceeded $context
    $range.Validation.IgnoreBlank = $true
    $range.Validation.ShowError = $true
    $range.Validation.ErrorTitle = 'Incomplete reviewer input'
    $range.Validation.ErrorMessage = 'Complete required reviewer fields; blank remains unresolved.'
}
function VerifyCustomValidations($workbook) {
    foreach ($entry in $script:SuccessfulValidations) {
        if ($entry.validation_type -ne 7) { continue }
        $script:CurrentValidation = $entry
        $validation = $workbook.Worksheets.Item([string]$entry.worksheet).Range([string]$entry.range).Validation
        $actualType = [int]$validation.Type
        $actualFormula = [string]$validation.Formula1
        $match = $actualType -eq 7 -and -not [string]::IsNullOrWhiteSpace($actualFormula) -and $actualFormula -ceq [string]$entry.localized_formula
        WriteDiagnostic ('CUSTOM_VALIDATION_READBACK|' + (ConvertTo-Json -Compress -Depth 8 -InputObject ([ordered]@{worksheet=$entry.worksheet;field=$entry.field;range=$entry.range;validation_type=$actualType;formula1=$actualFormula;invariant_formula=$entry.invariant_formula;localized_formula=$entry.localized_formula;expected_formula1=$entry.localized_formula;matched=$match})))
        if (-not $match) { throw "Persisted custom validation mismatch: $($entry.worksheet)!$($entry.range) field=$($entry.field)" }
        $script:CurrentValidation = $null
    }
}
function AddReviewerFormats($range,[int]$column) {
  if ($column -le 0 -or $range.Rows.Count -le 0) { return }
  $target = $range.Columns.Item($column)
    $f = $target.FormatConditions.Add(1,3,'APPROVE'); $f.Interior.Color = (RGB 198 224 180)
    $f = $target.FormatConditions.Add(1,3,'APPROVE_WITH_CHANGE'); $f.Interior.Color = (RGB 198 224 180)
    $f = $target.FormatConditions.Add(1,3,'REJECT'); $f.Interior.Color = (RGB 244 204 204)
    $f = $target.FormatConditions.Add(1,3,'DEFER'); $f.Interior.Color = (RGB 255 242 204)
    $f = $target.FormatConditions.Add(1,3,'REQUEST_EVIDENCE'); $f.Interior.Color = (RGB 255 242 204)
}
function VerifyGeneratedHeaders($workbook,$specs) {
    foreach ($spec in $specs) {
        if ([bool]$spec.direct_grid) { continue }
        $headerRow = 1
        if ([string]$spec.title) { $headerRow++ }
        if ([string]$spec.note) { $headerRow++ }
        $sheet = $workbook.Worksheets.Item([string]$spec.name)
        for ($c=0; $c -lt $spec.columns.Count; $c++) {
            $cell = $sheet.Cells.Item($headerRow,$c+1)
            if ([string]$cell.Value2 -cne [string]$spec.columns[$c] -or -not [bool]$cell.Locked -or [bool]$cell.HasFormula) {
                throw "Missing, altered or unprotected generated header: $($spec.name)!$(ColName ($c+1))$headerRow expected=$($spec.columns[$c])"
            }
        }
    }
    WriteDiagnostic 'GENERATED_HEADERS_VERIFIED|all expected protected header values present after fresh reopen'
}
function BuildSheet($workbook,$spec,$index) {
  if ($index -eq 1) { $ws = $workbook.Worksheets.Item(1) } else { $ws = $workbook.Worksheets.Add([Type]::Missing,$workbook.Worksheets.Item($workbook.Worksheets.Count)) }
  $ws.Name = [string]$spec.name
  $ws.Cells.Locked = $true
    $directGrid = [bool]$spec.direct_grid
    $acceptance = [bool]$spec.acceptance_test
        if ($acceptance) { CompleteStage '04_SHEET_CREATE' 'Unicode Test worksheet created through Excel COM.'; StartStage '05_UNICODE_WRITE' 'Write exact Unicode values to A1:A10.' }
  $title = [string]$spec.title
  $note = [string]$spec.note
  $cols = @($spec.columns)
  $startRow = 1
  if ($title) { $ws.Cells.Item(1,1).Value2 = $title; ApplyCellStyle $ws.Cells.Item(1,1) 'title'; $ws.Cells.Item(1,1).NumberFormat='@'; $startRow=2 }
  if ($note) { $ws.Cells.Item($startRow,1).Value2 = $note; ApplyCellStyle $ws.Cells.Item($startRow,1) 'warning'; $ws.Cells.Item($startRow,1).NumberFormat='@'; $startRow++ }
    if ($directGrid) {
        $headerRow = 0
        $dataStart = 1
    } else {
        $headerRow = $startRow
        $ws.Rows.Item(1).RowHeight = 32
        for ($c=0; $c -lt $cols.Count; $c++) { WriteCell $ws.Cells.Item($headerRow,$c+1) $cols[$c] 'header' }
        $ws.Rows.Item($headerRow).RowHeight = 34
        $dataStart = $headerRow + 1
    }
  $rows = @($spec.rows)
  $editable = @($spec.editable_fields)
    $editableCells = @($spec.editable_cells)
  $dropdowns = $spec.dropdowns
  $expected = New-Object System.Collections.ArrayList
  for ($r=0; $r -lt $rows.Count; $r++) {
        $ws.Rows.Item($dataStart+$r).RowHeight = 42
    $row = $rows[$r]
    for ($c=0; $c -lt $cols.Count; $c++) {
      $field = [string]$cols[$c]
      $value = GetProp $row $field
      $style = 'fact'
      if ($field -eq 'agent_recommendation' -or $field -eq 'proposed_target_value' -or $field -eq 'proposed_target_unit') { $style='recommendation' }
      if ($field -eq 'machine_state' -and [string]$value -eq 'MANUAL_REVIEW') { $style='warning' }
    $cellAddress = "$(ColName ($c+1))$($dataStart+$r)"
    if (($editable -contains $field) -or ($editableCells -contains $cellAddress)) { $style='input' }
      $cell = $ws.Cells.Item($dataStart+$r,$c+1)
      WriteCell $cell $value $style
      [void]$expected.Add([pscustomobject]@{Sheet=$ws.Name; Row=$dataStart+$r; Column=$c+1; Value=(TextValue $value)})
    }
  }
    if ($acceptance) { CompleteStage '05_UNICODE_WRITE' 'Unicode values written as native .NET strings.' }
  $lastRow = [math]::Max($headerRow,$dataStart+$rows.Count-1)
  $lastCol = [math]::Max(1,$cols.Count)
  $all = $ws.Range("A1:$(ColName $lastCol)$lastRow")
  for ($c=0; $c -lt $cols.Count; $c++) {
        $width = [math]::Min(48,[math]::Max(14,([string]$cols[$c]).Length + 3))
        $ws.Columns.Item($c+1).ColumnWidth = $width
  }
    if ($rows.Count -gt 0 -and -not $directGrid) {
    $filterRange = $ws.Range("A$headerRow`:$(ColName $lastCol)$lastRow")
    $filterRange.AutoFilter() | Out-Null
  }
    if (-not $directGrid) {
        ComCall { $ws.Activate() }
        $app.ActiveWindow.SplitRow = $headerRow
        $app.ActiveWindow.FreezePanes = $true
    }
  $editableReviewerColumn = 0
  for ($c=0; $c -lt $cols.Count; $c++) { if ([string]$cols[$c] -eq 'reviewer_decision') { $editableReviewerColumn=$c+1 } }
    if ($acceptance) { StartStage '06_DROPDOWN_CREATE' 'Create reviewer dropdown through Excel Validation API.' }
  if ($rows.Count -gt 0) {
    foreach ($field in $dropdowns.PSObject.Properties) {
      $column = [array]::IndexOf($cols,[string]$field.Name) + 1
      if ($column -le 0) { continue }
      $range = $ws.Range("$(ColName $column)$dataStart`:$(ColName $column)$lastRow")
            AddInlineListValidation $ws $range ([string]$field.Name) @($field.Value)
    }
    if ($editableReviewerColumn -gt 0) {
      $range = $ws.Range("$(ColName $editableReviewerColumn)$dataStart`:$(ColName $editableReviewerColumn)$lastRow")
      AddReviewerFormats $ws.Range("A$dataStart`:$(ColName $lastCol)$lastRow") $editableReviewerColumn
    }
        $customAcceptance = $mode -eq 'acceptance_test' -and [string]$ws.Name -eq 'Approval Queue'
        if ($customAcceptance) { StartStage '06_CUSTOM_VALIDATIONS' 'Add the applicable model-specific custom rules in order; stop at first failure.' }
        foreach ($entry in $spec.reviewer_field_formulas.PSObject.Properties) {
            $column = [array]::IndexOf($cols,[string]$entry.Name) + 1
            if ($column -le 0 -or $editable -notcontains [string]$entry.Name) { continue }
            $range = $ws.Range("$(ColName $column)$dataStart`:$(ColName $column)$lastRow")
            AddCustomReviewerValidation $ws $range ([string]$entry.Name) ([string]$entry.Value)
        }
        if ($customAcceptance) { CompleteStage '06_CUSTOM_VALIDATIONS' 'All applicable model-specific custom validations added successfully.' }
        foreach ($entry in $spec.dropdown_ranges.PSObject.Properties) {
            $range = $ws.Range([string]$entry.Name)
            $rangeField = if ([string]$ws.Name -eq 'START HERE') { 'session_reviewer_identity' } else { 'reviewer_decision' }
            AddInlineListValidation $ws $range $rangeField @($entry.Value)
        }
  }
    if ($acceptance) { CompleteStage '06_DROPDOWN_CREATE' 'Reviewer dropdown created through Excel COM.'; StartStage '07_PROTECTION_APPLY' 'Apply protected source and editable reviewer cells.' }
    # Protect generated evidence while preserving the built-in filter/sort affordances.
    ComCall { $ws.Protect([Type]::Missing,$true,$true,$true,$false,$false,$false,$false,$false,$false,$false,$false,$false,$true,$true,$false) }
    if ($acceptance) { CompleteStage '07_PROTECTION_APPLY' 'Worksheet protection applied through Excel COM.' }
    return @{Name=[string]$ws.Name; Expected=@($expected); HeaderRow=$headerRow; DataStart=$dataStart; LastRow=$lastRow; Columns=$cols; Rows=$rows; Editable=$editable; EditableCells=$editableCells; DirectGrid=$directGrid}
}
try {
    if ($mode -eq 'acceptance_test') {
        StartStage '01_START' 'Initialize isolated acceptance test and diagnostic logging.'
        if (Test-Path -LiteralPath $outputPath) { throw 'Temporary acceptance output path unexpectedly exists.' }
        CompleteStage '01_START' 'Acceptance input and temporary output path validated.'
        StartStage '02_EXCEL_CREATE' 'Create a dedicated Microsoft Excel COM instance.'
        $app = New-Object -ComObject Excel.Application
        $app.Visible = $false
        $app.DisplayAlerts = $false
        LogExcelProcess $app
        CompleteStage '02_EXCEL_CREATE' 'Excel COM instance created.'
        StartStage '03_WORKBOOK_CREATE' 'Create a new temporary workbook through Excel.'
        $book = $app.Workbooks.Add(-4167)
        CompleteStage '03_WORKBOOK_CREATE' 'Temporary workbook created.'
        StartStage '04_SHEET_CREATE' 'Create the Unicode Test worksheet through shared BuildSheet.'
        $result = BuildSheet $book $data.sheets[0] 1
        $queueResult = BuildSheet $book $data.sheets[1] 2
        for ($i=2; $i -lt $data.sheets.Count; $i++) { $null = BuildSheet $book $data.sheets[$i] ($i+1) }
        if ($book.Worksheets.Count -ne $data.sheets.Count -or $result.Name -cne 'Unicode Test' -or $queueResult.Name -cne 'Approval Queue' -or $queueResult.DataStart -ne 4) { throw 'Acceptance worksheets or decision-row position mismatch before save.' }
        $customAdded = @($script:SuccessfulValidations | Where-Object { $_.validation_type -eq 7 })
        if ($customAdded.Count -ne $data.expected_custom_validation_count) { throw 'Acceptance custom validation count mismatch.' }
        $createdOutput = $true
        StartStage '08_SAVE' 'Save the temporary workbook normally as xlsx.'
        ComCall { $book.SaveAs($outputPath,51) }
        CompleteStage '08_SAVE' 'Excel SaveAs completed.'
        StartStage '09_CLOSE_FIRST_INSTANCE' 'Close the workbook and first Excel instance before reopening.'
        StopExcelInstance 'generation'
        CompleteStage '09_CLOSE_FIRST_INSTANCE' 'First workbook closed; COM references released; generation Excel process exited.'
        StartStage '10_REOPEN' 'Reopen saved workbook in Excel normal-load mode; recovery is not accepted.'
        OpenFreshWorkbook
        if ($readback.Worksheets.Count -ne $data.sheets.Count) { throw 'Acceptance workbook sheet count mismatch.' }
        for ($i=0; $i -lt $data.sheets.Count; $i++) { if ([string]$readback.Worksheets.Item($i+1).Name -cne [string]$data.sheets[$i].name) { throw 'Acceptance worksheet name/order mismatch.' } }
        VerifyGeneratedHeaders $readback $data.sheets
        $ws = $readback.Worksheets.Item('Unicode Test')
        CompleteStage '10_REOPEN' 'Workbook reopened normally in Excel without recovery.'
        StartStage '11_UNICODE_READBACK' 'Compare exact Unicode values from A1 through A10.'
        for ($i=0; $i -lt $data.acceptance_values.Count; $i++) {
            $actual = [string]$ws.Cells.Item($i+1,1).Value2
            if ($actual -cne [string]$data.acceptance_values[$i]) { throw "Acceptance Unicode mismatch at A$($i+1): expected '$($data.acceptance_values[$i])', got '$actual'" }
        }
        CompleteStage '11_UNICODE_READBACK' 'A1:A10 exact Unicode equality verified.'
        StartStage '12_DROPDOWN_VERIFY' 'Verify B1 dropdown type and every controlled option.'
        VerifyInlineLists $readback
        if (@($data.reviewer_decisions).Count -ne 5) { throw 'Acceptance must verify exactly five logical reviewer choices.' }
        $queueSheet = $readback.Worksheets.Item('Approval Queue')
        if ([string]$queueSheet.Range('K4').Value2 -cne '' -or [string]$queueSheet.Range('E4').Value2 -cne 'PENDING_REVIEW') { throw 'Blank reviewer decision did not remain unresolved.' }
        CompleteStage '12_DROPDOWN_VERIFY' 'B1 and K4 dropdown types/options persisted; reviewer decision remains blank and unresolved.'
        StartStage '12_CUSTOM_VALIDATIONS_VERIFY' 'Read back every custom validation type and exact Formula1 after normal reopen.'
        VerifyCustomValidations $readback
        CompleteStage '12_CUSTOM_VALIDATIONS_VERIFY' 'All model-specific custom validation types and exact Formula1 values persisted.'
        StartStage '13_PROTECTION_VERIFY' 'Verify sheet protection and locked/unlocked cells.'
        if (-not $ws.ProtectContents) { throw 'Acceptance sheet protection did not persist after reopen.' }
        if (-not [bool]$ws.Range('A1').Locked) { throw 'Generated/source cell A1 is not protected after reopen.' }
        if ([bool]$ws.Range('B1').Locked) { throw 'Reviewer input cell B1 is not unlocked after reopen.' }
        $sessionSheet = $readback.Worksheets.Item('START HERE')
        if (-not $sessionSheet.ProtectContents -or -not [bool]$sessionSheet.Range('B14').Locked -or -not [bool]$sessionSheet.Range('B13').Locked) { throw 'Bound reviewer or session ID protection mismatch.' }
        if ([string]$sessionSheet.Range('B14').Value2 -cne 'test-reviewer-a' -or [string]$sessionSheet.Range('B13').Value2 -cne 'synthetic-session') { throw 'Bound session identity mismatch.' }
        $sessionQueue = $readback.Worksheets.Item('Session Approval Queue')
        if (-not $sessionQueue.ProtectContents) { throw 'Session queue protection missing.' }
        for ($c=0; $c -lt $data.sheets[3].columns.Count; $c++) {
            $field=[string]$data.sheets[3].columns[$c]
            if ($field -in @('reviewer','reviewed_timestamp','normalized_at')) { throw 'Manual row metadata is prohibited in session mode.' }
            $shouldUnlock=@($data.sheets[3].editable_fields) -contains $field
            if ($shouldUnlock -eq [bool]$sessionQueue.Cells.Item(4,$c+1).Locked) { throw "Session row editability mismatch: $field" }
        }
        WriteDiagnostic 'SESSION_REVIEWER_MODEL_PASS|single controlled identity on START HERE; no manual row identity/timestamp; protected session binding'
        if (-not $queueSheet.ProtectContents) { throw 'Approval Queue protection missing after reopen.' }
        for ($c=0; $c -lt $data.sheets[1].columns.Count; $c++) {
            $field = [string]$data.sheets[1].columns[$c]
            $shouldUnlock = @($data.sheets[1].editable_fields) -contains $field
            if ($shouldUnlock -eq [bool]$queueSheet.Cells.Item(4,$c+1).Locked) { throw "Approval Queue editability mismatch: $field" }
        }
        CompleteStage '13_PROTECTION_VERIFY' 'Both sheets protected; source cells locked; all declared reviewer cells unlocked.'
        StartStage '14_FINAL_CLOSE' 'Close the readback workbook and Excel instance.'
        StopExcelInstance 'readback'
        CompleteStage '14_FINAL_CLOSE' 'Readback workbook closed; COM references released; fresh Excel process exited.'
        StartStage '15_CLEANUP' 'Remove temporary workbook after all validation results were recorded.'
        Remove-Item -LiteralPath $outputPath -Force -ErrorAction Stop
        $createdOutput=$false
        CompleteStage '15_CLEANUP' 'Temporary workbook removed after validation.'
        StartStage '16_PASS' 'All Excel acceptance checks passed.'
        CompleteStage '16_PASS' 'Acceptance test passed.'
        WriteDiagnostic 'ACCEPTANCE_PASSED'
    } elseif ($mode -eq 'unicode_probe') {
    $app = New-Object -ComObject Excel.Application
    $app.Visible = $false
    $app.DisplayAlerts = $false
    LogExcelProcess $app
    $probe = $app.Workbooks.Add()
    $ws = $probe.Worksheets.Item(1)
    $ws.Name = 'Unicode Round Trip'
    for ($i=0; $i -lt $data.strings.Count; $i++) {
      $cell = $ws.Cells.Item($i+1,1); $cell.NumberFormat='@'; $cell.Value2=[string]$data.strings[$i]
    }
    ComCall { $probe.SaveAs($outputPath,51) }
        StopExcelInstance 'unicode_generation'
        OpenFreshWorkbook
    for ($i=0; $i -lt $data.strings.Count; $i++) {
            $actual=[string]$readback.Worksheets.Item(1).Cells.Item($i+1,1).Value2
      if ($actual -cne [string]$data.strings[$i]) { throw "Unicode probe mismatch at row $($i+1)" }
    }
    StopExcelInstance 'unicode_readback'
    Write-Output 'UNICODE_PROBE_OK'
  } else {
    if (Test-Path -LiteralPath $outputPath) { throw 'Output exists; refusing to overwrite without explicit authorization.' }
    $app = New-Object -ComObject Excel.Application
    $app.Visible = $false
    $app.DisplayAlerts = $false
    LogExcelProcess $app
    $book = $app.Workbooks.Add(-4167)
    $book.CheckCompatibility = $false
    $allExpected = New-Object System.Collections.ArrayList
    $built = New-Object System.Collections.ArrayList
    for ($i=0; $i -lt $data.sheets.Count; $i++) {
      $result=BuildSheet $book $data.sheets[$i] ($i+1)
      foreach ($cell in $result.Expected) { [void]$allExpected.Add($cell) }
      [void]$built.Add($result)
    }
    # Ensure no duplicate workbook defined names. Excel creates relationships internally.
    $seenNames=@{}
    foreach ($defined in $book.Names) {
      $key=([string]$defined.Name).ToLowerInvariant()
      if ($seenNames.ContainsKey($key)) { throw "Duplicate workbook defined name: $($defined.Name)" }
      $seenNames[$key]=$true
    }
    $createdOutput=$true
    StartStage '08_SAVE' 'Save generated workbook normally.'
    ComCall { $book.SaveAs($outputPath,51) }
    CompleteStage '08_SAVE' 'Generated workbook saved.'
    StartStage '09_CLOSE_FIRST_INSTANCE' 'Close generation Excel and require process exit.'
    StopExcelInstance 'generation'
    CompleteStage '09_CLOSE_FIRST_INSTANCE' 'Generation Excel process exited after COM release.'
    StartStage '10_REOPEN' 'Require exclusive file access and a simple Open in a fresh Excel process.'
    OpenFreshWorkbook
    CompleteStage '10_REOPEN' 'Fresh-instance normal open succeeded; RepairMode=false.'
    $actualNames=@(); for ($i=1; $i -le $readback.Worksheets.Count; $i++) { $actualNames += [string]$readback.Worksheets.Item($i).Name }
    $expectedNames = @($data.sheets | ForEach-Object { [string]$_.name })
    if (($actualNames -join "`n") -cne ($expectedNames -join "`n")) { throw 'Worksheet-name/readback mismatch' }
    VerifyGeneratedHeaders $readback $data.sheets
    foreach ($item in $allExpected) {
      $actual=$readback.Worksheets.Item([string]$item.Sheet).Cells.Item([int]$item.Row,[int]$item.Column).Value2
      if ((TextValue $actual) -cne [string]$item.Value) { throw "Workbook text readback mismatch at $($item.Sheet)!R$($item.Row)C$($item.Column)" }
    }
        $readbackNames = @{}
        foreach ($defined in $readback.Names) {
            $key=([string]$defined.Name).ToLowerInvariant()
            if ($readbackNames.ContainsKey($key)) { throw "Duplicate workbook defined name after readback: $($defined.Name)" }
            $readbackNames[$key]=$true
        }
    foreach ($result in $built) {
    $ws=$readback.Worksheets.Item([string]$result.Name)
    if (-not $ws.ProtectContents) { throw "Worksheet protection missing: $($result.Name)" }
      for ($c=0; $c -lt $result.Columns.Count; $c++) {
        $field=[string]$result.Columns[$c]
        if ($result.Rows.Count -eq 0) { continue }
        $cell=$ws.Cells.Item([int]$result.DataStart,$c+1)
        $cellAddress = "$(ColName ($c+1))$($result.DataStart)"
        $shouldUnlock=($result.Editable -contains $field) -or ($result.EditableCells -contains $cellAddress)
        if ($shouldUnlock -eq [bool]$cell.Locked) { throw "Protection mismatch at $($ws.Name)!$field" }
      }
    $sheetSpec = @($data.sheets | Where-Object { $_.name -eq $ws.Name })[0]
    foreach ($field in $sheetSpec.dropdowns.PSObject.Properties) {
        $column=[array]::IndexOf($result.Columns,[string]$field.Name)+1
        if ($column -gt 0 -and $result.Rows.Count -gt 0) {
          $validation=$ws.Cells.Item([int]$result.DataStart,$column).Validation
          if ([int]$validation.Type -ne 3) { throw "Dropdown validation type mismatch for $($ws.Name).$($field.Name)" }
        }
      }
            if ($result.Rows.Count -gt 0) {
        $col=[array]::IndexOf($result.Columns,'reviewer_decision')+1
                foreach ($entry in $sheetSpec.reviewer_field_formulas.PSObject.Properties) {
                    $fieldColumn = [array]::IndexOf($result.Columns,[string]$entry.Name)+1
                    if ($fieldColumn -gt 0 -and $result.Editable -contains [string]$entry.Name -and [int]$ws.Cells.Item([int]$result.DataStart,$fieldColumn).Validation.Type -ne 7) { throw "Reviewer field validation missing: $($ws.Name).$($entry.Name)" }
                }
      }
    }
    VerifyInlineLists $readback
    StartStage '12_CUSTOM_VALIDATIONS_VERIFY' 'Verify persisted custom types and exact Excel-local Formula1 values.'
    VerifyCustomValidations $readback
    CompleteStage '12_CUSTOM_VALIDATIONS_VERIFY' 'All custom validations persisted exactly.'
    StopExcelInstance 'readback'
    Write-Output ('EXCEL_NORMAL_OPEN_OK|' + ($actualNames -join '|'))
  }
} catch {
    $failure = $_
        $exception = $failure.Exception
        $hresult = $null
        if ($null -ne $exception) {
            try { $hresult = ('0x{0:X8}' -f ([long]$exception.HResult -band 0xFFFFFFFFL)) }
            catch { $hresult = [string]$exception.HResult }
        }
        $failureDetails = [ordered]@{
            stage = $script:CurrentStage
            last_completed_stage = $script:LastCompletedStage
            validation = $script:CurrentValidation
            last_successful_validation = $script:LastSuccessfulValidation
            successful_validations = @($script:SuccessfulValidations)
            error_type = if ($null -ne $exception) { $exception.GetType().FullName } else { [string]$failure.GetType().FullName }
            error_message = if ($null -ne $exception) { [string]$exception.Message } else { [string]$failure }
            hresult = $hresult
            fully_qualified_error_id = [string]$failure.FullyQualifiedErrorId
            powershell_script_stack_trace = [string]$failure.ScriptStackTrace
            powershell_error_details = [string]$failure.ErrorDetails
            script_position = [string]$failure.InvocationInfo.PositionMessage
        }
        WriteDiagnostic ('FAILURE|' + (ConvertTo-Json -InputObject $failureDetails -Compress -Depth 8))
        foreach ($openBook in @($readback,$probe,$book)) {
            if ($null -ne $openBook) {
                try { $openBook.Close($false); WriteDiagnostic 'CLEANUP_SUCCESS|workbook_close' }
                catch { WriteDiagnostic ('CLEANUP_FAILURE|workbook_close|' + $_.Exception.GetType().FullName + '|' + $_.Exception.Message) }
            }
        }
    $readback=$null; $probe=$null; $book=$null
        if ($null -ne $app) { try { $app.Quit(); WriteDiagnostic 'CLEANUP_SUCCESS|excel_quit' } catch { WriteDiagnostic ('CLEANUP_FAILURE|excel_quit|' + $_.Exception.GetType().FullName + '|' + $_.Exception.Message) } }
        if ($createdOutput -and (Test-Path -LiteralPath $outputPath)) {
            try { Remove-Item -LiteralPath $outputPath -Force -ErrorAction Stop; WriteDiagnostic 'CLEANUP_SUCCESS|temporary_workbook_removed' }
            catch { WriteDiagnostic ('CLEANUP_FAILURE|temporary_workbook_remove|' + $_.Exception.GetType().FullName + '|' + $_.Exception.Message) }
        }
    Write-Error $failure
  exit 1
} finally {
  if ($null -ne $probe) { try { $probe.Close($false) } catch {} }
  if ($null -ne $book) { try { $book.Close($false) } catch {} }
  if ($null -ne $readback) { try { $readback.Close($false) } catch {} }
  if ($null -ne $app) { try { $app.Quit() } catch {}; try { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app) } catch {} }
}
'''


def _run_excel(input_obj: dict[str, Any], output_path: Path, mode: str) -> str:
    powershell = os.environ.get("POWERSHELL_EXE", "powershell.exe")
    # Keep COM diagnostics outside the disposable worker directory, including on failure.
    log_fd, log_name = tempfile.mkstemp(prefix="finanstant-approval-worker-", suffix=".log")
    os.close(log_fd)
    diagnostic_path = Path(log_name)
    with tempfile.TemporaryDirectory(prefix="finanstant-approval-") as temp_dir:
        input_path = Path(temp_dir) / "input.json"
        input_path.write_text(json.dumps(input_obj, ensure_ascii=False), encoding="utf-8", errors="strict")
        script_path = Path(temp_dir) / "excel-workbook-writer.ps1"
        script_path.write_text(POWERSHELL_WRITER, encoding="utf-8-sig", errors="strict")
        command = [
            powershell, "-NoProfile", "-NonInteractive", "-STA", "-ExecutionPolicy", "Bypass",
            "-File", str(script_path), str(input_path), str(output_path), mode, str(diagnostic_path),
        ]
        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="strict",
                check=False,
                timeout=120,
            )
        except subprocess.TimeoutExpired as exc:
            captured = exc.stdout or ""
            if isinstance(captured, bytes):
                captured = captured.decode("utf-8", errors="strict")
            stages = [line.partition("|")[2] for line in str(captured).splitlines() if line.startswith("ACCEPTANCE_STAGE|")]
            last_stage = stages[-1] if stages else "stage unavailable (Excel COM startup or first operation)"
            raise GenerationError(f"Excel automation timed out during: {last_stage}; generation failed closed; retained diagnostics: {diagnostic_path}") from exc
        except OSError as exc:
            raise GenerationError(f"Excel automation is unavailable: {exc}; retained diagnostics: {diagnostic_path}") from exc
        if completed.returncode != 0:
            detail = "\n".join(part for part in (completed.stdout, completed.stderr) if part).strip()
            raise GenerationError(f"{detail or f'Excel automation failed with exit code {completed.returncode}'}\nRetained diagnostics: {diagnostic_path}")
        return completed.stdout.strip()


def _validate_model_readback(payload: dict[str, Any], log_text: str) -> dict[str, Any]:
    """Reconcile exact native Excel validation fields/ranges, not a legacy count."""
    model = payload["pack"]["reviewer_model"]
    expected_fields = CUSTOM_FIELDS_BY_MODEL.get(model)
    if expected_fields is None:
        raise GenerationError(f"Unsupported acceptance reviewer model: {model}")
    queue = next(sheet for sheet in payload["sheets"] if sheet["name"] == "Approval Queue")
    if list(queue["reviewer_field_formulas"]) != expected_fields:
        raise GenerationError("Acceptance custom fields do not match active reviewer model")
    if model == "SESSION_V1" and {"reviewer", "reviewed_timestamp", "normalized_at"}.intersection(queue["columns"]):
        raise GenerationError("SESSION_V1 must not require row identity or processing timestamps")
    events: dict[str, list[Any]] = {}
    for line in log_text.splitlines():
        marker = line.split(" ", 1)[-1]
        kind, separator, body = marker.partition("|")
        if not separator:
            continue
        try:
            value = json.loads(body)
        except json.JSONDecodeError:
            value = body
        events.setdefault(kind, []).append(value)
    expected = set()
    for sheet in payload["sheets"]:
        if not sheet["rows"]:
            continue
        first = 2 + bool(sheet["title"]) + bool(sheet["note"])
        last = first + len(sheet["rows"]) - 1
        for field in sheet["reviewer_field_formulas"]:
            column = sheet["columns"].index(field) + 1
            expected.add((sheet["name"], field, f"{_cell_address(column, first)}:{_cell_address(column, last)}"))
    rows = events.get("CUSTOM_VALIDATION_READBACK", [])
    actual = {(row["worksheet"], row["field"], row["range"]) for row in rows}
    if actual != expected or len(rows) != len(expected) or any(row.get("matched") is not True or row.get("validation_type") != 7 for row in rows):
        raise GenerationError("Exact model-specific custom fields/ranges/type/Formula1 did not persist")
    reviewers = [row for row in events.get("LIST_VALIDATION_READBACK", []) if row.get("field") == "reviewer_decision"]
    if not reviewers or any(row.get("validation_type") != 3 or row.get("matched") is not True or row.get("persisted_choices") != REVIEWER_DECISIONS
                            or row.get("choice_count") != 5 or row.get("joined_string_is_single_choice") is not False for row in reviewers):
        raise GenerationError("Five separate reviewer choices did not persist")
    closed = events.get("EXCEL_INSTANCE_CLOSED", [])
    opens = events.get("FRESH_REOPEN_START", [])
    if (len(closed) != 2 or any(row.get("process_exited") is not True for row in closed)
            or len(opens) != 1 or opens[0]["generation_pid"] == opens[0]["readback_pid"]
            or not events.get("EXCLUSIVE_FILE_ACCESS_OK") or not events.get("FRESH_REOPEN_SUCCESS")):
        raise GenerationError("Fresh-instance model acceptance lifecycle incomplete")
    return {"reviewer_model": model, "queue_custom_fields": expected_fields, "queue_custom_rule_count": len(expected_fields),
            "all_custom_ranges_reconciled": True, "five_separate_reviewer_choices": True,
            "review_session_bound": model == "SESSION_V1", "normalization_timestamp_in_workbook_required": False,
            "fresh_instance_validation": True, "custom_readbacks": rows}


def generate(input_path: Path, output_path: Path) -> dict[str, Any]:
    if output_path.exists():
        raise GenerationError(f"Output already exists; immutable versioning forbids overwrite: {output_path}")
    try:
        pack = json.loads(input_path.read_text(encoding="utf-8", errors="strict"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise GenerationError(f"Could not read UTF-8 JSON input: {exc}") from exc
    if not isinstance(pack, dict):
        raise GenerationError("Top-level input must be a JSON object")
    payload = _build_workbook_payload(pack)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Probe every required Unicode string through Excel's own save/open/readback path.
    with tempfile.TemporaryDirectory(prefix="finanstant-unicode-") as temp_dir:
        probe_path = Path(temp_dir) / "unicode-round-trip.xlsx"
        probe_result = _run_excel({"strings": UNICODE_ROUND_TRIP_STRINGS}, probe_path, "unicode_probe")
        if "UNICODE_PROBE_OK" not in probe_result:
            raise GenerationError("Excel Unicode probe did not pass")

    # Verify all generated user data through Excel itself before reporting success.
    try:
        excel_result = _run_excel(payload, output_path, "generate")
    except GenerationError:
        raise
    if not any(line.startswith("EXCEL_NORMAL_OPEN_OK|") for line in excel_result.splitlines()):
        raise GenerationError("Workbook did not pass Microsoft Excel normal-open validation")
    model_acceptance = _validate_model_readback(payload, excel_result)
    return {
        "output_path": str(output_path.resolve()),
        "pack_version": payload["pack"].get("pack_version"),
        "sheets_created": [sheet["name"] for sheet in payload["sheets"]],
        "validation_status": "PASS: Excel normal-open and exact Unicode/readback validation",
        "model_acceptance": model_acceptance,
    }


def _append_acceptance_log(path: Path, line: str) -> None:
    with path.open("a", encoding="utf-8", errors="strict", newline="\n") as stream:
        stream.write(line.rstrip("\r\n") + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def _acceptance_stage_state(path: Path) -> tuple[str | None, str | None, dict[str, str]]:
    last_completed: str | None = None
    current: str | None = None
    completed: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8", errors="strict").splitlines()
    except FileNotFoundError:
        return None, None, completed
    for line in lines:
        marker = line.split(" ", 1)[-1]
        if marker.startswith("STAGE_START|"):
            parts = marker.split("|", 2)
            if len(parts) >= 2:
                current = parts[1]
        elif marker.startswith("STAGE_SUCCESS|"):
            parts = marker.split("|", 2)
            if len(parts) >= 2:
                last_completed = parts[1]
                completed[parts[1]] = line
                if current == parts[1]:
                    current = None
    return last_completed, current, completed


def log_text_lines(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8", errors="strict").splitlines()
    except OSError:
        return []


def _terminate_acceptance_excel(path: Path, diagnostic_path: Path) -> str:
    """Best-effort cleanup only for the Excel PID explicitly logged by this test."""
    try:
        text = diagnostic_path.read_text(encoding="utf-8", errors="strict")
    except OSError as exc:
        _append_acceptance_log(diagnostic_path, f"TIMEOUT_CLEANUP_LOG_READ_ERROR|{type(exc).__name__}|{exc}")
        return "Excel PID unavailable; diagnostic log could not be read."
    match = next((re.search(r"EXCEL_PID\|(\d+)", line) for line in reversed(text.splitlines()) if "EXCEL_PID|" in line), None)
    if not match:
        _append_acceptance_log(diagnostic_path, "TIMEOUT_CLEANUP|no logged Excel PID; no process was terminated")
        return "No Excel PID had been logged; no process was terminated."
    pid = match.group(1)
    try:
        result = subprocess.run(
            ["taskkill.exe", "/PID", pid, "/T", "/F"],
            capture_output=True,
            text=True,
            encoding="mbcs",
            errors="replace",
            check=False,
            timeout=10,
        )
        detail = (result.stdout or result.stderr).strip()
        _append_acceptance_log(diagnostic_path, f"TIMEOUT_EXCEL_CLEANUP|pid={pid}|exit={result.returncode}|{detail}")
        return detail or f"Excel PID {pid} cleanup command exited {result.returncode}."
    except (OSError, subprocess.TimeoutExpired) as exc:
        _append_acceptance_log(diagnostic_path, f"TIMEOUT_EXCEL_CLEANUP_FAILURE|pid={pid}|{type(exc).__name__}|{exc}")
        return f"Excel PID {pid} cleanup failed: {type(exc).__name__}: {exc}"


def _run_acceptance_excel(payload: dict[str, Any], output_path: Path, diagnostic_path: Path, timeout_seconds: int) -> str:
    powershell = os.environ.get("POWERSHELL_EXE", "powershell.exe")
    with tempfile.TemporaryDirectory(prefix="finanstant-acceptance-process-") as temp_dir:
        temp = Path(temp_dir)
        input_path = temp / "acceptance-input.json"
        script_path = temp / "excel-acceptance-worker.ps1"
        input_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8", errors="strict")
        script_path.write_text(POWERSHELL_WRITER, encoding="utf-8-sig", errors="strict")
        command = [powershell, "-NoProfile", "-NonInteractive", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script_path), str(input_path), str(output_path), "acceptance_test", str(diagnostic_path)]
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        output_lines: list[str] = []
        output_queue: queue.Queue[str | None] = queue.Queue()

        def relay_output() -> None:
            assert process.stdout is not None
            try:
                for line in process.stdout:
                    output_queue.put(line)
            finally:
                output_queue.put(None)

        reader = threading.Thread(target=relay_output, name="approval-excel-output", daemon=True)
        reader.start()
        deadline = time.monotonic() + timeout_seconds
        reader_finished = False
        try:
            while process.poll() is None or not reader_finished or not output_queue.empty():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, timeout_seconds, output="".join(output_lines))
                try:
                    line = output_queue.get(timeout=min(0.1, remaining))
                except queue.Empty:
                    continue
                if line is None:
                    reader_finished = True
                    continue
                output_lines.append(line)
                print(line, end="", flush=True)
            return_code = process.wait(timeout=1)
        except subprocess.TimeoutExpired as exc:
            if process.poll() is None:
                process.kill()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
            reader.join(timeout=2)
            while not output_queue.empty():
                line = output_queue.get_nowait()
                if line is not None:
                    output_lines.append(line)
                    print(line, end="", flush=True)
            last_completed, current, _ = _acceptance_stage_state(diagnostic_path)
            cleanup = _terminate_acceptance_excel(output_path, diagnostic_path)
            timeout_record = {
                "status": "FAILED",
                "error_type": "TimeoutExpired",
                "error_message": f"Overall Excel acceptance timeout after {timeout_seconds}s; current stage={current or 'unknown'}; last completed={last_completed or 'none'}; {cleanup}",
                "last_completed_stage": last_completed,
                "current_stage": current,
                "hresult": None,
            }
            _append_acceptance_log(diagnostic_path, "PYTHON_TIMEOUT|" + json.dumps(timeout_record, ensure_ascii=False))
            print("ACCEPTANCE_TIMEOUT|" + json.dumps(timeout_record, ensure_ascii=False), flush=True)
            raise GenerationError(timeout_record["error_message"]) from exc
        if return_code != 0:
            diagnostic = diagnostic_path.read_text(encoding="utf-8", errors="strict") if diagnostic_path.exists() else ""
            worker_output = "".join(output_lines).strip()
            raise GenerationError(f"PowerShell/Excel worker exited {return_code}; diagnostic log: {diagnostic_path}\nWorker output:\n{worker_output}\nDiagnostic log:\n{diagnostic}")
        return "".join(output_lines) + (diagnostic_path.read_text(encoding="utf-8", errors="strict") if diagnostic_path.exists() else "")


def run_acceptance_test() -> dict[str, Any]:
    """Run the isolated acceptance workbook with a persistent stage/error log."""
    payload = _build_acceptance_test_payload()
    log_fd, log_name = tempfile.mkstemp(prefix="finanstant-approval-acceptance-", suffix=".log")
    os.close(log_fd)
    diagnostic_path = Path(log_name)
    output_path: Path | None = None
    result: dict[str, Any] = {
        "status": "FAILED",
        "last_completed_stage": None,
        "current_stage": "01_START",
        "error_type": None,
        "error_message": None,
        "hresult": None,
        "powershell_error_details": None,
        "diagnostic_log": str(diagnostic_path),
        "temporary_workbook": None,
        "unicode_result": "NOT_RUN",
        "dropdown_result": "NOT_RUN",
        "protection_result": "NOT_RUN",
        "excel_open_result": "NOT_RUN",
    }
    _append_acceptance_log(diagnostic_path, "STAGE_START|01_START|acceptance harness initialized")
    print("STAGE_START|01_START|acceptance harness initialized", flush=True)
    try:
        with tempfile.TemporaryDirectory(prefix="finanstant-approval-acceptance-") as temp_dir:
            output_path = Path(temp_dir) / "unicode-test.xlsx"
            result["temporary_workbook"] = str(output_path)
            _append_acceptance_log(diagnostic_path, "STAGE_SUCCESS|01_START|temporary output directory allocated")
            try:
                log_text = _run_acceptance_excel(payload, output_path, diagnostic_path, timeout_seconds=180)
            except GenerationError as exc:
                result["error_type"] = "ExcelAutomationError"
                result["error_message"] = str(exc)
                failure_line = next((line.split("FAILURE|", 1)[1] for line in reversed(log_text_lines(diagnostic_path)) if "FAILURE|" in line), None)
                if failure_line:
                    try:
                        failure = json.loads(failure_line)
                        result["error_type"] = failure.get("error_type") or result["error_type"]
                        result["error_message"] = failure.get("error_message") or result["error_message"]
                        result["hresult"] = failure.get("hresult")
                        result["powershell_error_details"] = {
                            key: failure.get(key)
                            for key in (
                                "fully_qualified_error_id",
                                "powershell_script_stack_trace",
                                "powershell_error_details",
                                "script_position",
                            )
                        }
                        result["current_stage"] = failure.get("stage") or result["current_stage"]
                        result["last_completed_stage"] = failure.get("last_completed_stage")
                    except json.JSONDecodeError:
                        pass
                timeout_line = next((line.split("PYTHON_TIMEOUT|", 1)[1] for line in reversed(log_text_lines(diagnostic_path)) if "PYTHON_TIMEOUT|" in line), None)
                if timeout_line:
                    timeout = json.loads(timeout_line)
                    result["error_type"] = timeout.get("error_type")
                    result["error_message"] = timeout.get("error_message")
                    result["hresult"] = timeout.get("hresult")
                    result["powershell_error_details"] = timeout.get("powershell_error_details")
                    result["current_stage"] = timeout.get("current_stage")
                    result["last_completed_stage"] = timeout.get("last_completed_stage")
                _, active_stage, completed_stages = _acceptance_stage_state(diagnostic_path)
                for stage_id, field_name, label in (
                    ("10_REOPEN", "excel_open_result", "normal Excel reopen"),
                    ("11_UNICODE_READBACK", "unicode_result", "exact A1:A10 Unicode readback"),
                    ("12_DROPDOWN_VERIFY", "dropdown_result", "dropdown persistence"),
                    ("13_PROTECTION_VERIFY", "protection_result", "protection/editability persistence"),
                ):
                    if stage_id in completed_stages:
                        result[field_name] = "PASS"
                    elif active_stage == stage_id:
                        result[field_name] = f"FAIL during {label}"
                _append_acceptance_log(diagnostic_path, "PYTHON_RESULT|" + json.dumps(result, ensure_ascii=False))
            else:
                last_completed, current, completed = _acceptance_stage_state(diagnostic_path)
                if "ACCEPTANCE_PASSED" in log_text and last_completed == "16_PASS":
                    result.update(
                        {
                            "status": "PASSED",
                            "last_completed_stage": last_completed,
                            "current_stage": None,
                            "error_type": None,
                            "error_message": None,
                            "hresult": None,
                            "unicode_result": "PASS: exact A1:A10",
                            "dropdown_result": "PASS: B1 and K4 list validation and controlled values persisted",
                            "protection_result": "PASS: both sheets protected; source cells locked; reviewer cells unlocked",
                            "excel_open_result": "PASS: normal Excel reopen without recovery",
                        }
                    )
                else:
                    result.update(
                        {
                            "status": "FAILED",
                            "last_completed_stage": last_completed,
                            "current_stage": current,
                            "error_type": "AcceptanceResultMissing",
                            "error_message": "Excel worker exited without the final ACCEPTANCE_PASSED marker and 16_PASS stage.",
                        }
                    )
                _append_acceptance_log(diagnostic_path, "PYTHON_RESULT|" + json.dumps(result, ensure_ascii=False))
            if output_path.exists():
                try:
                    output_path.unlink()
                    result["temporary_workbook_cleanup"] = "PASS: removed after results captured"
                    _append_acceptance_log(diagnostic_path, "PYTHON_CLEANUP_SUCCESS|temporary workbook removed after result capture")
                except OSError as exc:
                    result["status"] = "FAILED"
                    result["error_type"] = type(exc).__name__
                    result["error_message"] = f"Temporary workbook cleanup failed: {exc}"
                    result["temporary_workbook_cleanup"] = "FAIL"
                    _append_acceptance_log(diagnostic_path, "PYTHON_CLEANUP_FAILURE|" + json.dumps({"type": type(exc).__name__, "message": str(exc)}, ensure_ascii=False))
            else:
                result["temporary_workbook_cleanup"] = "PASS: temporary workbook absent after worker cleanup"
    except Exception as exc:
        result.update(
            {
                "status": "FAILED",
                "error_type": type(exc).__name__,
                "error_message": str(exc),
                "hresult": getattr(exc, "hresult", None),
            }
        )
        last_completed, current, _ = _acceptance_stage_state(diagnostic_path)
        result["last_completed_stage"] = last_completed
        result["current_stage"] = current
        _append_acceptance_log(diagnostic_path, "PYTHON_HARNESS_FAILURE|" + json.dumps(result, ensure_ascii=False))
    # Summarize exact per-entry diagnostics without suppressing the persistent raw log.
    successful: list[dict[str, Any]] = []
    readbacks: list[dict[str, Any]] = []
    list_readbacks: list[dict[str, Any]] = []
    failed_validation = None
    last_attempt = None
    last_success = None
    lifecycles: list[dict[str, Any]] = []
    fresh_reopens: list[dict[str, Any]] = []
    exclusive_access = False
    fresh_reopen_succeeded = False
    for line in log_text_lines(diagnostic_path):
        marker = line.split(" ", 1)[-1]
        kind, separator, value = marker.partition("|")
        if kind == "EXCLUSIVE_FILE_ACCESS_OK":
            exclusive_access = True
            continue
        if kind == "FRESH_REOPEN_SUCCESS":
            fresh_reopen_succeeded = True
            continue
        if not separator or kind not in {"CUSTOM_VALIDATION_START", "LIST_VALIDATION_START", "LIST_VALIDATION_READBACK", "VALIDATION_SUCCESS", "CUSTOM_VALIDATION_READBACK", "FAILURE", "EXCEL_INSTANCE_CLOSED", "FRESH_REOPEN_START"}:
            continue
        try:
            entry = json.loads(value)
        except json.JSONDecodeError:
            continue
        if kind == "CUSTOM_VALIDATION_START":
            last_attempt = entry
        elif kind == "VALIDATION_SUCCESS":
            successful.append(entry)
            last_success = entry
        elif kind == "CUSTOM_VALIDATION_READBACK":
            readbacks.append(entry)
        elif kind == "LIST_VALIDATION_READBACK":
            list_readbacks.append(entry)
        elif kind == "FAILURE":
            failed_validation = entry.get("validation")
        elif kind == "EXCEL_INSTANCE_CLOSED":
            lifecycles.append(entry)
        elif kind == "FRESH_REOPEN_START":
            fresh_reopens.append(entry)
    _, _, completed_stages = _acceptance_stage_state(diagnostic_path)
    result.update({
        "diagnostic_log": str(diagnostic_path),
        "failed_validation": failed_validation,
        "last_successful_validation": last_success,
        "validations_added": successful,
        "custom_validations_added": [entry for entry in successful if entry.get("validation_type") == 7],
        "excel_environment": last_attempt.get("excel") if last_attempt else None,
        "save_occurred": "08_SAVE" in completed_stages,
        "first_excel_instance_closed": "09_CLOSE_FIRST_INSTANCE" in completed_stages,
        "excel_process_shutdowns": lifecycles,
        "exclusive_file_access": exclusive_access,
        "fresh_instance_reopens": fresh_reopens,
        "fresh_instance_reopen_succeeded": fresh_reopen_succeeded,
        "reopen_occurred": "10_REOPEN" in completed_stages,
        "persisted_validations": readbacks,
        "list_validation_readbacks": list_readbacks,
        "persisted_formula1_result": "PASS" if len(readbacks) == payload["expected_custom_validation_count"] and all(entry.get("matched") is True for entry in readbacks) else ("FAIL" if readbacks else "NOT_RUN"),
        "decision": "LOCALIZED_LIST_VALIDATION_ACCEPTANCE_PASSED" if result["status"] == "PASSED" else "LOCALIZED_LIST_VALIDATION_ACCEPTANCE_FAILED",
    })
    lifecycle_ok = (
        len(lifecycles) == 2
        and all(entry.get("process_exited") is True for entry in lifecycles)
        and len(fresh_reopens) == 1
        and fresh_reopens[0].get("generation_pid") != fresh_reopens[0].get("readback_pid")
        and exclusive_access
        and fresh_reopen_succeeded
    )
    reviewer_readbacks = [entry for entry in list_readbacks if entry.get("field") == "reviewer_decision"]
    identity_readbacks = [entry for entry in list_readbacks if entry.get("field") == "session_reviewer_identity"]
    lists_ok = (
        len(list_readbacks) == 3 and len(reviewer_readbacks) == 3 and len(identity_readbacks) == 0
        and {(entry.get("worksheet"), entry.get("range")) for entry in reviewer_readbacks} == {("Unicode Test", "B1"), ("Approval Queue", "K4"), ("Session Approval Queue", "K4")}
        and all(entry.get("matched") is True and entry.get("validation_type") == 3
                and entry.get("choice_count") == 5 and entry.get("persisted_choices") == REVIEWER_DECISIONS
                and entry.get("joined_string_is_single_choice") is False for entry in reviewer_readbacks)
    )
    result["five_separate_reviewer_choices"] = lists_ok
    result["session_reviewer_model"] = any("SESSION_REVIEWER_MODEL_PASS|" in line for line in log_text_lines(diagnostic_path))
    if result["status"] == "PASSED" and (result["persisted_formula1_result"] != "PASS" or not lifecycle_ok or not lists_ok or not result["session_reviewer_model"]):
        result.update({"status": "FAILED", "decision": "LOCALIZED_LIST_VALIDATION_ACCEPTANCE_FAILED", "error_type": "ValidationReadbackMissing", "error_message": "Five separate reviewer choices, the exact model-specific custom Formula1/type readbacks, and verified fresh-instance lifecycle are required."})
    result["decision"] = "SESSION_REVIEWER_ACCEPTANCE_PASSED" if result["status"] == "PASSED" else "SESSION_REVIEWER_ACCEPTANCE_FAILED"
    _append_acceptance_log(diagnostic_path, "FINAL_RESULT|" + json.dumps(result, ensure_ascii=False))
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--input", type=Path, help="UTF-8 JSON pack and decision input")
    mode.add_argument(
        "--acceptance-test",
        action="store_true",
        help="Run the isolated internal Excel/Unicode acceptance test; no project pack is generated",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="New .xlsx output path; existing files are never overwritten (required with --input)",
    )
    args = parser.parse_args(argv)
    if args.acceptance_test:
        if args.output is not None:
            parser.error("--output cannot be supplied with --acceptance-test")
        result = run_acceptance_test()
        return 0 if result.get("status") == "PASSED" else 2

    if args.output is None:
        parser.error("--output is required with --input")
    if args.output.suffix.lower() != ".xlsx":
        parser.error("--output must have the .xlsx extension")
    try:
        result = generate(args.input, args.output)
    except GenerationError as exc:
        print(json.dumps({"validation_status": "FAIL", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
