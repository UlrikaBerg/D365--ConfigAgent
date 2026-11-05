"""Command-line interface for the read-only Phase 1 orchestrator MVP."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys

from .cockpit import build_cockpit, render_markdown, write_cockpit
from .context import load_trusted_context
from .connector_waves import (continue_wave, connector_action_text, import_wave_result,
                              load_wave_result, next_waiting_wave, plan_connector_waves)
from .demo import run_efficiency_demo, run_local_demo
from .intake import collect_intake
from .manifest import manifest_from_intake, validate_mission_readiness
from .production_planner import prepare_read_feasibility_wave
from .scheduler import run_mission
from .decisions import record_decision
from .decisions import aggregate_decisions
from .store import MissionStore, atomic_yaml, initial_state
from .workers import default_worker_definitions
from .yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STORE = Path(".orchestrator/missions")


def _mission_command(args) -> int:
    store = MissionStore(args.store)
    if args.command in {"new", "new-mission"}:
        context = load_trusted_context(ROOT)
        intake = collect_intake(trusted_context=context)
        if intake["selected_missions"] == ["resume"]:
            mission_id = intake.get("resume_mission_id")
            if not mission_id:
                raise ValueError("Mission ID is required to resume")
            state = run_mission(store, mission_id)
            print(f"Resumed {mission_id}: {state['status']}")
            return 0
        manifest = manifest_from_intake(intake, context, store.root)
        mission_path = store.save_mission(manifest)
        specs = default_worker_definitions(manifest)
        store.save_state(initial_state(manifest, specs))
        print(f"Mission created: {manifest['mission']['mission_id']}")
        print(f"Manifest: {mission_path}")
        print(f"Worker lanes initialized: {', '.join(spec['worker_id'] for spec in specs)}")
        unresolved = validate_mission_readiness(manifest)
        if unresolved:
            print("Readiness items (execution remains fail-closed):")
            for item in unresolved:
                print(f"- {item}")
        return 0

    if args.command == "validate":
        manifest = store.load_mission(args.mission_id)
        issues = validate_mission_readiness(manifest)
        print(f"Manifest schema: VALID ({manifest['schema_version']})")
        if issues:
            print("Readiness: UNRESOLVED")
            for item in issues:
                print(f"- {item}")
            return 1
        print("Readiness: RESOLVED")
        return 0

    if args.command in {"run", "resume"}:
        try:
            state = run_mission(store, args.mission_id)
        except KeyboardInterrupt:
            _set_mission_state(store, args.mission_id, "PAUSE")
            print("Mission paused safely; completed results and checkpoints retained.")
            return 130
        print(f"Mission {args.mission_id}: {state['status']}")
        print(render_markdown(build_cockpit(store, args.mission_id)))
        return 0

    if args.command == "cockpit":
        path = write_cockpit(store, args.mission_id)
        markdown = render_markdown(build_cockpit(store, args.mission_id))
        md_path = store.mission_dir(args.mission_id) / "cockpit.md"
        md_path.write_text(markdown, encoding="utf-8")
        print(markdown)
        print(f"Cockpit files: {path} and {md_path}")
        return 0

    if args.command == "plan-waves":
        waves = plan_connector_waves(store, args.mission_id)
        if not waves:
            print("No dependency-ready connector workers to queue.")
            return 0
        print(f"Connector waves planned: {len(waves)}")
        wave = next_waiting_wave(store.load_state(args.mission_id))
        if wave:
            print(connector_action_text(wave))
        return 0

    if args.command == "plan-feasibility-wave":
        prepared = prepare_read_feasibility_wave(ROOT, store, args.mission_id, args.limit)
        gate = prepared["gate"]
        if gate is None:
            print("No eligible NOT_ESTABLISHED IN feasibility work remains.")
            return 0
        print(gate["title"])
        print("\nEnable:\n" + gate["enable"])
        print("\nExpected:\n" + gate["expected"])
        print("\nFeasibility workers queued:\n" + str(gate["feasibility_workers_queued"]))
        print("\nCapabilities:")
        for capability in gate["capabilities"]:
            print("- " + capability)
        print("\nExpected user effort:\n" + gate["expected_user_effort"])
        print("\n" + gate["instruction"])
        print("\nNo live connector access has occurred. The wave remains human-gated.")
        return 0

    if args.command == "continue":
        identity_path = args.identity_evidence or (store.mission_dir(args.mission_id) / "session-identity.yaml")
        if not identity_path.is_file():
            raise ValueError(f"CONNECTOR WAVE RESULT PERSISTENCE BLOCKED: active host identity evidence is unavailable at {identity_path}")
        handoff = continue_wave(store, args.mission_id, load_yaml(identity_path))
        print(f"Verified connector wave handoff: {handoff['wave_id']}")
        print(f"Host batch: {store.handoff_path(args.mission_id, handoff['wave_id'])}")
        print("Super Agent host must execute the complete read-only batch and persist one wave result package.")
        return 0

    if args.command == "import-wave-result":
        package = load_wave_result(args.result_package)
        state = import_wave_result(store, args.mission_id, package)
        mission = store.load_mission(args.mission_id)
        results = [store.load_result(args.mission_id, row["result_reference"])
                   for row in state["workers"] if row.get("result_reference")]
        queue = aggregate_decisions(args.mission_id, results,
                                    int(mission["human_decision_budget"]["max_per_checkpoint"]))
        store.save_decisions(queue)
        state["pending_decisions"] = [item["decision_id"] for item in queue["items"] + queue.get("deferred_items", [])
                                      if item["status"] == "OPEN"]
        store.save_state(state)
        print(f"Wave checkpoint imported: {package['wave_id']}")
        print(f"Decision aggregation complete: {len(queue['items'])} capability-level decision(s) pending.")
        print(render_markdown(build_cockpit(store, args.mission_id)))
        pending = next_waiting_wave(state)
        if pending:
            print(connector_action_text(pending))
        return 0

    if args.command == "list":
        rows = store.list_missions()
        if not rows:
            print("No saved missions.")
        for row in rows:
            print(f"{row['mission']['mission_id']}\t{row['mission']['status']}\t{row['state_status']}\t{row['mission']['name']}")
        return 0

    if args.command in {"pause", "cancel"}:
        state = _set_mission_state(store, args.mission_id, "PAUSE" if args.command == "pause" else "CANCEL")
        print(f"Mission {args.mission_id}: {state['status']}")
        return 0

    if args.command == "resolve-decision":
        record_decision(store, args.mission_id, args.decision_id, args.status.upper(),
                        args.response, args.recorded_by)
        print(f"Decision {args.decision_id} recorded as {args.status.upper()}.")
        print("Attribution is unverified; this record is not an execution approval.")
        return 0

    if args.command == "demo":
        mission_id, mission_dir = run_local_demo(ROOT)
        demo_store = MissionStore(ROOT / ".orchestrator" / "demo-run" / "missions")
        path = write_cockpit(demo_store, mission_id)
        markdown = render_markdown(build_cockpit(demo_store, mission_id))
        md_path = demo_store.mission_dir(mission_id) / "cockpit.md"
        md_path.write_text(markdown, encoding="utf-8")
        print(markdown)
        print(f"Demo mission directory: {mission_dir}")
        print(f"Cockpit: {path}")
        return 0
    if args.command == "demo-efficiency":
        mission_id, cockpit_path = run_efficiency_demo(ROOT)
        print(f"Efficiency demo mission: {mission_id}")
        print(f"Cockpit: {cockpit_path}")
        return 0
    return 2


def _set_mission_state(store: MissionStore, mission_id: str, mode: str) -> dict:
    state = store.load_state(mission_id)
    manifest = store.load_mission(mission_id)
    now = datetime.now(timezone.utc).isoformat()
    if mode == "PAUSE":
        state["status"] = "PAUSED"
        state["cancellation"] = {"requested": True, "mode": "PAUSE", "requested_at": now}
        manifest["mission"]["status"] = "PAUSED"
        # Running is impossible after process restart for Phase 1; retain work as queued.
        for worker in state["workers"]:
            if worker["status"] == "RUNNING":
                worker["status"] = "QUEUED"
                worker["checkpoints"].append({"at": now, "state": "QUEUED", "detail": "recovered after safe pause"})
    else:
        state["status"] = "CANCELLED"
        state["cancellation"] = {"requested": True, "mode": "CANCEL", "requested_at": now}
        manifest["mission"]["status"] = "CANCELLED"
        for worker in state["workers"]:
            if worker["status"] in {"QUEUED", "READY_FOR_EXECUTION", "WAITING_FOR_DEPENDENCY"}:
                worker["status"] = "CANCELLED"
                worker["checkpoints"].append({"at": now, "state": "CANCELLED", "detail": "mission cancellation requested"})
            elif worker["status"] == "RUNNING":
                worker["status"] = "CANCELLED"
                worker["checkpoints"].append({"at": now, "state": "CANCELLED", "detail": "recovered after cancellation; Phase 1 has no writes"})
    store.save_mission(manifest)
    store.save_state(state)
    return state


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mto-orchestrator", description="Read-only-first Phase 1 orchestration MVP")
    parser.add_argument("--store", type=Path, default=DEFAULT_STORE, help="mission store directory (default: .orchestrator/missions)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("new", aliases=["new-mission"], help="run guided intake and persist a draft mission")
    validate = sub.add_parser("validate", help="validate a saved manifest and report readiness blockers")
    validate.add_argument("mission_id")
    run = sub.add_parser("run", help="run fixture/local-only read-only workers")
    run.add_argument("mission_id")
    resume = sub.add_parser("resume", help="resume unfinished workers without rerunning completed work")
    resume.add_argument("mission_id")
    cockpit = sub.add_parser("cockpit", help="render the capability-level cockpit")
    cockpit.add_argument("mission_id")
    plan = sub.add_parser("plan-waves", help="group eligible read-only workers into durable connector waves")
    plan.add_argument("mission_id")
    feasibility_plan = sub.add_parser("plan-feasibility-wave", help="select and persist one human-gated MTO TARGET read-feasibility wave")
    feasibility_plan.add_argument("mission_id")
    feasibility_plan.add_argument("--limit", type=int, default=12, help="maximum feasibility workers to select (default: 12)")
    cont = sub.add_parser("continue", help="verify host connector identity and prepare the active wave batch")
    cont.add_argument("mission_id")
    cont.add_argument("--identity-evidence", type=Path, help="host-produced active-session identity evidence; defaults to mission session-identity.yaml")
    imp = sub.add_parser("import-wave-result", help="validate/import one complete read-only wave result package")
    imp.add_argument("mission_id")
    imp.add_argument("result_package", type=Path)
    sub.add_parser("list", help="list saved missions")
    pause = sub.add_parser("pause", help="pause and preserve a mission")
    pause.add_argument("mission_id")
    cancel = sub.add_parser("cancel", help="cancel queued work while preserving evidence")
    cancel.add_argument("mission_id")
    decision = sub.add_parser("resolve-decision", help="record a local read-only decision response; grants no execution authority")
    decision.add_argument("mission_id")
    decision.add_argument("decision_id")
    decision.add_argument("--status", required=True, choices=["answered", "deferred"])
    decision.add_argument("--response", required=True)
    decision.add_argument("--recorded-by", required=True)
    sub.add_parser("demo", help="run the local MTO Phase 1 fixture demonstration")
    sub.add_parser("demo-efficiency", help="run the local AUTOMATION NOT ECONOMIC fixture demonstration")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _mission_command(args)
    except (ValueError, OSError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
