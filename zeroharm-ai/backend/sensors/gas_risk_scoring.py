from __future__ import annotations

from datetime import datetime
from typing import Any

HAZARD_LABELS = ["normal", "CO_risk", "LEL_risk", "VOC_risk", "toxic_gas_risk"]


def severity_from_score(score: float) -> str:
    if score >= 0.80:
        return "critical"
    if score >= 0.60:
        return "high"
    if score >= 0.35:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def adapt_gas_class_to_hazard(predicted_gas_class: Any) -> str:
    text = str(predicted_gas_class).strip().lower()
    if "co" in text or "carbon" in text:
        return "CO_risk"
    if "methane" in text or "ethylene" in text or "flammable" in text or "lel" in text:
        return "LEL_risk"
    if "toluene" in text or "acetone" in text or "ethanol" in text or "acetaldehyde" in text or "voc" in text:
        return "VOC_risk"
    if "ammonia" in text or "h2s" in text or "toxic" in text:
        return "toxic_gas_risk"
    try:
        numeric = int(float(text))
        return HAZARD_LABELS[numeric % len(HAZARD_LABELS)]
    except ValueError:
        return "normal"


def detect_rising_trend(values: list[float], min_delta: float = 1.0) -> str:
    if len(values) < 2:
        return "stable"
    delta = values[-1] - values[0]
    if delta >= min_delta:
        return "rising"
    if delta <= -min_delta:
        return "dropping"
    return "stable"


def detect_gas_anomaly(
    value: float,
    threshold: float,
    trend: str,
    hazard_label: str,
) -> dict[str, Any]:
    threshold_crossed = value >= threshold
    near_threshold = value >= threshold * 0.80
    abnormal = threshold_crossed or near_threshold or trend in {"rising", "dropping"} or hazard_label != "normal"
    return {
        "abnormal": abnormal,
        "threshold_crossed": threshold_crossed,
        "near_threshold": near_threshold,
    }


def calculate_gas_risk_score(
    value: float,
    threshold: float,
    trend: str,
    hazard_label: str,
    predicted_probability: float | None = None,
) -> float:
    ratio = value / threshold if threshold else 0.0
    score = min(0.45, ratio * 0.45)
    if hazard_label != "normal":
        score += 0.15
    if trend == "rising":
        score += 0.18
    elif trend == "dropping" and hazard_label in {"toxic_gas_risk", "CO_risk"}:
        score += 0.10
    if ratio >= 0.80:
        score += 0.12
    if ratio >= 1.0:
        score += 0.20
    if predicted_probability is not None:
        score += min(0.10, max(0.0, predicted_probability - 0.5) * 0.20)
    return round(min(score, 1.0), 2)


def build_gas_safety_signal(
    zone_id: str,
    sensor_id: str,
    gas_type: str,
    value: float,
    threshold: float,
    trend: str,
    predicted_gas_class: Any,
    timestamp: str | None = None,
    predicted_probability: float | None = None,
) -> dict[str, Any]:
    hazard_label = adapt_gas_class_to_hazard(predicted_gas_class if predicted_gas_class is not None else gas_type)
    risk_score = calculate_gas_risk_score(value, threshold, trend, hazard_label, predicted_probability)
    anomaly = detect_gas_anomaly(value, threshold, trend, hazard_label)
    if trend == "rising" and not anomaly["threshold_crossed"]:
        explanation = "Gas pattern is abnormal and rising, but threshold has not crossed yet."
    elif anomaly["threshold_crossed"]:
        explanation = "Gas threshold has crossed the configured alarm limit."
    elif anomaly["abnormal"]:
        explanation = "Gas pattern is abnormal for the current zone condition."
    else:
        explanation = "Gas pattern is normal."
    return {
        "zone_id": zone_id,
        "timestamp": timestamp or datetime.utcnow().replace(microsecond=0).isoformat(),
        "sensor_id": sensor_id,
        "gas_type": gas_type,
        "predicted_gas_class": str(predicted_gas_class),
        "hazard_label": hazard_label,
        "gas_risk_score": risk_score,
        "trend": trend,
        "value": value,
        "threshold": threshold,
        "threshold_crossed": anomaly["threshold_crossed"],
        "severity": severity_from_score(risk_score),
        "explanation": explanation,
    }
