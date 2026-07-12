from __future__ import annotations

from typing import Any

from incidents.incident_pattern_agent import analyze_incident_pattern
from risk.risk_explainer import build_risk_explanation, recommended_actions
from risk.safety_rules import (
    detect_cctv_violation,
    detect_gas_trend,
    detect_maintenance_degradation,
    detect_shift_log_risk_keywords,
    detect_unsafe_permit_overlap,
    detect_worker_presence,
)


def severity_from_score(score: float) -> str:
    if score >= 0.85:
        return "critical"
    if score >= 0.65:
        return "high"
    if score >= 0.35:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def calculate_compound_risk(zone_id: str, timestamp: str, inputs: dict[str, Any]) -> dict[str, Any]:
    gas = detect_gas_trend(inputs.get("gas", []))
    scada = inputs.get("scada") or inputs.get("process") or {}
    fire_smoke = inputs.get("fire_smoke_signal") if isinstance(inputs.get("fire_smoke_signal"), dict) else {}
    equipment_anomaly = inputs.get("equipment_anomaly_signal") if isinstance(inputs.get("equipment_anomaly_signal"), dict) else {}
    asset_health = inputs.get("asset_health_signal") if isinstance(inputs.get("asset_health_signal"), dict) else {}
    chemical_process = inputs.get("chemical_process_signal") if isinstance(inputs.get("chemical_process_signal"), dict) else {}
    domain_context = inputs.get("domain_context") if isinstance(inputs.get("domain_context"), dict) else {}
    permit = detect_unsafe_permit_overlap(inputs.get("permits", []), gas_rising=gas["rising"])
    maintenance = detect_maintenance_degradation(inputs.get("maintenance", []), gas_rising=gas["rising"])
    workers = detect_worker_presence(inputs.get("workers", []), inputs.get("cctv"))
    cctv = detect_cctv_violation(inputs.get("cctv"))
    shift = detect_shift_log_risk_keywords(inputs.get("shift_logs", []))

    risk_factors: list[str] = []
    for part in [gas, permit, maintenance, workers, cctv, shift]:
        risk_factors.extend(part.get("factors", []))
    process_risk_score = float(scada.get("process_risk_score", 0.0) or 0.0) if isinstance(scada, dict) else 0.0
    process_anomaly = bool(scada.get("is_anomaly")) if isinstance(scada, dict) else False
    if process_anomaly or process_risk_score >= 0.35:
        risk_factors.append("SCADA process anomaly detected from TEP baseline")
        if scada.get("predicted_fault"):
            risk_factors.append(f"SCADA predicted {scada.get('predicted_fault')}")
    fire_smoke_score = float(fire_smoke.get("fire_smoke_risk_score", 0.0) or 0.0)
    if fire_smoke:
        risk_factors.append("Fire/smoke CCTV channel available as emergency escalation evidence")
    if fire_smoke.get("fire_detected"):
        risk_factors.append("Fire detected by CCTV emergency channel")
    elif fire_smoke.get("smoke_detected"):
        risk_factors.append("Smoke detected by CCTV emergency channel")
    equipment_score = float(equipment_anomaly.get("maintenance_risk_score", 0.0) or 0.0)
    if equipment_score >= 0.60:
        risk_factors.append("Equipment anomaly pattern detected for ventilation/rotating equipment")
    asset_health_score = float(asset_health.get("maintenance_risk_score", 0.0) or 0.0)
    if asset_health_score >= 0.60:
        risk_factors.append("FAN-22 asset health degraded")
        if asset_health.get("predicted_rul_cycles") is not None:
            risk_factors.append("low remaining useful life predicted")
        if asset_health.get("failure_probability") is not None:
            risk_factors.append("high machine failure probability")
        risk_factors.append("ventilation reliability risk supports gas escalation")
    chemical_score = float(chemical_process.get("chemical_process_risk_score", 0.0) or 0.0)
    if chemical_score >= 0.65:
        risk_factors.append("Chemical process reactor fault signal detected")
    if domain_context:
        domain_name = domain_context.get("display_name") or domain_context.get("domain_id")
        if domain_name:
            risk_factors.append(f"Domain mode: {domain_name}")
        domain_rules = domain_context.get("default_compound_rules") or []
        if domain_rules:
            risk_factors.append(f"Domain rule applied: {domain_rules[0]}")

    incident_intelligence = inputs.get("incident_intelligence") if isinstance(inputs.get("incident_intelligence"), dict) else None
    if incident_intelligence is None:
        incident_intelligence = analyze_incident_pattern(
            {
                "zone_id": zone_id,
                "risk_factors": risk_factors,
                "permit_type": "hot_work" if any("hot work" in item.lower() for item in risk_factors) else None,
                "zone_type": "hazardous_process",
                "equipment": maintenance["equipment_ids"],
                "gas_status": "rising" if gas["rising"] else "normal",
            }
        )
    incident_pattern_score = float(incident_intelligence.get("incident_pattern_score", 0.0) or 0.0)
    if incident_pattern_score > 0.75 or int(incident_intelligence.get("similar_incidents_found", 0) or 0) > 0:
        risk_factors.append("Historical incident patterns show high potential severity")

    raw_score = (
        gas["score"]
        + min(process_risk_score * 0.40, 0.38)
        + min(chemical_score * 0.06, 0.05)
        + min(equipment_score * 0.05, 0.04)
        + min(asset_health_score * 0.06, 0.05)
        + min(fire_smoke_score * 0.20, 0.20)
        + min(incident_pattern_score * 0.08, 0.07)
        + permit["score"]
        + maintenance["score"]
        + workers["score"]
        + cctv["score"]
        + shift["score"]
    )
    text = " ".join(risk_factors).lower()
    forced_compound_critical = False
    if gas["rising"] and "hot work" in text and workers["worker_count"] > 0 and (process_anomaly or process_risk_score >= 0.65):
        forced_compound_critical = True
        raw_score = max(raw_score, 0.96)
    elif gas["rising"] and "hot work" in text and workers["worker_count"] > 0:
        forced_compound_critical = True
        raw_score = max(raw_score, 0.94)
    if process_anomaly and gas["rising"]:
        raw_score = max(raw_score, 0.78)
    if process_anomaly and "hot work" in text:
        raw_score = max(raw_score, 0.76)
    if gas["rising"] and cctv["factors"]:
        raw_score = max(raw_score, 0.82)
    if "confined" in text and ("no_goggle" in text or "no_gloves" in text):
        raw_score = max(raw_score, 0.76)
    if gas["rising"] and maintenance["equipment_ids"]:
        raw_score = max(raw_score, 0.74)
    if fire_smoke.get("fire_detected"):
        raw_score = max(raw_score, 0.95)
        forced_compound_critical = True
    if fire_smoke.get("smoke_detected") and gas["rising"] and "hot work" in text:
        raw_score = max(raw_score, 0.92)
        forced_compound_critical = True
    if equipment_score >= 0.60 and (gas["rising"] or "hot work" in text):
        raw_score = max(raw_score, 0.74)
    if asset_health_score >= 0.65 and gas["rising"]:
        raw_score = max(raw_score, 0.76)
    if asset_health_score >= 0.65 and "hot work" in text:
        raw_score = max(raw_score, 0.76)
    if asset_health_score >= 0.65 and (process_anomaly or process_risk_score >= 0.65):
        raw_score = max(raw_score, 0.78)
    if asset_health_score >= 0.65 and gas["rising"] and "hot work" in text and workers["worker_count"] > 0:
        raw_score = max(raw_score, 0.94)
    if chemical_score >= 0.65 and (process_anomaly or gas["rising"]):
        raw_score = max(raw_score, 0.78)
    if float(chemical_process.get("predicted_time_to_fault_min", 9999) or 9999) < 60:
        raw_score = max(raw_score, 0.76)
    if float(chemical_process.get("predicted_time_to_fault_min", 9999) or 9999) < 30:
        raw_score = max(raw_score, 0.88)
        forced_compound_critical = True

    score = round(min(raw_score, 0.96 if forced_compound_critical and process_anomaly else 0.94 if forced_compound_critical else 1.0), 2)
    severity = severity_from_score(score)
    zone_name = inputs.get("zone_name") or ("Coke Oven Battery Area" if zone_id == "ZONE_B" else zone_id)
    explanation = build_risk_explanation(str(zone_name), risk_factors)

    return {
        "zone_id": zone_id,
        "zone_name": zone_name,
        "timestamp": timestamp,
        "compound_risk_score": score,
        "severity": severity,
        "risk_factors": list(dict.fromkeys(risk_factors)),
        "explanation": explanation["detailed_explanation"] if severity in {"critical", "high"} else explanation["short_explanation"],
        "short_explanation": explanation["short_explanation"],
        "detailed_explanation": explanation["detailed_explanation"],
        "recommended_actions": recommended_actions(risk_factors),
        "evidence": {
            "gas_sensor_ids": gas["sensor_ids"],
            "permit_ids": permit["permit_ids"],
            "equipment_ids": maintenance["equipment_ids"],
            "camera_ids": cctv["camera_ids"],
            "process_sources": [scada.get("source")] if isinstance(scada, dict) and scada.get("source") else [],
            "incident_sources": ["Industrial Safety and Health Analytics accident dataset"] if incident_intelligence else [],
            "fire_smoke_sources": [fire_smoke.get("source")] if fire_smoke.get("source") else [],
            "equipment_sources": [equipment_anomaly.get("source")] if equipment_anomaly.get("source") else [],
            "asset_health_sources": [asset_health.get("source")] if asset_health.get("source") else [],
            "asset_health": {
                "source": asset_health.get("source"),
                "asset_id": asset_health.get("asset_id"),
                "predicted_rul_cycles": asset_health.get("predicted_rul_cycles"),
                "failure_probability": asset_health.get("failure_probability"),
                "predicted_failure_modes": asset_health.get("predicted_failure_modes", []),
                "maintenance_risk_score": asset_health.get("maintenance_risk_score"),
                "severity": asset_health.get("severity"),
            } if asset_health else {},
            "chemical_process_sources": [chemical_process.get("source")] if chemical_process.get("source") else [],
            "domain_sources": domain_context.get("source_groups", []) if domain_context else [],
            "shift_log_refs": shift["log_ids"],
        },
        "compliance_notes": explanation["compliance_notes"],
        "incident_pattern": explanation["incident_pattern"],
        "incident_intelligence": {
            "incident_pattern_score": round(incident_pattern_score, 2),
            "predicted_critical_risk": incident_intelligence.get("predicted_critical_risk"),
            "predicted_potential_level": incident_intelligence.get("predicted_potential_level"),
            "similar_incidents_found": incident_intelligence.get("similar_incidents_found", 0),
            "pattern_summary": incident_intelligence.get("pattern_summary"),
            "top_similar_incidents": incident_intelligence.get("similar_incidents", [])[:3],
            "prevention_priority": incident_intelligence.get("prevention_priority"),
            "prevention_priorities": incident_intelligence.get("prevention_priorities", []),
        },
        "component_scores": {
            "gas": gas["score"],
            "scada_process": round(process_risk_score, 2),
            "chemical_process": round(chemical_score, 2),
            "equipment_anomaly": round(equipment_score, 2),
            "asset_health": round(asset_health_score, 2),
            "fire_smoke": round(fire_smoke_score, 2),
            "incident_pattern": round(incident_pattern_score, 2),
            "permit": permit["score"],
            "maintenance": maintenance["score"],
            "workers": workers["score"],
            "cctv": round(cctv["score"], 2),
            "shift_logs": shift["score"],
            "domain_context": 0.0,
        },
    }
