"""Capability-level Markdown and structured cockpit rendering."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from .schema import validate_document
from .connector_waves import automation_economics, connector_action_text, next_waiting_wave
from .store import MissionStore
from .yamlio import dump_yaml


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
        "drill_down": [
            {"worker_id": worker["worker_id"], "status": worker["status"], "result_reference": worker.get("result_reference")}
            for worker in state["workers"]
        ],
    }
    validate_document("cockpit", cockpit)
    return cockpit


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
