#!/usr/bin/env python3
"""Explicit, local legacy-session migration; NEVER normalizes or approves.

Only canonical decisions and an append-only project-log journal may change.
The saved workbook is read without Excel using read-only ZIP/XML inspection.
This is not an Excel normal-open compatibility test or identity authentication.
"""
from __future__ import annotations

import argparse
import base64
import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import tempfile
import zipfile
import xml.etree.ElementTree as ET

from local_yaml import load_mapping
from approval_provenance import authorization_class

LEGACY = "LEGACY_AGENT_RECOMMENDATION"
MODEL = "LEGACY_SESSION_MIGRATED_V1"
CHOICES = {"APPROVE", "APPROVE_WITH_CHANGE", "REJECT", "DEFER", "REQUEST_EVIDENCE"}
REQUIRED = {"pack_id", "pack_version", "workbook_path", "decisions_yaml_path", "evidence_index_path",
            "reviewer_id", "reviewer_display_name", "reviewer_type", "review_session_id", "decision_bindings"}
# Supported legacy ROW_V1 queue: v4's 15 base columns plus the two review
# detail columns. Native schema 2/session queues belong to the runtime elsewhere.
# Keep this local contract explicit; do not infer missing fields from metadata.
LEGACY_QUEUE_COLUMNS = (
    "decision_id", "domain", "subject", "decision", "machine_state",
    "agent_recommendation", "rationale", "evidence_summary", "risk", "dependency",
    "reviewer_decision", "override_value", "reviewer_comment", "reviewer",
    "reviewed_timestamp", "deferral_reason", "evidence_request",
)
LEGACY_PROTECTED_COLUMNS = LEGACY_QUEUE_COLUMNS[:10]


class MigrationError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise MigrationError(message)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def document_digest(value):
    return hashlib.sha256(encode(value)).hexdigest()


def text(value):
    return isinstance(value, str) and bool(value.strip())


def render(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return str(value)


def confined(root, reference, *, existing=True):
    require(text(reference), "Unresolved path")
    path = (root / reference).resolve(strict=existing)
    require(path.is_relative_to(root), f"Path escapes authorized project: {reference}")
    if existing:
        require(path.is_file(), f"Not a file: {path}")
    return path


def workbook_snapshot(path):
    """Read exact saved cell values/formulas, including every reviewer column."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path, "r") as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "Duplicate workbook ZIP members")
        require(sum(member.file_size for member in archive.infolist()) < 50_000_000, "Workbook exceeds inspection limit")
        strings = []
        if "xl/sharedStrings.xml" in names:
            strings = ["".join(node.itertext()) for node in ET.fromstring(archive.read("xl/sharedStrings.xml")).findall("s:si", ns)]
        relationships = {node.get("Id"): node.get("Target") for node in ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))}
        result = {}
        for node in ET.fromstring(archive.read("xl/workbook.xml")).findall("s:sheets/s:sheet", ns):
            name = node.get("name")
            require(name not in result, "Duplicate worksheet name")
            relation = node.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
            target = relationships[relation]
            member = target.lstrip("/") if target.startswith("/") else str(PurePosixPath("xl") / target)
            rows, formulas = {}, set()
            for cell in ET.fromstring(archive.read(member)).findall("s:sheetData/s:row/s:c", ns):
                address = cell.get("r")
                row = int("".join(c for c in address if c.isdigit()))
                column = "".join(c for c in address if c.isalpha())
                value = cell.findtext("s:v", "", ns)
                if cell.get("t") == "s":
                    value = strings[int(value)]
                elif cell.get("t") == "inlineStr":
                    value = "".join(t.text or "" for t in cell.findall(".//s:t", ns))
                rows.setdefault(row, {})[column] = value
                if cell.find("s:f", ns) is not None:
                    formulas.add((row, column))
            result[name] = {"rows": rows, "formulas": formulas}
    require("START HERE" in result and "Approval Queue" in result, "Required identity/decision worksheets missing")
    start = result["START HERE"]
    metadata = {}
    for row in start["rows"].values():
        topic = row.get("A")
        if topic in {"Pack", "Version", "Project"}:
            require(topic not in metadata, "Duplicate pack identity metadata")
            metadata[topic] = row.get("B", "")
    queue = result["Approval Queue"]
    return metadata, saved_queue_rows(queue)


def saved_queue_rows(queue):
    """Validate the complete legacy header and every literal row, in memory."""
    headers = [(r, cells) for r, cells in queue["rows"].items() if "decision_id" in cells.values() or "reviewer_decision" in cells.values()]
    require(len(headers) == 1, "Exactly one Approval Queue header required")
    header_row, headers = headers[0]
    require(len(headers.values()) == len(set(headers.values())), "Duplicate queue headers")
    require(set(headers.values()) == set(LEGACY_QUEUE_COLUMNS),
            "Unsupported legacy queue headers; missing=" + str(sorted(set(LEGACY_QUEUE_COLUMNS) - set(headers.values())))
            + "; unexpected=" + str(sorted(set(headers.values()) - set(LEGACY_QUEUE_COLUMNS))))
    require(not any((header_row, col) in queue["formulas"] for col in headers), "Formula-based queue header")
    selected = {}
    for row, cells in queue["rows"].items():
        if row <= header_row:
            continue
        require(not any((row, col) in queue["formulas"] for col in cells), "Formula-based decision input is not a literal saved human choice")
        if not any(cells.values()):
            continue
        require(not any(value for col, value in cells.items() if col not in headers), "Unmapped saved queue cell")
        values = {field: cells.get(col, "") for col, field in headers.items()}
        did = values.get("decision_id")
        require(text(did) and did not in selected, "Missing/duplicate saved decision ID")
        require(values["reviewer_decision"] in CHOICES | {""}, f"{did}: unsupported saved reviewer choice")
        selected[did] = values
    return selected


def canonical_queue_facts(decision):
    """Read explicit schema-1 source fields, never synthesize absent facts."""
    require(isinstance(decision, dict), "Canonical decision must be a mapping")

    def field(mapping, name, alternate=None):
        require(isinstance(mapping, dict), f"Canonical {name} container must be a mapping")
        key = name if name in mapping else alternate
        require(key is not None and key in mapping, f"Missing canonical queue source field: {name}")
        return mapping[key]

    risk = field(decision, "risk")
    return {
        "decision_id": field(decision, "decision_id"),
        "domain": field(decision, "domain"),
        "subject": field(decision, "subject"),
        "decision": field(decision, "decision_question", "question"),
        "machine_state": field(decision, "state"),
        "agent_recommendation": field(field(decision, "agent_recommendation"), "value"),
        "rationale": field(field(decision, "agent_recommendation"), "rationale"),
        "evidence_summary": field(field(decision, "evidence_summary"), "summary"),
        "risk": field(risk, "description") if isinstance(risk, dict) else risk,
        "dependency": field(decision, "dependency_ids", "dependency_reference"),
    }


def reconcile_queue(canonical, saved):
    """Check every row, including decisions outside the requested bindings."""
    require(type(canonical.get("schema_version")) is int and canonical["schema_version"] == 1,
            "Only explicit legacy canonical schema_version 1 is supported")
    rows = canonical.get("decisions")
    require(isinstance(rows, list), "Canonical decisions must be a list")
    records = {}
    for decision in rows:
        expected = canonical_queue_facts(decision)
        did = expected["decision_id"]
        require(text(did) and did not in records, "Missing/duplicate canonical decision ID")
        records[did] = decision
        require(did in saved, f"{did}: missing saved decision")
        require(set(saved[did]) == set(LEGACY_QUEUE_COLUMNS), f"{did}: unsupported legacy queue fields")
        for field in LEGACY_PROTECTED_COLUMNS:
            require(saved[did][field] == render(expected[field]), f"{did}: protected {field} differs from canonical source")
    require(set(records) == set(saved), "Saved/canonical decision IDs must reconcile exactly")
    return records


def append_journal(path, event, *, new=False):
    with path.open("xb" if new else "ab") as stream:
        stream.write((json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


def migrate(repository, migration):
    stage = "INPUT_VALIDATE"
    result = {"status": "LEGACY_APPROVAL_MIGRATION_FAILED", "stage": stage, "error_type": None,
              "error_message": None, "normalized": False, "canonical_updated": False, "idempotent_replay": False}
    lock = None
    owned = False
    temporary = None
    journal = None
    changed = False
    original_bytes = None
    updated_bytes = None
    try:
        require(isinstance(migration, dict) and REQUIRED.issubset(migration), "All explicit structured migration fields are required")
        require(set(migration) == REQUIRED, "Unknown migration fields; no implicit overrides")
        for key in REQUIRED - {"pack_version", "decision_bindings"}:
            require(text(migration[key]), f"{key} must be a nonempty string")
        require(type(migration["pack_version"]) is int and migration["pack_version"] > 0, "pack_version must be a positive integer")
        bindings = migration["decision_bindings"]
        require(isinstance(bindings, list) and bool(bindings), "Explicit nonempty decision_bindings required")
        for binding in bindings:
            require(isinstance(binding, dict) and set(binding) == {"decision_id", "decision_class", "recommender_provenance", "migration_reason"}, "Each decision requires exactly four explicit binding fields")
            require(all(text(value) for value in binding.values()), "Empty decision binding")
            require(binding["recommender_provenance"] == LEGACY, "Only explicit LEGACY_AGENT_RECOMMENDATION is supported by this migration")
        bound_ids = [b["decision_id"] for b in bindings]
        require(len(bound_ids) == len(set(bound_ids)), "Duplicate decision bindings")
        stage = "PROJECT_AUTHORITY"
        root = Path(repository).resolve(strict=True)
        active_path = root / "active-project.yaml"
        active = load_mapping(active_path)["active_project"]
        manifest_path = confined(root, active["manifest"])
        manifest = load_mapping(manifest_path)
        require(manifest["project"]["id"] == active["id"], "Active-project identity conflict")
        policy = manifest["approval_policy"]
        require(policy.get("enabled") is True, "Approval policy disabled")
        project = manifest_path.parent
        permission = policy.get("legacy_session_migration", {})
        require(permission.get("enabled") is True and permission.get("allow_unknown_agent_provenance") is True,
                "Project must explicitly enable legacy_session_migration and allow_unknown_agent_provenance")
        pilot = policy.get("products_proposal_model", {}).get("historical_pilot_versions", {})
        if pilot.get("pack_id") == migration["pack_id"] and migration["pack_version"] in pilot.get("versions", []):
            require(pilot.get("migrate_or_modify") is not False, "Project explicitly prohibits migration/modification of this historical pilot")
        reviewer = policy.get("reviewer_authorizations", {}).get(migration["reviewer_id"])
        require(isinstance(reviewer, dict) and migration["reviewer_type"] == "HUMAN"
                and reviewer.get("principal_type") == "HUMAN"
                and reviewer.get("reviewer_type", "HUMAN") == "HUMAN"
                and reviewer.get("display_name") == migration["reviewer_display_name"], "Reviewer identity/type/name not project authorized")
        require(migration["reviewer_id"] not in policy.get("agent_authorizations", {}), "Agent cannot be human reviewer")
        for binding in bindings:
            require(authorization_class(policy, binding["decision_class"]) in reviewer.get("decision_classes", []), "Reviewer not authorized for explicit decision class")
        directories = {key: confined(project, value, existing=False) for key, value in policy["paths"].items()}
        workbook = confined(root, migration["workbook_path"])
        decisions = confined(root, migration["decisions_yaml_path"])
        evidence = confined(root, migration["evidence_index_path"])
        require(workbook.parent == directories["approval_pack_products"] and decisions.parent == directories["approval_decision_output"]
                and evidence.parent == directories["approval_evidence"], "Input artifact path is not project-authorized")
        require(len({workbook, decisions, evidence}) == 3, "Artifact paths must be distinct")
        scope = confined(project, manifest["project_files"]["approved_scope"])
        build = confined(project, manifest["project_files"]["build_state"])
        logs = confined(project, manifest["output_policy"]["logs"]["path"], existing=False)
        stage = "HASH_AND_IDENTITY_VALIDATE"
        protected = [workbook, evidence, scope, build, active_path, manifest_path]
        hashes = {str(p): digest(p) for p in protected}
        original_bytes = decisions.read_bytes()
        original_hash = hashlib.sha256(original_bytes).hexdigest()
        canonical = load_mapping(decisions)
        index = load_mapping(evidence)
        for obj in (canonical["pack"], index):
            require(obj.get("pack_id") == migration["pack_id"] and obj.get("pack_version") == migration["pack_version"], "Pack ID/version conflict")
        require(canonical.get("project", {}).get("project_id", canonical["pack"].get("project_id")) == active["id"]
                and index.get("project_id") == active["id"], "Artifact project identity mismatch")
        require(canonical["pack"].get("execution_authority") is False and canonical["pack"].get("creates_scope") is False, "Legacy pack must have explicit false scope/execution authority")
        metadata, saved = workbook_snapshot(workbook)
        require(metadata.get("Pack") == migration["pack_id"] and metadata.get("Version") == str(migration["pack_version"])
                and metadata.get("Project") == active["id"], "Saved workbook pack/version/project conflict")
        records = reconcile_queue(canonical, saved)
        evidence_ids = [r["evidence_id"] for r in index["records"]]
        require(len(evidence_ids) == len(set(evidence_ids)), "Duplicate evidence ID")
        request = copy.deepcopy(migration)
        request["decision_bindings"] = sorted(request["decision_bindings"], key=lambda b: b["decision_id"])
        request_hash = document_digest(request)
        journal = logs / f"legacy-session-migration-{request_hash}.jsonl"
        result["migration_record"] = str(journal)
        result["before_hashes"] = {**hashes, str(decisions): original_hash}
        existing_session = canonical["pack"].get("review_session")
        if existing_session is not None:
            require(existing_session.get("migration_request_sha256") == request_hash and canonical["pack"].get("reviewer_model") == MODEL,
                    "Conflicting/existing session binding; migration refused")
            require(journal.is_file(), "Idempotent replay requires existing immutable audit journal")
            events = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
            commits = [event for event in events if event.get("event") == "COMMITTED"]
            prepared = [event for event in events if event.get("event") == "PREPARED"]
            require(len(prepared) == 1 and not any(event.get("event") == "FAILED" for event in events), "Incomplete/failed migration journal requires manual review")
            require(len(commits) == 1 and commits[0]["decisions_after_sha256"] == original_hash, "Canonical record differs from committed migration")
            require(prepared[0]["protected_hashes"] == hashes, "Protected project inputs changed since migration; replay refused")
            require(commits[0]["workbook_sha256"] == hashes[str(workbook)] and commits[0]["evidence_sha256"] == hashes[str(evidence)], "Submission/evidence changed since migration")
            require(all(any(e.get("migration_request_sha256") == request_hash for e in records[did].get("decision_history", [])) for did in bound_ids), "Replay history incomplete")
            result.update(status="LEGACY_APPROVAL_MIGRATION_SUCCEEDED", stage="COMPLETE", idempotent_replay=True)
            return result
        require(canonical["pack"].get("reviewer_model") in (None, "ROW_V1"), "Only pre-session legacy packs may be migrated")
        stage = "EXPLICIT_BINDINGS_VALIDATE"
        for binding in bindings:
            did = binding["decision_id"]
            require(did in records, "Binding targets unknown decision")
            decision = records[did]
            recommendation = decision.get("agent_recommendation")
            require(isinstance(recommendation, dict) and "value" in recommendation, "Original Agent recommendation must already exist")
            require(not recommendation.get("recommender_id") and not recommendation.get("author_identity"), "Known originating Agent identity cannot be replaced with legacy marker")
            require(decision.get("state") == "PENDING_REVIEW", "Migrated decision must remain unresolved PENDING_REVIEW")
            require(isinstance(decision.get("decision_history", []), list), "Invalid append-only history")
            require(decision.get("decision_class") in (None, binding["decision_class"]), "Conflicting canonical decision class")
            require(not decision.get("recommender_provenance"), "Existing recommender provenance cannot be overwritten")
            require(not decision.get("human_decision", {}).get("approved_value") and not decision.get("human_decision", {}).get("normalized_at"), "Cannot migrate normalized decision")
            refs = decision.get("evidence_summary", {}).get("evidence_refs")
            require(isinstance(refs, list) and set(refs).issubset(evidence_ids), "Canonical evidence references unresolved")
            require(saved[did]["reviewer"] in ("", migration["reviewer_id"]), "Conflicting saved reviewer identity; no reinterpretation permitted")
            require(saved[did].get("machine_state") == "PENDING_REVIEW", "Saved decision state differs from canonical source")
        stage = "MIGRATION_PREPARE"
        timestamp = datetime.now(timezone.utc).isoformat()
        session = {"review_session_id": migration["review_session_id"], "session_id": migration["review_session_id"],
                   "reviewer_id": migration["reviewer_id"], "reviewer_display_name": migration["reviewer_display_name"],
                   "display_name": migration["reviewer_display_name"], "reviewer_type": "HUMAN",
                   "migration_timestamp": timestamp, "timestamp_semantics": "migration_processing_time_not_Excel_interaction_time",
                   "source_workbook_reference": migration["workbook_path"], "source_workbook_sha256": hashes[str(workbook)],
                   "authorized_decision_classes": sorted({b["decision_class"] for b in bindings}),
                   "bound_decision_ids": sorted(bound_ids), "session_status": "MIGRATED_PENDING_SEPARATE_NORMALIZATION",
                   "authority_source": manifest_path.relative_to(root).as_posix() + "#approval_policy",
                   "migration_request_sha256": request_hash}
        migrated = copy.deepcopy(canonical)
        migrated["pack"]["reviewer_model"] = MODEL
        migrated["pack"]["review_session"] = session
        updated = {d["decision_id"]: d for d in migrated["decisions"]}
        for binding in bindings:
            did = binding["decision_id"]
            source = records[did]
            previous = {"reviewer_model": canonical["pack"].get("reviewer_model"), "review_session": canonical["pack"].get("review_session"),
                        "decision_class": source.get("decision_class"), "recommender_provenance": source.get("recommender_provenance")}
            provenance = {"representation": LEGACY, "exact_originating_agent_identity_recorded": False,
                          "limitation": "Original recommendation retained; exact originating Agent identity was not recorded. No identity, role or original timestamp is asserted."}
            target = updated[did]
            target["decision_class"] = binding["decision_class"]
            target["recommender_provenance"] = provenance
            target.setdefault("decision_history", []).append({"event_type": "LEGACY_SESSION_MIGRATION", "migration_type": "EXPLICIT_LEGACY_SESSION_BINDING",
                "pack_id": migration["pack_id"], "pack_version": migration["pack_version"], "decision_id": did,
                "migration_request_sha256": request_hash, "previous_provenance_state": previous, "new_review_session_binding": session,
                "decision_class_binding": binding["decision_class"], "recommender_provenance_result": provenance,
                "human_reviewer_identity": migration["reviewer_id"], "migration_timestamp": timestamp,
                "timestamp_semantics": "migration_processing_time_not_Excel_interaction_time", "migration_reason": binding["migration_reason"],
                "source_workbook_reference": migration["workbook_path"], "source_workbook_sha256": hashes[str(workbook)],
                "source_decisions_sha256": original_hash, "source_evidence_sha256": hashes[str(evidence)],
                "saved_workbook_inputs": saved[did], "original_agent_recommendation": copy.deepcopy(source["agent_recommendation"]),
                "original_proposed_value": copy.deepcopy(source.get("proposed_value")), "previous_state": source["state"], "new_state": source["state"],
                "normalization_performed": False, "execution_authority": False, "creates_scope": False})
            require(target["agent_recommendation"] == source["agent_recommendation"] and target.get("proposed_value") == source.get("proposed_value")
                    and target.get("human_decision") == source.get("human_decision") and target["state"] == source["state"], "Original decision inputs must remain unchanged")
        require(all(updated[did] == records[did] for did in records if did not in bound_ids), "Unrelated decisions changed")
        updated_bytes = encode(migrated)
        updated_hash = hashlib.sha256(updated_bytes).hexdigest()
        logs.mkdir(parents=True, exist_ok=True)
        lock = decisions.with_name(decisions.name + ".migration.lock")
        with lock.open("xb") as stream:
            owned = True
            stream.write(request_hash.encode("ascii"))
        require(digest(decisions) == original_hash and all(digest(Path(p)) == h for p, h in hashes.items()), "Input changed before commit")
        prepared = {"event": "PREPARED", "migration_request_sha256": request_hash, "migration_input": migration,
                    "migration_timestamp": timestamp, "decisions_before_sha256": original_hash,
                    "decisions_planned_sha256": updated_hash, "protected_hashes": hashes, "normalization_performed": False}
        append_journal(journal, prepared, new=True)
        stage = "CANONICAL_COMMIT"
        fd, name = tempfile.mkstemp(prefix=".legacy-migration-", suffix=".tmp", dir=decisions.parent)
        temporary = Path(name)
        with os.fdopen(fd, "wb") as stream:
            stream.write(updated_bytes); stream.flush(); os.fsync(stream.fileno())
        require(digest(decisions) == original_hash and all(digest(Path(p)) == h for p, h in hashes.items()), "Concurrent input mutation; commit refused")
        os.replace(temporary, decisions)
        temporary = None
        changed = True
        stage = "POST_COMMIT_VERIFY"
        require(digest(decisions) == updated_hash and load_mapping(decisions) == migrated, "Canonical migration readback mismatch")
        require(all(digest(Path(p)) == h for p, h in hashes.items()), "Workbook/evidence/scope/build/policy changed during migration")
        _, after_saved = workbook_snapshot(workbook)
        require(after_saved == saved, "Saved workbook choices/content changed")
        append_journal(journal, {"event": "COMMITTED", "migration_request_sha256": request_hash,
            "decisions_after_sha256": updated_hash, "workbook_sha256": hashes[str(workbook)], "evidence_sha256": hashes[str(evidence)],
            "normalization_performed": False, "committed_at": datetime.now(timezone.utc).isoformat()})
        result.update(status="LEGACY_APPROVAL_MIGRATION_SUCCEEDED", stage="COMPLETE", canonical_updated=True,
                      decision_ids_migrated=bound_ids, review_session=session, saved_inputs={did: saved[did] for did in bound_ids},
                      workbook_unchanged=True, evidence_unchanged=True, scope_unchanged=True, build_state_unchanged=True,
                      decisions_after_sha256=updated_hash)
    except Exception as exc:
        result.update(stage=stage, error_type=type(exc).__name__, error_message=str(exc))
        if changed and original_bytes is not None:
            try:
                require(decisions.read_bytes() == updated_bytes, "Rollback refused because canonical record was modified concurrently")
                fd, rollback_name = tempfile.mkstemp(prefix=".legacy-rollback-", suffix=".tmp", dir=decisions.parent)
                rollback_path = Path(rollback_name)
                try:
                    with os.fdopen(fd, "wb") as stream:
                        stream.write(original_bytes); stream.flush(); os.fsync(stream.fileno())
                    require(decisions.read_bytes() == updated_bytes, "Rollback refused because canonical record changed before replacement")
                    os.replace(rollback_path, decisions)
                finally:
                    rollback_path.unlink(missing_ok=True)
                result["rollback"] = "Original canonical bytes restored"
            except Exception as rollback_error:
                result["rollback_error"] = str(rollback_error)
        if journal is not None and journal.is_file():
            try:
                append_journal(journal, {"event": "FAILED", "stage": stage, "error_type": type(exc).__name__, "error_message": str(exc)})
            except OSError as audit_error:
                result["audit_error"] = str(audit_error)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        if owned:
            lock.unlink(missing_ok=True)
    return result


def pure_fixture():
    """Complete legacy source and literal queue; no files or Excel involved."""
    decision = {"decision_id": "TEST-BRAND", "domain": "Products", "subject": "Synthetic brand",
                "decision_question": "Use synthetic brand?", "state": "PENDING_REVIEW",
                "proposed_value": "Synthetic brand", "dependency_ids": [],
                "risk": {"description": "Synthetic risk"},
                "agent_recommendation": {"value": "Synthetic brand", "rationale": "Synthetic rationale", "immutable": True},
                "human_decision": {"choice": None},
                "evidence_summary": {"summary": "Synthetic evidence", "status": "AVAILABLE", "evidence_refs": ["e-1"]},
                "decision_history": []}
    canonical = {"schema_version": 1,
                 "pack": {"pack_id": "LEGACY-TEST", "pack_version": 1, "project_id": "SYNTHETIC",
                          "execution_authority": False, "creates_scope": False},
                 "decisions": [decision]}
    # Explicit fixture, independent of canonical_queue_facts and its renderer.
    values = ("TEST-BRAND", "Products", "Synthetic brand", "Use synthetic brand?", "PENDING_REVIEW",
              "Synthetic brand", "Synthetic rationale", "Synthetic evidence", "Synthetic risk", "[]",
              "APPROVE", "", "", "", "", "", "")
    columns = [chr(ord("A") + i) for i in range(len(LEGACY_QUEUE_COLUMNS))]
    queue = {"rows": {1: dict(zip(columns, LEGACY_QUEUE_COLUMNS)), 2: dict(zip(columns, values))}, "formulas": set()}
    return canonical, queue


def unit_tests():
    """Pure acceptance: in-memory dictionaries only; never call migrate/Excel."""
    import unittest

    class LegacyQueueTests(unittest.TestCase):
        def setUp(self):
            self.canonical, self.queue = pure_fixture()

        def reconcile(self):
            return reconcile_queue(self.canonical, saved_queue_rows(self.queue))

        def test_complete_contract_and_no_mutation(self):
            before = copy.deepcopy((self.canonical, self.queue))
            self.assertEqual(len(LEGACY_QUEUE_COLUMNS), 17)
            self.assertEqual(set(canonical_queue_facts(self.canonical["decisions"][0])), set(LEGACY_PROTECTED_COLUMNS))
            self.assertEqual(set(self.reconcile()), {"TEST-BRAND"})
            self.assertEqual((self.canonical, self.queue), before)

        def test_each_missing_header_rejected_even_when_blank(self):
            for col in tuple(self.queue["rows"][1]):
                with self.subTest(column=col):
                    _, queue = pure_fixture()
                    del queue["rows"][1][col]
                    with self.assertRaises(MigrationError):
                        saved_queue_rows(queue)

        def test_each_changed_protected_value_rejected(self):
            for i, field in enumerate(LEGACY_PROTECTED_COLUMNS):
                with self.subTest(field=field):
                    self.canonical, self.queue = pure_fixture()
                    self.queue["rows"][2][chr(ord("A") + i)] = "TAMPERED"
                    with self.assertRaises(MigrationError):
                        self.reconcile()

        def test_missing_canonical_facts_not_inferred(self):
            paths = [(field,) for field in ("decision_id", "domain", "subject", "decision_question", "state",
                                           "agent_recommendation", "evidence_summary", "risk", "dependency_ids")]
            paths += [("agent_recommendation", "value"), ("agent_recommendation", "rationale"),
                      ("evidence_summary", "summary"), ("risk", "description")]
            for path in paths:
                with self.subTest(path=path):
                    self.canonical, self.queue = pure_fixture()
                    mapping = self.canonical["decisions"][0]
                    for part in path[:-1]:
                        mapping = mapping[part]
                    del mapping[path[-1]]
                    with self.assertRaises(MigrationError):
                        self.reconcile()

        def test_explicit_aliases_and_nullable_values(self):
            decision = self.canonical["decisions"][0]
            decision["question"] = decision.pop("decision_question")
            decision["dependency_reference"] = decision.pop("dependency_ids")
            decision["agent_recommendation"]["rationale"] = None
            self.queue["rows"][2]["G"] = ""
            self.reconcile()

        def test_extra_duplicate_and_formula_headers_rejected(self):
            for value in ("decision_class", "proposed_value", "proposed_target_value", "domain", ""):
                with self.subTest(value=value):
                    _, queue = pure_fixture()
                    queue["rows"][1]["R"] = value
                    with self.assertRaises(MigrationError):
                        saved_queue_rows(queue)
            self.queue["formulas"].add((1, "B"))
            with self.assertRaises(MigrationError):
                self.reconcile()

        def test_formula_rows_including_blank_cached_values_rejected(self):
            for col in self.queue["rows"][2]:
                with self.subTest(column=col):
                    _, queue = pure_fixture()
                    queue["formulas"].add((2, col))
                    with self.assertRaises(MigrationError):
                        saved_queue_rows(queue)
            self.queue["rows"][3] = {"A": ""}
            self.queue["formulas"].add((3, "A"))
            with self.assertRaises(MigrationError):
                self.reconcile()

        def test_all_rows_checked_not_only_bound_rows(self):
            other = copy.deepcopy(self.canonical["decisions"][0])
            other["decision_id"] = "UNBOUND"
            self.canonical["decisions"].append(other)
            self.queue["rows"][3] = dict(self.queue["rows"][2], A="UNBOUND")
            self.reconcile()
            self.queue["rows"][3]["B"] = "TAMPERED"
            with self.assertRaises(MigrationError):
                self.reconcile()

        def test_exact_row_ids_required(self):
            for mutation in ("duplicate_saved", "duplicate_canonical", "extra_saved", "missing_saved", "blank_id"):
                with self.subTest(mutation=mutation):
                    self.canonical, self.queue = pure_fixture()
                    if mutation == "duplicate_canonical":
                        self.canonical["decisions"] *= 2
                    elif mutation == "missing_saved":
                        del self.queue["rows"][2]
                    elif mutation == "blank_id":
                        self.queue["rows"][2]["A"] = ""
                    else:
                        self.queue["rows"][3] = dict(self.queue["rows"][2])
                        if mutation == "extra_saved":
                            self.queue["rows"][3]["A"] = "EXTRA"
                    with self.assertRaises(MigrationError):
                        self.reconcile()

        def test_schema_is_explicitly_legacy_one(self):
            for version in (None, 2, True, "1"):
                with self.subTest(version=version):
                    self.canonical["schema_version"] = version
                    with self.assertRaises(MigrationError):
                        self.reconcile()
            del self.canonical["schema_version"]
            with self.assertRaises(MigrationError):
                self.reconcile()

        def test_reviewer_fields_are_not_normalized(self):
            for choice in CHOICES | {""}:
                with self.subTest(choice=choice):
                    self.queue["rows"][2].update(K=choice, L="override", M="comment", N="human", O="saved time", P="reason", Q="request")
                    before = copy.deepcopy(self.queue)
                    self.reconcile()
                    self.assertEqual(self.queue, before)
            self.queue["rows"][2]["K"] = "UNSUPPORTED"
            with self.assertRaises(MigrationError):
                self.reconcile()

        def test_header_order_blank_rows_and_unmapped_cells(self):
            self.queue["rows"][1] = dict(reversed(list(self.queue["rows"][1].items())))
            self.queue["rows"][3] = {"A": ""}
            self.reconcile()
            self.queue["rows"][2]["R"] = "unmapped"
            with self.assertRaises(MigrationError):
                self.reconcile()

    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LegacyQueueTests))
    return 0 if result.wasSuccessful() else 2


def acceptance():
    """Single synthetic saved-APPROVE test, idempotency and conflict rejection."""
    folder = Path(tempfile.mkdtemp(prefix="legacy-session-acceptance-"))
    root = folder / "workspace"
    project = root / "Projects" / "Synthetic"
    products = project / "Output" / "Products"
    evdir = project / "Output" / "Evidence"
    products.mkdir(parents=True); evdir.mkdir(parents=True)
    report = {"decision": "LEGACY_APPROVAL_MIGRATION_ACCEPTANCE_FAILED", "stage": "PREPARE", "diagnostics": str(folder)}
    try:
        def write(path, value):
            path.write_bytes(encode(value))
        write(root / "active-project.yaml", {"active_project": {"id": "SYNTHETIC", "manifest": "Projects/Synthetic/project.yaml"}})
        policy = {"enabled": True, "legacy_session_migration": {"enabled": True, "allow_unknown_agent_provenance": True},
            "reviewer_authorizations": {"test-human": {"principal_type": "HUMAN", "display_name": "Test Reviewer", "decision_classes": ["test_brand"]}},
            "paths": {"approval_pack_products": "Output/Products", "approval_decision_output": "Output/Products", "approval_evidence": "Output/Evidence"}}
        write(project / "project.yaml", {"project": {"id": "SYNTHETIC"}, "approval_policy": policy,
            "project_files": {"approved_scope": "scope.yaml", "build_state": "build-state.yaml"},
            "output_policy": {"logs": {"path": "Output/Logs"}}})
        write(project / "scope.yaml", {"scope": {"items": []}})
        write(project / "build-state.yaml", {"build_state": {"current_phase": "NOT_STARTED"}})
        decisions = products / "decisions-v1.yaml"
        evidence = evdir / "index-v1.yaml"
        workbook = products / "review-v1.xlsx"
        canonical, fixture_queue = pure_fixture()
        write(decisions, canonical)
        write(evidence, {"pack_id": "LEGACY-TEST", "pack_version": 1, "project_id": "SYNTHETIC", "records": [{"evidence_id": "e-1"}]})
        report["stage"] = "SYNTHETIC_WORKBOOK_SAVE"
        command = r'''
$ErrorActionPreference='Stop'
$app=$null;$book=$null
try {
 $app=New-Object -ComObject Excel.Application;$app.Visible=$false;$app.DisplayAlerts=$false
 $book=$app.Workbooks.Add(-4167);$start=$book.Worksheets.Item(1);$start.Name='START HERE'
 $start.Range('A1').Value2='Pack';$start.Range('B1').Value2='LEGACY-TEST'
 $start.Range('A2').Value2='Version';$start.Range('B2').Value2='1'
 $start.Range('A3').Value2='Project';$start.Range('B3').Value2='SYNTHETIC'
 $queue=$book.Worksheets.Add();$queue.Name='Approval Queue'
 $fixture=ConvertFrom-Json $env:LEGACY_TEST_QUEUE
 $headers=@($fixture.headers);$values=@($fixture.values)
 for($i=0;$i -lt $headers.Count;$i++){$queue.Cells.Item(1,$i+1).Value2=$headers[$i];$queue.Cells.Item(2,$i+1).Value2=$values[$i]}
 $book.SaveAs($env:LEGACY_TEST_WORKBOOK,51)
} finally {
 if($null -ne $book){$book.Close($false)};if($null -ne $app){$app.Quit()}
 $roots=@(Get-Variable | Where-Object {$null -ne $_.Value -and [Runtime.InteropServices.Marshal]::IsComObject($_.Value)})
 $seen=New-Object 'System.Collections.Generic.HashSet[int]'
 foreach($root in $roots){if($seen.Add([Runtime.CompilerServices.RuntimeHelpers]::GetHashCode($root.Value))){[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($root.Value)};$root.Value=$null}
 $roots=$null;$root=$null;[GC]::Collect();[GC]::WaitForPendingFinalizers();[GC]::Collect()
}
'''
        completed = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", base64.b64encode(command.encode("utf-16-le")).decode()],
            env=dict(os.environ, LEGACY_TEST_WORKBOOK=str(workbook), LEGACY_TEST_QUEUE=json.dumps({
                "headers": list(fixture_queue["rows"][1].values()), "values": list(fixture_queue["rows"][2].values())})),
            capture_output=True, encoding="utf-8", errors="replace", timeout=120)
        (folder / "excel-stderr.txt").write_text(completed.stderr, encoding="utf-8")
        require(completed.returncode == 0 and workbook.is_file(), "Synthetic workbook save failed: " + completed.stderr)
        original_wb = digest(workbook); original_ev = digest(evidence)
        explicit = {"pack_id": "LEGACY-TEST", "pack_version": 1, "workbook_path": workbook.relative_to(root).as_posix(),
            "decisions_yaml_path": decisions.relative_to(root).as_posix(), "evidence_index_path": evidence.relative_to(root).as_posix(),
            "reviewer_id": "test-human", "reviewer_display_name": "Test Reviewer", "reviewer_type": "HUMAN", "review_session_id": "legacy-test-session",
            "decision_bindings": [{"decision_id": "TEST-BRAND", "decision_class": "test_brand", "recommender_provenance": LEGACY,
                                   "migration_reason": "Explicit synthetic pre-session pilot migration test"}]}
        write(folder / "migration-input.json", explicit)
        report["stage"] = "MIGRATION"
        outcome = migrate(root, explicit)
        report["migration_result"] = outcome
        require(outcome["status"] == "LEGACY_APPROVAL_MIGRATION_SUCCEEDED", f"{outcome['stage']}: {outcome['error_message']}")
        migrated = load_mapping(decisions)
        row = migrated["decisions"][0]
        require(row["state"] == "PENDING_REVIEW" and row["human_decision"] == canonical["decisions"][0]["human_decision"], "Migration normalized human choice")
        require(row["agent_recommendation"] == canonical["decisions"][0]["agent_recommendation"] and row["proposed_value"] == "Synthetic brand", "Original recommendation/proposal altered")
        require(row["decision_class"] == "test_brand" and row["recommender_provenance"]["representation"] == LEGACY, "Explicit provenance binding missing")
        require(len(row["decision_history"]) == 1 and row["decision_history"][0]["saved_workbook_inputs"]["reviewer_decision"] == "APPROVE", "Append-only choice provenance missing")
        require(digest(workbook) == original_wb and digest(evidence) == original_ev, "Workbook/evidence changed")
        before_replay = digest(decisions)
        replay = migrate(root, explicit)
        require(replay.get("idempotent_replay") is True and digest(decisions) == before_replay, "Replay was not idempotent")
        conflict = copy.deepcopy(explicit); conflict["review_session_id"] = "conflicting-session"
        rejected = migrate(root, conflict)
        require(rejected["status"] == "LEGACY_APPROVAL_MIGRATION_FAILED" and digest(decisions) == before_replay, "Conflicting input was accepted")
        report.update(decision="LEGACY_APPROVAL_MIGRATION_ACCEPTANCE_PASSED", stage="COMPLETE", workbook_unchanged=True,
                      evidence_unchanged=True, state="PENDING_REVIEW", normalized=False, idempotency=True, conflict_rejected=True)
    except Exception as exc:
        report.update(error_type=type(exc).__name__, error_message=str(exc))
    (folder / "acceptance-result.json").write_bytes(encode(report))
    print(json.dumps(report, ensure_ascii=True, indent=2), flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--input", type=Path, help="Explicit UTF-8 JSON migration request; paths relative to repository")
    parser.add_argument("--acceptance-test", action="store_true", help="Synthetic temporary legacy pack only")
    parser.add_argument("--unit-test", action="store_true", help="Pure in-memory legacy queue tests; no Excel or artifact writes")
    args = parser.parse_args()
    if args.unit_test:
        if args.input or args.acceptance_test:
            parser.error("--unit-test cannot consume input or run Excel acceptance")
        return unit_tests()
    if args.acceptance_test:
        if args.input:
            parser.error("--acceptance-test cannot consume real input")
        outcome = acceptance()
        return 0 if outcome["decision"] == "LEGACY_APPROVAL_MIGRATION_ACCEPTANCE_PASSED" else 2
    if args.input is None:
        parser.error("--input is required")
    try:
        request = json.loads(args.input.read_text(encoding="utf-8"))
        outcome = migrate(args.project_root, request)
    except Exception as exc:
        outcome = {"status": "LEGACY_APPROVAL_MIGRATION_FAILED", "stage": "INPUT_READ", "error_type": type(exc).__name__, "error_message": str(exc)}
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    return 0 if outcome["status"] == "LEGACY_APPROVAL_MIGRATION_SUCCEEDED" else 2


if __name__ == "__main__":
    raise SystemExit(main())