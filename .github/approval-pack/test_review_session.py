"""Synthetic-only pure tests. No real approval artifacts or external systems."""
import copy
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import unittest

from normalize_review_session import NormalizationError, build_review_session, fingerprint, normalize_review_session
from approval_provenance import ProvenanceError, validate_provenance


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.doc = {
            "schema_version": 2,
            "pack": {"pack_id": "TEST", "pack_version": 1, "project_id": "TEST-PROJECT", "execution_authority": False,
                     "creates_scope": False, "reviewer_model": "SESSION_V1", "review_session": {
                         "session_id": "session-1", "reviewer_id": "human-1", "display_name": "Synthetic Reviewer",
                         "reviewer_type": "HUMAN", "authority_source": "synthetic-manifest:approval_policy", "session_status": "BOUND"}},
            "decisions": [{"decision_id": did, "decision_class": "brand", "state": "PENDING_REVIEW", "proposed_value": "Proposal",
                "agent_recommendation": {"value": "Proposal", "recommender_id": "agent-1", "immutable": True,
                                         "recommender_type": "AGENT", "agent_role": "RECOMMENDER",
                                         "recommended_at": "2030-01-01T12:00:00Z", "recommendation_reference": "synthetic:recommendation"},
                "human_decision": {"choice": None}, "decision_history": [],
                "evidence_summary": {"summary": "Synthetic", "status": "AVAILABLE", "evidence_refs": ["e-1"]}}
                for did in ("d-1", "d-2")], "evidence": [{"evidence_id": "e-1"}]}
        self.sub = {"pack_id": "TEST", "pack_version": 1, "project_id": "TEST-PROJECT", "session_id": "session-1",
                    "reviewer_identity": "human-1", "workbook_sha256": "a" * 64, "canonical_sha256": fingerprint(self.doc),
                    "decisions": {"d-1": {"reviewer_decision": "APPROVE"}, "d-2": {"reviewer_decision": ""}}}
        self.policy = {"project_id": "TEST-PROJECT", "enabled": True, "authority_source": "synthetic-manifest:approval_policy",
                   "agent_authorizations": {"agent-1": {"principal_type": "AGENT", "agent_roles": ["RECOMMENDER"]}},
                   "reviewer_authorizations": {"human-1": {"principal_type": "HUMAN", "display_name": "Synthetic Reviewer",
                                       "decision_classes": ["brand"]}}}
        self.identity = {**{k: self.sub[k] for k in ("pack_id", "pack_version", "project_id", "session_id", "reviewer_identity")},
                         "verified": True, "provenance_reference": "synthetic-trusted-attestation"}
        self.index = {"pack_id": "TEST", "pack_version": 1, "project_id": "TEST-PROJECT", "records": [{"evidence_id": "e-1"}]}
        self.time = datetime(2030, 1, 2, 3, 4, 5, tzinfo=timezone.utc)

    def run_normalizer(self, doc=None):
        return normalize_review_session(doc or self.doc, self.sub, self.policy, self.identity, self.index, clock=lambda: self.time)

    def test_success_identity_once_and_provenance(self):
        prior = copy.deepcopy(self.doc)
        result = self.run_normalizer()["record"]
        first = result["decisions"][0]
        self.assertEqual(self.doc, prior)
        self.assertEqual(first["state"], "APPROVED")
        self.assertEqual(first["human_decision"]["reviewer_identity"], "human-1")
        self.assertEqual(first["human_decision"]["normalized_at"], self.time.isoformat())
        self.assertNotIn("reviewed_timestamp", first["human_decision"])
        self.assertEqual(first["agent_recommendation"], prior["decisions"][0]["agent_recommendation"])
        self.assertEqual(first["decision_history"][0]["previous_state"], "PENDING_REVIEW")
        self.assertEqual(result["decisions"][1], prior["decisions"][1])
        self.assertFalse(result["pack"]["execution_authority"])
        self.assertFalse(result["pack"]["creates_scope"])

    def test_idempotent_replay(self):
        first = self.run_normalizer()["record"]
        second = self.run_normalizer(first)
        self.assertTrue(second["idempotent_replay"])
        self.assertEqual(first, second["record"])

    def test_all_choice_specific_rules(self):
        cases = [("APPROVE_WITH_CHANGE", {"override_value": "Other", "reviewer_comment": "Why"}),
                 ("REJECT", {"reviewer_comment": "No"}), ("DEFER", {"deferral_reason": "Later"}),
                 ("REQUEST_EVIDENCE", {"evidence_request": "Provide evidence"})]
        for choice, fields in cases:
            with self.subTest(choice=choice):
                self.sub["decisions"]["d-1"] = {"reviewer_decision": choice, **fields}
                result = self.run_normalizer()["record"]
                self.assertEqual(result["decisions"][0]["human_decision"]["choice"], choice)
                for key in fields:
                    self.sub["decisions"]["d-1"] = {"reviewer_decision": choice, **{k: v for k, v in fields.items() if k != key}}
                    with self.assertRaises(NormalizationError):
                        self.run_normalizer()

    def test_denials_atomic(self):
        base = copy.deepcopy((self.doc, self.sub, self.policy, self.identity, self.index))
        mutations = [
            lambda: self.sub.update(reviewer_identity="unknown"),
            lambda: self.policy["reviewer_authorizations"]["human-1"].update(decision_classes=["other"]),
            lambda: self.policy["reviewer_authorizations"]["human-1"].update(decision_classes=["*"]),
            lambda: self.policy.update(project_id="OTHER"),
            lambda: self.identity.update(verified=False),
            lambda: self.identity.update(provenance_reference=""),
            lambda: self.sub.update(session_id="wrong"),
            lambda: self.sub.update(pack_version=2),
            lambda: self.sub.update(canonical_sha256="bad"),
            lambda: self.index.update(records=[]),
            lambda: self.doc["decisions"][0].update(decision_class=None),
            lambda: self.doc["decisions"][0]["agent_recommendation"].update(recommender_id=None),
            lambda: self.policy["agent_authorizations"].update({"human-1": {"principal_type": "AGENT", "agent_roles": ["RECOMMENDER"]}}),
            lambda: self.sub["decisions"]["d-1"].update(override_value="forbidden"),
            lambda: self.sub["decisions"]["d-1"].update(reviewed_timestamp="manual"),
        ]
        for i, mutate in enumerate(mutations):
            with self.subTest(case=i):
                self.doc, self.sub, self.policy, self.identity, self.index = copy.deepcopy(base)
                mutate()
                before = copy.deepcopy(self.doc)
                with self.assertRaises(NormalizationError):
                    self.run_normalizer()
                self.assertEqual(before, self.doc)

    def test_blank_not_approval(self):
        self.sub["decisions"]["d-1"] = {"reviewer_decision": ""}
        result = self.run_normalizer()
        self.assertEqual(result["normalized_count"], 0)
        self.assertEqual(result["record"], self.doc)

    def test_multiple_decisions_same_session(self):
        self.sub["decisions"]["d-2"] = {"reviewer_decision": "APPROVE"}
        result = self.run_normalizer()
        self.assertEqual(result["normalized_count"], 2)
        self.assertEqual({d["human_decision"]["reviewer_identity"] for d in result["record"]["decisions"]}, {"human-1"})

    def test_history_append_and_clock(self):
        self.doc["decisions"][0]["decision_history"].append({"event_type": "EARLIER"})
        self.sub["canonical_sha256"] = fingerprint(self.doc)
        result = self.run_normalizer()["record"]
        self.assertEqual(result["decisions"][0]["decision_history"][0], {"event_type": "EARLIER"})
        with self.assertRaises(NormalizationError):
            normalize_review_session(self.doc, self.sub, self.policy, self.identity, self.index, clock=lambda: datetime(2030, 1, 1))

    def test_generator_requires_policy_projection(self):
        path = Path(__file__).with_name("generate-approval-workbook.py")
        spec = importlib.util.spec_from_file_location("session_test_generator", path)
        gen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen)
        doc = copy.deepcopy(self.doc)
        doc["pack"].update(review_mode="DECISIONS_AND_EVIDENCE", status="READY_FOR_REVIEW")
        invalid = copy.deepcopy(doc)
        invalid["pack"]["review_session"].pop("reviewer_id")
        with self.assertRaises(ProvenanceError):
            gen._build_workbook_payload(invalid)
        payload = gen._build_workbook_payload(doc)
        start = payload["sheets"][0]
        self.assertEqual(start["rows"][11]["details"], "human-1")
        self.assertEqual(start["editable_cells"], [])
        for sheet in payload["sheets"]:
            self.assertFalse({"reviewer", "reviewed_timestamp", "normalized_at"}.intersection(sheet["columns"]))
        queue = next(s for s in payload["sheets"] if s["name"] == "Approval Queue")
        self.assertEqual(len(queue["reviewer_field_formulas"]), 4)

    def test_schema_structure(self):
        schema = json.loads(Path(__file__).with_name("reviewer-authorization-schema.json").read_text())
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("reviewer_authorizations", schema["required"])

    def test_human_grant_schema_contract(self):
        schema = json.loads(Path(__file__).with_name("reviewer-authorization-schema.json").read_text())
        human = schema["properties"]["reviewer_authorizations"]["additionalProperties"]
        self.assertEqual(set(human["required"]), {"principal_type", "display_name", "decision_classes"})
        fields = human["properties"]
        self.assertEqual(fields["principal_type"], {"const": "HUMAN"})
        self.assertEqual(fields["reviewer_type"]["const"], "HUMAN")
        self.assertIn("Legacy compatibility", fields["reviewer_type"]["description"])
        self.assertEqual(fields["display_name"], {"type": "string", "minLength": 1, "pattern": r"\S"})
        self.assertEqual(fields["decision_classes"], {"type": "array", "minItems": 1, "uniqueItems": True,
                         "items": {"type": "string", "minLength": 1, "pattern": r"\S", "not": {"const": "*"}}})

    def test_human_grant_runtime_contract(self):
        base = self.policy["reviewer_authorizations"]["human-1"]
        cases = [(base, True), ({**base, "reviewer_type": "HUMAN"}, True),
                 ({k: v for k, v in base.items() if k != "principal_type"}, False),
                 ({**{k: v for k, v in base.items() if k != "principal_type"}, "reviewer_type": "HUMAN"}, False)]
        for field, values in {
            "principal_type": (None, "AGENT", "human", ""),
            "reviewer_type": (None, "AGENT", "human", ""),
            "display_name": (None, "", " \t\n"),
            "decision_classes": (None, [], ["*"], ["brand", "brand"], [""], [" \t\n"], [None]),
        }.items():
            cases.extend(({**base, field: value}, False) for value in values)
        for field in ("display_name", "decision_classes"):
            cases.append(({k: v for k, v in base.items() if k != field}, False))
        for grant, valid in cases:
            with self.subTest(grant=grant):
                policy = copy.deepcopy(self.policy)
                policy["reviewer_authorizations"]["human-1"] = grant
                before = copy.deepcopy(policy)
                if valid:
                    validate_provenance(self.provenance_data(), policy)
                else:
                    with self.assertRaises(ProvenanceError):
                        validate_provenance(self.provenance_data(), policy)
                    with self.assertRaises(NormalizationError):
                        build_review_session(policy, self.doc["pack"], "test-session", "test-policy", reviewer_id="human-1")
                    with self.assertRaises(NormalizationError):
                        normalize_review_session(self.doc, self.sub, policy, self.identity, self.index)
                self.assertEqual(policy, before)

    def test_canonical_schema_version_required_before_normalization(self):
        for version in (None, 1, 0, 3, "2", "1", True, False, 2.0, [], {}):
            with self.subTest(version=version):
                doc = copy.deepcopy(self.doc)
                doc["schema_version"] = version
                before = copy.deepcopy(doc)
                message = "Legacy canonical schema_version 1" if type(version) is int and version == 1 else "schema_version must explicitly"
                with self.assertRaisesRegex(NormalizationError, message):
                    self.run_normalizer(doc)
                self.assertEqual(doc, before)
        doc = copy.deepcopy(self.doc)
        del doc["schema_version"]
        with self.assertRaisesRegex(NormalizationError, "schema_version must explicitly"):
            self.run_normalizer(doc)

    def test_legacy_schema_rejected_even_for_blank_or_replayed_submission(self):
        replayed = self.run_normalizer()["record"]
        replayed["schema_version"] = 1
        with self.assertRaisesRegex(NormalizationError, "Legacy canonical schema_version 1"):
            self.run_normalizer(replayed)
        self.doc["schema_version"] = 1
        self.sub["decisions"] = {did: {} for did in self.sub["decisions"]}
        self.sub["canonical_sha256"] = fingerprint(self.doc)
        with self.assertRaisesRegex(NormalizationError, "Legacy canonical schema_version 1"):
            self.run_normalizer()

    def test_project_defined_dropdown_projection(self):
        session = build_review_session(self.policy, self.doc["pack"], "new-session", "trusted-test-policy", reviewer_id="human-1")
        self.assertEqual(session["reviewer_choices"], ["human-1"])
        self.assertEqual(session["reviewer_id"], "human-1")
        self.assertEqual(session["display_name"], "Synthetic Reviewer")
        self.assertEqual(session["authority_source"], self.policy["authority_source"])
        self.assertEqual(session["session_status"], "BOUND")
        self.policy["reviewer_authorizations"]["agent-1"] = {"principal_type": "HUMAN", "display_name": "Forged Human", "decision_classes": ["brand"]}
        with self.assertRaises(NormalizationError):
            build_review_session(self.policy, self.doc["pack"], "new-session", "trusted-test-policy", reviewer_id="human-1")

    def provenance_data(self):
        """Synthetic generation fixture; never resolves policy from an artifact."""
        return {**copy.deepcopy(self.doc), "evidence": copy.deepcopy(self.index["records"])}

    def test_gate_structural_and_authoritative_are_pure(self):
        data = self.provenance_data()
        before = copy.deepcopy((data, self.policy))
        self.assertIsNone(validate_provenance(data))
        self.assertIsNone(validate_provenance(data, self.policy))
        self.assertEqual((data, self.policy), before)
        # Structural validation deliberately cannot infer project authorization.
        data["pack"]["review_session"]["display_name"] = "Untrusted display name"
        self.assertIsNone(validate_provenance(data))
        with self.assertRaises(ProvenanceError):
            validate_provenance(data, self.policy)

    def test_malformed_structures_fail_with_provenance_error(self):
        cases = [None, [], {}, {**self.provenance_data(), "pack": []},
                 {**self.provenance_data(), "decisions": None},
                 {**self.provenance_data(), "decisions": [None]},
                 {**self.provenance_data(), "evidence": {}},
                 {**self.provenance_data(), "evidence": [None]},
                 {**self.provenance_data(), "evidence": [{"evidence_id": []}]}]
        for data in cases:
            with self.subTest(data=data), self.assertRaises(ProvenanceError):
                validate_provenance(data, self.policy)
        with self.assertRaises(NormalizationError):
            normalize_review_session(self.doc, self.sub, None, self.identity, self.index)

    def test_index_not_embedded_evidence_is_authoritative(self):
        self.assertIsNone(validate_provenance(self.doc, self.policy))
        # A forged embedded record must not repair a missing bound index record.
        self.index["records"] = []
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_missing_provenance_fields(self):
        data = self.provenance_data()
        targets = [("pack", ["reviewer_model", "execution_authority", "creates_scope", "project_id", "review_session"]),
                   ("session", ["session_id", "reviewer_id", "display_name", "reviewer_type", "authority_source", "session_status"]),
                   ("decision", ["decision_id", "decision_class", "agent_recommendation", "evidence_summary"]),
                   ("recommendation", ["immutable", "recommender_id", "recommender_type", "agent_role", "recommended_at", "recommendation_reference"])]
        for target, fields in targets:
            for field in fields:
                with self.subTest(target=target, field=field):
                    mutated = copy.deepcopy(data)
                    objects = {"pack": mutated["pack"], "session": mutated["pack"]["review_session"],
                               "decision": mutated["decisions"][0], "recommendation": mutated["decisions"][0]["agent_recommendation"]}
                    del objects[target][field]
                    before = copy.deepcopy(mutated)
                    with self.assertRaises(ProvenanceError):
                        validate_provenance(mutated, self.policy)
                    self.assertEqual(mutated, before)

    def test_invalid_provenance_matrix(self):
        mutations = [
            lambda d: d["pack"].update(reviewer_model="LEGACY"),
            lambda d: d["pack"].update(execution_authority=0),
            lambda d: d["pack"].update(creates_scope=True),
            lambda d: d["pack"]["review_session"].update(session_status="UNBOUND"),
            lambda d: d["pack"]["review_session"].update(reviewer_type="AGENT"),
            lambda d: d["pack"]["review_session"].update(reviewer_id="unknown"),
            lambda d: d["pack"]["review_session"].update(display_name="Forged"),
            lambda d: d["pack"]["review_session"].update(authority_source="workbook-policy"),
            lambda d: d["decisions"][1].update(decision_id="d-1"),
            lambda d: d["decisions"][1].update(decision_class="ungranted"),
            lambda d: d["decisions"][0].update(decision_class="*"),
            lambda d: d["decisions"][0]["agent_recommendation"].update(immutable=1),
            lambda d: d["decisions"][0]["agent_recommendation"].update(recommender_id="human-1"),
            lambda d: d["decisions"][0]["agent_recommendation"].update(recommender_id="unknown-agent"),
            lambda d: d["decisions"][0]["agent_recommendation"].update(recommender_type="HUMAN"),
            lambda d: d["decisions"][0]["agent_recommendation"].update(agent_role="UNGRANTED"),
            lambda d: d["decisions"][0]["agent_recommendation"].update(recommended_at="2030-01-01T12:00:00"),
            lambda d: d["decisions"][0]["agent_recommendation"].update(recommended_at="invalid"),
            lambda d: d["decisions"][0]["agent_recommendation"].update(recommendation_reference="  "),
            lambda d: d["decisions"][0].update(human_decision={"choice": "APPROVE"}),
            lambda d: d["decisions"][0].update(reviewer_comment="already reviewed"),
            lambda d: d["decisions"][0]["evidence_summary"].update(status="INVALID"),
            lambda d: d["decisions"][0]["evidence_summary"].update(evidence_refs=[]),
            lambda d: d["decisions"][0]["evidence_summary"].update(evidence_refs=["unknown"]),
            lambda d: d["decisions"][0]["evidence_summary"].update(evidence_refs=["e-1", "e-1"]),
            lambda d: d["decisions"][0]["evidence_summary"].update(evidence_refs=[{}]),
            lambda d: d["decisions"][0].update(decision_id="  "),
            lambda d: d["decisions"][0].update(decision_class="  "),
            lambda d: d["evidence"].append({"evidence_id": "e-1"}),
            lambda d: d["evidence"][0].update(evidence_id="  "),
        ]
        for i, mutate in enumerate(mutations):
            with self.subTest(case=i):
                data = self.provenance_data()
                mutate(data)
                with self.assertRaises(ProvenanceError):
                    validate_provenance(data, self.policy)

    def test_policy_denials_and_embedded_forgery(self):
        mutations = [
            lambda p: p.update(enabled=False), lambda p: p.update(project_id="OTHER"),
            lambda p: p.pop("authority_source"), lambda p: p.pop("agent_authorizations"),
            lambda p: p["reviewer_authorizations"]["human-1"].update(display_name="Different"),
            lambda p: p["reviewer_authorizations"]["human-1"].update(principal_type="AGENT"),
            lambda p: p["reviewer_authorizations"]["human-1"].update(decision_classes=[]),
            lambda p: p["reviewer_authorizations"]["human-1"].update(decision_classes=["*"]),
            lambda p: p["reviewer_authorizations"]["human-1"].update(decision_classes=["brand", "brand"]),
            lambda p: p["agent_authorizations"]["agent-1"].update(principal_type="HUMAN"),
            lambda p: p["agent_authorizations"]["agent-1"].update(agent_roles=[]),
            lambda p: p["agent_authorizations"]["agent-1"].update(agent_roles=["*"]),
        ]
        for i, mutate in enumerate(mutations):
            with self.subTest(case=i):
                policy = copy.deepcopy(self.policy)
                mutate(policy)
                data = self.provenance_data()
                # Attacker-supplied grants must not supersede the trusted argument.
                data["trusted_policy"] = copy.deepcopy(self.policy)
                data["pack"]["approval_policy"] = copy.deepcopy(self.policy)
                with self.assertRaises(ProvenanceError):
                    validate_provenance(data, policy)
        self.doc["pack"]["trusted_policy"] = copy.deepcopy(self.policy)
        self.policy["reviewer_authorizations"]["human-1"]["decision_classes"] = ["other"]
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_project_and_reviewer_choice_restrictions(self):
        self.policy["allowed_reviewer_decisions"] = ["DEFER"]
        with self.assertRaises(NormalizationError):
            self.run_normalizer()
        self.policy.pop("allowed_reviewer_decisions")
        self.policy["reviewer_authorizations"]["human-1"]["allowed_reviewer_decisions"] = ["REQUEST_EVIDENCE"]
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_bound_reviewer_inferred_but_never_authenticated(self):
        del self.sub["reviewer_identity"]
        self.assertEqual(self.run_normalizer()["record"]["decisions"][0]["human_decision"]["reviewer_identity"], "human-1")
        self.identity["reviewer_id"] = self.identity.pop("reviewer_identity")
        self.assertEqual(self.run_normalizer()["normalized_count"], 1)
        self.sub["reviewer_id"] = "other"
        with self.assertRaises(NormalizationError):
            self.run_normalizer()
        del self.sub["reviewer_id"]
        self.identity["reviewer_id"] = "other"
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_unselected_decisions_still_require_provenance(self):
        self.doc["decisions"][1]["agent_recommendation"].pop("recommender_id")
        self.sub["canonical_sha256"] = fingerprint(self.doc)
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_legacy_recommender_and_policy_rejected(self):
        self.doc["decisions"][0]["agent_recommendation"]["author_identity"] = "agent-1"
        self.doc["decisions"][0]["agent_recommendation"].pop("recommender_id")
        with self.assertRaises(NormalizationError):
            self.run_normalizer()
        self.setUp()
        self.policy["agent_identities"] = ["agent-1"]
        self.policy.pop("agent_authorizations")
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_evidence_statuses_and_policy_requirement(self):
        for status in ("PARTIAL", "UNAVAILABLE"):
            data = self.provenance_data()
            data["decisions"][0]["evidence_summary"].update(status=status, evidence_refs=[])
            self.assertIsNone(validate_provenance(data, self.policy))
        self.doc["decisions"][0]["evidence_summary"]["status"] = "PARTIAL"
        self.sub["canonical_sha256"] = fingerprint(self.doc)
        self.policy["requires_available_evidence_classes"] = ["brand"]
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_legacy_reviewer_type_not_a_grant_and_explicit_single_binding(self):
        grant = self.policy["reviewer_authorizations"]["human-1"]
        grant["reviewer_type"] = "HUMAN"
        self.assertIsNone(validate_provenance(self.provenance_data(), self.policy))
        self.assertEqual(self.run_normalizer()["normalized_count"], 1)
        grant.pop("principal_type")
        with self.assertRaisesRegex(ProvenanceError, "principal_type HUMAN required"):
            validate_provenance(self.provenance_data(), self.policy)
        with self.assertRaises(NormalizationError):
            self.run_normalizer()
        grant["principal_type"] = "HUMAN"
        self.policy["reviewer_authorizations"]["human-2"] = {**grant, "display_name": "Another Synthetic Human"}
        session = build_review_session(self.policy, self.doc["pack"], "session-2", "synthetic-reference", reviewer_id="human-2")
        self.assertEqual(session["reviewer_choices"], ["human-2"])
        self.assertEqual(session["display_name"], "Another Synthetic Human")
        with self.assertRaises(TypeError):
            build_review_session(self.policy, self.doc["pack"], "session-2", "synthetic-reference")
        with self.assertRaises(NormalizationError):
            build_review_session(self.policy, self.doc["pack"], "session-2", "synthetic-reference", reviewer_id="unknown")

    def test_prior_inputs_not_inherited_and_history_preserved(self):
        self.doc["decisions"][0]["human_decision"] = {"override_value": "OLD", "reviewer_comment": "Earlier reviewer", "evidence_request": "Old request"}
        self.sub["canonical_sha256"] = fingerprint(self.doc)
        record = self.run_normalizer()["record"]["decisions"][0]
        self.assertIsNone(record["human_decision"]["override_value"])
        self.assertIsNone(record["human_decision"]["reviewer_comment"])
        self.assertEqual(record["decision_history"][0]["previous_human_decision"]["override_value"], "OLD")

    def test_null_proposal_not_approved(self):
        self.doc["decisions"][0]["proposed_value"] = None
        self.sub["canonical_sha256"] = fingerprint(self.doc)
        with self.assertRaises(NormalizationError):
            self.run_normalizer()

    def test_new_workbook_does_not_reattribute_prior_inputs(self):
        path = Path(__file__).with_name("generate-approval-workbook.py")
        spec = importlib.util.spec_from_file_location("session_roundtrip_generator", path)
        gen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen)
        doc = self.run_normalizer()["record"]
        doc["pack"].update(review_mode="DECISIONS_AND_EVIDENCE", status="READY_FOR_REVIEW")
        doc["pack"]["review_session"].update(session_id="new-session", reviewer_choices=["human-1"], authorization_policy_reference="policy")
        with self.assertRaises(ProvenanceError):
            gen._build_workbook_payload(doc)


if __name__ == "__main__":
    unittest.main(verbosity=2)