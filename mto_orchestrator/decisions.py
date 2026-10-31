"""Capability-level decision aggregation with lossless checkpoint deferral."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json

from .schema import validate_document


def _decision_id(key: str) -> str:
    return "DEC-" + hashlib.sha256(key.encode("utf-8")).hexdigest()[:12].upper()


def aggregate_decisions(mission_id: str, worker_results: list[dict], max_per_checkpoint: int = 5,
                        checkpoint_id: str | None = None) -> dict:
    if not 1 <= max_per_checkpoint <= 5:
        raise ValueError("Decision checkpoint cap must be between 1 and 5")
    groups: dict[str, dict] = {}
    for result in worker_results:
        for raw in result.get("decisions", []):
            capability = str(raw.get("capability", result.get("capability", "Unspecified")))
            dedupe = str(raw.get("dedupe_key") or raw.get("question", "")).strip().casefold()
            if not dedupe:
                raise ValueError("Decision records require a question or dedupe_key")
            key = f"{capability.casefold()}::{dedupe}"
            if key not in groups:
                groups[key] = {
                    "decision_id": _decision_id(key),
                    "capability": capability,
                    "question": raw.get("question", ""),
                    "affected_worker_ids": [],
                    "affected_record_count": 0,
                    "evidence_references": [],
                    "recommendation": raw.get("recommendation"),
                    "consequence": raw.get("consequence", ""),
                    "status": raw.get("status", "OPEN"),
                    "priority": int(raw.get("priority", 50)),
                }
            item = groups[key]
            item["affected_worker_ids"].append(result["worker_id"])
            item["affected_record_count"] += int(raw.get("affected_record_count", 0))
            item["evidence_references"].extend(raw.get("evidence_references", []))
            if not item["recommendation"] and raw.get("recommendation"):
                item["recommendation"] = raw["recommendation"]
            if raw.get("consequence") and raw["consequence"] not in item["consequence"]:
                item["consequence"] = (item["consequence"] + " " + raw["consequence"]).strip()
            item["priority"] = min(item["priority"], int(raw.get("priority", 50)))

    records = sorted(groups.values(), key=lambda row: (row["priority"], row["capability"], row["decision_id"]))
    for row in records:
        row["affected_worker_ids"] = sorted(set(row["affected_worker_ids"]))
        row["evidence_references"] = sorted(set(row["evidence_references"]))
    visible = records[:max_per_checkpoint]
    deferred = records[max_per_checkpoint:]
    queue = {
        "schema_version": 1,
        "mission_id": mission_id,
        "checkpoint_id": checkpoint_id or datetime.now(timezone.utc).strftime("CP-%Y%m%dT%H%M%SZ"),
        "max_per_checkpoint": max_per_checkpoint,
        "items": visible,
        "deferred_ids": [item["decision_id"] for item in deferred],
        "deferred_items": deferred,
        "total_decisions": len(records),
    }
    validate_document("decision-queue", queue)
    return queue


def record_decision(store, mission_id: str, decision_id: str, status: str,
                    response: str, recorded_by: str) -> dict:
    """Record a local user response for read-only orchestration continuation.

    Attribution is explicitly unverified and this record is not an approval token.
    """
    if status not in {"ANSWERED", "DEFERRED"}:
        raise ValueError("Decision status must be ANSWERED or DEFERRED")
    if not response.strip() or not recorded_by.strip():
        raise ValueError("A response and recorded-by label are required")
    queue = store.load_decisions(mission_id)
    candidate_lists = [queue["items"], queue.get("deferred_items", [])]
    item = next((row for rows in candidate_lists for row in rows if row["decision_id"] == decision_id), None)
    if item is None:
        raise KeyError(f"Unknown decision ID: {decision_id}")
    if item["status"] != "OPEN":
        raise ValueError(f"Decision {decision_id} is already {item['status']}")
    item["status"] = status
    item["human_resolution"] = {
        "response": response.strip(),
        "recorded_by": recorded_by.strip(),
        "identity_provenance": "UNVERIFIED_USER_ENTRY",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    store.save_decisions(queue)

    state = store.load_state(mission_id)
    all_items = queue["items"] + queue.get("deferred_items", [])
    for worker in state["workers"]:
        if worker["status"] != "WAITING_FOR_FINANSTANT":
            continue
        related = [row for row in all_items if worker["worker_id"] in row.get("affected_worker_ids", [])]
        if related and all(row["status"] != "OPEN" for row in related):
            target_status = "PARKED" if any(row["status"] == "DEFERRED" for row in related) else "COMPLETE"
            worker["status"] = target_status
            worker["checkpoints"].append({"at": datetime.now(timezone.utc).isoformat(),
                                          "state": target_status,
                                          "detail": "local decision response recorded; identity is unverified"})
    state["pending_decisions"] = [row["decision_id"] for row in all_items if row["status"] == "OPEN"]
    store.save_state(state)
    return queue
