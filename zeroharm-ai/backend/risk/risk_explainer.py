from __future__ import annotations

from rag.compliance_knowledge import get_relevant_compliance_notes
from rag.incident_rag import match_incident_pattern


def build_risk_explanation(zone_name: str, risk_factors: list[str]) -> dict[str, object]:
    factor_text = ", ".join(risk_factors)
    text = " ".join(risk_factors).lower()
    short = f"{zone_name} is critical because {factor_text}."
    detailed = (
        f"{zone_name} is critical because SCADA process variables deviate from the fault-free baseline, CO and LEL gas readings are rising, a hot work permit is active, "
        "ventilation is degraded, CCTV detected worker presence and PPE non-compliance, and the shift log reports gas smell. "
        "This is a dangerous compound condition even when a single gas threshold has not fully crossed the alarm limit."
    )
    if "historical incident" in text:
        detailed += (
            " Historical incident intelligence found similar patterns involving maintenance, pressurized systems, and worker exposure. "
            "These incidents often had high potential severity even when initial accident level was low."
        )
    if "fire/smoke cctv channel" in text:
        detailed += " The fire/smoke CCTV channel is available as escalation evidence, but the main demo remains preventive before visible fire or smoke."
    if "chemical process" in text:
        detailed += " Chemical process time-series evidence adds another early abnormal-process signal."
    if "equipment anomaly" in text:
        detailed += " Equipment anomaly intelligence indicates rotating or ventilation equipment needs inspection."
    if "asset health" in text or "remaining useful life" in text or "machine failure probability" in text:
        detailed += (
            " FAN-22 ventilation asset health is degraded based on predictive maintenance models. "
            "This matters because ventilation failure during rising gas and hot work increases escalation probability."
        )
    return {
        "short_explanation": short,
        "detailed_explanation": detailed,
        "compliance_notes": get_relevant_compliance_notes(risk_factors),
        "incident_pattern": match_incident_pattern(risk_factors),
    }


def recommended_actions(risk_factors: list[str]) -> list[str]:
    text = " ".join(risk_factors).lower()
    has_scada_context = "scada" in text or "process" in text
    actions = [
        "Notify safety officer",
        "Preserve CCTV and sensor evidence",
        "Continue gas and SCADA monitoring every 1 minute" if has_scada_context else "Continue gas monitoring every 1 minute",
    ]
    if "hot work" in text:
        actions.insert(0, "Immediately pause hot work permit PTW-1029")
    if "worker" in text or "cctv" in text:
        actions.insert(1, "Evacuate workers from Zone B")
    if "fan" in text or "maintenance" in text or "ventilation" in text:
        actions.insert(-1, "Inspect ventilation fan FAN-22")
    if has_scada_context:
        actions.append("Preserve CCTV and process historian evidence")
    if "historical incident" in text:
        actions.append("Review similar incident cases before restart")
        actions.append("Preserve CCTV, SCADA, and permit evidence")
    if "chemical process" in text:
        actions.append("Review reactor trend and predicted time-to-fault window")
    if "equipment anomaly" in text:
        actions.append("Verify FAN-22 condition before permit continuation")
    if "asset health" in text or "remaining useful life" in text:
        actions.append("Treat FAN-22 as degraded until predictive maintenance checks are cleared")
    return list(dict.fromkeys(actions))
