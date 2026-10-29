"""Isolated deterministic temporary-repository tests; no project or Excel access."""
import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest

from approval_provenance import ProvenanceError, authorization_class, validate_provenance
from recommendation_identity import classify_new_decision, new_recommendation, resolve_agent
from normalize_review_session import build_review_session


class ProductGovernanceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="approval-governance-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.agent_id = "fixture-architect"
        self.definition_reference = ".github/agents/fixture-architect.agent.md"
        self.governance_reference = "governance/proposal-policy.md"
        self.registry_reference = "governance/identities.json"
        self.manifest_reference = "projects/fixture/manifest.json"
        self.denied_authorities = ("human_approval", "scope_change", "d365_execution",
                                  "azure_devops_execution", "build_state_change", "execution_authority")
        identity = {"recommender_id": self.agent_id, "recommender_type": "AGENT",
                    "recommender_role": "Fixture Architect", "definition_reference": self.definition_reference,
                    "governance_reference": self.governance_reference,
                    "supported_action_classes": ["ANALYZE", "PLAN"],
                    "permitted_proposal_kinds": ["recommendations", "approval_pack_proposals"],
                    **{key: False for key in self.denied_authorities}}
        policy = {"enabled": True,
                  "reviewer_authorizations": {"fixture-human": {"principal_type": "HUMAN",
                      "display_name": "Fixture Reviewer", "decision_classes": ["catalog", "lifecycle"]}},
                  "agent_authorizations": {self.agent_id: {"principal_type": "AGENT",
                      "agent_roles": ["Fixture Architect"], "identity_registry_reference": self.registry_reference,
                      "governing_agent_reference": self.definition_reference,
                      "allowed_action_classes": ["ANALYZE", "PLAN"],
                      "allowed_proposal_kinds": ["recommendations", "approval_pack_proposals"],
                      **{key: False for key in self.denied_authorities}}},
                  "decision_class_authorizations": {"catalog_definition": "catalog", "retirement_policy": "lifecycle"},
                  "products_proposal_model": {"reviewer_id": "fixture-human",
                      "decision_classes_by_domain": {"Fixture Catalog": "catalog_definition"},
                      "decision_class_overrides": {"FIXTURE-RETIRE": "retirement_policy"}}}
        for reference, text in (
            (self.definition_reference, "---\nname: Fixture Architect\n---\n# Fixture Architect\nAnalyze and plan proposals only.\n"),
            (self.governance_reference, "# Fixture governance\nANALYZE and PLAN only; no approval or execution authority.\n"),
            (self.registry_reference, json.dumps({"agents": {self.agent_id: identity}})),
            (self.manifest_reference, json.dumps({"project": {"id": "FIXTURE"}, "approval_policy": policy})),
        ):
            path = self.root / reference
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        manifest = json.loads((self.root / self.manifest_reference).read_text(encoding="utf-8"))
        self.policy = {**manifest["approval_policy"], "project_id": manifest["project"]["id"],
                       "authority_source": self.manifest_reference + "#approval_policy"}

    def test_existing_definition_binding(self):
        identity = resolve_agent(self.root, self.policy, self.agent_id)
        self.assertEqual(identity["recommender_role"], "Fixture Architect")
        self.assertEqual(identity["definition_reference"], self.definition_reference)
        self.assertFalse(identity["human_approval"])

    def test_project_declares_only_proposal_authority(self):
        grant = self.policy["agent_authorizations"][self.agent_id]
        self.assertEqual(grant["allowed_action_classes"], ["ANALYZE", "PLAN"])
        self.assertEqual(grant["allowed_proposal_kinds"], ["recommendations", "approval_pack_proposals"])
        for key in self.denied_authorities:
            self.assertIs(grant[key], False)

    def test_one_bound_reviewer_without_rows(self):
        reviewer = self.policy["products_proposal_model"]["reviewer_id"]
        session = build_review_session(self.policy, {"project_id": self.policy["project_id"], "reviewer_model": "SESSION_V1",
            "execution_authority": False, "creates_scope": False}, "FIXTURE-SESSION", self.policy["authority_source"], reviewer_id=reviewer)
        self.assertEqual(session["reviewer_id"], reviewer)
        self.assertEqual(session["reviewer_type"], "HUMAN")
        self.assertEqual(session["display_name"], self.policy["reviewer_authorizations"][reviewer]["display_name"])

    def test_all_project_classes_use_explicit_existing_grants(self):
        reviewer = self.policy["products_proposal_model"]["reviewer_id"]
        grants = self.policy["reviewer_authorizations"][reviewer]["decision_classes"]
        model = self.policy["products_proposal_model"]
        for domain, expected in model["decision_classes_by_domain"].items():
            value = classify_new_decision(self.policy, "NEW-TEST-DECISION", domain)
            self.assertEqual(value, expected)
            self.assertIn(authorization_class(self.policy, value), grants)
        for did, expected in model["decision_class_overrides"].items():
            self.assertEqual(classify_new_decision(self.policy, did, "Fixture Catalog"), expected)
            self.assertIn(authorization_class(self.policy, expected), grants)
        with self.assertRaises(ProvenanceError):
            classify_new_decision(self.policy, "UNKNOWN", "Unmapped domain")

    def test_new_recommendation_metadata_not_historical_attribution(self):
        timestamp = datetime(2031, 1, 1, tzinfo=timezone.utc)
        metadata = new_recommendation(self.root, self.policy, self.agent_id, "TEST ONLY", "Pure fixture", "test:unsaved-not-a-pack", clock=lambda: timestamp)
        self.assertEqual(metadata["recommendation_created_at"], timestamp.isoformat())
        self.assertEqual(metadata["recommender_role"], metadata["agent_role"])
        self.assertEqual(metadata["recommendation_created_at"], metadata["recommended_at"])
        self.assertEqual(metadata["recommender_type"], "AGENT")
        self.assertEqual(metadata["governing_agent_reference"], self.definition_reference)
        self.assertEqual(metadata, new_recommendation(self.root, self.policy, self.agent_id,
                         "TEST ONLY", "Pure fixture", "test:unsaved-not-a-pack", clock=lambda: timestamp))
        with self.assertRaises(ProvenanceError):
            resolve_agent(self.root, self.policy, "unknown-agent")

    def test_analyze_plan_bounds_and_denials(self):
        for actions in (["ANALYZE"], ["PLAN"], ["ANALYZE", "PLAN"]):
            with self.subTest(actions=actions):
                policy = copy.deepcopy(self.policy)
                policy["agent_authorizations"][self.agent_id]["allowed_action_classes"] = actions
                resolve_agent(self.root, policy, self.agent_id)
        for field, values in {
            "allowed_action_classes": (None, [], ["EXECUTE"], ["ANALYZE", "EXECUTE"], ["APPROVE"], ["*"]),
            "allowed_proposal_kinds": (None, [], ["execution"], ["recommendations", "execution"], ["*"]),
        }.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    policy = copy.deepcopy(self.policy)
                    policy["agent_authorizations"][self.agent_id][field] = value
                    before = copy.deepcopy(policy)
                    with self.assertRaises(ProvenanceError):
                        resolve_agent(self.root, policy, self.agent_id)
                    self.assertEqual(policy, before)

    def test_explicit_denial_of_approval_and_execution_authorities(self):
        for field in self.denied_authorities:
            for value in (True, None, 0):
                with self.subTest(field=field, value=value):
                    policy = copy.deepcopy(self.policy)
                    policy["agent_authorizations"][self.agent_id][field] = value
                    with self.assertRaisesRegex(ProvenanceError, "explicitly deny " + field):
                        resolve_agent(self.root, policy, self.agent_id)
            policy = copy.deepcopy(self.policy)
            del policy["agent_authorizations"][self.agent_id][field]
            with self.assertRaisesRegex(ProvenanceError, "explicitly deny " + field):
                resolve_agent(self.root, policy, self.agent_id)

    def test_registered_recommendation_provenance(self):
        pack = {"project_id": self.policy["project_id"], "reviewer_model": "SESSION_V1",
                "execution_authority": False, "creates_scope": False}
        pack["review_session"] = build_review_session(self.policy, pack, "FIXTURE-SESSION",
                self.policy["authority_source"], reviewer_id="fixture-human")
        recommendation = new_recommendation(self.root, self.policy, self.agent_id,
                "Proposal", "Fixture rationale", "fixture:recommendation", clock=lambda: datetime(2031, 1, 1, tzinfo=timezone.utc))
        data = {"pack": pack, "evidence": [], "decisions": [{"decision_id": "FIXTURE-DECISION",
                "decision_class": "catalog_definition", "agent_recommendation": recommendation,
                "human_decision": {}, "evidence_summary": {"status": "UNAVAILABLE", "evidence_refs": []}}]}
        before = copy.deepcopy(data)
        validate_provenance(data, self.policy)
        self.assertEqual(data, before)
        for field in ("recommender_role", "recommendation_created_at", "governing_agent_reference"):
            with self.subTest(field=field):
                invalid = copy.deepcopy(data)
                del invalid["decisions"][0]["agent_recommendation"][field]
                with self.assertRaises(ProvenanceError):
                    validate_provenance(invalid, self.policy)


if __name__ == "__main__":
    unittest.main(verbosity=2)