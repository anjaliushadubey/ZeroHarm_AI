from __future__ import annotations

from fastapi import APIRouter, Query

from api.demo_support import demo_inputs, ensure_demo_data, read_json
from db.cctv_events_repository import insert_cctv_event
from domain_assistant.domain_assistant_agent import answer_domain_question
from domain_assistant.domain_mode_manager import get_domain_context, validate_domain
from risk.compound_risk_engine import calculate_compound_risk
from synthetic_data.generate_demo_data import generate_demo_data

router = APIRouter(prefix="/api/demo", tags=["Demo"])


@router.post("/generate-data")
def generate_data() -> dict[str, object]:
    return {"status": "generated", "files": generate_demo_data()}


@router.get("/scenario")
def scenario() -> dict[str, object]:
    ensure_demo_data()
    return read_json("demo_scenario.json")


@router.get("/run")
def run_demo(
    scada_mode: str = Query(default="auto", pattern="^(auto|trained|demo)$"),
    anomaly_only: bool = Query(default=False),
) -> dict[str, object]:
    ensure_demo_data()
    inputs = demo_inputs("ZONE_B", scada_mode=scada_mode, anomaly_only=anomaly_only)
    if inputs.get("cctv"):
        insert_cctv_event(inputs["cctv"])
    result = calculate_compound_risk("ZONE_B", "2026-07-07T10:13:00", inputs)
    scada_signal = inputs.get("scada") or {}
    result["scada_mode"] = scada_mode
    result["scada_source"] = scada_signal.get("source")
    result["process_risk_score"] = scada_signal.get("process_risk_score")
    result["fault_prediction"] = {
        "predicted_fault": scada_signal.get("predicted_fault"),
        "fault_confidence": scada_signal.get("fault_confidence"),
        "top_faults": scada_signal.get("top_faults", []),
    }
    result["anomaly_score"] = scada_signal.get("anomaly_score")
    result["trained_model_used"] = bool(scada_signal.get("trained_model_used"))
    result["scada_signal"] = scada_signal
    result["cctv_fire_smoke_signal"] = inputs.get("fire_smoke_signal")
    result["asset_health_signal"] = inputs.get("asset_health_signal")
    result["demo_storyline"] = read_json("demo_scenario.json")["timeline"]
    return result


@router.get("/final")
def final_demo(
    scada_mode: str = Query(default="auto", pattern="^(auto|trained|demo)$"),
    anomaly_only: bool = Query(default=True),
    domain: str = Query(default="manufacturing"),
) -> dict[str, object]:
    ensure_demo_data()
    domain_id = validate_domain(domain)
    inputs = demo_inputs("ZONE_B", scada_mode=scada_mode, anomaly_only=anomaly_only)
    inputs["domain_context"] = get_domain_context(domain_id)
    if inputs.get("cctv"):
        insert_cctv_event(inputs["cctv"])
    result = calculate_compound_risk("ZONE_B", "2026-07-07T10:13:00", inputs)
    domain_answer = answer_domain_question(
        "Why should SafeTwin stop hot work in this compound risk condition?",
        domain_id=domain_id,
        zone_id="ZONE_B",
        include_current_risk=False,
        top_k=5,
    )
    incident = result.get("incident_intelligence", {})
    scada_signal = inputs.get("scada") or {}
    fire_smoke_signal = inputs.get("fire_smoke_signal") or {}
    equipment_signal = inputs.get("equipment_anomaly_signal") or {}
    asset_health_signal = inputs.get("asset_health_signal") or {}
    chemical_signal = inputs.get("chemical_process_signal") or {}
    cctv_signal = inputs.get("cctv") or {}
    gas_rows = inputs.get("gas") or []
    permit_rows = inputs.get("permits") or []
    maintenance_rows = inputs.get("maintenance") or []
    shift_rows = inputs.get("shift_logs") or []
    zone_context = inputs.get("zone_context") or {}
    operational_data_source = inputs.get("operational_data_source") or "synthetic_operations_demo"
    explanation = (
        f"{result['explanation']} No fire or smoke is detected yet, which shows SafeTwin AI is intervening before visible emergency conditions begin."
    )
    return {
        "scenario_name": "Coke Oven Compound Risk",
        "zone_id": "ZONE_B",
        "zone_name": result.get("zone_name"),
        "compound_risk_score": result["compound_risk_score"],
        "severity": result["severity"],
        "scada_mode": scada_mode,
        "scada_source": scada_signal.get("source"),
        "domain_mode": domain_id,
        "domain_context": {
            "domain_id": domain_answer.get("domain_id"),
            "domain_name": domain_answer.get("domain_name"),
            "hazards_considered": domain_answer.get("hazards_considered", []),
            "recommended_actions": domain_answer.get("recommended_actions", [])[:5],
            "citations": domain_answer.get("citations", []),
            "limitations": domain_answer.get("limitations", []),
        },
        "operational_data_source": operational_data_source,
        "synthetic_data_notice": (
            "Permit-to-work logs, shift logs, worker locations, and plant layout are realistic synthetic operational records for demo because such plant data is proprietary. "
            "The platform supports CSV/JSON upload to replace them with real user plant data."
        ),
        "replace_with_real_data": {
            "supported": True,
            "upload_endpoints": [
                "/api/operations/upload/permit_to_work",
                "/api/operations/upload/shift_logs",
                "/api/operations/upload/worker_locations",
                "/api/operations/upload/plant_zones",
                "/api/operations/upload/equipment_registry",
                "/api/operations/upload/maintenance_work_orders",
            ],
        },
        "trained_model_used": bool(scada_signal.get("trained_model_used")),
        "process_risk_score": scada_signal.get("process_risk_score"),
        "anomaly_score": scada_signal.get("anomaly_score"),
        "risk_factors": result["risk_factors"],
        "live_signals": {
            "scada": scada_signal,
            "chemical_process": chemical_signal,
            "gas": {"source": "demo_gas_stream", "readings": gas_rows[-4:]},
            "permit": {"source": operational_data_source, "active_permits": permit_rows},
            "equipment_anomaly": equipment_signal,
            "asset_health": asset_health_signal,
            "maintenance": {"source": operational_data_source, "records": maintenance_rows},
            "cctv_ppe": cctv_signal,
            "cctv_fire_smoke": fire_smoke_signal,
            "shift_log": {"source": operational_data_source, "records": shift_rows},
            "domain": inputs.get("domain_context"),
            "operational_context": {
                "source": operational_data_source,
                "zone": zone_context,
                "active_permit": next((row for row in permit_rows if row.get("permit_id") == "PTW-1029"), permit_rows[0] if permit_rows else {}),
                "fan_work_order": next((row for row in maintenance_rows if row.get("equipment_id") == "FAN-22"), maintenance_rows[0] if maintenance_rows else {}),
                "workers_present": worker_rows if (worker_rows := inputs.get("workers") or []) else [],
                "shift_note": next((row for row in shift_rows if "gas smell" in str(row.get("note", "")).lower()), shift_rows[0] if shift_rows else {}),
            },
        },
        "incident_intelligence": {
            "similar_incidents_found": incident.get("similar_incidents_found", 0),
            "predicted_critical_risk": incident.get("predicted_critical_risk"),
            "predicted_potential_level": incident.get("predicted_potential_level"),
            "pattern_summary": incident.get("pattern_summary"),
            "top_similar_incidents": incident.get("top_similar_incidents", []),
            "prevention_priority": incident.get("prevention_priority"),
        },
        "explanation": explanation,
        "recommended_actions": list(
            dict.fromkeys(
                [
                    "Pause hot work permit PTW-1029",
                    "Evacuate workers from Zone B",
                    "Verify gas test and ventilation status",
                    "Inspect FAN-22",
                    "Review FAN-22 asset health and predicted RUL",
                    "Review similar incident cases",
                    "Preserve CCTV, SCADA, and permit evidence",
                    *result.get("recommended_actions", []),
                ]
            )
        )[:10],
        "demo_storyline": read_json("demo_scenario.json")["timeline"],
    }
