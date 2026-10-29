"""Pure model-count/range tests; no Excel or project input."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ModelAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.gen = load("model_test_gen", "generate-approval-workbook.py")
        self.fields = ["override_value", "reviewer_comment", "deferral_reason", "evidence_request"]
        self.payload = {"pack": {"reviewer_model": "SESSION_V1"}, "sheets": [{"name": "Approval Queue",
            "title": "Queue", "note": "Note", "columns": ["reviewer_decision"] + self.fields,
            "rows": [{}], "reviewer_field_formulas": {f: "=TRUE" for f in self.fields}}]}
        self.events = [("CUSTOM_VALIDATION_READBACK", {"worksheet": "Approval Queue", "field": f,
                        "range": f"{chr(66+i)}4:{chr(66+i)}4", "matched": True, "validation_type": 7}) for i, f in enumerate(self.fields)]
        self.events += [("LIST_VALIDATION_READBACK", {"field": "reviewer_decision", "validation_type": 3,
            "matched": True, "persisted_choices": self.gen.REVIEWER_DECISIONS, "choice_count": 5, "joined_string_is_single_choice": False}),
            ("EXCEL_INSTANCE_CLOSED", {"process_exited": True}), ("EXCEL_INSTANCE_CLOSED", {"process_exited": True}),
            ("FRESH_REOPEN_START", {"generation_pid": 1, "readback_pid": 2}),
            ("EXCLUSIVE_FILE_ACCESS_OK", "test"), ("FRESH_REOPEN_SUCCESS", "RepairMode=false")]

    def validate(self, events=None, payload=None):
        log = "\n".join("TEST " + kind + "|" + json.dumps(value) for kind, value in (events or self.events))
        return self.gen._validate_model_readback(payload or self.payload, log)

    def test_exact_four_not_six(self):
        result = self.validate()
        self.assertEqual(result["queue_custom_fields"], self.fields)
        self.assertEqual(result["queue_custom_rule_count"], 4)

    def test_missing_duplicate_or_legacy_rejected(self):
        variants = [self.events[1:], self.events + [self.events[0]]]
        extra = copy.deepcopy(self.events)
        extra.append(("CUSTOM_VALIDATION_READBACK", {"worksheet": "Approval Queue", "field": "reviewer", "range": "N4:N4", "matched": True, "validation_type": 7}))
        variants.append(extra)
        for events in variants:
            with self.subTest(events=len(events)):
                with self.assertRaises(self.gen.GenerationError):
                    self.validate(events)

    def test_one_joined_choice_rejected(self):
        events = copy.deepcopy(self.events)
        events[4][1].update(choice_count=1, joined_string_is_single_choice=True)
        with self.assertRaises(self.gen.GenerationError):
            self.validate(events)

    def test_legacy_columns_not_restored(self):
        payload = copy.deepcopy(self.payload)
        payload["sheets"][0]["columns"].append("reviewer")
        with self.assertRaises(self.gen.GenerationError):
            self.validate(payload=payload)

    def test_only_queue_editable_and_evidence_limitations_visible(self):
        from test_review_session import SessionTests
        fixture = SessionTests()
        fixture.setUp()
        data = copy.deepcopy(fixture.doc)
        data["pack"].update(review_mode="DECISIONS_AND_EVIDENCE", status="READY_FOR_REVIEW")
        for decision in data["decisions"]:
            decision["evidence_summary"].update(status="PARTIAL", caveat="Underlying raw trace unavailable")
        data["prerequisites"] = [{"decision_id": "d-1", "reviewer_decision": "", "override_value": ""}]
        data["domain_tabs"] = [{"name": "Drill Down", "columns": ["decision_id", "reviewer_decision", "source_fact"],
                                "rows": [{"decision_id": "d-1", "reviewer_decision": "", "source_fact": "Protected"}],
                                "editable_fields": ["reviewer_decision", "source_fact"],
                                "dropdowns": {"reviewer_decision": self.gen.REVIEWER_DECISIONS}}]
        sheets = self.gen._build_workbook_payload(data)["sheets"]
        for sheet in sheets:
            if sheet["name"] != "Approval Queue":
                self.assertEqual(sheet["editable_fields"], [])
                self.assertEqual(sheet["editable_cells"], [])
                self.assertEqual(sheet["dropdowns"], {})
                self.assertEqual(sheet["reviewer_field_formulas"], {})
            if sheet["name"] in {"Approval Queue", "Domain Details"}:
                self.assertIn("evidence_status", sheet["columns"])
                self.assertIn("evidence_caveat", sheet["columns"])
                self.assertNotIn("evidence_status", sheet["editable_fields"])
                self.assertNotIn("evidence_caveat", sheet["editable_fields"])
                self.assertEqual(sheet["rows"][0]["evidence_status"], "PARTIAL")
                self.assertEqual(sheet["rows"][0]["evidence_caveat"], "Underlying raw trace unavailable")


if __name__ == "__main__":
    unittest.main(verbosity=2)