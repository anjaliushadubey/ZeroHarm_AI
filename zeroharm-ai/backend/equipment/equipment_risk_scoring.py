from __future__ import annotations

from typing import Any


def equipment_severity(score: float) -> str:
    if score > 0.80:
        return "critical"
    if score >= 0.60:
        return "high"
    if score >= 0.30:
        return "medium"
    return "low"


def score_equipment_risk(
    fault_probability: float,
    equipment_type: str = "",
    gas_rising: bool = False,
    scada_anomaly: bool = False,
    active_permit: bool = False,
) -> dict[str, Any]:
    score = max(0.0, min(float(fault_probability), 1.0))
    text = equipment_type.lower()
    if gas_rising and ("fan" in text or "ventilation" in text):
        score += 0.08
    if scada_anomaly and any(token in text for token in ["pump", "valve", "compressor"]):
        score += 0.08
    if active_permit:
        score += 0.05
    score = round(min(score, 1.0), 2)
    return {
        "maintenance_risk_score": score,
        "severity": equipment_severity(score),
        "explanation": "Equipment sensor pattern resembles faulty operating condition." if score >= 0.60 else "Equipment condition is under watch.",
    }
