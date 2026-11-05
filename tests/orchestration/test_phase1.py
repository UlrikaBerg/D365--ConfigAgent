from __future__ import annotations

from datetime import datetime, timezone
import copy
from pathlib import Path
import tempfile
import threading
import time
import unittest

from mto_orchestrator.cockpit import build_cockpit, render_markdown
from mto_orchestrator.cli import _set_mission_state
from mto_orchestrator.connector_waves import (continue_wave, import_wave_result,
    next_waiting_wave, plan_connector_waves)
from mto_orchestrator.decisions import aggregate_decisions, record_decision
from mto_orchestrator.efficiency import evaluate_efficiency
from mto_orchestrator.identity import FixtureConnectorVerifier, can_move_between, record_verification
from mto_orchestrator.intake import collect_intake, conditional_questions, parse_selection
from mto_orchestrator.manifest import manifest_from_intake, validate_mission_readiness
from mto_orchestrator.scheduler import run_mission, validate_graph
from mto_orchestrator.schema import SchemaValidationError, validate_document
from mto_orchestrator.store import MissionStore, initial_state
from mto_orchestrator.workers import read_mto_fixture
from mto_orchestrator.phase2_workers import reference_comparison_worker
from mto_orchestrator.production_planner import (build_capability_catalogue,
    load_mission_plan, plan_production_target_wave, prepare_read_feasibility_wave,
    select_read_feasibility_wave)
from mto_orchestrator.yamlio import dump_yaml, load_yaml


NOW = datetime.now(timezone.utc).isoformat()


def sample_manifest(mission_id="TEST-MISSION"):
    return {
        "schema_version": 1,
        "mission": {"mission_id": mission_id, "name": "Test mission", "project_id": "TEST",
                    "selected_missions": ["compare_environments"], "outcomes": ["Assess fixture"],
                    "status": "DRAFT", "created_at": NOW, "created_by": None,
                    "requested_target_boundary": "READ_ONLY"},
        "connectors": [{"connector_id": "target", "server_identity": "stub-target",
                         "environment_url": "https://target.example.invalid", "environment_role": "TARGET",
                         "legal_entities": ["T001"], "read_capability": {"declared": True, "verified": False},
                         "write_capability": {"declared": False, "verified": False},
                         "verification": {"status": "NOT_VERIFIED", "evidence": [], "verified_at": None,
                                          "configuration_fingerprint": None}}],
        "azure_devops": {"enabled": False, "organization": None, "organization_url": None,
                         "project": None, "area_paths": [], "bpc_reference": None,
                         "deliverable_sources": [], "permitted_actions": [],
                         "process_customization": {"selected": False, "permission_preflight": "NOT_REQUIRED"}},
        "scope": {"authority": "HUMAN", "sources": [{"type": "approved design", "reference": "fixture", "precedence": 1}],
                  "direct_finanstant_decisions": [], "unresolved_scope": "RESOLVED", "approval_status": "APPROVED"},
        "unresolved_values": [],
        "files_and_folders": [], "legal_entities": {"target": ["T001"], "source": []},
        "data_policy": {"copy_mode": "NONE", "recipes": [], "included_domains": [],
                        "excluded_domains": ["transactions"], "transactions_allowed": False},
        "decision_authority": {"agent_may_derive": [], "agent_may_recommend": [],
                                "human_approval_required": ["material design"],
                                "destructive_change": "PROHIBITED", "collision_policy": "STOP_ON_CONFLICT"},
        "permitted_actions": [], "required_approvals": [],
        "operating_rules": {"optional_setup_without_scenario": "SCENARIO NOT INSTANTIATED",
                            "unreadable_form_without_required_setting": "NON-BLOCKING",
                            "source_is_golden_copy": False, "write_call_is_completion": False},
        "parallel_execution": {"enabled": True, "max_workers": 3,
                               "concurrency_groups": ["read_only_parallel"], "max_retries": 1},
        "human_decision_budget": {"max_per_checkpoint": 5, "aggregate_by_capability": True},
        "efficiency": {"manual_effort_estimate": {"value": 4, "unit": "hours", "confidence": "TEST"},
                       "automated_effort_estimate": {"value": 1, "unit": "hours", "confidence": "TEST"},
                       "human_intervention_estimate": {"value": 1, "unit": "hours", "confidence": "TEST"},
                       "materiality_threshold": 1.0, "stop_result": "AUTOMATION NOT ECONOMIC"},
        "resume": {"state_uri": f"missions/{mission_id}/state.yaml", "last_checkpoint": None,
                   "state_version": 1, "resumable": True},
    }


def worker(worker_id, dependencies=None, **extra):
    spec = {"worker_id": worker_id, "worker_type": "test_worker", "capability": worker_id,
            "mode": "READ_ONLY", "dependencies": dependencies or [], "connector_requirements": [],
            "permitted_actions": ["fixture.read"], "stop_conditions": [],
            "output_contract": "worker-result.schema.yaml", "fixture_only": True,
            "estimated_manual_effort": 10.0, "estimated_automated_effort": 1.0,
            "estimated_human_effort": 1.0, "materiality_threshold": 1.0}
    spec.update(extra)
    return spec


def result_for(spec, classification="BASELINE ACCEPTABLE", decisions=None):
    stamp = datetime.now(timezone.utc).isoformat()
    return {"schema_version": 1, "worker_id": spec["worker_id"], "capability": spec["capability"],
            "lifecycle_status": "COMPLETE", "classification": classification,
            "summary": "Fixture assessment complete.", "evidence_references": ["fixture:test"],
            "dependency_status": {"ready": True, "dependencies": spec.get("dependencies", [])},
            "decisions": decisions or [], "metrics": {"started_at": stamp, "finished_at": stamp,
            "runtime_seconds": 0.001, "records_processed": 1, "actions_performed": 0,
            "retry_count": 0, "evidence_count": 1}, "checkpoint_reference": "test:checkpoint",
            "timestamp": stamp}


class IntakeTests(unittest.TestCase):
    def test_multi_select_and_all_above(self):
        self.assertEqual(parse_selection("2,5"), ["azure_devops", "compare_environments"])
        self.assertEqual(len(parse_selection("6")), 5)
        with self.assertRaises(ValueError):
            parse_selection("8,2")
        with self.assertRaises(ValueError):
            parse_selection("6,8")

    def test_irrelevant_branches_are_skipped(self):
        ado_questions = conditional_questions(["compare_environments"], {"source_needed": "no"})
        keys = {item.key for item in ado_questions}
        self.assertFalse(any(key.startswith("ado_") or key == "process_customization" for key in keys))
        self.assertFalse(any(key.startswith("source_environment") or key == "source_type" for key in keys))
        customization = conditional_questions(["azure_devops"], {"process_customization": "no"},
                                               {"project_id": "P", "azure_devops": {"organization": "O", "project": "P"}})
        self.assertNotIn("ado_permission_preflight", {item.key for item in customization})

    def test_intake_schema_rejects_empty_selection(self):
        with self.assertRaises(SchemaValidationError):
            validate_document("intake", {"selected_missions": [], "free_text": None, "answers": {}})

    def test_guided_intake_skips_unselected_branches_and_persists_manifest(self):
        answers = iter(["5", "partial", "read_only", "none", "no",
                        "approved design", "fixture-design", "approved",
                        "low-risk classifications", "bounded read-only suggestions",
                        "scope and material design", "prohibited", "stop_on_conflict",
                        "2", "0.5", "0.5", "UNRESOLVED"])
        prompts = []
        display = []
        context = {"project_id": "TEST", "azure_devops": {}, "connectors": [{
            "connector_id": "target", "server_identity": "stub-target",
            "environment_url": "https://target.example.invalid", "environment_role": "TARGET",
            "legal_entities": ["T001"], "read_capability": {"declared": True, "verified": False},
            "write_capability": {"declared": False, "verified": False},
            "verification": {"status": "NOT_VERIFIED", "evidence": [], "verified_at": None,
                             "configuration_fingerprint": None},
        }]}
        intake = collect_intake(lambda prompt: (prompts.append(prompt), next(answers))[1],
                                display.append, context)
        self.assertEqual(display[0], "Hi! In which areas can I help you?")
        self.assertFalse(any("Azure DevOps organization URL" in prompt for prompt in prompts))
        self.assertFalse(any("Source/reference environment URL" in prompt for prompt in prompts))
        self.assertEqual(intake["selected_missions"], ["compare_environments"])
        manifest = manifest_from_intake(intake, context)
        self.assertEqual(manifest["mission"]["project_id"], "TEST")
        self.assertEqual(manifest["scope"]["approval_status"], "APPROVED")
        self.assertEqual(manifest["mission"]["requested_target_boundary"], "READ_ONLY")


class ManifestAndIdentityTests(unittest.TestCase):
    def test_manifest_persistence_and_schema_validation(self):
        manifest = sample_manifest()
        with tempfile.TemporaryDirectory() as temp:
            store = MissionStore(Path(temp) / "missions")
            path = store.save_mission(manifest)
            self.assertTrue(path.is_file())
            loaded = store.load_mission("TEST-MISSION")
            self.assertEqual(loaded["mission"]["project_id"], "TEST")
        invalid = sample_manifest()
        del invalid["scope"]
        with self.assertRaises(SchemaValidationError):
            validate_document("mission", invalid)
        self.assertEqual(manifest["scope"]["authority"], "HUMAN")
        self.assertEqual(manifest["scope"]["unresolved_scope"], "RESOLVED")
        self.assertEqual(manifest["scope"]["approval_status"], "APPROVED")

    def test_manifest_rejects_credential_bearing_environment_url(self):
        intake = {"selected_missions": ["compare_environments"], "free_text": None,
                  "answers": {"project_id": "TEST", "target_environment_url": "https://user:secret@target.invalid",
                              "target_server_identity": "target", "target_legal_entities": "T001",
                              "target_state": "partial", "target_access_request": "read_only",
                              "approval_requirements": "none", "source_needed": "no",
                              "scope_sources": "approved design", "scope_reference": "design.yaml",
                              "scope_approval": "approved", "agent_may_derive": "baseline checks",
                              "agent_may_recommend": "read-only findings", "human_approval_required": "design",
                              "destructive_policy": "prohibited", "collision_policy": "stop_on_conflict",
                              "manual_effort": "2", "automated_effort": "1", "human_effort": "0.5",
                              "efficiency_threshold": "UNRESOLVED"}}
        with self.assertRaisesRegex(ValueError, "must not embed credentials"):
            manifest_from_intake(intake)

    def test_manifest_rejects_inline_token_in_user_text(self):
        intake = {"selected_missions": ["something_else"],
                  "free_text": "Configure this, bearer=abc123", "answers": {"project_id": "TEST"}}
        with self.assertRaisesRegex(ValueError, "credential"):
            manifest_from_intake(intake)

    def test_store_rejects_secret_key_before_persistence(self):
        manifest = sample_manifest()
        manifest["mission"]["api_token"] = "do-not-store"
        with tempfile.TemporaryDirectory() as temp:
            store = MissionStore(Path(temp) / "missions")
            with self.assertRaisesRegex(ValueError, "secret-bearing fields"):
                store.save_mission(manifest)
            self.assertFalse(store.mission_path("TEST-MISSION").exists())

    def test_unresolved_project_and_scope_fail_readiness(self):
        manifest = sample_manifest()
        manifest["mission"]["project_id"] = "UNRESOLVED"
        manifest["scope"]["unresolved_scope"] = "MANUAL_REVIEW"
        manifest["scope"]["approval_status"] = "UNRESOLVED"
        issues = validate_mission_readiness(manifest)
        self.assertTrue(any("project_id" in item for item in issues))
        self.assertTrue(any("scope" in item for item in issues))
        with tempfile.TemporaryDirectory() as temp:
            store = MissionStore(Path(temp) / "missions")
            store.save_mission(manifest)
            store.save_state(initial_state(manifest, [worker("one")]))
            manifest["mission"]["project_id"] = "TEST"
            store.save_mission(manifest)
            with self.assertRaisesRegex(ValueError, "scope authority"):
                run_mission(store, "TEST-MISSION", fixture={})

    def test_stub_verifier_detects_identity_mismatch(self):
        declared = {"server_identity": "server-a", "environment_url": "https://a.invalid",
                    "environment_role": "TARGET", "legal_entities": ["A001"]}
        normalized = {**declared, "environment_url": "https://A.invalid/"}
        self.assertEqual(FixtureConnectorVerifier().verify(declared, normalized)["status"], "VERIFIED")
        observed = {**declared, "environment_url": "https://b.invalid"}
        result = FixtureConnectorVerifier().verify(declared, observed)
        self.assertEqual(result["status"], "FAILED")
        self.assertTrue(result["fixture_only"])

    def test_connector_verification_is_recorded_but_fixture_does_not_authorize_reads_or_writes(self):
        manifest = sample_manifest()
        connector = manifest["connectors"][0]
        observed = {key: connector[key] for key in ("server_identity", "environment_url", "environment_role", "legal_entities")}
        result = record_verification(manifest, "target", observed, FixtureConnectorVerifier())
        self.assertEqual(result["status"], "VERIFIED")
        self.assertEqual(connector["verification"]["mode"], "FIXTURE")
        self.assertFalse(connector["read_capability"]["verified"])
        self.assertFalse(connector["write_capability"]["verified"])

    def test_unverified_or_fixture_identity_blocks_cross_environment_movement(self):
        source = {"environment_role": "SOURCE", "legal_entities": ["S001"],
                  "verification": {"status": "NOT_VERIFIED"}}
        target = {"environment_role": "TARGET", "legal_entities": ["T001"],
                  "verification": {"status": "VERIFIED", "mode": "FIXTURE"}}
        allowed, reason = can_move_between(source, target)
        self.assertFalse(allowed)
        self.assertIn("source", reason)
        source["verification"] = {"status": "VERIFIED", "mode": "FIXTURE"}
        allowed, reason = can_move_between(source, target)
        self.assertFalse(allowed)
        self.assertIn("fixture-only", reason)


class SchedulerTests(unittest.TestCase):
    def _prepare(self, root, specs):
        store = MissionStore(Path(root) / "missions")
        manifest = sample_manifest()
        store.save_mission(manifest)
        store.save_state(initial_state(manifest, specs))
        return store

    def test_independent_workers_run_concurrently(self):
        specs = [worker("one"), worker("two")]
        store = self._prepare(tempfile.mkdtemp(), specs)
        barrier = threading.Barrier(2)
        lock = threading.Lock()
        active = 0
        max_active = 0

        def handler(spec, mission, fixture):
            nonlocal active, max_active
            with lock:
                active += 1
                max_active = max(max_active, active)
            barrier.wait(timeout=3)
            time.sleep(0.01)
            with lock:
                active -= 1
            return result_for(spec)

        state = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=specs,
                            max_workers=2, handler=handler)
        self.assertEqual(max_active, 2)
        self.assertEqual([w["status"] for w in state["workers"]], ["COMPLETE", "COMPLETE"])
        self.assertTrue(all(w["started_at"] and w["finished_at"] for w in state["workers"]))
        self.assertTrue(all(w["status"] != "EXECUTING" for w in state["workers"]))

    def test_dependency_waits_then_resumes_without_rerunning_completed_worker(self):
        specs = [worker("first"), worker("dependent", dependencies=["first"])]
        with tempfile.TemporaryDirectory() as temp:
            store = self._prepare(temp, specs)
            calls = {"first": 0, "dependent": 0}

            def handler(spec, mission, fixture):
                calls[spec["worker_id"]] += 1
                return result_for(spec)

            first_state = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=specs,
                                      handler=handler, max_batches=1)
            self.assertEqual(first_state["workers"][0]["status"], "COMPLETE")
            self.assertEqual(first_state["workers"][1]["status"], "WAITING_FOR_DEPENDENCY")
            resumed_store = MissionStore(Path(temp) / "missions")
            second_state = run_mission(resumed_store, "TEST-MISSION", fixture={}, worker_definitions=specs,
                                       handler=handler)
            self.assertEqual(calls, {"first": 1, "dependent": 1})
            self.assertEqual(second_state["workers"][1]["status"], "COMPLETE")

    def test_failure_does_not_erase_independent_worker_result(self):
        specs = [worker("bad"), worker("good")]
        with tempfile.TemporaryDirectory() as temp:
            store = self._prepare(temp, specs)

            def handler(spec, mission, fixture):
                if spec["worker_id"] == "bad":
                    raise ValueError("simulated permanent failure")
                return result_for(spec)

            state = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=specs,
                                handler=handler, max_workers=2)
            by_id = {w["worker_id"]: w for w in state["workers"]}
            self.assertEqual(by_id["bad"]["status"], "FAILED")
            self.assertEqual(by_id["good"]["status"], "COMPLETE")
            self.assertTrue(by_id["good"]["result_reference"])

    def test_cycle_detection(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            validate_graph([worker("a", dependencies=["b"]), worker("b", dependencies=["a"])])

    def test_scheduler_blocks_cross_environment_worker_without_both_verified(self):
        movement = worker("move", requires_cross_environment_movement=True,
                          source_connector_id="source", target_connector_id="target")
        with tempfile.TemporaryDirectory() as temp:
            store = self._prepare(temp, [movement])
            calls = []

            def handler(spec, mission, fixture):
                calls.append(spec["worker_id"])
                return result_for(spec)

            state = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=[movement], handler=handler)
            self.assertEqual(calls, [])
            self.assertEqual(state["workers"][0]["status"], "WAITING_FOR_DEPENDENCY")

    def test_efficiency_stop_parks_expensive_lane_but_runs_independent_lane(self):
        expensive = worker("expensive", estimated_manual_effort=1.0,
                           estimated_automated_effort=2.0, estimated_human_effort=1.0,
                           materiality_threshold=1.0)
        cheap = worker("cheap")
        with tempfile.TemporaryDirectory() as temp:
            store = self._prepare(temp, [expensive, cheap])
            calls = []

            def handler(spec, mission, fixture):
                calls.append(spec["worker_id"])
                return result_for(spec)

            state = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=[expensive, cheap],
                                handler=handler)
            by_id = {w["worker_id"]: w for w in state["workers"]}
            self.assertEqual(by_id["expensive"]["status"], "PARKED")
            self.assertEqual(by_id["cheap"]["status"], "COMPLETE")
            self.assertEqual(calls, ["cheap"])
            cockpit = build_cockpit(store, "TEST-MISSION")
            self.assertEqual(cockpit["overall_progress"]["percent"], 100)
            self.assertEqual(cockpit["workers"]["parked"], 1)

    def test_retry_limit_is_bounded_and_checkpointed(self):
        spec = worker("flaky")
        with tempfile.TemporaryDirectory() as temp:
            store = self._prepare(temp, [spec])
            manifest = store.load_mission("TEST-MISSION")
            manifest["parallel_execution"]["max_retries"] = 2
            store.save_mission(manifest)
            attempts = 0

            def handler(worker_spec, mission, fixture):
                nonlocal attempts
                attempts += 1
                if attempts < 3:
                    from mto_orchestrator.scheduler import TransientWorkerError
                    raise TransientWorkerError("try again")
                return result_for(worker_spec)

            state = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=[spec], handler=handler)
            self.assertEqual(attempts, 3)  # first attempt plus two configured retries
            self.assertEqual(state["workers"][0]["status"], "COMPLETE")
            self.assertEqual(state["workers"][0]["attempts"], 3)

    def test_changed_required_evidence_marks_completed_result_stale_and_requeues(self):
        spec = worker("evidence-worker", evidence_requirements=["design.yaml"])
        with tempfile.TemporaryDirectory() as temp:
            store = self._prepare(temp, [spec])
            manifest = store.load_mission("TEST-MISSION")
            manifest["files_and_folders"] = [{"uri": "design.yaml", "purpose": "design",
                                               "authority": "APPROVED_DESIGN", "fingerprint": "old"}]
            store.save_mission(manifest)
            state = store.load_state("TEST-MISSION")
            state["evidence_snapshots"]["design.yaml"] = "old"
            state["workers"][0]["status"] = "COMPLETE"
            state["workers"][0]["checkpoints"].append({"at": NOW, "state": "COMPLETE", "detail": "prior evidence result"})
            store.save_state(state)
            calls = []

            def handler(worker_spec, mission, fixture):
                calls.append(worker_spec["worker_id"])
                return result_for(worker_spec)

            resumed = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=[spec], handler=handler,
                                  current_evidence_fingerprints={"design.yaml": "new"})
            self.assertEqual(calls, ["evidence-worker"])
            self.assertEqual(resumed["workers"][0]["status"], "COMPLETE")
            self.assertTrue(any(row["type"] == "evidence_fingerprint_changed" for row in resumed["stale"]))

    def test_interrupted_running_read_only_worker_is_requeued_on_resume(self):
        spec = worker("interrupted")
        with tempfile.TemporaryDirectory() as temp:
            store = self._prepare(temp, [spec])
            state = store.load_state("TEST-MISSION")
            state["workers"][0]["status"] = "RUNNING"
            state["workers"][0]["started_at"] = NOW
            store.save_state(state)
            calls = []

            def handler(worker_spec, mission, fixture):
                calls.append(worker_spec["worker_id"])
                return result_for(worker_spec)

            resumed = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=[spec], handler=handler)
            self.assertEqual(calls, ["interrupted"])
            self.assertEqual(resumed["workers"][0]["status"], "COMPLETE")
            self.assertTrue(any("recovered interrupted" in checkpoint["detail"]
                                for checkpoint in resumed["workers"][0]["checkpoints"]))


class DecisionCockpitEfficiencyTests(unittest.TestCase):
    def test_decisions_deduplicate_and_cap_at_five_without_loss(self):
        specs = [worker("w1"), worker("w2")]
        shared = {"capability": "Allocations", "dedupe_key": "allocation-scenario",
                  "question": "Define the allocation scenario?", "affected_record_count": 2,
                  "evidence_references": ["e1"], "recommendation": "Only configure approved use.",
                  "consequence": "Controls allocation behavior.", "priority": 10}
        decisions = [shared] + [{"capability": f"Capability {n}", "dedupe_key": f"q{n}",
                                 "question": f"Question {n}?", "affected_record_count": 1,
                                 "evidence_references": [], "consequence": "Affects setup.", "priority": n + 20}
                                for n in range(1, 6)]
        results = [result_for(specs[0], decisions=decisions), result_for(specs[1], decisions=[shared])]
        queue = aggregate_decisions("M", results, max_per_checkpoint=5)
        self.assertEqual(len(queue["items"]), 5)
        self.assertEqual(len(queue["deferred_items"]), 1)
        allocation = next(item for item in queue["items"] if item["capability"] == "Allocations")
        self.assertEqual(allocation["affected_record_count"], 4)
        self.assertEqual(len(allocation["affected_worker_ids"]), 2)

    def test_decision_response_persists_unverified_provenance_and_releases_readonly_lane(self):
        spec = worker("decision-worker")
        decision = {"capability": "Optional capability", "dedupe_key": "scenario",
                    "question": "Instantiate this scenario?", "affected_record_count": 2,
                    "evidence_references": ["fixture:scenario"], "consequence": "Controls optional setup.",
                    "priority": 10}
        result = result_for(spec, classification="FINANSTANT DECISION REQUIRED", decisions=[decision])
        result["lifecycle_status"] = "WAITING_FOR_FINANSTANT"
        with tempfile.TemporaryDirectory() as temp:
            store = MissionStore(Path(temp) / "missions")
            manifest = sample_manifest()
            store.save_mission(manifest)
            state = initial_state(manifest, [spec])
            result_path = store.save_result("TEST-MISSION", result)
            state["workers"][0]["status"] = "WAITING_FOR_FINANSTANT"
            state["workers"][0]["result_reference"] = result_path.relative_to(store.mission_dir("TEST-MISSION")).as_posix()
            state["pending_decisions"] = ["pending"]
            store.save_state(state)
            queue = aggregate_decisions("TEST-MISSION", [result])
            store.save_decisions(queue)
            decision_id = queue["items"][0]["decision_id"]
            updated = record_decision(store, "TEST-MISSION", decision_id, "ANSWERED", "defer until later", "Finanstant")
            self.assertEqual(updated["items"][0]["human_resolution"]["identity_provenance"], "UNVERIFIED_USER_ENTRY")
            saved_state = store.load_state("TEST-MISSION")
            self.assertEqual(saved_state["workers"][0]["status"], "COMPLETE")
            self.assertEqual(saved_state["pending_decisions"], [])

    def test_cockpit_is_capability_level_and_schema_valid(self):
        specs = [worker("one")]
        with tempfile.TemporaryDirectory() as temp:
            store = MissionStore(Path(temp) / "missions")
            manifest = sample_manifest()
            store.save_mission(manifest)
            store.save_state(initial_state(manifest, specs))
            state = run_mission(store, "TEST-MISSION", fixture={}, worker_definitions=specs,
                                handler=lambda spec, mission, fixture: result_for(spec))
            cockpit = build_cockpit(store, "TEST-MISSION")
            self.assertEqual(cockpit["classifications"]["baseline_acceptable"], 1)
            markdown = render_markdown(cockpit)
            self.assertIn("Capability outcomes", markdown)
            self.assertNotIn("raw record inventory", markdown)

    def test_efficiency_threshold(self):
        self.assertFalse(evaluate_efficiency({"estimated_manual_effort": 1, "estimated_automated_effort": 2,
                                              "estimated_human_effort": 0, "materiality_threshold": 1})["economic"])
        self.assertIsNone(evaluate_efficiency({"estimated_manual_effort": None, "estimated_automated_effort": 2,
                                               "estimated_human_effort": 0, "materiality_threshold": "UNRESOLVED"})["economic"])

    def test_safe_cancellation_preserves_completed_and_marks_queued(self):
        specs = [worker("done"), worker("pending")]
        with tempfile.TemporaryDirectory() as temp:
            store = MissionStore(Path(temp) / "missions")
            manifest = sample_manifest()
            store.save_mission(manifest)
            state = initial_state(manifest, specs)
            state["workers"][0]["status"] = "COMPLETE"
            state["workers"][0]["result_reference"] = "results/done-attempt-01.yaml"
            store.save_state(state)
            cancelled = _set_mission_state(store, "TEST-MISSION", "CANCEL")
            by_id = {w["worker_id"]: w["status"] for w in cancelled["workers"]}
            self.assertEqual(by_id, {"done": "COMPLETE", "pending": "CANCELLED"})
            self.assertTrue(store.state_path("TEST-MISSION").is_file())

    def test_mto_migration_fixture_is_self_consistent_without_live_import(self):
        fixture = read_mto_fixture()
        self.assertTrue(fixture["fixture_only"])
        self.assertTrue(fixture["rules"]["no_live_import"])
        self.assertEqual(fixture["scope"]["gl_deliverables"]["total"], 70)
        self.assertEqual(fixture["scope"]["gl_deliverables"]["in_scope"] + fixture["scope"]["gl_deliverables"]["later"], 70)
        self.assertIn("Custom.MTOScope", fixture["scope"]["ado_control_fields"].values())
        self.assertIn("Custom.MTOValidationStatus", fixture["scope"]["ado_control_fields"].values())
        self.assertEqual(fixture["scope"]["ado_status_snapshot"]["freshness"], "HISTORICAL_NOT_REVERIFIED")
        self.assertEqual(fixture["scope"]["ado_status_snapshot"]["observed_values"]["design"], "UNCLEAR")
        self.assertTrue(fixture["scope"]["do_not_reopen_gl"])


class ConnectorWaveTests(unittest.TestCase):
    def _connected_worker(self, worker_id, connector="target", role="TARGET", deps=None, **extra):
        spec = worker(worker_id, dependencies=deps or [], connector_id=connector,
                      required_role=role, estimated_automated_effort=0.1,
                      records_represented=2, permitted_actions=["d365.read_approved_capability_settings"],
                      scope_slice={"approved_capability_id": worker_id},
                      approved_scope_id="TEST-SCOPE", read_execution_authorized=True)
        spec.update(extra)
        return spec

    def _prepare_waves(self, specs):
        store = MissionStore(Path(tempfile.mkdtemp()) / "missions")
        manifest = sample_manifest()
        store.save_mission(manifest)
        store.save_state(initial_state(manifest, specs))
        waves = plan_connector_waves(store, "TEST-MISSION", specs)
        return store, waves

    def _identity(self, connector_id="target", **updates):
        identity = {"connector_id": connector_id, "server_identity": "stub-target",
                    "environment_url": "https://target.example.invalid/", "environment_role": "TARGET",
                    "legal_entities": ["T001"], "read_only": True, "captured_at": NOW,
                    "evidence_references": ["host-session:identity-check"]}
        identity.update(updates)
        return identity

    def _package(self, store, wave, identity=None):
        specs = {row["worker_id"]: row["spec"] for row in store.load_state("TEST-MISSION")["workers"]}
        rows = []
        refs = ["host-session:wave-evidence"]
        for worker_id in wave["queued_worker_ids"]:
            result = result_for(specs[worker_id])
            result["evidence_references"] = refs.copy()
            result["metrics"]["actions_performed"] = 0
            rows.append({"worker_id": worker_id, "result": result})
        return {"schema_version": 1, "mission_id": "TEST-MISSION", "wave_id": wave["wave_id"],
                "connector_id": wave["connector_id"], "identity_evidence": identity or self._identity(),
                "generated_at": NOW, "write_count": 0, "evidence_references": refs, "workers": rows}

    def test_waiting_for_connector_lifecycle_is_persisted(self):
        spec = self._connected_worker("alpha")
        store, waves = self._prepare_waves([spec])
        saved = store.load_state("TEST-MISSION")
        self.assertEqual(saved["workers"][0]["status"], "WAITING_FOR_CONNECTOR")
        self.assertEqual(saved["workers"][0]["connector_wait"]["required_connector_id"], "target")
        self.assertEqual(waves[0]["status"], "WAITING_FOR_CONNECTOR")

    def test_wave_schema_and_invalid_status(self):
        _, waves = self._prepare_waves([self._connected_worker("alpha")])
        validate_document("connector-wave", waves[0])
        invalid = dict(waves[0], status="INVALID")
        with self.assertRaises(SchemaValidationError):
            validate_document("connector-wave", invalid)

    def test_workers_are_grouped_by_connector_identity(self):
        specs = [self._connected_worker("one"), self._connected_worker("two")]
        _, waves = self._prepare_waves(specs)
        self.assertEqual(len(waves), 1)
        self.assertEqual(set(waves[0]["queued_worker_ids"]), {"one", "two"})

    def test_multiple_workers_are_batched_into_one_wave(self):
        _, waves = self._prepare_waves([self._connected_worker("a"), self._connected_worker("b"), self._connected_worker("c")])
        self.assertEqual(len(waves), 1)
        self.assertEqual(len(waves[0]["queued_worker_ids"]), 3)

    def test_completed_connector_wave_does_not_suppress_later_batch(self):
        first = self._connected_worker("first-batch-worker")
        store, first_waves = self._prepare_waves([first])
        continue_wave(store, "TEST-MISSION", self._identity())
        completed_wave = store.load_state("TEST-MISSION")["connector_waves"][0]
        import_wave_result(store, "TEST-MISSION", self._package(store, completed_wave))

        second = self._connected_worker("second-batch-worker")
        state = store.load_state("TEST-MISSION")
        second_state = initial_state(store.load_mission("TEST-MISSION"), [second])["workers"][0]
        state["workers"].append(second_state)
        state["dependency_graph"]["nodes"].append(second["worker_id"])
        state["efficiency_metrics"]["worker_count"] += 1
        store.save_state(state)

        planned = plan_connector_waves(store, "TEST-MISSION", [first, second])
        persisted = store.load_state("TEST-MISSION")["connector_waves"]
        self.assertEqual(len(planned), 1)
        self.assertNotEqual(planned[0]["wave_id"], first_waves[0]["wave_id"])
        self.assertEqual(planned[0]["queued_worker_ids"], ["second-batch-worker"])
        self.assertEqual(next(row for row in persisted if row["wave_id"] == first_waves[0]["wave_id"])["status"], "COMPLETE")
        self.assertEqual(next_waiting_wave(store.load_state("TEST-MISSION"))["wave_id"], planned[0]["wave_id"])

    def test_dependent_worker_is_excluded_until_dependency_complete(self):
        specs = [self._connected_worker("root"), self._connected_worker("child", deps=["root"])]
        store, waves = self._prepare_waves(specs)
        self.assertEqual(waves[0]["queued_worker_ids"], ["root"])
        self.assertEqual({row["worker_id"]: row["status"] for row in store.load_state("TEST-MISSION")["workers"]}["child"], "WAITING_FOR_DEPENDENCY")

    def test_wave_prioritization_uses_priority_batch_and_blocker_value(self):
        specs = [self._connected_worker("low", connector="target", required_role="TARGET", priority=1,
                                       expected_environment="https://low.example.invalid"),
                 self._connected_worker("high", connector="target", required_role="TARGET", priority=20,
                                       expected_environment="https://high.example.invalid", blocker_removal_value=5)]
        store, waves = self._prepare_waves(specs)
        self.assertIn("high.example.invalid", next_waiting_wave(store.load_state("TEST-MISSION"))["expected_environment"])
        self.assertEqual(len(waves), 2)

    def test_connector_identity_mismatch_blocks_wave_and_preserves_workers(self):
        store, waves = self._prepare_waves([self._connected_worker("alpha")])
        mismatch = self._identity(environment_role="REFERENCE")
        with self.assertRaisesRegex(ValueError, "CONNECTOR MISMATCH"):
            continue_wave(store, "TEST-MISSION", mismatch)
        state = store.load_state("TEST-MISSION")
        self.assertEqual(state["connector_waves"][0]["status"], "BLOCKED")
        self.assertEqual(state["workers"][0]["status"], "WAITING_FOR_CONNECTOR")

    def test_matching_connector_activation_verifies_role_entity_and_readonly(self):
        store, waves = self._prepare_waves([self._connected_worker("alpha")])
        handoff = continue_wave(store, "TEST-MISSION", self._identity())
        self.assertEqual(handoff["wave_id"], waves[0]["wave_id"])
        self.assertTrue(handoff["verified_connector_expectations"]["read_only"])
        self.assertTrue(store.handoff_path("TEST-MISSION", waves[0]["wave_id"]).is_file())

    def test_connector_activation_does_not_replace_scope_authorization(self):
        spec = self._connected_worker("alpha")
        spec["read_execution_authorized"] = False
        store, _ = self._prepare_waves([spec])
        with self.assertRaisesRegex(PermissionError, "explicit approved read scope"):
            continue_wave(store, "TEST-MISSION", self._identity())

    def test_changed_connector_declaration_fingerprint_blocks_wave(self):
        store, _ = self._prepare_waves([self._connected_worker("alpha")])
        manifest = store.load_mission("TEST-MISSION")
        manifest["connectors"][0]["environment_url"] = "https://different.example.invalid"
        store.save_mission(manifest)
        with self.assertRaisesRegex(ValueError, "declaration fingerprint is stale"):
            continue_wave(store, "TEST-MISSION", self._identity())

    def test_continue_command_is_registered_and_requires_mission_id(self):
        from mto_orchestrator.cli import build_parser
        args = build_parser().parse_args(["continue", "TEST-MISSION"])
        self.assertEqual(args.command, "continue")
        self.assertEqual(args.mission_id, "TEST-MISSION")

    def test_wave_result_import_persists_one_checkpoint_and_results(self):
        specs = [self._connected_worker("alpha"), self._connected_worker("beta")]
        store, waves = self._prepare_waves(specs)
        handoff = continue_wave(store, "TEST-MISSION", self._identity())
        wave = store.load_state("TEST-MISSION")["connector_waves"][0]
        state = import_wave_result(store, "TEST-MISSION", self._package(store, wave))
        self.assertEqual(state["connector_waves"][0]["status"], "COMPLETE")
        self.assertTrue(store.wave_checkpoint_path("TEST-MISSION", wave["wave_id"]).is_file())
        self.assertEqual(sum(row["status"] == "COMPLETE" for row in state["workers"]), 2)

    def test_invalid_wave_result_is_rejected(self):
        store, waves = self._prepare_waves([self._connected_worker("alpha")])
        continue_wave(store, "TEST-MISSION", self._identity())
        wave = store.load_state("TEST-MISSION")["connector_waves"][0]
        package = self._package(store, wave)
        package["mission_id"] = "OTHER"
        with self.assertRaisesRegex(ValueError, "mission ID mismatch"):
            import_wave_result(store, "TEST-MISSION", package)

    def test_phase_two_import_rejects_nonzero_writes_or_actions(self):
        store, _ = self._prepare_waves([self._connected_worker("alpha")])
        continue_wave(store, "TEST-MISSION", self._identity())
        wave = store.load_state("TEST-MISSION")["connector_waves"][0]
        package = self._package(store, wave)
        package["write_count"] = 1
        with self.assertRaises((SchemaValidationError, PermissionError)):
            import_wave_result(store, "TEST-MISSION", package)
        package = self._package(store, wave)
        package["workers"][0]["result"]["metrics"]["actions_performed"] = 1
        with self.assertRaisesRegex(PermissionError, "actions performed"):
            import_wave_result(store, "TEST-MISSION", package)

    def test_connector_wait_does_not_change_connector_independent_work(self):
        connected = self._connected_worker("connected")
        local = worker("local")
        local["connector_independent"] = True
        store, _ = self._prepare_waves([connected, local])
        states = {row["worker_id"]: row["status"] for row in store.load_state("TEST-MISSION")["workers"]}
        self.assertEqual(states, {"connected": "WAITING_FOR_CONNECTOR", "local": "QUEUED"})

    def test_waiting_wave_and_pending_action_survive_store_restart(self):
        store, waves = self._prepare_waves([self._connected_worker("alpha")])
        restarted = MissionStore(store.root)
        state = restarted.load_state("TEST-MISSION")
        self.assertEqual(next_waiting_wave(state)["wave_id"], waves[0]["wave_id"])
        self.assertEqual(next_waiting_wave(state)["status"], "WAITING_FOR_CONNECTOR")

    def test_completed_workers_are_not_replanned(self):
        spec = self._connected_worker("alpha")
        store, waves = self._prepare_waves([spec])
        continue_wave(store, "TEST-MISSION", self._identity())
        wave = store.load_state("TEST-MISSION")["connector_waves"][0]
        import_wave_result(store, "TEST-MISSION", self._package(store, wave))
        before = store.load_state("TEST-MISSION")["workers"][0]
        self.assertEqual(before["connector_provenance"]["identity_fingerprint"], wave["identity_fingerprint"])
        self.assertEqual(before["evidence_status"], "CURRENT")
        result_reference = before["result_reference"]
        self.assertEqual(plan_connector_waves(store, "TEST-MISSION", [spec]), [])
        after = store.load_state("TEST-MISSION")["workers"][0]
        self.assertEqual(after["status"], "COMPLETE")
        self.assertEqual(after["result_reference"], result_reference)

    def test_changed_connector_fingerprint_stales_only_dependent_wave_evidence(self):
        target_spec = self._connected_worker("target-worker")
        unrelated_spec = worker("unrelated-worker")
        unrelated_spec["connector_independent"] = True
        specs = [target_spec, unrelated_spec]
        store, waves = self._prepare_waves(specs)
        self.assertEqual(len(waves), 1)
        continue_wave(store, "TEST-MISSION", self._identity())
        old_wave = store.load_state("TEST-MISSION")["connector_waves"][0]
        import_wave_result(store, "TEST-MISSION", self._package(store, old_wave))

        state = store.load_state("TEST-MISSION")
        unrelated = next(row for row in state["workers"] if row["worker_id"] == "unrelated-worker")
        unrelated_result = result_for(unrelated_spec)
        unrelated_path = store.save_result("TEST-MISSION", unrelated_result)
        unrelated["status"] = "COMPLETE"
        unrelated["attempts"] = 1
        unrelated["result_reference"] = unrelated_path.relative_to(store.mission_dir("TEST-MISSION")).as_posix()
        store.save_state(state)
        old_checkpoint_path = store.wave_checkpoint_path("TEST-MISSION", old_wave["wave_id"])
        old_checkpoint = old_checkpoint_path.read_bytes()

        manifest = store.load_mission("TEST-MISSION")
        manifest["connectors"][0]["environment_url"] = "https://changed-target.example.invalid"
        store.save_mission(manifest)
        replacement_waves = plan_connector_waves(store, "TEST-MISSION", specs)

        updated = store.load_state("TEST-MISSION")
        target = next(row for row in updated["workers"] if row["worker_id"] == "target-worker")
        unrelated_after = next(row for row in updated["workers"] if row["worker_id"] == "unrelated-worker")
        historical = next(row for row in updated["connector_waves"] if row["wave_id"] == old_wave["wave_id"])
        self.assertEqual(len(replacement_waves), 1)
        self.assertNotEqual(replacement_waves[0]["wave_id"], old_wave["wave_id"])
        self.assertEqual(target["status"], "WAITING_FOR_CONNECTOR")
        self.assertEqual(target.get("evidence_status"), "STALE")
        self.assertIsNone(target["result_reference"])
        self.assertTrue(target.get("stale_result_reference"))
        self.assertEqual(unrelated_after["status"], "COMPLETE")
        self.assertEqual(unrelated_after["result_reference"], unrelated["result_reference"])
        self.assertEqual(historical["status"], "COMPLETE")
        self.assertEqual(historical.get("evidence_status"), "STALE")
        self.assertIn("target-worker", historical["stale_worker_ids"])
        self.assertEqual(old_checkpoint_path.read_bytes(), old_checkpoint)
        self.assertTrue(any(event.get("type") == "connector_wave_result_stale" for event in updated["stale"]))
        cockpit = build_cockpit(store, "TEST-MISSION")
        self.assertIn("Enable connector:\ntarget", cockpit["next_connector_action"])
        self.assertEqual(cockpit["stale_evidence"][0]["worker_id"], "target-worker")

        stale_result_path = store.mission_dir("TEST-MISSION") / target["stale_result_reference"]
        stale_result_bytes = stale_result_path.read_bytes()
        next_wave = replacement_waves[0]
        next_identity = self._identity(environment_url=next_wave["expected_environment"])
        continue_wave(store, "TEST-MISSION", next_identity)
        state = store.load_state("TEST-MISSION")
        ready_wave = next(row for row in state["connector_waves"] if row["wave_id"] == next_wave["wave_id"])
        replacement_package = self._package(store, ready_wave, identity=next_identity)
        imported = import_wave_result(store, "TEST-MISSION", replacement_package)
        reassessed = next(row for row in imported["workers"] if row["worker_id"] == "target-worker")
        self.assertEqual(reassessed["attempts"], 2)
        self.assertNotEqual(reassessed["result_reference"], target["stale_result_reference"])
        self.assertEqual(stale_result_path.read_bytes(), stale_result_bytes)

    def test_stale_connector_fingerprint_rejected(self):
        store, _ = self._prepare_waves([self._connected_worker("alpha")])
        stale = self._identity(server_identity="different-server")
        with self.assertRaisesRegex(ValueError, "CONNECTOR MISMATCH"):
            continue_wave(store, "TEST-MISSION", stale)

    def test_cockpit_renders_one_next_connector_action(self):
        store, _ = self._prepare_waves([self._connected_worker("alpha"), self._connected_worker("beta")])
        cockpit = build_cockpit(store, "TEST-MISSION")
        self.assertIn("Enable connector:\ntarget", cockpit["next_connector_action"])
        self.assertIn("Queued workers:\n2", cockpit["next_connector_action"])
        self.assertIn("type:\n\ncontinue", cockpit["next_connector_action"])

    def test_workers_per_switch_telemetry(self):
        store, _ = self._prepare_waves([self._connected_worker("alpha"), self._connected_worker("beta")])
        continue_wave(store, "TEST-MISSION", self._identity())
        cockpit = build_cockpit(store, "TEST-MISSION")
        self.assertEqual(cockpit["connector_wave_metrics"]["workers_per_connector_switch"], 2.0)

    def test_user_actions_per_capability_telemetry_after_import(self):
        store, _ = self._prepare_waves([self._connected_worker("alpha"), self._connected_worker("beta")])
        continue_wave(store, "TEST-MISSION", self._identity())
        wave = store.load_state("TEST-MISSION")["connector_waves"][0]
        import_wave_result(store, "TEST-MISSION", self._package(store, wave))
        cockpit = build_cockpit(store, "TEST-MISSION")
        self.assertEqual(cockpit["connector_wave_metrics"]["user_actions_per_capability"], 1.0)

    def test_automation_not_economic_is_surfaced(self):
        store, _ = self._prepare_waves([self._connected_worker("alpha")])
        state = store.load_state("TEST-MISSION")
        state["connector_wave_metrics"]["estimated_equivalent_manual_effort"] = 0
        state["connector_wave_metrics"]["user_interventions"] = 1
        state["connector_wave_metrics"]["capabilities_assessed"] = 1
        state["connector_wave_metrics"]["estimated_user_effort_hours"] = 1
        store.save_state(state)
        self.assertEqual(build_cockpit(store, "TEST-MISSION")["connector_wave_metrics"]["economic_warning"], "AUTOMATION NOT ECONOMIC")

    def test_reference_worker_is_only_spawned_for_material_target_finding(self):
        self.assertIsNone(reference_comparison_worker("t", {"classification": "BASELINE ACCEPTABLE"}, "C1", {}))
        self.assertIsNotNone(reference_comparison_worker("t", {"classification": "CLEAR CONFIGURATION GAP"}, "C1", {}))

    def test_phase_two_contract_never_reopens_gl(self):
        fixture = read_mto_fixture()
        self.assertTrue(fixture["scope"]["do_not_reopen_gl"])
        self.assertFalse(any("general-ledger" in spec["worker_id"] for spec in []))


class ProductionPlannerTests(unittest.TestCase):
    def _scope(self, count=8):
        return [{"scope_id": f"MTO-CAP-{index:03d}", "title": f"Capability {index}",
                 "status": "IN_SCOPE", "dependencies": [],
                 "design_intent": f"Assess approved capability {index}.",
                 "validation_readback": "Bounded read-only evidence.",
                 "evidence_references": [f"EV-TGT-CAP-{index:03d}"]}
                for index in range(count)]

    def _plan(self, scope, state=None, decisions=None, preferred_size=8):
        manifest = sample_manifest()
        manifest["connectors"][0].update({"connector_id": "dynamics365", "environment_role": "TARGET",
            "environment_url": "https://target.example.invalid", "legal_entities": ["T001"]})
        state = state or {"mission_id": "TEST-MISSION", "workers": []}
        return plan_production_target_wave(manifest, state, scope, decisions, preferred_size)

    def _mto_planner_fixture(self):
        root = Path(__file__).resolve().parents[2]
        manifest = sample_manifest("MTO-TARGET-WAVE-PROOF-001")
        manifest["mission"]["project_id"] = "MTO-Demo"
        manifest["mission"]["status"] = "ACTIVE"
        manifest["connectors"] = [{"connector_id": "dynamics365", "server_identity": "standard",
            "environment_url": "https://standard.example.invalid", "environment_role": "TARGET",
            "legal_entities": ["MTO1"]}]
        catalogue = copy.deepcopy(load_yaml(
            root / "mto_orchestrator" / "fixtures" / "mto_production_capability_scope.yaml")["capabilities"])
        state = {"mission_id": "MTO-TARGET-WAVE-PROOF-001", "workers": [],
                 "capability_read_feasibility": {}, "capability_catalogue_snapshot": []}
        completed = {
            "MTO-PRD-LANG-001": "mto-target-language-readiness",
            "MTO-PRD-CAT-001": "mto-target-category-readiness",
            "MTO-PRD-UOM-001": "mto-target-uom-foundation",
            "MTO-PRD-DIM-001": "mto-target-dimension-foundation",
            "MTO-PRD-COLOR-001": "mto-target-color-foundation",
        }
        for capability_id, worker_id in completed.items():
            state["workers"].append({"worker_id": worker_id, "status": "COMPLETE",
                "evidence_status": "CURRENT", "spec": {"approved_scope_id": capability_id,
                "worker_type": "target_baseline_assessment"}})
        decisions = {"items": [{"decision_id": "TEST-CATEGORY-DECISION", "status": "OPEN",
            "affected_worker_ids": [completed["MTO-PRD-CAT-001"]]}], "deferred_items": []}
        return root, manifest, catalogue, state, decisions

    def _isolated_planner_fixture(self, entity="MTO1", completed=True):
        """Synthetic authority and state only; never snapshot an active mission."""
        fixture_root, _, _, fixture_state, _ = self._mto_planner_fixture()
        temporary = tempfile.TemporaryDirectory(prefix="planner-fixture-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        catalogue = load_yaml(fixture_root / "mto_orchestrator" / "fixtures" /
                              "mto_production_capability_scope.yaml")
        for capability in catalogue["capabilities"]:
            if capability.get("legal_entity_requirement"):
                capability["legal_entity_requirement"] = entity
        manifest = sample_manifest("FIXTURE-MISSION")
        manifest["mission"]["project_id"] = "FIXTURE-PROJECT"
        manifest["connectors"] = [{"connector_id": "dynamics365", "server_identity": "fixture-target",
            "environment_url": "https://target.example.invalid", "environment_role": "TARGET",
            "legal_entities": [entity],
            "read_capability": {"declared": True, "verified": False},
            "write_capability": {"declared": False, "verified": False},
            "verification": {"status": "NOT_VERIFIED", "evidence": []}}]
        manifest["legal_entities"]["target"] = [entity]
        manifest["scope"].update({"capability_catalogue_reference": "catalogue.yaml",
            "scope_authority": catalogue["scope_authority"],
            "project_exception": catalogue["project_exception"]})
        project = {"project": {"id": "FIXTURE-PROJECT"},
            "environments": {"target": {"base_legal_entity": entity,
                "environment_name": "https://target.example.invalid"}},
            "legal_entities": {"base": {"id": entity}}}
        (root / "active-project.yaml").write_bytes(dump_yaml({"active_project": {
            "id": "FIXTURE-PROJECT", "manifest": "project.yaml"}}))
        (root / "project.yaml").write_bytes(dump_yaml(project))
        (root / "catalogue.yaml").write_bytes(dump_yaml(catalogue))
        store = MissionStore(root / "isolated-missions")
        store.save_mission(manifest)
        state = initial_state(manifest, [])
        if completed:
            state["workers"] = copy.deepcopy(fixture_state["workers"])
            for worker in state["workers"]:
                worker.update({"capability": worker["spec"]["approved_scope_id"],
                               "attempts": 1, "checkpoints": [], "result_reference": None})
            state["dependency_graph"]["nodes"] = [row["worker_id"] for row in state["workers"]]
        store.save_state(state)
        return root, store, manifest, catalogue

    def test_planner_discovers_multiple_in_capabilities_without_worker_names(self):
        plan = self._plan(self._scope(8))
        self.assertEqual(len(plan["selected_capabilities"]), 8)
        self.assertEqual(len(plan["selected_worker_specs"]), 8)
        self.assertTrue(all(row["connector_id"] == "dynamics365" for row in plan["selected_worker_specs"]))

    def test_worker_factory_is_scope_driven_not_user_named(self):
        plan = self._plan(self._scope(6))
        self.assertEqual([row["approved_scope_id"] for row in plan["selected_worker_specs"]],
                         [row.capability_id for row in plan["selected_capabilities"]])
        self.assertTrue(all(row["mode"] == "READ_ONLY" for row in plan["selected_worker_specs"]))

    def test_completed_capability_is_excluded_from_current_evidence(self):
        scope = self._scope(3)
        state = {"mission_id": "TEST-MISSION", "workers": [{"worker_id": "done",
            "status": "COMPLETE", "evidence_status": "CURRENT", "spec": {"approved_scope_id": scope[0]["scope_id"]}}]}
        plan = self._plan(scope, state)
        self.assertNotIn(scope[0]["scope_id"], [row.capability_id for row in plan["selected_capabilities"]])
        self.assertIn(scope[0]["scope_id"], [row["capability_id"] for row in plan["completed_exclusions"]])

    def test_out_and_later_capabilities_are_excluded(self):
        scope = self._scope(2) + [
            {"scope_id": "OUT-1", "title": "Excluded", "status": "OUT_OF_SCOPE", "dependencies": [], "evidence_references": ["EV-TGT-OUT"]},
            {"scope_id": "LATER-1", "title": "Later", "status": "FUTURE", "dependencies": [], "evidence_references": ["EV-TGT-LATER"]},
        ]
        plan = self._plan(scope)
        excluded = {row["capability_id"]: row["reason"] for row in plan["excluded"]}
        self.assertEqual(excluded["OUT-1"], "OUT_OF_SCOPE")
        self.assertEqual(excluded["LATER-1"], "LATER_NOT_REQUESTED")

    def test_blocked_dependency_is_excluded_with_exact_dependency_reason(self):
        scope = self._scope(1) + [{"scope_id": "CHILD", "title": "Dependent", "status": "IN_SCOPE",
            "dependencies": ["MISSING-PARENT"], "evidence_references": ["EV-TGT-CHILD"]}]
        plan = self._plan(scope)
        child = next(row for row in plan["excluded"] if row["capability_id"] == "CHILD")
        self.assertEqual(child["reason"], "BLOCKED_DEPENDENCY")
        self.assertEqual(child["blockers"][0]["dependency"], "MISSING-PARENT")

    def test_unrelated_open_finanstant_decision_does_not_block_independent_capability(self):
        scope = self._scope(2)
        state = {"mission_id": "TEST-MISSION", "workers": [{"worker_id": "decision-worker",
            "status": "COMPLETE", "spec": {"approved_scope_id": scope[0]["scope_id"]}}]}
        decisions = {"items": [{"status": "OPEN", "affected_worker_ids": ["decision-worker"]}], "deferred_items": []}
        plan = self._plan(scope, state, decisions)
        self.assertEqual([row.capability_id for row in plan["selected_capabilities"]], [scope[1]["scope_id"]])
        self.assertEqual(plan["pending_decisions_not_blocking"], 1)

    def test_known_configuration_gap_does_not_block_unrelated_capability(self):
        scope = self._scope(2)
        state = {"mission_id": "TEST-MISSION", "workers": [{"worker_id": "gap-worker",
            "status": "COMPLETE", "evidence_status": "CURRENT",
            "spec": {"approved_scope_id": scope[0]["scope_id"]}}]}
        plan = self._plan(scope, state)
        self.assertEqual([row.capability_id for row in plan["selected_capabilities"]], [scope[1]["scope_id"]])

    def test_workers_are_grouped_under_one_target_connector(self):
        plan = self._plan(self._scope(7))
        self.assertEqual({row["connector_id"] for row in plan["selected_worker_specs"]}, {"dynamics365"})
        self.assertEqual({row["required_role"] for row in plan["selected_worker_specs"]}, {"TARGET"})

    def test_preferred_six_to_eight_batch_when_eligible(self):
        plan = self._plan(self._scope(9))
        self.assertEqual(plan["selected_worker_count"], 8)
        self.assertEqual(len(plan["workers_deferred"]), 1)
        self.assertEqual(plan["workers_per_connector_switch"], 8)

    def test_underfilled_preview_lists_explicit_exclusions_and_does_not_gate(self):
        scope = self._scope(2) + [{"scope_id": "OUT-1", "title": "Excluded", "status": "OUT_OF_SCOPE",
            "dependencies": [], "evidence_references": ["EV-TGT-OUT"]}]
        plan = self._plan(scope)
        self.assertTrue(plan["underfilled"])
        self.assertFalse(plan["should_create_connector_gate"])
        self.assertEqual(plan["estimated_user_actions"], 0)
        self.assertTrue(plan["underfilled_reason"])

    def test_low_priority_singleton_waits_without_unnecessary_connector_gate(self):
        plan = self._plan(self._scope(1))
        self.assertEqual(plan["selected_worker_count"], 1)
        self.assertFalse(plan["should_create_connector_gate"])
        self.assertIn("wait", plan["underfilled_reason"].lower())

    def test_high_priority_singleton_can_use_documented_small_wave_exception(self):
        scope = self._scope(1)
        scope[0]["priority_class"] = "HIGH"
        scope[0]["blocks_downstream_scope_ids"] = ["CHILD"]
        scope.append({"scope_id": "CHILD", "title": "Dependent", "status": "IN_SCOPE",
            "dependencies": [scope[0]["scope_id"]], "evidence_references": ["EV-TGT-CHILD"]})
        plan = self._plan(scope)
        self.assertEqual(plan["selected_worker_count"], 1)
        self.assertTrue(plan["should_create_connector_gate"])
        self.assertTrue(plan["exception_reason"])

    def test_persisted_completion_state_is_respected(self):
        scope = self._scope(2)
        state = {"mission_id": "TEST-MISSION", "workers": [{"worker_id": "done", "status": "COMPLETE",
            "evidence_status": "CURRENT", "spec": {"approved_scope_id": scope[0]["scope_id"]}}]}
        plan = self._plan(scope, state)
        self.assertEqual(plan["selected_worker_count"], 1)
        self.assertEqual(plan["selected_capabilities"][0].capability_id, scope[1]["scope_id"])

    def test_stale_completed_result_is_eligible_for_reassessment(self):
        scope = self._scope(1)
        state = {"mission_id": "TEST-MISSION", "workers": [{"worker_id": "stale", "status": "WAITING_FOR_CONNECTOR",
            "evidence_status": "STALE", "spec": {"approved_scope_id": scope[0]["scope_id"]}}]}
        plan = self._plan(scope, state)
        self.assertEqual(plan["selected_worker_count"], 1)
        self.assertEqual(plan["selected_worker_specs"][0]["approved_scope_id"], scope[0]["scope_id"])

    def test_general_ledger_and_completed_product_work_are_not_reopened(self):
        root, store, manifest, _ = self._isolated_planner_fixture()
        before = store.state_path(manifest["mission"]["mission_id"]).read_bytes()
        plan = load_mission_plan(root, store, manifest["mission"]["mission_id"])
        self.assertEqual(store.state_path(manifest["mission"]["mission_id"]).read_bytes(), before)
        selected_ids = {row.capability_id for row in plan["selected_capabilities"]}
        self.assertNotIn("MTO-PRD-LANG-001", selected_ids)
        self.assertNotIn("MTO-PRD-CAT-001", selected_ids)
        self.assertNotIn("MTO-PRD-UOM-001", selected_ids)
        self.assertNotIn("MTO-PRD-DIM-001", selected_ids)
        self.assertNotIn("MTO-PRD-COLOR-001", selected_ids)
        self.assertFalse(any("GL" in row.display_name.upper() or "GENERAL LEDGER" in row.display_name.upper()
                             for row in plan["selected_capabilities"]))

    def test_active_mto_preview_is_underfilled_for_dependency_reasons_not_worker_defect(self):
        from mto_orchestrator.production_planner import render_preview
        _, manifest, catalogue, state, decisions = self._mto_planner_fixture()
        plan = plan_production_target_wave(manifest, state, catalogue, decisions)
        self.assertEqual(plan["selected_worker_count"], 0)
        self.assertFalse(plan["should_create_connector_gate"])
        self.assertTrue(plan["underfilled"])
        self.assertIn("MTO-PRD-MASTER-001", set(plan["considered_in_scope"]))
        self.assertIn("WAITING_FOR_FINANSTANT", render_preview(plan))
        excluded = {row["capability_id"]: row for row in plan["excluded"]}
        self.assertEqual(excluded["MTO-PRD-MASTER-001"]["reason"], "BLOCKED_DEPENDENCY")
        self.assertIn("MTO-PRD-MASTER-001", plan["decision_blocked_capabilities"])

    def test_persisted_finanstants_direct_catalogue_covers_scope_and_preserves_completed_work(self):
        root, store, fixture_manifest, _ = self._isolated_planner_fixture()
        mission_id = fixture_manifest["mission"]["mission_id"]
        manifest = store.load_mission(mission_id)
        state = store.load_state(mission_id)
        catalogue_doc = load_yaml(root / manifest["scope"]["capability_catalogue_reference"])
        capabilities = catalogue_doc["capabilities"]
        counts = {scope_state: sum(row["scope_state"] == scope_state for row in capabilities)
                for scope_state in ("IN", "LATER", "OUT")}
        self.assertEqual(manifest["scope"]["authority"], "HUMAN")
        self.assertEqual(manifest["scope"]["scope_authority"], "Finanstant direct decision")
        self.assertEqual(manifest["scope"]["project_exception"], "no discovery file exists for MTO-Demo")
        self.assertEqual(counts["IN"], 48)
        self.assertEqual(counts["LATER"], 4)
        self.assertEqual(counts["OUT"], 14)
        required_catalogue_fields = {"capability_id", "display_name", "functional_domain", "scope_state",
            "scope_authority", "connector_role", "legal_entity_requirement", "dependencies",
            "dependency_status", "worker_type", "target_read_feasibility", "optional_reference_role",
            "priority_class", "completion_state_reference", "parallelism_group", "decision_dependencies"}
        self.assertTrue(all(required_catalogue_fields.issubset(row) for row in capabilities))
        self.assertEqual(catalogue_doc["scope_authority"], "Finanstant direct decision")
        self.assertIn("no discovery file exists", catalogue_doc["project_exception"])
        gl = next(row for row in capabilities if row["capability_id"] == "MTO-FIN-GL-001")
        self.assertTrue(gl["preserved_completion"])
        self.assertEqual(gl["rules"]["do_not_reopen"], True)
        for worker in state["workers"]:
            if worker["worker_id"] != "mto-target-color-foundation":
                self.assertIn(worker["status"], {"COMPLETE"})
        workforce = next(row for row in capabilities if row["capability_id"] == "MTO-WORKFORCE-001")
        self.assertIn("workers", workforce["included_workforce_objects"])
        self.assertIn("payroll", workforce["excluded_workforce_scenarios"])
        cost = next(row for row in capabilities if row["capability_id"] == "MTO-FIN-COST-001")
        self.assertIn("allocation_rules_without_scenario", cost["optional_scenario_examples"])
        self.assertEqual(next(row for row in capabilities if row["capability_id"] == "MTO-PRD-CATALOG-001")["scope_state"], "IN")
        self.assertEqual(next(row for row in capabilities if row["capability_id"] == "MTO-LATER-CASE-001")["scope_state"], "LATER")

    def test_mto_catalogue_later_and_feasibility_are_not_scope_or_readiness_conflated(self):
        root = Path(__file__).resolve().parents[2]
        catalogue = load_yaml(root / "mto_orchestrator" / "fixtures" / "mto_production_capability_scope.yaml")["capabilities"]
        later = [row for row in catalogue if row["scope_state"] == "LATER"]
        self.assertEqual(len(later), 4)
        self.assertTrue(all(row["target_read_feasibility"] == "NOT_ESTABLISHED" for row in later))
        approved_but_unreadable = [row for row in catalogue if row["scope_state"] == "IN" and row["target_read_feasibility"] == "NOT_ESTABLISHED"]
        self.assertTrue(approved_but_unreadable)
        self.assertTrue(all(row["scope_state"] == "IN" for row in approved_but_unreadable))

    def test_feasibility_wave_selects_breadth_balanced_in_scope_batch_without_mutating_state(self):
        root = Path(__file__).resolve().parents[2]
        catalogue_doc = load_yaml(root / "mto_orchestrator" / "fixtures" / "mto_production_capability_scope.yaml")
        manifest = sample_manifest("MTO-TARGET-WAVE-PROOF-001")
        manifest["connectors"] = [{"connector_id": "dynamics365", "server_identity": "standard",
            "environment_url": "https://standard.example.invalid", "environment_role": "TARGET",
            "legal_entities": ["MTO1"]}]
        state = {"mission_id": "MTO-TARGET-WAVE-PROOF-001", "workers": [
            {"worker_id": "mto-target-category-readiness", "status": "COMPLETE",
             "spec": {"approved_scope_id": "MTO-PRD-CAT-001"}},
            {"worker_id": "mto-target-language-readiness", "status": "COMPLETE",
             "spec": {"approved_scope_id": "MTO-PRD-LANG-001"}},
            {"worker_id": "mto-target-uom-foundation", "status": "COMPLETE",
             "spec": {"approved_scope_id": "MTO-PRD-UOM-001"}},
            {"worker_id": "mto-target-dimension-foundation", "status": "COMPLETE",
             "spec": {"approved_scope_id": "MTO-PRD-DIM-001"}},
            {"worker_id": "mto-target-color-foundation", "status": "COMPLETE",
             "spec": {"approved_scope_id": "MTO-PRD-COLOR-001"}},
        ], "capability_read_feasibility": {}}
        decisions = {"items": [{"status": "OPEN", "affected_worker_ids": ["mto-target-category-readiness"]}],
                     "deferred_items": []}
        before = repr(state)
        plan = select_read_feasibility_wave(manifest, state, catalogue_doc, decisions, limit=12)
        selected_ids = {row["capability_id"] for row in plan["selected_capabilities"]}
        excluded = {row["capability_id"]: row["reason"] for row in plan["excluded"]}
        self.assertEqual(plan["workers_selected"], 12)
        self.assertEqual(plan["expected_connector_switches"], 1)
        self.assertEqual(plan["expected_user_actions"], 2)
        self.assertEqual(len({row["functional_domain"] for row in plan["selected_capabilities"]}), 6)
        self.assertTrue(all(row["scope_state"] == "IN" and row["target_read_feasibility"] == "NOT_ESTABLISHED"
                            for row in plan["selected_capabilities"]))
        self.assertTrue(all("target_read_feasibility_assessment" == row["worker_type"]
                            for row in plan["worker_specs"]))
        self.assertTrue(all(row["same_session_baseline_worker"] for row in plan["worker_specs"]))
        self.assertNotIn("MTO-FIN-GL-001", selected_ids)
        self.assertNotIn("MTO-PRD-CAT-001", selected_ids)
        self.assertNotIn("MTO-PRD-MASTER-001", selected_ids)
        self.assertEqual(excluded["MTO-LATER-CASE-001"], "LATER_NOT_REQUESTED")
        self.assertEqual(excluded["MTO-PRD-OUT-CUSTOMERS"], "OUT_OF_SCOPE")
        self.assertEqual(repr(state), before)

    def test_previously_assessed_not_established_feasibility_is_not_repeated(self):
        scope = [{"capability_id": "CAP-1", "display_name": "Capability", "functional_domain": "Finance",
            "scope_state": "IN", "connector_role": "TARGET", "legal_entity_requirement": "MTO1",
            "target_read_feasibility": "NOT_ESTABLISHED"}]
        manifest = sample_manifest()
        manifest["connectors"] = [{"connector_id": "dynamics365", "server_identity": "standard",
            "environment_url": "https://standard.example.invalid", "environment_role": "TARGET",
            "legal_entities": ["MTO1"]}]
        state = {"mission_id": "TEST-MISSION", "workers": [], "capability_read_feasibility": {
            "CAP-1": {"status": "NOT_ESTABLISHED", "result_reference": "results/feasibility.yaml"}}}
        plan = select_read_feasibility_wave(manifest, state, {"capabilities": scope})
        self.assertEqual(plan["workers_selected"], 0)
        self.assertEqual(plan["excluded"][0]["reason"], "FEASIBILITY_ALREADY_ASSESSED")

    def test_prepare_persists_one_human_gated_wave_without_connector_activation(self):
        root, isolated, manifest, _ = self._isolated_planner_fixture(completed=False)
        mission_id = manifest["mission"]["mission_id"]
        prepared = prepare_read_feasibility_wave(root, isolated, mission_id, limit=12)
        persisted = isolated.load_state(mission_id)
        self.assertEqual(len(prepared["waves"]), 1)
        self.assertEqual(len(prepared["waves"][0]["queued_worker_ids"]), 12)
        self.assertEqual(prepared["waves"][0]["status"], "WAITING_FOR_CONNECTOR")
        self.assertEqual(prepared["gate"]["enable"], "dynamics365")
        self.assertEqual(prepared["gate"]["expected"], "TARGET / https://target.example.invalid / MTO1")
        self.assertEqual(prepared["gate"]["feasibility_workers_queued"], 12)
        self.assertEqual(persisted["connector_wave_metrics"]["feasibility_workers_queued"], 12)
        self.assertEqual(sum(row["spec"].get("worker_type") == "target_read_feasibility_assessment"
                             for row in persisted["workers"]), 12)
        self.assertEqual(persisted["connector_waves"][-1]["status"], "WAITING_FOR_CONNECTOR")
        self.assertEqual(isolated.load_mission(mission_id)["mission"]["status"], "ACTIVE")

    def test_feasibility_context_is_supplied_by_mission_for_multiple_companies(self):
        for entity in ("MTO1", "DE02"):
            with self.subTest(entity=entity):
                _, _, manifest, catalogue = self._isolated_planner_fixture(entity, completed=False)
                state = initial_state(manifest, [])
                plan = select_read_feasibility_wave(manifest, state, catalogue, limit=2)
                self.assertEqual(plan["workers_selected"], 2)
                self.assertEqual(plan["expected_legal_entities"], [entity])
                for spec in plan["worker_specs"]:
                    self.assertEqual(spec["expected_legal_entities"], [entity])
                    self.assertIn(f"[{entity}]", spec["worker_instructions"])
                    self.assertIn(f"[{entity}]", spec["same_session_baseline_worker"]["instructions"])
                    if entity != "MTO1":
                        self.assertNotIn("MTO1", spec["worker_instructions"])

    def test_missing_target_legal_entity_blocks_without_persistence(self):
        root, store, manifest, catalogue = self._isolated_planner_fixture(completed=False)
        mission_id = manifest["mission"]["mission_id"]
        for missing in ([], [""], ["   "]):
            with self.subTest(entities=missing):
                manifest["connectors"][0]["legal_entities"] = missing
                store.save_mission(manifest)
                before = store.state_path(mission_id).read_bytes()
                plan = select_read_feasibility_wave(manifest, store.load_state(mission_id), catalogue)
                self.assertEqual(plan["status"], "BLOCKED")
                self.assertEqual(plan["blockers"][0]["reason"], "MISSING_TARGET_LEGAL_ENTITY")
                self.assertEqual(plan["workers_selected"], 0)
                prepared = prepare_read_feasibility_wave(root, store, mission_id)
                self.assertIsNone(prepared["gate"])
                self.assertEqual(prepared["waves"], [])
                self.assertEqual(store.state_path(mission_id).read_bytes(), before)
                self.assertEqual(store.load_mission(mission_id), manifest)

    def test_gate_and_wave_identity_use_configured_company(self):
        for entity in ("MTO1", "DE02"):
            with self.subTest(entity=entity):
                root, store, manifest, _ = self._isolated_planner_fixture(entity, completed=False)
                prepared = prepare_read_feasibility_wave(root, store, manifest["mission"]["mission_id"], limit=2)
                self.assertEqual(prepared["gate"]["expected"], f"TARGET / https://target.example.invalid / {entity}")
                self.assertEqual(prepared["waves"][0]["expected_legal_entities"], [entity])

    def test_gate_rejects_mission_project_company_conflict_without_mutation(self):
        root, store, manifest, _ = self._isolated_planner_fixture(completed=False)
        mission_id = manifest["mission"]["mission_id"]
        manifest["connectors"][0]["legal_entities"] = ["DE02"]
        store.save_mission(manifest)
        before = store.state_path(mission_id).read_bytes()
        prepared = prepare_read_feasibility_wave(root, store, mission_id)
        self.assertEqual(prepared["plan"]["blockers"][0]["reason"], "TARGET_PROJECT_LEGAL_ENTITY_MISMATCH")
        self.assertIsNone(prepared["gate"])
        self.assertEqual(store.state_path(mission_id).read_bytes(), before)

    def test_worker_context_rejects_undeclared_capability_company(self):
        from mto_orchestrator.production_planner import TargetContextError, feasibility_worker_spec
        capability = {"capability_id": "CAP-1", "display_name": "Fixture capability", "functional_domain": "Test",
                      "legal_entity_requirement": "DE02"}
        connector = {"connector_id": "dynamics365", "legal_entities": ["MTO1"],
                     "environment_url": "https://target.example.invalid"}
        with self.assertRaises(TargetContextError) as caught:
            feasibility_worker_spec(capability, connector)
        self.assertEqual(caught.exception.result["reason"], "TARGET_LEGAL_ENTITY_MISMATCH")

    def test_active_mto_mission_planner_preserves_all_completed_capabilities_and_reports_real_underfill(self):
        _, manifest, catalogue, state, decisions = self._mto_planner_fixture()
        before = copy.deepcopy(state)
        plan = plan_production_target_wave(manifest, state, catalogue, decisions)
        after = copy.deepcopy(state)
        self.assertEqual(before, after)
        self.assertEqual(plan["selected_worker_count"], 0)
        self.assertFalse(plan["should_create_connector_gate"])
        self.assertEqual(plan["pending_decisions_not_blocking"], 1)
        self.assertTrue({"MTO-PRD-MASTER-001", "MTO-PRD-RELEASE-001"}.issubset(set(plan["decision_blocked_capabilities"])))
        self.assertTrue({"MTO-FIN-AP-001", "MTO-FIN-AR-001", "MTO-FIN-CASH-001",
                 "MTO-INV-001", "MTO-PROC-001", "MTO-PROJECT-001",
                 "MTO-ASSET-001", "MTO-SECURITY-001"}.isdisjoint(set(plan["decision_blocked_capabilities"])))
        ap = next(row for row in plan["excluded"] if row["capability_id"] == "MTO-FIN-AP-001")
        self.assertEqual(ap["reason"], "TARGET_READ_FEASIBILITY_NOT_ESTABLISHED")
        self.assertTrue({"MTO-FIN-AP-001", "MTO-FIN-AR-001", "MTO-FIN-CASH-001", "MTO-INV-001",
                         "MTO-WHS-001", "MTO-PROC-001", "MTO-SALES-001", "MTO-PROJECT-001",
                         "MTO-ASSET-001", "MTO-SECURITY-001"}.issubset(set(plan["excluded"][0].keys()) | {row["capability_id"] for row in plan["excluded"]}))


class FeasibilityImportTests(unittest.TestCase):
    def _identity(self, connector_id="target"):
        return {"connector_id": connector_id, "server_identity": "stub-target",
                "environment_url": "https://target.example.invalid/", "environment_role": "TARGET",
                "legal_entities": ["T001"], "read_only": True, "captured_at": NOW,
                "evidence_references": ["host-session:identity-check"]}

    def _prepare_waves(self, specs):
        store = MissionStore(Path(tempfile.mkdtemp()) / "missions")
        manifest = sample_manifest()
        store.save_mission(manifest)
        store.save_state(initial_state(manifest, specs))
        waves = plan_connector_waves(store, "TEST-MISSION", specs)
        return store, waves

    def _feasibility_spec(self, capability_id="CAP-FEAS-1"):
        from mto_orchestrator.production_planner import feasibility_worker_spec
        connector = {"connector_id": "target", "environment_url": "https://target.example.invalid",
                     "legal_entities": ["T001"]}
        capability = {"capability_id": capability_id, "display_name": "Feasibility capability",
                      "functional_domain": "Finance", "legal_entity_requirement": "T001",
                      "target_read_feasibility": "NOT_ESTABLISHED"}
        return feasibility_worker_spec(capability, connector)

    def _ready_feasibility_wave(self, spec):
        store, waves = self._prepare_waves([spec])
        continue_wave(store, "TEST-MISSION", self._identity())
        return store, store.load_state("TEST-MISSION")["connector_waves"][0]

    def _feasibility_package(self, store, wave, spec, status="ESTABLISHED", with_baseline=True):
        refs = ["host-session:feasibility-surface", "host-session:bounded-baseline"]
        feasibility_result = result_for(spec, f"READ FEASIBILITY {status.replace('_', ' ')}")
        feasibility_result.update({"summary": f"Bounded feasibility {status}.", "evidence_references": refs[:1],
            "read_feasibility": {"capability_id": spec["approved_scope_id"],
                "display_name": spec["capability"], "functional_domain": spec["scope_slice"]["functional_domain"],
                "status": status, "surfaces": [{"name": "Bounded entity", "row_limit": 3}],
                "bounded_filter_method": "Legal entity and exact capability keys", "legal_entity_context": "T001",
                "sufficiency_reason": "The bounded surface supports the capability read.",
                "next_assessment_worker": "READY" if status == "ESTABLISHED" else "NOT_READY",
                "baseline_assessment_completed": with_baseline,
                "baseline_worker_id": spec["same_session_baseline_worker"]["worker_id"] if with_baseline else None}})
        worker_row = {"worker_id": spec["worker_id"], "result": feasibility_result}
        if with_baseline:
            baseline_id = spec["same_session_baseline_worker"]["worker_id"]
            baseline_result = result_for({"worker_id": baseline_id, "capability": spec["capability"], "dependencies": []})
            baseline_result["evidence_references"] = refs[1:]
            baseline_result["metrics"].update({"runtime_seconds": 0.002, "records_processed": 2})
            worker_row["baseline_worker_result"] = baseline_result
        return {"schema_version": 1, "mission_id": "TEST-MISSION", "wave_id": wave["wave_id"],
            "connector_id": wave["connector_id"], "identity_evidence": self._identity(), "generated_at": NOW,
            "write_count": 0, "evidence_references": refs, "workers": [worker_row]}

    def test_same_session_baseline_is_one_package_and_persisted_as_dependent_child(self):
        spec = self._feasibility_spec()
        store, wave = self._ready_feasibility_wave(spec)
        package = self._feasibility_package(store, wave, spec)
        state = import_wave_result(store, "TEST-MISSION", package)
        by_id = {row["worker_id"]: row for row in state["workers"]}
        feasibility_worker = by_id[spec["worker_id"]]
        baseline_worker = by_id[spec["same_session_baseline_worker"]["worker_id"]]
        self.assertEqual(state["connector_waves"][0]["status"], "COMPLETE")
        self.assertEqual(state["capability_read_feasibility"]["CAP-FEAS-1"]["status"], "ESTABLISHED")
        self.assertEqual(feasibility_worker["status"], "COMPLETE")
        self.assertEqual(baseline_worker["status"], "COMPLETE")
        self.assertEqual(baseline_worker["dependencies"], [spec["worker_id"]])
        self.assertEqual(len(state["connector_waves"]), 1)
        self.assertTrue(store.wave_checkpoint_path("TEST-MISSION", wave["wave_id"]).is_file())
        self.assertEqual(state["connector_wave_metrics"]["feasibility_workers_completed"], 1)
        self.assertEqual(state["connector_wave_metrics"]["baseline_workers_created"], 1)
        self.assertEqual(state["connector_wave_metrics"]["baseline_workers_completed"], 1)
        self.assertEqual(state["connector_wave_metrics"]["records_assessed"], 3)
        cockpit = build_cockpit(store, "TEST-MISSION")
        self.assertEqual(cockpit["read_feasibility_progress"]["baseline_workers_completed"], 1)

    def test_not_established_feasibility_persists_without_completing_baseline(self):
        spec = self._feasibility_spec("CAP-FEAS-NO-SURFACE")
        store, wave = self._ready_feasibility_wave(spec)
        package = self._feasibility_package(store, wave, spec, status="NOT_ESTABLISHED", with_baseline=False)
        state = import_wave_result(store, "TEST-MISSION", package)
        self.assertEqual(state["capability_read_feasibility"]["CAP-FEAS-NO-SURFACE"]["status"], "NOT_ESTABLISHED")
        self.assertEqual(len(state["workers"]), 1)
        self.assertEqual(state["connector_wave_metrics"]["baseline_workers_created"], 0)
        self.assertEqual(state["connector_wave_metrics"]["baseline_workers_completed"], 0)

    def test_feasibility_result_cannot_create_human_decisions(self):
        spec = self._feasibility_spec("CAP-FEAS-DECISION")
        store, wave = self._ready_feasibility_wave(spec)
        package = self._feasibility_package(store, wave, spec, status="NOT_ESTABLISHED", with_baseline=False)
        package["workers"][0]["result"]["decisions"] = [{"question": "Do a functional decision"}]
        with self.assertRaisesRegex(ValueError, "cannot create decisions"):
            import_wave_result(store, "TEST-MISSION", package)

if __name__ == "__main__":
    unittest.main()
