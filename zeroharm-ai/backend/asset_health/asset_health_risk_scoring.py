from __future__ import annotations

from typing import Any


def asset_health_severity(score: float) -> str:
    if score >= 0.9:
        return "critical"
    if score >= 0.65:
        return "high"
    if score >= 0.35:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def calculate_asset_health_risk(
    predicted_rul_cycles: float | None,
    failure_probability: float | None,
    asset_type: str = "",
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    context = context or {}
    factors: list[str] = []
    score = 0.0

    if predicted_rul_cycles is not None:
        if predicted_rul_cycles < 30:
            score += 0.45
            factors.append("remaining useful life below 30 cycles")
        elif predicted_rul_cycles <= 60:
            score += 0.34
            factors.append("remaining useful life between 30 and 60 cycles")
        elif predicted_rul_cycles <= 100:
            score += 0.22
            factors.append("remaining useful life between 60 and 100 cycles")
        else:
            score += 0.08
            factors.append("remaining useful life above 100 cycles")

    if failure_probability is not None:
        if failure_probability > 0.8:
            score += 0.42
            factors.append("machine failure probability above 80 percent")
        elif failure_probability >= 0.6:
            score += 0.32
            factors.append("machine failure probability between 60 and 80 percent")
        elif failure_probability >= 0.3:
            score += 0.18
            factors.append("machine failure probability between 30 and 60 percent")
        else:
            score += 0.06
            factors.append("machine failure probability below 30 percent")

    gas_rising = bool(context.get("gas_rising"))
    hot_work = bool(context.get("hot_work"))
    scada_anomaly = bool(context.get("scada_anomaly"))
    asset_is_ventilation = "fan" in asset_type.lower() or "ventilation" in asset_type.lower()

    if asset_is_ventilation and gas_rising:
        score += 0.10
        factors.append("ventilation asset degraded while gas is rising")
    if hot_work and score >= 0.35:
        score += 0.06
        factors.append("asset degradation overlaps active hot work")
    if scada_anomaly and score >= 0.35:
        score += 0.05
        factors.append("asset degradation overlaps SCADA process anomaly")

    score = min(score, 0.89)
    severity = asset_health_severity(score)
    explanation = "Asset health is normal."
    if severity in {"high", "critical"}:
        explanation = "Asset health is degraded and increases maintenance-driven safety risk."
    elif severity == "medium":
        explanation = "Asset health shows early degradation and should be monitored."

    return {
        "maintenance_risk_score": round(score, 2),
        "severity": severity,
        "risk_factors": factors,
        "explanation": explanation,
    }

