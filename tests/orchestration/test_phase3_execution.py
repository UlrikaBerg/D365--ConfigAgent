from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from mto_orchestrator.phase3_execution import (
    Phase3ContractError,
    build_action_batch,
    classify_economics,
    identity_fingerprint,
    persist_phase3_batch,
    preflight_batch,
    reconcile_batch,
    uneconomic_batch_result,
    validate_batch_approval,
)
from mto_orchestrator.store import MissionStore, initial_state
from mto_orchestrator.yamlio import load_yaml
from tests.orchestration.test_phase1 import sample_manifest, worker


NOW = datetime.now(timezone.utc).isoformat()


def identity():
    value = {
        "connector_id": "dynamics365",
        "server_identity": "dynamics365",
        "environment_url": "https://target.example.invalid/",
        "environment_role": "TARGET",
        "legal_entities": ["MTO1"],
    }
    value["identity_fingerprint"] = identity_fingerprint(value)
    return value


def actions(count=2):
    return [{
        "action_id": f"color-{index}",
        "operation": "CREATE",
        "entity_set": "ProductColors",
        "entity_type": "EcoResProductColorEntity",
        "scope_disposition": "IN_SCOPE",
        "natural_key": {"ColorId": f"Color{index}"},
        "payload": {"ColorId": f"Color{index}"},
        "readback_fields": ["ColorId"],
    } for index in range(count)]


def package(action_list=None, economics=None):
    target = identity()
    return build_action_batch(
        mission_id="TEST-MISSION",
        batch_id="COLOR-WAVE-001",
        scope_id="MTO-PRD-COLOR-001",
        capability="Product color foundation",
        target=target,
        execution_path="ODATA",
        mechanism_status="SUPPORTED",
        mechanism_evidence=["entity-specific-create-contract"],
        actions=action_list or actions(),
        prerequisites=[{"id": "language-available", "status": "SATISFIED"},
                   {"id": "approved-scope", "scope_id": "MTO-PRD-COLOR-001", "status": "SATISFIED"}],
        readback_strategy={"method": "exact natural-key queries", "reconcile": "all payload fields"},
        recovery={"non_destructive_plan": "On rejection, retain the authoritative error and stop; never retry automatically."},
        economics=economics or {"classification": "NOT YET MEASURABLE", "evidence": []},
        created_at=NOW,
    )


def observation(action_id, state, record=None):
    return {"action_id": action_id, "read_status": state, "record": record,
            "evidence_references": [f"read:{action_id}"]}


def preflight(pkg, observations):
    return preflight_batch(pkg, identity(), observations, captured_at=NOW)


def approval_for(pkg, pf):
    return {
        "schema_version": 1,
        "mission_id": pkg["mission_id"],
        "batch_id": pkg["batch_id"],
        "decision": "APPROVE",
        "approval_count": 1,
        "approval_reference": "approval:one-wave",
        "package_sha256": pkg["package_sha256"],
        "preflight_sha256": pf["preflight_sha256"],
        "target_identity_fingerprint": pkg["target"]["identity_fingerprint"],
        "approved_action_ids": list(pf["eligible_action_ids"]),
        "recorded_at": NOW,
    }


class Phase3ExecutionTests(unittest.TestCase):
    def test_batch_preflight_classifies_absent_identical_and_conflict(self):
        pkg = package(actions(3))
        pf = preflight(pkg, [
            observation("color-0", "ABSENT"),
            observation("color-1", "FOUND", {"ColorId": "Color1"}),
            observation("color-2", "FOUND", {"ColorId": "AnotherColor"}),
        ])
        states = {row["action_id"]: row["classification"] for row in pf["actions"]}
        self.assertEqual(states, {"color-0": "ABSENT", "color-1": "IDENTICAL", "color-2": "CONFLICT"})
        self.assertEqual(pf["eligible_action_ids"], ["color-0"])
        self.assertEqual(pf["exception_action_ids"], ["color-2"])

    def test_update_collision_requires_exact_expected_before_baseline(self):
        update_action = {
            "action_id": "update-color",
            "operation": "UPDATE",
            "entity_set": "ProductColors",
            "entity_type": "EcoResProductColorEntity",
            "scope_disposition": "IN_SCOPE",
            "natural_key": {"ColorId": "Black"},
            "expected_before": {"ColorId": "Black", "Name": "Old label"},
            "payload": {"ColorId": "Black", "Name": "New label"},
            "readback_fields": ["ColorId", "Name"],
        }
        pkg = package([update_action])
        pf = preflight(pkg, [observation("update-color", "FOUND", {"ColorId": "Black", "Name": "Old label"})])
        self.assertEqual(pf["actions"][0]["classification"], "UPDATE BASELINE MATCHED")
        self.assertEqual(pf["eligible_action_ids"], ["update-color"])
        incomplete = preflight(pkg, [observation("update-color", "FOUND", {"ColorId": "Black"})])
        self.assertEqual(incomplete["actions"][0]["classification"], "UNVERIFIABLE")
        conflict = preflight(pkg, [observation("update-color", "FOUND", {"ColorId": "Black", "Name": "Unexpected"})])
        self.assertEqual(conflict["actions"][0]["classification"], "CONFLICT")
        invalid_update = dict(update_action, expected_before=None)
        with self.assertRaisesRegex(Phase3ContractError, "expected-before baseline"):
            package([invalid_update])

    def test_action_dependencies_and_ids_are_bounded(self):
        actions_with_dependency = actions(2)
        actions_with_dependency[1]["dependencies"] = ["color-0"]
        pkg = package(actions_with_dependency)
        self.assertEqual(pkg["actions"][1]["dependencies"], ["color-0"])
        duplicate_ids = actions(2)
        duplicate_ids[1]["action_id"] = duplicate_ids[0]["action_id"]
        with self.assertRaisesRegex(Phase3ContractError, "Action IDs must be unique"):
            package(duplicate_ids)
        forward_dependency = actions(2)
        forward_dependency[0]["dependencies"] = ["color-1"]
        with self.assertRaisesRegex(Phase3ContractError, "dependencies must reference earlier"):
            package(forward_dependency)

    def test_one_approval_binds_exact_coherent_batch(self):
        pkg = package()
        pf = preflight(pkg, [observation("color-0", "ABSENT"), observation("color-1", "ABSENT")])
        approval = approval_for(pkg, pf)
        validate_batch_approval(pkg, pf, approval)
        altered = dict(approval, approved_action_ids=["color-0"])
        with self.assertRaisesRegex(Phase3ContractError, "exactly the collision-eligible"):
            validate_batch_approval(pkg, pf, altered)
        duplicated = dict(approval, approval_count=2)
        with self.assertRaises(ValueError):
            validate_batch_approval(pkg, pf, duplicated)

    def test_end_to_end_batch_lifecycle_uses_one_approval_and_persists_exact_result(self):
        pkg = package(actions(3))
        pf = preflight(pkg, [observation("color-0", "ABSENT"),
                             observation("color-1", "ABSENT"),
                             observation("color-2", "FOUND", {"ColorId": "Color2"})])
        approval = approval_for(pkg, pf)
        responses = [{"action_id": action_id, "response_status": "SUCCEEDED", "attempt_count": 1,
                      "retry_count": 0,
                      "attempted_payload": next(row["payload"] for row in pkg["actions"] if row["action_id"] == action_id)}
                     for action_id in pf["eligible_action_ids"]]
        readbacks = [{"action_id": row["action_id"], "status": "FOUND", "record": row["attempted_payload"]}
                     for row in responses]
        result = reconcile_batch(pkg, pf, approval, current_identity=identity(),
                                 responses=responses, readbacks=readbacks)
        self.assertEqual(result["approval_count"], 1)
        self.assertEqual(result["attempted_writes"], 2)
        self.assertEqual(result["write_count"], 2)
        self.assertEqual(result["exception_only_escalations"], [])

    def test_partial_batch_rejection_returns_only_exception_for_escalation(self):
        pkg = package()
        pf = preflight(pkg, [observation("color-0", "ABSENT"), observation("color-1", "ABSENT")])
        approval = approval_for(pkg, pf)
        responses = [
            {"action_id": "color-0", "response_status": "SUCCEEDED", "attempt_count": 1,
             "retry_count": 0, "attempted_payload": pkg["actions"][0]["payload"], "response": {"ok": True}},
            {"action_id": "color-1", "response_status": "REJECTED", "attempt_count": 1,
             "retry_count": 0, "attempted_payload": pkg["actions"][1]["payload"],
             "error": {"message": "Entity validation rejected the row"}},
        ]
        readbacks = [{"action_id": "color-0", "status": "FOUND", "record": {"ColorId": "Color0"}}]
        result = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=responses, readbacks=readbacks)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["write_count"], 1)
        self.assertEqual(result["affected_records"], 1)
        self.assertEqual(result["retry_count"], 0)
        self.assertEqual(result["exception_only_escalations"], ["color-1"])
        self.assertEqual(result["outcomes"][1]["reconciliation"], "WRITE REJECTED — CONTRACT LEARNING REQUIRED")

    def test_retry_attempt_is_rejected(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        approval = approval_for(pkg, pf)
        response = {"action_id": "color-0", "response_status": "SUCCEEDED", "attempt_count": 2,
                    "retry_count": 1, "attempted_payload": pkg["actions"][0]["payload"]}
        with self.assertRaisesRegex(Phase3ContractError, "retries are prohibited"):
            reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response], readbacks=[])

    def test_rejection_requires_authoritative_error_detail(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        approval = approval_for(pkg, pf)
        response = {"action_id": "color-0", "response_status": "REJECTED", "attempt_count": 1,
                    "retry_count": 0, "attempted_payload": pkg["actions"][0]["payload"], "error": {}}
        with self.assertRaisesRegex(Phase3ContractError, "authoritative error details"):
            reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response], readbacks=[])

    def test_success_requires_immediate_readback_and_exact_reconciliation(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        approval = approval_for(pkg, pf)
        response = {"action_id": "color-0", "response_status": "SUCCEEDED", "attempt_count": 1,
                    "retry_count": 0, "attempted_payload": pkg["actions"][0]["payload"]}
        mismatch = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
                                   readbacks=[{"action_id": "color-0", "status": "FOUND", "record": {"ColorId": "Other"}}])
        self.assertEqual(mismatch["outcomes"][0]["reconciliation"], "READBACK MISMATCH")
        self.assertEqual(mismatch["write_count"], 1)
        missing = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
                                  readbacks=[{"action_id": "color-0", "status": "NOT_FOUND"}])
        self.assertEqual(missing["outcomes"][0]["reconciliation"], "NOT FOUND AFTER CREATE")
        failed = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
                                 readbacks=[{"action_id": "color-0", "status": "FAILED", "error": "read failed"}])
        self.assertEqual(failed["outcomes"][0]["reconciliation"], "READBACK FAILED")
        self.assertEqual(failed["write_count"], 1)
        self.assertEqual(failed["affected_records"], 1)
        incomplete = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
            readbacks=[{"action_id": "color-0", "status": "FOUND", "record": {}}])
        self.assertEqual(incomplete["outcomes"][0]["reconciliation"], "READBACK FAILED")

    def test_ambiguous_transport_requires_bounded_readback_without_retry(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        approval = approval_for(pkg, pf)
        response = {"action_id": "color-0", "response_status": "AMBIGUOUS", "attempt_count": 1,
                    "retry_count": 0, "attempted_payload": pkg["actions"][0]["payload"]}
        missing = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
            readbacks=[{"action_id": "color-0", "status": "NOT_FOUND"}])
        self.assertEqual(missing["write_count"], 0)
        self.assertEqual(missing["unknown_write_outcome_action_ids"], ["color-0"])
        unresolved = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
            readbacks=[{"action_id": "color-0", "status": "FAILED"}])
        self.assertEqual(unresolved["unknown_write_outcome_action_ids"], ["color-0"])
        exact = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
            readbacks=[{"action_id": "color-0", "status": "FOUND", "record": pkg["actions"][0]["payload"]}])
        self.assertEqual(exact["outcomes"][0]["reconciliation"], "CREATE SUCCESS")
        self.assertEqual(exact["write_count"], 1)
        false_success = dict(response, response_status="SUCCEEDED")
        missing_readback = reconcile_batch(pkg, pf, approval, current_identity=identity(),
                                           responses=[false_success], readbacks=[])
        self.assertEqual(missing_readback["outcomes"][0]["reconciliation"], "READBACK FAILED")
        self.assertEqual(missing_readback["write_count"], 1)
        self.assertEqual(missing_readback["exception_only_escalations"], ["color-0"])

    def test_identical_key_requires_no_write_and_no_approval(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "FOUND", {"ColorId": "Color0"})])
        result = reconcile_batch(pkg, pf, None, current_identity=identity(), responses=[], readbacks=[])
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(result["outcomes"][0]["reconciliation"], "NO CHANGE REQUIRED")
        self.assertEqual(result["approval_count"], 0)
        self.assertEqual(result["write_count"], 0)

    def test_conflict_batch_is_blocked_without_approval_or_writes(self):
        pkg = package(actions(2))
        pf = preflight(pkg, [
            observation("color-0", "FOUND", {"ColorId": "Conflict-A"}),
            observation("color-1", "UNVERIFIABLE"),
        ])
        self.assertEqual(pf["eligible_action_ids"], [])
        self.assertEqual(pf["approval_count_required"], 0)
        result = reconcile_batch(pkg, pf, None, current_identity=identity(), responses=[], readbacks=[])
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["write_count"], 0)
        self.assertEqual(result["affected_records"], 0)
        self.assertEqual(result["exception_only_escalations"], ["color-0", "color-1"])

    def test_stale_target_identity_blocks_approval_or_result_acceptance(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        approval = approval_for(pkg, pf)
        stale = dict(identity(), environment_url="https://old-target.example.invalid/")
        stale["identity_fingerprint"] = identity_fingerprint(stale)
        with self.assertRaisesRegex(Phase3ContractError, "identity became stale"):
            reconcile_batch(pkg, pf, approval, current_identity=stale, responses=[], readbacks=[])

    def test_connector_id_mismatch_invalidates_dependent_package(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        changed = dict(identity(), connector_id="replacement-connector")
        changed["identity_fingerprint"] = identity_fingerprint(changed)
        with self.assertRaisesRegex(Phase3ContractError, "identity became stale"):
            reconcile_batch(pkg, pf, approval_for(pkg, pf), current_identity=changed,
                            responses=[], readbacks=[])

    def test_one_action_approval_does_not_authorize_another_action(self):
        pkg = package(actions(2))
        pf = preflight(pkg, [observation("color-0", "ABSENT"), observation("color-1", "ABSENT")])
        approval = approval_for(pkg, pf)
        approval["approved_action_ids"] = ["color-0"]
        with self.assertRaisesRegex(Phase3ContractError, "exactly the collision-eligible"):
            validate_batch_approval(pkg, pf, approval)
        self.assertEqual(approval["approved_action_ids"], ["color-0"])

    def test_rejection_is_preserved_as_exception_and_cannot_be_retried_or_revised_under_old_approval(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        approval = approval_for(pkg, pf)
        rejected = {"action_id": "color-0", "response_status": "REJECTED", "attempt_count": 1,
                    "retry_count": 0, "attempted_payload": pkg["actions"][0]["payload"],
                    "error": {"message": "Authoritative entity validation rejection"}}
        result = reconcile_batch(pkg, pf, approval, current_identity=identity(),
                                 responses=[rejected], readbacks=[])
        self.assertEqual(result["outcomes"][0]["response"]["error"], rejected["error"])
        self.assertEqual(result["outcomes"][0]["reconciliation"],
                         "WRITE REJECTED — CONTRACT LEARNING REQUIRED")
        self.assertEqual(result["retry_count"], 0)
        revised_actions = actions(1)
        revised_actions[0]["payload"]["Name"] = "Revised payload"
        revised_actions[0]["readback_fields"] = ["ColorId", "Name"]
        revised = package(revised_actions)
        revised_pf = preflight(revised, [observation("color-0", "ABSENT")])
        with self.assertRaisesRegex(Phase3ContractError, "immutable package fingerprint"):
            validate_batch_approval(revised, revised_pf, approval)

    def test_economics_and_ux_default(self):
        self.assertEqual(classify_economics(automated_effort=None, human_effort=None,
            likely_expert_manual_effort=None)["classification"], "NOT YET MEASURABLE")
        self.assertEqual(classify_economics(automated_effort=3, human_effort=1,
            likely_expert_manual_effort=2)["classification"], "AUTOMATION NOT ECONOMIC")
        with self.assertRaisesRegex(Phase3ContractError, "UX automation is prohibited"):
            classify_economics(automated_effort=1, human_effort=1,
                likely_expert_manual_effort=3, ux_automation=True)
        with self.assertRaisesRegex(Phase3ContractError, "UX automation is prohibited"):
            build_action_batch(mission_id="M", batch_id="B", scope_id="S", capability="C",
                target=identity(), execution_path="UX", mechanism_status="SUPPORTED",
                mechanism_evidence=["x"], actions=actions(1), prerequisites=[],
                readback_strategy={"method": "exact"}, recovery={"non_destructive_plan": "stop"},
                economics={"classification": "AUTOMATION ECONOMIC"})
        ux_actions = actions(1)
        ux_action_key = {"entity_set": ux_actions[0]["entity_set"], "natural_key": ux_actions[0]["natural_key"]}
        ux_action_id = "ProductColors:" + hashlib.sha256(
            json.dumps(ux_action_key, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")).encode()).hexdigest()[:12]
        ux_actions[0]["action_id"] = ux_action_id
        ux_package = build_action_batch(mission_id="M", batch_id="B-UX", scope_id="S", capability="C",
            target=identity(), execution_path="UX", mechanism_status="SUPPORTED",
            mechanism_evidence=["exception mechanism evidence"], actions=ux_actions,
            prerequisites=[{"id": "approved-scope", "scope_id": "S", "status": "SATISFIED"}],
            readback_strategy={"method": "exact"}, recovery={"non_destructive_plan": "stop"},
            economics={"classification": "AUTOMATION ECONOMIC"},
            ux_exception_approval={"status": "APPROVED", "approval_reference": "explicit-finanstant-ux-exception",
                                   "approved_action_ids": [ux_action_id]})
        self.assertEqual(ux_package["ux_automation"], "EXCEPTION_APPROVED")
        self.assertEqual(ux_package["execution_path"], "UX")
        invalid_ux_actions = actions(1)
        invalid_ux_actions[0]["operation"] = "DELETE"
        with self.assertRaisesRegex(Phase3ContractError, "DELETE and transaction"):
            build_action_batch(mission_id="M", batch_id="B-DELETE", scope_id="S", capability="C",
                target=identity(), execution_path="ODATA", mechanism_status="SUPPORTED",
                mechanism_evidence=["proof"], actions=invalid_ux_actions,
                prerequisites=[{"id": "approved-scope", "scope_id": "S", "status": "SATISFIED"}],
                readback_strategy={"method": "exact"}, recovery={"non_destructive_plan": "stop"},
                economics={"classification": "AUTOMATION ECONOMIC"})

    def test_uneconomic_batch_is_blocked_without_approval_or_writes(self):
        econ = classify_economics(automated_effort=5, human_effort=2,
                                  likely_expert_manual_effort=3)
        self.assertEqual(econ["classification"], "AUTOMATION NOT ECONOMIC")
        pkg = package(actions(2), economics=econ)
        result = uneconomic_batch_result(pkg, econ)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["approval_count"], 0)
        self.assertEqual(result["attempted_writes"], 0)
        self.assertEqual(result["write_count"], 0)
        self.assertEqual(result["retry_count"], 0)
        self.assertTrue(all(row["reconciliation"] == "AUTOMATION NOT ECONOMIC" for row in result["outcomes"]))

    def test_uneconomic_reconciliation_does_not_consume_approval_or_host_results(self):
        econ = classify_economics(automated_effort=5, human_effort=2,
                                  likely_expert_manual_effort=3)
        pkg = package(actions(1), economics=econ)
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        result = reconcile_batch(pkg, pf, None, current_identity=identity(),
                                 responses=[], readbacks=[], economics=econ)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["approval_count"], 0)
        self.assertEqual(result["attempted_writes"], 0)
        self.assertEqual(result["write_count"], 0)

    def test_package_fails_closed_without_proven_mechanism_or_resolved_prerequisites(self):
        with self.assertRaisesRegex(Phase3ContractError, "not proven"):
            build_action_batch(mission_id="M", batch_id="B", scope_id="S", capability="C",
                target=identity(), execution_path="ODATA", mechanism_status="NOT_ESTABLISHED",
                mechanism_evidence=[], actions=actions(1), prerequisites=[],
                readback_strategy={"method": "exact"}, recovery={"non_destructive_plan": "stop"},
                economics={"classification": "NOT YET MEASURABLE"})
        with self.assertRaisesRegex(Phase3ContractError, "Unresolved prerequisites"):
            build_action_batch(mission_id="M", batch_id="B", scope_id="S", capability="C",
                target=identity(), execution_path="ODATA", mechanism_status="SUPPORTED",
                mechanism_evidence=["proof"], actions=actions(1), prerequisites=[{"id": "x", "status": "UNRESOLVED"}],
                readback_strategy={"method": "exact"}, recovery={"non_destructive_plan": "stop"},
                economics={"classification": "NOT YET MEASURABLE"})

    def test_action_package_requires_recovery_consideration(self):
        with self.assertRaisesRegex(Phase3ContractError, "recovery plan"):
            build_action_batch(mission_id="M", batch_id="B", scope_id="S", capability="C",
                target=identity(), execution_path="ODATA", mechanism_status="SUPPORTED",
                mechanism_evidence=["proof"], actions=actions(1), prerequisites=[],
                readback_strategy={"method": "exact"}, recovery={},
                economics={"classification": "AUTOMATION ECONOMIC"})

    def test_batch_persistence_is_append_only_and_preserves_prior_vertical_slice_history(self):
        with tempfile.TemporaryDirectory() as temp:
            store = MissionStore(Path(temp) / "missions")
            manifest = sample_manifest("TEST-MISSION")
            store.save_mission(manifest)
            state = initial_state(manifest, [worker("historic-worker")])
            state["phase3_preflight"] = {
                "status": "VERTICAL_SLICE_COMPLETE",
                "write_count": 1,
                "attempt1_exception_reference": "Projects/MTO-Demo/Output/Exceptions/MTO-ORCH025-ST-CREATE-REJECTED.yaml",
                "attempt2_result_reference": "results/target-st-create-attempt-002-attempt-01.yaml",
                "history": ["st-attempt-1-rejected", "st-attempt-2-success"],
            }
            store.save_state(state)
            history = dict(store.load_state("TEST-MISSION")["phase3_preflight"])
            historic_attempt1 = store.results_dir("TEST-MISSION") / "st-attempt-01.yaml"
            historic_attempt2 = store.results_dir("TEST-MISSION") / "st-attempt-02.yaml"
            historic_attempt1.parent.mkdir(parents=True, exist_ok=True)
            historic_attempt1.write_text("historical: attempt-1-rejected\n", encoding="utf-8")
            historic_attempt2.write_text("historical: attempt-2-success\n", encoding="utf-8")
            historic_bytes = (historic_attempt1.read_bytes(), historic_attempt2.read_bytes())
            pkg = package(actions(1))
            pf = preflight(pkg, [observation("color-0", "ABSENT")])
            approval = approval_for(pkg, pf)
            response = {"action_id": "color-0", "response_status": "SUCCEEDED", "attempt_count": 1,
                        "retry_count": 0, "attempted_payload": pkg["actions"][0]["payload"]}
            result = reconcile_batch(pkg, pf, approval, current_identity=identity(), responses=[response],
                readbacks=[{"action_id": "color-0", "status": "FOUND", "record": pkg["actions"][0]["payload"]}])
            persisted = persist_phase3_batch(store, "TEST-MISSION", pkg, preflight=pf, approval=approval, result=result)
            self.assertEqual(persisted["aggregate"]["write_count"], 1)
            self.assertEqual(persisted["aggregate"]["affected_records"], 1)
            self.assertEqual(persisted["aggregate"]["attempted_writes"], 1)
            reloaded = store.load_state("TEST-MISSION")
            self.assertEqual(reloaded["phase3_preflight"], history)
            self.assertEqual(reloaded["write_count"], 0)  # legacy read-only/Phase 2 root counter stays zero
            self.assertEqual((historic_attempt1.read_bytes(), historic_attempt2.read_bytes()), historic_bytes)
            self.assertEqual(len(reloaded["workers"]), 1)
            self.assertEqual(persisted["batches"][0]["lifecycle_status"], "COMPLETE")
            result_path = store.mission_dir("TEST-MISSION") / "phase3-batches" / pkg["batch_id"] / "execution-result.yaml"
            self.assertEqual(load_yaml(result_path)["outcomes"][0]["reconciliation"], "CREATE SUCCESS")
            completed_evidence = result_path.read_bytes()
            cancelled_state = store.load_state("TEST-MISSION")
            cancelled_state["status"] = "CANCELLED"
            cancelled_state["cancellation"] = {"requested": True, "mode": "CANCEL"}
            store.save_state(cancelled_state)
            self.assertEqual(result_path.read_bytes(), completed_evidence)
            before_retry = (store.state_path("TEST-MISSION").read_bytes(),
                            (store.mission_dir("TEST-MISSION") / "phase3-batches" / pkg["batch_id"] / "execution-result.yaml").read_bytes())
            with self.assertRaisesRegex(Phase3ContractError, "Refusing to overwrite conflicting historical"):
                altered_result = dict(result, status="PARTIAL")
                persist_phase3_batch(store, "TEST-MISSION", pkg, preflight=pf, approval=approval, result=altered_result)
            with self.assertRaisesRegex(Phase3ContractError, "cannot move backwards"):
                persist_phase3_batch(store, "TEST-MISSION", pkg, preflight=pf, approval=approval)
            forged_result = dict(result)
            forged_result["outcomes"] = [dict(result["outcomes"][0], reconciliation="NO CHANGE REQUIRED",
                                                write_count=0, affected_records=0)]
            forged_result["write_count"] = 0
            forged_result["affected_records"] = 0
            with tempfile.TemporaryDirectory() as second_temp:
                second_store = MissionStore(Path(second_temp) / "missions")
                second_store.save_mission(manifest)
                second_store.save_state(initial_state(manifest, [worker("fresh-worker")]))
                with self.assertRaisesRegex(Phase3ContractError, "does not reconcile to package"):
                    persist_phase3_batch(second_store, "TEST-MISSION", pkg, preflight=pf,
                                         approval=approval, result=forged_result)
            self.assertEqual(before_retry[0], store.state_path("TEST-MISSION").read_bytes())
            self.assertEqual(before_retry[1], (store.mission_dir("TEST-MISSION") / "phase3-batches" / pkg["batch_id"] / "execution-result.yaml").read_bytes())
    def test_approval_and_preflight_expire_or_cannot_be_rebound(self):
        pkg = package(actions(1))
        pf = preflight(pkg, [observation("color-0", "ABSENT")])
        approval = approval_for(pkg, pf)
        stale_preflight = dict(pf, captured_at="2000-01-01T00:00:00+00:00")
        stale_preflight["preflight_sha256"] = __import__("hashlib").sha256(
            __import__("json").dumps({k: v for k, v in stale_preflight.items() if k != "preflight_sha256"}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        stale_approval = dict(approval, preflight_sha256=stale_preflight["preflight_sha256"])
        with self.assertRaisesRegex(Phase3ContractError, "stale or future-dated"):
            validate_batch_approval(pkg, stale_preflight, stale_approval)


if __name__ == "__main__":
    unittest.main()
