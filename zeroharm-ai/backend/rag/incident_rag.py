from __future__ import annotations


def match_incident_pattern(risk_factors: list[str]) -> dict[str, object]:
    text = " ".join(risk_factors).lower()
    if "gas" in text and "hot work" in text and ("worker" in text or "cctv" in text):
        return {
            "similar_pattern": "Gas trend + hot work + worker exposure resembles explosion/fire precursor incidents.",
            "prevention_priority": "Stop ignition sources, evacuate exposed workers, verify ventilation, and repeat gas testing.",
            "confidence": 0.82,
        }
    if "confined" in text and ("oxygen" in text or "worker" in text):
        return {
            "similar_pattern": "Confined space atmospheric deviation with worker presence resembles asphyxiation risk.",
            "prevention_priority": "Suspend entry, retest atmosphere, confirm rescue readiness, and reauthorize permit.",
            "confidence": 0.78,
        }
    if "maintenance" in text or "degradation" in text:
        return {
            "similar_pattern": "Degraded equipment plus abnormal process condition resembles escalation-before-failure incidents.",
            "prevention_priority": "Derate or isolate the asset and increase inspection frequency.",
            "confidence": 0.72,
        }
    return {
        "similar_pattern": "No close historical pattern matched in the lightweight demo memory.",
        "prevention_priority": "Continue monitoring and supervisor review.",
        "confidence": 0.45,
    }
