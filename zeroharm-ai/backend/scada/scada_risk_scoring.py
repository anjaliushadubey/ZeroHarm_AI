from __future__ import annotations

from typing import Any


def severity_from_score(score: float) -> str:
    if score >= 0.90:
        return "critical"
    if score >= 0.65:
        return "high"
    if score >= 0.35:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def calculate_process_risk(
    anomaly_score: float,
    is_anomaly: bool,
    predicted_fault: str | None = None,
    fault_confidence: float | None = None,
    zone_type: str = "process",
) -> dict[str, Any]:
    score = max(0.0, min(float(anomaly_score), 1.0))
    if is_anomaly:
        score = max(score, 0.35)
    if fault_confidence is not None and fault_confidence > 0.80:
        score += 0.10
    if zone_type.lower() in {"hazardous", "process", "coke_oven", "confined_space", "hazardous_gas"}:
        score += 0.08
    score = round(min(score, 1.0), 2)
    severity = severity_from_score(score)
    process_state = "abnormal" if is_anomaly or score >= 0.35 else "normal"
    fault_text = f" Predicted fault {predicted_fault} confidence {fault_confidence:.2f}." if predicted_fault and fault_confidence is not None else ""
    return {
        "process_risk_score": score,
        "severity": severity,
        "process_state": process_state,
        "explanation": f"SCADA process pattern deviates from fault-free baseline.{fault_text}" if process_state == "abnormal" else "SCADA process pattern is close to the fault-free baseline.",
    }
