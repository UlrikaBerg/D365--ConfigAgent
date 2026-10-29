"""Synthetic end-to-end pack generation, saved APPROVE readback and normalization.

No real project inputs. Native Excel edits only the temporary workbook. Retains
diagnostics outside the temporary pack. Never normalizes historical pilot packs.
"""
from pathlib import Path
import base64
import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

from normalize_review_session import build_review_session, fingerprint, normalize_review_session
from approval_provenance import validate_provenance
from local_yaml import load_mapping


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run():
    control = Path(tempfile.mkdtemp(prefix="provenance-complete-acceptance-"))
    root = control / "project"
    folder = root / "Projects" / "Synthetic"
    folder.mkdir(parents=True)
    def write(path, value):
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    result = {"decision": "PROVENANCE_COMPLETE_APPROVAL_ACCEPTANCE_FAILED", "stage": "PREPARE", "diagnostics": str(control)}
    try:
        authority = "Projects/Synthetic/project.yaml#approval_policy"
        policy = {"enabled": True, "reviewer_authorizations": {
            "synthetic-human": {"display_name": "Synthetic Reviewer", "principal_type": "HUMAN",
                                "decision_classes": ["test_brand"], "allowed_reviewer_decisions": ["APPROVE", "APPROVE_WITH_CHANGE", "REJECT", "DEFER", "REQUEST_EVIDENCE"]}},
            "agent_authorizations": {"synthetic-architect-v1": {"principal_type": "AGENT", "agent_roles": ["Test Architect"]}},
            "paths": {"approval_pack_products": "Output/Products", "approval_decision_output": "Output/Products",
                      "approval_evidence": "Output/Evidence", "approval_exceptions": "Output/Exceptions"}}
        write(root / "active-project.yaml", {"active_project": {"id": "SYNTHETIC", "manifest": "Projects/Synthetic/project.yaml"}})
        write(folder / "project.yaml", {"project": {"id": "SYNTHETIC"}, "approval_policy": policy})
        trusted = {**policy, "project_id": "SYNTHETIC", "authority_source": authority}
        pack = {"pack_id": "PROVENANCE-TEST", "pack_version": 1, "project_id": "SYNTHETIC", "reviewer_model": "SESSION_V1",
                "status": "READY_FOR_REVIEW", "review_mode": "DECISIONS_AND_EVIDENCE", "execution_authority": False, "creates_scope": False}
        pack["review_session"] = build_review_session(trusted, pack, "synthetic-session", authority, reviewer_id="synthetic-human")
        recommendation = {"value": "Synthetic bågformad brand", "rationale": "Isolated test only", "immutable": True,
                          "recommender_id": "synthetic-architect-v1", "recommender_type": "AGENT", "agent_role": "Test Architect",
                          "recommended_at": datetime.now(timezone.utc).isoformat(), "recommendation_reference": "synthetic-recommendation-v1"}
        decision = {"decision_id": "TEST-BRAND", "decision_class": "test_brand", "domain": "Test", "subject": "Synthetic brand",
                    "proposed_value": recommendation["value"], "state": "PENDING_REVIEW", "agent_recommendation": recommendation,
                    "human_decision": {}, "decision_history": [],
                    "evidence_summary": {"summary": "å ä ö Å Ä Ö", "status": "AVAILABLE", "evidence_refs": ["TEST-EVIDENCE"]}}
        data = {"pack": pack, "decisions": [decision], "evidence": [{"evidence_id": "TEST-EVIDENCE", "description": "Synthetic only"}]}
        input_path = control / "input.json"
        write(input_path, data)
        orchestrator = load("provenance_test_orchestrator", "generate-approval-pack.py")
        project = orchestrator._resolve_project(root)
        # All missing-field and forged-authority cases must fail before any Excel call or artifact.
        result["stage"] = "NEGATIVE_GENERATION_GATES"
        for field in ("recommender_id", "recommended_at", "recommendation_reference", "recommender_type", "agent_role"):
            invalid = copy.deepcopy(data)
            invalid["decisions"][0]["agent_recommendation"].pop(field)
            try:
                validate_provenance(invalid, project["trusted_policy"])
            except ValueError:
                pass
            else:
                raise AssertionError("Missing provenance passed: " + field)
        forged = copy.deepcopy(data)
        forged["pack"]["review_session"]["reviewer_id"] = "unknown-human"
        forged["trusted_policy"] = trusted
        try:
            validate_provenance(forged, project["trusted_policy"])
        except ValueError:
            pass
        else:
            raise AssertionError("Workbook-supplied policy bypassed real manifest")
        result["stage"] = "COMPLETE_PACK_GENERATION"
        machine = orchestrator.generate_pack(input_path, root, timeout_seconds=480)
        write(control / "orchestrator-result.json", machine)
        result["orchestrator_result"] = machine
        if machine["status"] != "PACK_READY":
            raise RuntimeError(f"{machine['current_stage']}: {machine['error_message']}")
        workbook = Path(machine["workbook_path"])
        canonical = load_mapping(Path(machine["decisions_path"]))
        evidence = load_mapping(Path(machine["evidence_index_path"]))
        result["stage"] = "SYNTHETIC_HUMAN_SAVE_AND_READBACK"
        # Simulated human interaction in TEST ONLY: no real identity claim or approval.
        command = r'''
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=New-Object Text.UTF8Encoding($false)
$app=$null; $book=$null
try {
 $app=New-Object -ComObject Excel.Application
 $app.Visible=$false; $app.DisplayAlerts=$true
 $book=$app.Workbooks.Open($env:TEST_APPROVAL_WORKBOOK)
 if($book.RepairMode){throw 'Repair mode prohibited'}
 $queue=$book.Worksheets.Item('Approval Queue')
 $queue.Range('K4').Value2='APPROVE'
 $book.Save(); $book.Close($false); $book=$null
 $book=$app.Workbooks.Open($env:TEST_APPROVAL_WORKBOOK,0,$true)
 if($book.RepairMode){throw 'Readback repair mode prohibited'}
 $queue=$book.Worksheets.Item('Approval Queue')
 $start=$book.Worksheets.Item('START HERE')
 $values=[ordered]@{choice=[string]$queue.Range('K4').Value2;reviewer_id=[string]$start.Range('B14').Value2;session_id=[string]$start.Range('B13').Value2;headers=@();override=[string]$queue.Range('L4').Value2;comment=[string]$queue.Range('M4').Value2}
 for($c=1;$c -le $queue.UsedRange.Columns.Count;$c++){$values.headers += [string]$queue.Cells.Item(3,$c).Value2}
 [Console]::WriteLine((ConvertTo-Json -Compress -Depth 10 -InputObject $values))
} finally {
 if($null -ne $book){$book.Close($false)}
 if($null -ne $app){$app.Quit()}
 $roots=@(Get-Variable | Where-Object {$null -ne $_.Value -and [Runtime.InteropServices.Marshal]::IsComObject($_.Value)})
 $seen=New-Object 'System.Collections.Generic.HashSet[int]'
 foreach($root in $roots){if($seen.Add([Runtime.CompilerServices.RuntimeHelpers]::GetHashCode($root.Value))){[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($root.Value)};$root.Value=$null}
 $roots=$null;$root=$null;[GC]::Collect();[GC]::WaitForPendingFinalizers();[GC]::Collect()
}
'''
        completed = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand",
            base64.b64encode(command.encode("utf-16-le")).decode()], env=dict(os.environ, TEST_APPROVAL_WORKBOOK=str(workbook)),
            capture_output=True, encoding="utf-8", errors="strict", timeout=120)
        (control / "human-simulation-stdout.json").write_text(completed.stdout, encoding="utf-8")
        (control / "human-simulation-stderr.txt").write_text(completed.stderr, encoding="utf-8")
        if completed.returncode:
            raise RuntimeError(completed.stderr)
        saved = json.loads(completed.stdout)
        assert saved["choice"] == "APPROVE" and saved["reviewer_id"] == "synthetic-human" and saved["session_id"] == "synthetic-session"
        assert not {"reviewer", "reviewed_timestamp", "normalized_at"}.intersection(saved["headers"])
        result["stage"] = "NORMALIZE_SAVED_CHOICE"
        submission = {"pack_id": pack["pack_id"], "pack_version": 1, "project_id": "SYNTHETIC", "session_id": "synthetic-session",
            "workbook_sha256": hashlib.sha256(workbook.read_bytes()).hexdigest(), "canonical_sha256": fingerprint(canonical),
            "decisions": {"TEST-BRAND": {"reviewer_decision": saved["choice"], "override_value": saved["override"], "reviewer_comment": saved["comment"]}}}
        # An explicitly simulated trusted test assertion, never a production auth bypass.
        assertion = {"pack_id": pack["pack_id"], "pack_version": 1, "project_id": "SYNTHETIC", "session_id": "synthetic-session",
                     "reviewer_identity": "synthetic-human", "verified": True, "provenance_reference": "SYNTHETIC_TEST_ASSERTION_NOT_REAL_AUTHENTICATION"}
        normalized = normalize_review_session(canonical, submission, project["trusted_policy"], assertion, evidence)
        record = normalized["record"]
        row = record["decisions"][0]
        assert row["state"] == "APPROVED" and row["human_decision"]["approved_value"] == recommendation["value"]
        assert row["human_decision"]["reviewer_identity"] == "synthetic-human" and row["human_decision"]["normalized_at"]
        assert row["agent_recommendation"] == recommendation and len(row["decision_history"]) == 1
        assert row["decision_history"][0]["previous_state"] == "PENDING_REVIEW"
        assert record["pack"]["execution_authority"] is False and record["pack"]["creates_scope"] is False
        write(control / "normalized-test-record.json", record)
        result.update({"decision": "PROVENANCE_COMPLETE_APPROVAL_ACCEPTANCE_PASSED", "stage": "COMPLETE",
                       "saved_review": saved, "normalized_at": row["human_decision"]["normalized_at"],
                       "canonical_state": row["state"], "original_recommendation_preserved": True,
                       "normalized_count": normalized["normalized_count"], "real_human_approval_consumed": False})
        shutil.rmtree(root)
        result["temporary_pack_cleanup"] = "PASS"
    except Exception as exc:
        result["error_type"] = type(exc).__name__
        result["error_message"] = str(exc)
    write(control / "result.json", result)
    print(json.dumps(result, ensure_ascii=True, indent=2), flush=True)
    return result


if __name__ == "__main__":
    outcome = run()
    raise SystemExit(0 if outcome["decision"] == "PROVENANCE_COMPLETE_APPROVAL_ACCEPTANCE_PASSED" else 2)