from __future__ import annotations

from typing import Any


def fire_smoke_severity(score: float) -> str:
    if score >= 0.81:
        return "critical"
    if score >= 0.61:
        return "high"
    if score >= 0.31:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def score_fire_smoke_risk(
    fire_detected: bool,
    smoke_detected: bool,
    zone_type: str = "process",
    hot_work_active: bool = False,
    gas_rising: bool = False,
) -> dict[str, Any]:
    if fire_detected and smoke_detected:
        score = 0.95
    elif fire_detected:
        score = 0.85
    elif smoke_detected:
        score = 0.60
    else:
        score = 0.0
    if score > 0 and zone_type.lower() in {"hazardous", "process", "hazardous_process", "coke_oven"}:
        score += 0.05
    if score > 0 and hot_work_active:
        score += 0.10
    if score > 0 and gas_rising:
        score += 0.10
    score = round(min(score, 1.0), 2)
    return {
        "fire_smoke_risk_score": score,
        "severity": fire_smoke_severity(score),
        "explanation": _explain(fire_detected, smoke_detected, score),
    }


def _explain(fire_detected: bool, smoke_detected: bool, score: float) -> str:
    if fire_detected and smoke_detected:
        return "Fire and smoke detected in hazardous process zone."
    if fire_detected:
        return "Possible fire detected in hazardous process zone."
    if smoke_detected:
        return "Smoke detected; verify ignition sources and gas conditions."
    return "No fire or smoke is detected yet; SafeTwin AI is escalating from precursor risk before visible emergency conditions begin."
