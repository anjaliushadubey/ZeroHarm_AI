from __future__ import annotations

from typing import Any


def chemical_severity(score: float) -> str:
    if score >= 0.85:
        return "critical"
    if score >= 0.65:
        return "high"
    if score >= 0.35:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def score_chemical_process_risk(
    fault_type: int | str | None,
    fault_confidence: float = 0.0,
    predicted_time_to_fault_min: float | None = None,
    pressure_deviation: float = 0.0,
    hot_work_nearby: bool = False,
    gas_rising: bool = False,
) -> dict[str, Any]:
    try:
        fault_number = int(float(fault_type or 0))
    except ValueError:
        fault_number = 0
    score = 0.0 if fault_number == 0 else max(0.55, float(fault_confidence))
    if predicted_time_to_fault_min is not None:
        if predicted_time_to_fault_min < 30:
            score = max(score, 0.90)
        elif predicted_time_to_fault_min < 60:
            score = max(score, 0.72)
    if abs(float(pressure_deviation or 0.0)) > 0.5 and hot_work_nearby:
        score = max(score, 0.70)
    if fault_number != 0 and gas_rising:
        score = max(score, 0.76)
    score = round(min(score, 1.0), 2)
    return {
        "chemical_process_risk_score": score,
        "severity": chemical_severity(score),
        "explanation": "Chemical process time-series indicates abnormal reactor behaviour." if score >= 0.65 else "Chemical process signal is under watch.",
    }
