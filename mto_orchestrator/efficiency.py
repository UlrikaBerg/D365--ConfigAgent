"""Explicit-threshold efficiency gate."""
from __future__ import annotations


def evaluate_efficiency(spec: dict) -> dict:
    manual = spec.get("estimated_manual_effort")
    automated = spec.get("estimated_automated_effort")
    human = spec.get("estimated_human_effort")
    threshold = spec.get("materiality_threshold")
    values = (manual, automated, human, threshold)
    if any(not isinstance(value, (int, float)) or isinstance(value, bool) for value in values):
        return {"economic": None, "classification": None, "reason": "effort estimate or materiality threshold is unresolved"}
    if manual < 0 or automated < 0 or human < 0 or threshold <= 0:
        raise ValueError("Effort estimates must be non-negative and threshold must be positive")
    total = automated + human
    economic = total <= manual * threshold
    return {
        "economic": economic,
        "classification": None if economic else "AUTOMATION NOT ECONOMIC",
        "reason": "within configured threshold" if economic else "automated plus human effort exceeds configured manual-effort threshold",
        "manual_effort": manual,
        "automated_effort": automated,
        "human_effort": human,
        "total_automated_and_human_effort": total,
        "threshold": threshold,
    }
