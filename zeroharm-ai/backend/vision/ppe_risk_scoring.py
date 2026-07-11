from __future__ import annotations

from typing import Any

VIOLATION_WEIGHTS = {
    "no_helmet": 0.55,
    "no_goggle": 0.35,
    "no_gloves": 0.35,
    "no_boots": 0.30,
}


def severity_from_score(score: float) -> str:
    if score <= 0:
        return "none"
    if score <= 0.30:
        return "low"
    if score <= 0.60:
        return "medium"
    if score <= 0.80:
        return "high"
    return "critical"


def score_ppe_risk(
    persons_detected: int,
    violations: list[dict[str, Any]] | list[str],
    zone_type: str = "normal",
) -> dict[str, Any]:
    if persons_detected <= 0:
        return {
            "score": 0.0,
            "severity": "none",
            "explanation": "No worker detected in the CCTV frame.",
        }

    score = 0.15
    violation_types: list[str] = []
    for violation in violations:
        violation_type = violation.get("type") if isinstance(violation, dict) else str(violation)
        if violation_type:
            violation_types.append(violation_type)
            score += VIOLATION_WEIGHTS.get(violation_type, 0.10)

    normalized_zone_type = zone_type.lower().replace("-", "_").replace(" ", "_")
    if normalized_zone_type in {"hazardous", "hazardous_gas", "coke_oven"}:
        score += 0.15
    if normalized_zone_type in {"confined", "confined_space", "tank"}:
        score += 0.20

    score = round(min(score, 1.0), 2)
    severity = severity_from_score(score)
    if violation_types:
        readable = ", ".join(sorted(set(violation_types)))
        explanation = f"Worker detected with {readable} violation in {zone_type} zone."
    else:
        explanation = f"Worker detected with no PPE violation in {zone_type} zone."

    return {"score": score, "severity": severity, "explanation": explanation}
