from __future__ import annotations

from typing import Any


def recommend_prevention(
    risk_factors: list[str],
    similar_incidents: list[dict[str, Any]] | None = None,
    predicted_critical_risk: str | None = None,
) -> dict[str, Any]:
    text = " ".join(risk_factors).lower()
    critical = (predicted_critical_risk or "").lower()
    actions: list[str] = []

    if "gas" in text and "hot work" in text:
        actions.extend([
            "Pause hot work until gas trend stabilizes",
            "Repeat gas test and verify LEL/CO readings before permit continuation",
            "Evacuate exposed workers from hazardous zone",
        ])
    if "pressurized" in critical or "pressure" in text or "pipe" in text or "valve" in text:
        actions.extend([
            "Isolate and depressurize affected process lines",
            "Check pump, pipe, valve, and flange integrity before restart",
        ])
    if "maintenance" in text and ("scada" in text or "process" in text or "anomaly" in text):
        actions.append("Stop maintenance activity until safe process condition is verified")
    if "helmet" in text or "ppe" in text or "no_" in text:
        actions.append("Remove worker from exposure area until PPE compliance is restored")
    if "ventilation" in text or "fan" in text:
        actions.append("Inspect ventilation fan and verify airflow before work resumes")
    if "confined" in text and ("oxygen" in text or "gas" in text):
        actions.append("Perform atmospheric testing and confirm rescue standby before confined entry")
    if "gas smell" in text or "shift log" in text:
        actions.append("Escalate shift-log gas smell report to field inspection")
    if similar_incidents:
        actions.append("Review similar incident cases before restarting work")
    actions.append("Preserve CCTV, SCADA, gas, permit, and shift-log evidence")

    deduped = list(dict.fromkeys(actions))
    priority = "Immediate intervention required" if any(token in text for token in ["hot work", "gas", "worker", "cctv"]) else "Supervisor review required"
    why = "Similar historical accidents had low actual injury but high potential severity." if similar_incidents else "Live risk factors indicate prevention controls should be verified."
    return {
        "recommended_actions": deduped,
        "prevention_priority": priority,
        "why": why,
    }
