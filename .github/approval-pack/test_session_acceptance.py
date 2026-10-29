"""One isolated SESSION_V1 acceptance; never generates or consumes real packs."""
import json
from pathlib import Path
from test_provenance_complete import run


def main():
    result = run()
    if result["decision"] != "PROVENANCE_COMPLETE_APPROVAL_ACCEPTANCE_PASSED":
        result["decision"] = "SESSION_V1_ACCEPTANCE_FAILED"
    else:
        acceptance = result.get("orchestrator_result", {}).get("model_acceptance", {})
        required = ["override_value", "reviewer_comment", "deferral_reason", "evidence_request"]
        if (acceptance.get("reviewer_model") == "SESSION_V1" and acceptance.get("queue_custom_fields") == required
                and acceptance.get("queue_custom_rule_count") == 4
                and all(acceptance.get(key) is True for key in ("all_custom_ranges_reconciled", "five_separate_reviewer_choices", "review_session_bound", "fresh_instance_validation"))
                and acceptance.get("normalization_timestamp_in_workbook_required") is False):
            result["decision"] = "SESSION_V1_ACCEPTANCE_PASSED"
        else:
            result.update({"decision": "SESSION_V1_ACCEPTANCE_FAILED", "stage": "MODEL_SPECIFIC_ACCEPTANCE",
                           "error_message": "SESSION_V1 four-rule native acceptance report is incomplete"})
    path = Path(result["diagnostics"]) / "session-acceptance-result.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=True, indent=2), flush=True)
    return 0 if result["decision"] == "SESSION_V1_ACCEPTANCE_PASSED" else 2


if __name__ == "__main__":
    raise SystemExit(main())