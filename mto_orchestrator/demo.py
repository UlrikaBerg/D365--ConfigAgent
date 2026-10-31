"""Local-only Phase 1 demonstration using the persisted MTO migration fixture."""
from __future__ import annotations

from pathlib import Path

from .context import load_trusted_context
from .intake import collect_intake
from .manifest import manifest_from_intake
from .scheduler import run_mission
from .store import MissionStore, initial_state
from .workers import demo_worker_definitions, read_mto_fixture


SCRIPTED_INTAKE_ANSWERS = [
    "2,5",                         # Azure DevOps plus environment comparison
    "partial",                     # target maturity
    "read_only",                   # no target writes in Phase 1
    "none",                        # no approvals for a local read-only demo
    "no",                          # no source connector needed
    "UNRESOLVED",                  # ADO URL is not persisted; no URL is invented
    "",                             # Area Path not required
    "existing project BPC reference",  # known project BPC
    "existing Configuration deliverables",  # bounded existing records
    "MTO Scope fields",            # existing approved scope source
    "read, query",                 # permitted demo actions
    "no",                          # no process customization
    "direct Finanstant decision", # scope authority
    "current MTO-Demo scope and supplied GL summary",
    "approved",                    # explicit human scope approval assertion for local fixture demo
    "classification from approved evidence",
    "readiness recommendations only",
    "scope changes, material design, destructive changes",
    "prohibited",
    "stop_on_conflict",
    "1", "0.2", "0.2", "UNRESOLVED",
]


def run_local_demo(repository_root: Path, output_fn=print) -> tuple[str, str]:
    root = Path(repository_root).resolve()
    context = load_trusted_context(root)
    store = MissionStore(root / ".orchestrator" / "demo-run" / "missions")
    scripted_answers = iter(SCRIPTED_INTAKE_ANSWERS)

    def scripted_input(prompt: str) -> str:
        output_fn(prompt)
        try:
            return next(scripted_answers)
        except StopIteration as exc:
            raise RuntimeError("Scripted demo intake answers exhausted") from exc

    intake = collect_intake(input_fn=scripted_input, output_fn=output_fn, trusted_context=context)
    manifest = manifest_from_intake(intake, context, store.root)
    store.save_mission(manifest)
    specs = demo_worker_definitions()
    store.save_state(initial_state(manifest, specs))
    mission_id = manifest["mission"]["mission_id"]
    fixture = read_mto_fixture()

    output_fn(f"\nCreated local fixture mission {mission_id}; no live MCP or ADO calls.")
    output_fn("Running first checkpoint: two independent fixture workers in parallel; dependent summary held.")
    run_mission(store, mission_id, fixture=fixture, worker_definitions=specs,
                max_workers=2, max_batches=1)

    output_fn("Simulating process/repository restart; reloading mission and durable worker state.")
    resumed_store = MissionStore(store.root)
    state_before = resumed_store.load_state(mission_id)
    completed_before = [w["worker_id"] for w in state_before["workers"] if w["status"] == "COMPLETE"]
    output_fn("Completed workers retained: " + (", ".join(completed_before) if completed_before else "none"))
    run_mission(resumed_store, mission_id, fixture=fixture, worker_definitions=specs,
                max_workers=2)
    state_after = resumed_store.load_state(mission_id)
    completed_after = [w["worker_id"] for w in state_after["workers"] if w["status"] == "COMPLETE"]
    if not set(completed_before).issubset(completed_after):
        raise RuntimeError("Resume lost a previously completed worker result")
    output_fn("Resumed run finished; previous completed worker results were not rerun.")
    return mission_id, str(resumed_store.mission_dir(mission_id))


def run_efficiency_demo(repository_root: Path, output_fn=print) -> tuple[str, str]:
    """Show the configured uneconomic stop using a local deterministic fixture."""
    from datetime import datetime, timezone
    from .cockpit import build_cockpit, render_markdown, write_cockpit
    from .decisions import aggregate_decisions
    from .schema import validate_document

    root = Path(repository_root).resolve()
    context = load_trusted_context(root)
    store = MissionStore(root / ".orchestrator" / "demo-run" / "efficiency-missions")
    now = datetime.now(timezone.utc).isoformat()
    mission_id = "EFFICIENCY-DEMO-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    manifest = {
        "schema_version": 1,
        "mission": {"mission_id": mission_id, "name": "Efficiency stop demonstration",
                    "project_id": context["project_id"], "selected_missions": ["compare_environments"],
                    "outcomes": ["Demonstrate automatic stop before uneconomic work"],
                    "status": "DRAFT", "created_at": now, "created_by": None,
                    "requested_target_boundary": "READ_ONLY"},
        "connectors": [],
        "azure_devops": {"enabled": False, "organization": None, "organization_url": None,
                         "project": None, "area_paths": [], "bpc_reference": None,
                         "deliverable_sources": [], "permitted_actions": [],
                         "process_customization": {"selected": False, "permission_preflight": "NOT_REQUIRED"}},
        "scope": {"authority": "HUMAN",
                  "sources": [{"type": "fixture demonstration", "reference": "mto-demo-phase1.yaml", "precedence": 1}],
                  "direct_finanstant_decisions": [], "unresolved_scope": "RESOLVED", "approval_status": "APPROVED"},
        "unresolved_values": [], "files_and_folders": [],
        "legal_entities": {"target": [], "source": []},
        "data_policy": {"copy_mode": "NONE", "recipes": [], "included_domains": [],
                        "excluded_domains": ["transactions"], "transactions_allowed": False},
        "decision_authority": {"agent_may_derive": [], "agent_may_recommend": [],
                                "human_approval_required": [], "destructive_change": "PROHIBITED",
                                "collision_policy": "STOP_ON_CONFLICT"},
        "permitted_actions": [], "required_approvals": [],
        "operating_rules": {"optional_setup_without_scenario": "SCENARIO NOT INSTANTIATED",
                             "unreadable_form_without_required_setting": "NON-BLOCKING",
                             "source_is_golden_copy": False, "write_call_is_completion": False},
        "parallel_execution": {"enabled": True, "max_workers": 2,
                                "concurrency_groups": ["fixture_read_only"], "max_retries": 1},
        "human_decision_budget": {"max_per_checkpoint": 5, "aggregate_by_capability": True},
        "efficiency": {"manual_effort_estimate": {"value": 1.0, "unit": "hours", "confidence": "FIXTURE"},
                       "automated_effort_estimate": {"value": 2.0, "unit": "hours", "confidence": "FIXTURE"},
                       "human_intervention_estimate": {"value": 1.0, "unit": "hours", "confidence": "FIXTURE"},
                       "materiality_threshold": 1.0, "stop_result": "AUTOMATION NOT ECONOMIC"},
        "resume": {"state_uri": f"{mission_id}/state.yaml", "last_checkpoint": None,
                   "state_version": 1, "resumable": True},
    }
    validate_document("mission", manifest)
    store.save_mission(manifest)
    spec = {"worker_id": "uneconomic-fixture-lane", "worker_type": "efficiency_demo",
            "capability": "Fixture workstream with intentionally uneconomic estimates", "mode": "READ_ONLY",
            "dependencies": [], "connector_requirements": [], "permitted_actions": ["fixture.read_only"],
            "stop_conditions": ["automation effort exceeds configured threshold"],
            "output_contract": "worker-result.schema.yaml", "fixture_only": True,
            "estimated_manual_effort": 1.0, "estimated_automated_effort": 2.0,
            "estimated_human_effort": 1.0, "materiality_threshold": 1.0}
    store.save_state(initial_state(manifest, [spec]))

    def forbidden_handler(_spec, _mission, _fixture):
        raise AssertionError("Uneconomic work must be parked before the worker handler runs")

    state = run_mission(store, mission_id, fixture=None, worker_definitions=[spec], handler=forbidden_handler)
    result = store.load_result(mission_id, state["workers"][0]["result_reference"])
    if result["classification"] != "AUTOMATION NOT ECONOMIC" or state["workers"][0]["status"] != "PARKED":
        raise RuntimeError("Efficiency stop demonstration did not park the workstream")
    queue = aggregate_decisions(mission_id, [result])
    store.save_decisions(queue)
    cockpit_path = write_cockpit(store, mission_id)
    markdown = render_markdown(build_cockpit(store, mission_id))
    (store.mission_dir(mission_id) / "cockpit.md").write_text(markdown, encoding="utf-8")
    output_fn("Efficiency fixture: manual=1.0h; automated=2.0h; human=1.0h; threshold=1.0x.")
    output_fn("Result: AUTOMATION NOT ECONOMIC; worker parked before execution; independent lanes are not cancelled.")
    return mission_id, str(cockpit_path)
