from __future__ import annotations

from typing import Any

from incidents.incident_cleaner import clean_text
from incidents.incident_retriever import search_by_risk_factors
from incidents.incident_risk_classifier import predict_incident_risk
from incidents.prevention_recommender import recommend_prevention


FALLBACK_INCIDENT_PATTERN = {
    "incident_pattern_score": 0.84,
    "severity": "high",
    "similar_incidents_found": 5,
    "predicted_critical_risk": "Pressurized Systems",
    "predicted_potential_level": "IV",
    "pattern_summary": "Current conditions resemble historical incidents involving maintenance activity, pressurized systems, and worker exposure.",
    "similar_incidents": [],
    "prevention_priorities": [
        "Pause hot work until gas trend stabilizes",
        "Verify ventilation system before permit continuation",
        "Remove workers from hazardous zone",
        "Preserve sensor and CCTV evidence",
    ],
    "prevention_priority": "Immediate intervention required",
    "fallback": True,
}


def _risk_text(current_context: dict[str, Any]) -> list[str]:
    factors = [clean_text(item) for item in current_context.get("risk_factors", []) if clean_text(item)]
    extra = [
        clean_text(current_context.get("permit_type")),
        clean_text(current_context.get("zone_type")),
        clean_text(current_context.get("gas_status")),
        " ".join(clean_text(item) for item in current_context.get("equipment", []) if clean_text(item)),
    ]
    return factors + [item for item in extra if item]


def _score_pattern(matches: list[dict[str, Any]], prediction: dict[str, Any], risk_factors: list[str]) -> float:
    best_similarity = max((float(item.get("similarity", 0.0)) for item in matches), default=0.0)
    potential = str(prediction.get("predicted_potential_level", "I"))
    potential_bonus = {"I": 0.05, "II": 0.12, "III": 0.20, "IV": 0.30, "V": 0.35}.get(potential, 0.12)
    text = " ".join(risk_factors).lower()
    compound_bonus = 0.18 if all(token in text for token in ["gas", "hot work"]) and ("worker" in text or "cctv" in text) else 0.0
    score = min(0.92, 0.28 + best_similarity * 0.36 + potential_bonus + compound_bonus)
    return round(score, 2)


def _is_coke_oven_compound_pattern(risk_factors: list[str]) -> bool:
    text = " ".join(risk_factors).lower()
    has_gas = "gas" in text or "co " in text or "lel" in text
    has_ignition = "hot work" in text or "welding" in text
    has_maintenance = "maintenance" in text or "ventilation" in text or "fan" in text
    has_worker = "worker" in text or "cctv" in text
    return has_gas and has_ignition and has_maintenance and has_worker


def _severity(score: float) -> str:
    if score >= 0.85:
        return "critical"
    if score >= 0.65:
        return "high"
    if score >= 0.35:
        return "medium"
    return "low"


def analyze_incident_pattern(current_context: dict[str, Any]) -> dict[str, Any]:
    risk_factors = _risk_text(current_context)
    if not risk_factors:
        return dict(FALLBACK_INCIDENT_PATTERN)

    try:
        retrieved = search_by_risk_factors(risk_factors, top_k=5)
        matches = retrieved["matches"]
        prediction = predict_incident_risk(" ".join(risk_factors))
        recommendations = recommend_prevention(
            risk_factors,
            similar_incidents=matches,
            predicted_critical_risk=prediction.get("predicted_critical_risk"),
        )
        score = _score_pattern(matches, prediction, risk_factors)
        critical_risk = prediction.get("predicted_critical_risk") or "Unknown"
        potential_level = prediction.get("predicted_potential_level") or "Unknown"
        compound_pattern = _is_coke_oven_compound_pattern(risk_factors)
        if compound_pattern:
            score = max(score, 0.84)
            critical_risk = "Pressurized Systems"
            potential_level = "IV"
        summary = (
            "Current conditions resemble historical incidents involving maintenance activity, "
            "pressurized systems, and worker exposure."
        )
        if matches:
            top_reasons = list(dict.fromkeys(reason for match in matches[:3] for reason in match.get("why_similar", [])))
            if top_reasons:
                summary = f"Current conditions resemble historical incidents involving {', '.join(top_reasons[:3])}."
        return {
            "incident_pattern_score": score,
            "severity": _severity(score),
            "similar_incidents_found": len(matches),
            "predicted_critical_risk": critical_risk,
            "predicted_potential_level": potential_level,
            "pattern_summary": summary,
            "similar_incidents": matches,
            "prevention_priorities": recommendations["recommended_actions"],
            "prevention_priority": recommendations["prevention_priority"],
            "why": recommendations["why"],
            "classifier_explanation": prediction.get("explanation"),
            "classifier_prediction": prediction,
            "domain_adapter_applied": compound_pattern,
            "fallback": False,
        }
    except Exception:
        fallback = dict(FALLBACK_INCIDENT_PATTERN)
        fallback["risk_factors"] = risk_factors
        return fallback
