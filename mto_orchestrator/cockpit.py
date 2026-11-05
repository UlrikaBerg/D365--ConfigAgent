"""Capability-level Markdown and structured cockpit rendering."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from .schema import validate_document
from .connector_waves import automation_economics, connector_action_text, next_waiting_wave
from .store import MissionStore
from .yamlio import dump_yaml, load_yaml


def build_cockpit(store: MissionStore, mission_id: str) -> dict:
    mission = store.load_mission(mission_id)
    state = store.load_state(mission_id)
    results = []
    for worker in state["workers"]:
        ref = worker.get("result_reference")
        if ref:
            results.append(store.load_result(mission_id, ref))
    classifications = Counter(result["classification"] for result in results)
    total = len(state["workers"])
    # Progress counts terminal dispositions as processed, including parked or
    # failed work; the worker-state breakdown retains the distinction.
    complete = sum(1 for worker in state["workers"]
                   if worker["status"] in {"COMPLETE", "PARKED", "FAILED", "CANCELLED"})
    percent = round(100 * complete / total) if total else 100
    counts = Counter(worker["status"] for worker in state["workers"])
    queue_path = store.decisions_path(mission_id)
    decisions = store.load_decisions(mission_id)["items"] if queue_path.is_file() else []
    warnings = [result["summary"] for result in results if result["classification"] == "AUTOMATION NOT ECONOMIC"]
    blockers = [result["summary"] for result in results if result["classification"] == "EVIDENCE / INTERFACE GAP — BLOCKING"]
    validation = [result["summary"] for result in results if result["lifecycle_status"] == "VALIDATING"]
    feasibility = state.get("capability_read_feasibility", {})
    catalogue = []
    catalogue_ref = mission.get("scope", {}).get("capability_catalogue_reference")
    if catalogue_ref:
        root = Path(__file__).resolve().parents[1]
        catalogue_path = (root / catalogue_ref).resolve(strict=True)
        if catalogue_path.is_relative_to(root):
            catalogue = load_yaml(catalogue_path).get("capabilities", [])
    snapshots = {row.get("capability_id"): row for row in state.get("capability_catalogue_snapshot", [])}
    in_scope_catalogue = [row for row in catalogue if row.get("scope_state") == "IN"]
    feasibility_counts = Counter(
        feasibility.get(row["capability_id"], {}).get("status",
            snapshots.get(row["capability_id"], {}).get("target_read_feasibility", row.get("target_read_feasibility")))
        for row in in_scope_catalogue)
    completed_scope_ids = {row["capability_id"] for row in in_scope_catalogue if row.get("preserved_completion") is True}
    completed_scope_ids.update(worker.get("spec", {}).get("approved_scope_id") for worker in state["workers"]
        if worker.get("status") == "COMPLETE" and worker.get("evidence_status") != "STALE" and
        worker.get("spec", {}).get("worker_type") != "target_read_feasibility_assessment" and
        worker.get("spec", {}).get("approved_scope_id"))
    baseline_results = [result for result in results
                        if result.get("worker_id", "").startswith("target-baseline-")]
    baseline_classifications = Counter(result.get("classification") for result in baseline_results)
    last_wave = state.get("connector_wave_metrics", {}).get("last_wave", {})
    evidence_gaps = sum(1 for result in baseline_results
                        if str(result.get("classification", "")).startswith("EVIDENCE / INTERFACE GAP"))
    cockpit = {
        "schema_version": 1,
        "mission_id": mission_id,
        "mission_name": mission["mission"]["name"],
        "mission_status": state["status"],
        "overall_progress": {"complete": complete, "total": total, "percent": percent},
        "workers": {
            "running": counts["RUNNING"], "waiting": counts["WAITING_FOR_DEPENDENCY"] + counts["WAITING_FOR_FINANSTANT"] + counts["WAITING_FOR_CONNECTOR"],
            "completed": counts["COMPLETE"], "parked": counts["PARKED"],
            "failed": counts["FAILED"], "cancelled": counts["CANCELLED"],
        },
        "classifications": {
            "baseline_acceptable": classifications["BASELINE ACCEPTABLE"],
            "scenario_not_instantiated": classifications["SCENARIO NOT INSTANTIATED"],
            "configuration_gaps": classifications["CLEAR CONFIGURATION GAP"],
            "blocking_evidence_gaps": classifications["EVIDENCE / INTERFACE GAP — BLOCKING"],
            "non_blocking_evidence_gaps": classifications["EVIDENCE / INTERFACE GAP — NON-BLOCKING"],
            "automation_not_economic": classifications["AUTOMATION NOT ECONOMIC"],
        },
        "safe_changes_ready": [],
        "executing_changes": [],
        "validation_outcomes": validation,
        "technical_blockers": blockers,
        "decisions": decisions,
        "warnings": warnings,
        "next_connector_action": connector_action_text(next_waiting_wave(state)) if next_waiting_wave(state) else None,
        "next_engineering_action": state.get("next_engineering_action"),
        "next_engineering_action_scope": state.get("next_engineering_action_scope"),
        "phase3_preflight": state.get("phase3_preflight", {}),
        "phase3_execution": state.get("phase3_execution"),
        "connector_waves": [{"wave_id": wave["wave_id"], "connector_id": wave["connector_id"],
                     "status": wave["status"], "workers": len(wave["queued_worker_ids"]),
                     "capabilities": wave["capabilities"], "priority": wave["priority"]}
                    for wave in state.get("connector_waves", [])],
        "connector_wave_metrics": _wave_metrics(state),
        "stale_evidence": [{"worker_id": worker["worker_id"],
                    "connector_id": worker.get("connector_provenance", {}).get("connector_id"),
                    "stale_result_reference": worker.get("stale_result_reference"),
                    "status": worker.get("evidence_status")}
                   for worker in state["workers"] if worker.get("evidence_status") == "STALE"],
        "read_feasibility_progress": {
            "in_scope_capabilities": len(in_scope_catalogue) or sum(1 for worker in state["workers"]
                                          if worker.get("spec", {}).get("approved_scope_id")),
            "completed_capabilities": len(completed_scope_ids),
            "established": feasibility_counts["ESTABLISHED"],
            "partial": feasibility_counts["PARTIAL"],
            "not_established": feasibility_counts["NOT_ESTABLISHED"],
            "baseline_workers_created": int(state.get("connector_wave_metrics", {}).get("baseline_workers_created", 0)),
            "baseline_workers_completed": int(state.get("connector_wave_metrics", {}).get("baseline_workers_completed", 0)),
            "baseline_acceptable": baseline_classifications["BASELINE ACCEPTABLE"],
            "scenario_not_instantiated": baseline_classifications["SCENARIO NOT INSTANTIATED"],
            "scenarios_parked": baseline_classifications["SCENARIO NOT INSTANTIATED"],
            "configuration_gaps": baseline_classifications["CLEAR CONFIGURATION GAP"],
            "decisions_required": baseline_classifications["FINANSTANT DECISION REQUIRED"],
            "evidence_gaps": evidence_gaps,
            "reference_workers_queued": len(state.get("reference_workers_queued", [])),
            "feasibility_workers_queued": int(state.get("connector_wave_metrics", {}).get("feasibility_workers_queued", 0)),
            "feasibility_workers_completed": int(state.get("connector_wave_metrics", {}).get("feasibility_workers_completed", 0)),
            "total_workers_completed": counts["COMPLETE"],
            "decisions_visible": len(decisions),
            "next_human_action": state.get("next_engineering_action") or _next_human_action(
                state, feasibility_counts, baseline_classifications,
                len(decisions), len(state.get("reference_workers_queued", []))),
            "last_wave_workers_per_connector_switch": last_wave.get("workers_per_connector_switch", 0),
            "last_wave_user_actions_per_capability": last_wave.get("user_actions_per_capability", 0),
            "last_wave_connector_switches": last_wave.get("connector_switches", 0),
            "last_wave_user_actions": last_wave.get("user_actions", 0),
            "configuration_gaps_found": last_wave.get("configuration_gaps_found", 0),
            "decisions_generated": last_wave.get("decisions_generated", 0),
        },
        "drill_down": [
            {"worker_id": worker["worker_id"], "status": worker["status"], "result_reference": worker.get("result_reference")}
            for worker in state["workers"]
        ],
    }
    validate_document("cockpit", cockpit)
    return cockpit


def _next_human_action(state: dict, feasibility_counts: Counter,
                       baseline_classifications: Counter, visible_decisions: int,
                       reference_workers: int) -> str:
    metrics = state.get("connector_wave_metrics", {})
    if automation_economics(metrics, int(metrics.get("capabilities_assessed", 0))) == "AUTOMATION NOT ECONOMIC":
        return "AUTOMATION NOT ECONOMIC"
    if reference_workers:
        return "ENABLE CMP REFERENCE WAVE"
    if feasibility_counts["NOT_ESTABLISHED"] or feasibility_counts["PARTIAL"]:
        return "CONTINUE TARGET FEASIBILITY WAVE"
    if visible_decisions:
        return "FINANSTANT DECISION GATE"
    if baseline_classifications["CLEAR CONFIGURATION GAP"]:
        return "TARGET CONFIGURATION GAPS READY FOR PHASE 3 PLANNING"
    return "TARGET CONFIGURATION GAPS READY FOR PHASE 3 PLANNING"


def _wave_metrics(state: dict) -> dict:
    metrics = state.get("connector_wave_metrics", {})
    switches = int(metrics.get("mcp_switches_requested", 0))
    workers = int(metrics.get("workers_batched", 0))
    capabilities = int(metrics.get("capabilities_assessed", 0))
    actions = int(metrics.get("user_interventions", 0))
    return {**metrics,
            "workers_per_connector_switch": round(workers / switches, 2) if switches else 0.0,
            "user_actions_per_capability": round(actions / capabilities, 2) if capabilities else 0.0,
            "economic_warning": automation_economics(metrics, capabilities)}


def render_markdown(cockpit: dict) -> str:
    validate_document("cockpit", cockpit)
    lines = [
        f"# Mission cockpit — {cockpit['mission_name']}",
        "",
        f"- Mission ID: `{cockpit['mission_id']}`",
        f"- Status: **{cockpit['mission_status']}**",
        f"- Progress: {cockpit['overall_progress']['complete']}/{cockpit['overall_progress']['total']} ({cockpit['overall_progress']['percent']}%)",
        "",
        "## Workers",
    ]
    if cockpit.get("next_connector_action"):
        lines.extend(["", "## Next connector action", "```text", cockpit["next_connector_action"], "```"])
    if cockpit.get("next_engineering_action"):
        lines.extend(["", "## Next engineering action",
                      f"- {cockpit['next_engineering_action']}",
                      f"- Scope: {cockpit.get('next_engineering_action_scope') or 'Not specified'}"])
        preflight = cockpit.get("phase3_preflight", {})
        if preflight:
            lines.append(f"- Phase 3 preflight write count: {preflight.get('write_count', 'NOT RECORDED')}")
            for worker in preflight.get("workers", []):
                lines.append(f"- {worker.get('worker_id')}: {worker.get('status')} / {worker.get('execution_readiness')}")
    phase3 = cockpit.get("phase3_execution", {})
    if phase3:
        aggregate = phase3.get("aggregate", {})
        lines.extend(["", "## Phase 3 controlled execution",
                      f"- UX automation: {phase3.get('ux_automation', 'PROHIBITED')}",
                      f"- Batches: {aggregate.get('batch_count', 0)}",
                      f"- Attempted writes / successful writes / affected records / retries: "
                      f"{aggregate.get('attempted_writes', 0)} / {aggregate.get('write_count', 0)} / "
                      f"{aggregate.get('affected_records', 0)} / {aggregate.get('retry_count', 0)}"])
        for batch in phase3.get("batches", []):
            lines.append(f"- {batch.get('batch_id')}: {batch.get('status')} — writes {batch.get('write_count', 0)}, "
                         f"records {batch.get('affected_records', 0)}, exceptions {len(batch.get('exception_action_ids', []))}")
    stale = cockpit.get("stale_evidence", [])
    if stale:
        lines.extend(["", "## Stale connector evidence"])
        for item in stale:
            lines.append(f"- {item['worker_id']} ({item.get('connector_id') or 'connector'}) — reassessment queued; prior result retained at {item.get('stale_result_reference') or 'history'}")
    wave_metrics = cockpit.get("connector_wave_metrics", {})
    if wave_metrics:
        lines.extend(["", "## Connector-wave efficiency",
                      f"- MCP switches requested: {wave_metrics.get('mcp_switches_requested', 0)}",
                      f"- Workers per connector switch: {wave_metrics.get('workers_per_connector_switch', 0)}",
                      f"- User actions per capability: {wave_metrics.get('user_actions_per_capability', 0)}"])
        if wave_metrics.get("economic_warning"):
            lines.append(f"- {wave_metrics['economic_warning']}")
    feasibility = cockpit.get("read_feasibility_progress", {})
    if feasibility:
        lines.extend(["", "## MTO read-feasibility progress",
                      f"- IN capabilities tracked: {feasibility.get('in_scope_capabilities', 0)}",
                      f"- Completed capabilities: {feasibility.get('completed_capabilities', 0)}",
                      f"- Read feasibility established / partial / not established: {feasibility.get('established', 0)} / {feasibility.get('partial', 0)} / {feasibility.get('not_established', 0)}",
                      f"- Feasibility workers queued / completed: {feasibility.get('feasibility_workers_queued', 0)} / {feasibility.get('feasibility_workers_completed', 0)}",
                      f"- Connector switches / user actions (last wave): {feasibility.get('last_wave_connector_switches', 0)} / {feasibility.get('last_wave_user_actions', 0)}",
                      f"- Workers per connector switch (last wave): {feasibility.get('last_wave_workers_per_connector_switch', 0)}",
                      f"- User actions per capability (last wave): {feasibility.get('last_wave_user_actions_per_capability', 0)}",
                      f"- Same-session baseline workers created / completed: {feasibility.get('baseline_workers_created', 0)} / {feasibility.get('baseline_workers_completed', 0)}",
                      f"- Baseline outcomes — acceptable / scenario not instantiated / gaps / decisions / evidence gaps: {feasibility.get('baseline_acceptable', 0)} / {feasibility.get('scenario_not_instantiated', 0)} / {feasibility.get('configuration_gaps', 0)} / {feasibility.get('decisions_required', 0)} / {feasibility.get('evidence_gaps', 0)}",
                      f"- Configuration gaps found / decisions generated (last wave): {feasibility.get('configuration_gaps_found', 0)} / {feasibility.get('decisions_generated', 0)}",
                      f"- Reference workers queued: {feasibility.get('reference_workers_queued', 0)}",
                      f"- Completed workers: {feasibility.get('total_workers_completed', 0)}",
                      f"- Visible decisions: {feasibility.get('decisions_visible', 0)}",
                      f"- Next human action: {feasibility.get('next_human_action', 'NOT DETERMINED')}"])
    for key, value in cockpit["workers"].items():
        lines.append(f"- {key.replace('_', ' ').title()}: {value}")
    lines.extend(["", "## Capability outcomes"])
    for key, value in cockpit["classifications"].items():
        lines.append(f"- {key.replace('_', ' ').title()}: {value}")
    for title, field in (("Safe changes ready", "safe_changes_ready"),
                         ("Executing changes", "executing_changes"),
                         ("Validation outcomes", "validation_outcomes"),
                         ("Technical blockers", "technical_blockers"),
                         ("Finanstant decisions", "decisions"),
                         ("Automation-not-economic warnings", "warnings")):
        lines.extend(["", f"## {title}"])
        values = cockpit[field]
        if not values:
            lines.append("- None")
        else:
            for value in values:
                lines.append(f"- {value if isinstance(value, str) else value.get('question', value)}")
    lines.extend(["", "## Drill-down", "| Worker | State | Result reference |", "|---|---|---|"])
    for row in cockpit["drill_down"]:
        lines.append(f"| {row['worker_id']} | {row['status']} | {row.get('result_reference') or '—'} |")
    return "\n".join(lines) + "\n"


def write_cockpit(store: MissionStore, mission_id: str) -> Path:
    cockpit = build_cockpit(store, mission_id)
    path = store.mission_dir(mission_id) / "cockpit.yaml"
    from .store import atomic_yaml
    atomic_yaml(path, cockpit)
    return path
