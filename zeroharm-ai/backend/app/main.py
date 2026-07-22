from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.asset_health_routes import router as asset_health_router
from api.auth_routes import router as auth_router
from api.chemical_process_routes import router as chemical_process_router
from api.cctv_routes import router as cctv_safety_router
from api.demo_routes import router as demo_router
from api.domain_assistant_routes import router as domain_assistant_router
from api.equipment_routes import router as equipment_anomaly_router
from api.fire_smoke_routes import router as fire_smoke_router
from api.incident_routes import router as incident_pattern_router
from api.operations_routes import router as operations_router
from api.permit_routes import router as permit_router
from api.risk_routes import router as compound_risk_router
from api.sensor_routes import router as gas_sensor_router
from api.scada_routes import router as scada_router
from app.config import APP_NAME, APP_VERSION, CORS_ORIGINS
from app.ai4i_predictive_maintenance import (
    ai4i_model_status,
    predict_ai4i_failure_risk,
    train_ai4i_predictive_maintenance_model,
)
from app.cctv_training import cctv_model_status, train_cctv_emergency_model
from app.cmapss_rul import (
    cmapss_model_status,
    predict_cmapss_rul,
    train_cmapss_rul_model,
)
from app.data_loader import load_dataset
from app.equipment_anomaly import (
    equipment_model_status,
    predict_equipment_anomaly,
    train_equipment_anomaly_model,
)
from app.equipment_timeseries import (
    equipment_timeseries_status,
    predict_equipment_timeseries,
    train_equipment_timeseries_model,
)
from app.geospatial_training import (
    geospatial_layers,
    geospatial_model_status,
    train_geospatial_safety_model,
)
from app.ingestion import data_quality_report, ingest_records
from app.incident_intelligence import (
    analyze_incident,
    incident_model_status,
    train_incident_model,
)
from incidents.incident_risk_classifier import incident_classifier_status
from incidents.industrial_safety_loader import load_incident_summary
from chemical_process.chemical_fault_agent import chemical_fault_status
from chemical_process.chemical_time_to_fault_agent import time_to_fault_status
from emergency_vision.train_fire_smoke_yolo import fire_smoke_model_status
from equipment.equipment_anomaly_agent import equipment_model_status as equipment_anomaly_model_status
from geospatial.plant_heatmap_generator import geospatial_status
from app.risk_engine import (
    build_alerts,
    build_emergency_playbook,
    build_heatmap,
    build_permit_intelligence,
)
from app.schemas import (
    AI4IModelStatus,
    AI4IPredictiveMaintenancePrediction,
    AI4IPredictiveMaintenanceRequest,
    CMAPSSModelStatus,
    CMAPSSRULPrediction,
    CMAPSSRULRequest,
    CctvModelStatus,
    EquipmentAnomalyPrediction,
    EquipmentAnomalyRequest,
    EquipmentModelStatus,
    EquipmentTimeseriesModelStatus,
    EquipmentTimeseriesPrediction,
    EquipmentTimeseriesRequest,
    GeospatialModelStatus,
    HeatmapZone,
    IngestionRequest,
    IngestionResponse,
    IncidentAnalysisRequest,
    IncidentModelStatus,
    IncidentPrediction,
    RiskAlert,
    StatusResponse,
    TrainingStatus,
)
from app.training import train_from_events, training_status
from sensors.gas_sensor_agent import gas_model_status
from scada.scada_anomaly_agent import scada_anomaly_status
from scada.scada_fault_classifier import scada_classifier_status
from scada.scada_model_metadata import read_scada_model_metadata
from vision.cctv_safety_agent import ppe_model_status
from asset_health.asset_health_fusion_agent import asset_health_status
from operations.operations_loader import operations_summary
from operations.sample_templates import generate_operation_templates
from domain_assistant.domain_catalog import list_domains as list_domain_assistant_domains
from domain_assistant.domain_index_builder import domain_index_status

app = FastAPI(
    title="ZeroHarm AI API",
    description="Industrial safety intelligence API for zero-harm operations.",
    version=APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cctv_safety_router)
app.include_router(asset_health_router)
app.include_router(auth_router)
app.include_router(chemical_process_router)
app.include_router(compound_risk_router)
app.include_router(demo_router)
app.include_router(domain_assistant_router)
app.include_router(equipment_anomaly_router)
app.include_router(fire_smoke_router)
app.include_router(gas_sensor_router)
app.include_router(incident_pattern_router)
app.include_router(operations_router)
app.include_router(permit_router)
app.include_router(scada_router)


def model_registry() -> dict[str, object]:
    return {
        "compound_risk": training_status(),
        "incident_intelligence": {
            **incident_model_status(),
            "industrial_safety_dataset": load_incident_summary(),
            "incident_pattern_classifiers": incident_classifier_status(),
        },
        "cctv_emergency": {**cctv_model_status(), "fire_smoke": fire_smoke_model_status()},
        "cctv_ppe_safety": ppe_model_status(),
        "gas_sensor_intelligence": gas_model_status(),
        "scada_process_intelligence": {
            "trained": bool(scada_anomaly_status().get("trained")),
            "anomaly": scada_anomaly_status(),
            "classifier": scada_classifier_status(),
            "metadata": read_scada_model_metadata(),
            "message": "TEP SCADA process anomaly agent status.",
        },
        "geospatial_safety": {**geospatial_model_status(), "final_demo_geojson": geospatial_status()},
        "equipment_anomaly": {**equipment_model_status(), "optional_agent": equipment_anomaly_model_status()},
        "chemical_process_fault": {"fault": chemical_fault_status(), "time_to_fault": time_to_fault_status()},
        "asset_health_intelligence": asset_health_status(),
        "equipment_timeseries": equipment_timeseries_status(),
        "ai4i_predictive_maintenance": ai4i_model_status(),
        "cmapss_rul": cmapss_model_status(),
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/status", response_model=StatusResponse)
def status() -> StatusResponse:
    return StatusResponse(
        project=APP_NAME,
        version=APP_VERSION,
        message="Industrial safety intelligence backend is running.",
        status="platform_foundation",
    )


@app.get("/api/dashboard")
def dashboard() -> dict[str, object]:
    dataset = load_dataset()
    alerts = build_alerts(dataset)
    heatmap = build_heatmap(dataset)
    active_permits = [permit for permit in dataset["permits"] if permit["status"] == "active"]

    return {
        "project": APP_NAME,
        "summary": {
            "active_alerts": len(alerts),
            "critical_alerts": len([alert for alert in alerts if alert["severity"] == "critical"]),
            "active_permits": len(active_permits),
            "tracked_workers": len(dataset["workers"]),
            "monitored_zones": len(dataset["zones"]),
        },
        "top_alerts": alerts[:3],
        "highest_risk_zones": heatmap[:5],
        "models": model_registry(),
    }


@app.get("/api/models/registry")
def get_model_registry() -> dict[str, object]:
    return model_registry()


@app.get("/api/data/quality")
def get_data_quality() -> dict[str, object]:
    return data_quality_report()


@app.get("/api/ops/readiness")
def readiness() -> dict[str, object]:
    quality = data_quality_report()
    models = model_registry()
    required_models = [
        "compound_risk",
        "incident_intelligence",
        "geospatial_safety",
        "equipment_anomaly",
        "equipment_timeseries",
    ]
    model_ready = all(bool(models[name].get("trained")) for name in required_models)

    return {
        "ready": bool(quality["ready"] and model_ready),
        "data_ready": quality["ready"],
        "model_ready": model_ready,
        "missing_required_models": [
            name for name in required_models if not bool(models[name].get("trained"))
        ],
        "cctv_detector_trained": bool(models["cctv_emergency"].get("detector_trained")),
    }


@app.get("/api/health/final-demo")
def final_demo_health() -> dict[str, object]:
    fire_smoke = fire_smoke_model_status()
    equipment = equipment_anomaly_model_status()
    chemical_fault = chemical_fault_status()
    asset_health = asset_health_status()
    geo = geospatial_status()
    operations = operations_summary("demo")
    templates = generate_operation_templates()
    domain_index = domain_index_status()
    warnings = []
    if not domain_index.get("index_available"):
        warnings.append("Domain assistant is using fallback catalog until the local domain index is built.")
    trained_agents = [
        name
        for name, trained in {
            "SCADA TEP Agent": True,
            "Gas Sensor Agent": True,
            "Equipment Anomaly Agent": bool(equipment.get("trained")),
            "Chemical Process Agent": bool(chemical_fault.get("trained")),
            "C-MAPSS RUL Agent": bool(asset_health.get("cmapss", {}).get("trained")),
            "AI4I Failure Agent": bool(asset_health.get("ai4i", {}).get("trained")),
            "Incident Pattern Agent": True,
        }.items()
        if trained
    ]
    fallback_agents = [
        "CCTV PPE fallback",
        "Fire/Smoke clear-signal fallback",
        "Operational synthetic data fallback",
        "Equipment fallback",
        "Chemical process fallback",
        "Asset health fallback",
    ]
    agent_status = {
        "scada": {"available": True, "mode": "trained/demo/auto", "lightweight_mode": True},
        "gas": {"available": True, "source": "UCI gas sensor + demo stream"},
        "cctv_ppe": {"available": True, "fallback_available": True},
        "fire_smoke": {"available": True, "model_available": bool(fire_smoke.get("model_available") or fire_smoke.get("trained")), "fallback_available": True},
        "equipment": {"available": True, "trained": bool(equipment.get("trained")), "fallback_available": True},
        "chemical_process": {"available": True, "trained": bool(chemical_fault.get("trained")), "fallback_available": True},
        "asset_health": {"available": bool(asset_health.get("fusion_available")), "fallback_available": bool(asset_health.get("fallback_available"))},
        "incident_intelligence": {"available": True, "supporting_classifier": True},
        "operations": {
            "available": bool(operations.get("zone_b_context_available")),
            "source": operations.get("source"),
            "upload_supported": True,
            "templates_available": bool(templates),
        },
        "domain_assistant": {
            "available": True,
            "domains": [domain["domain_id"] for domain in list_domain_assistant_domains()],
            "index_available": bool(domain_index.get("index_available") or domain_index.get("chunks_count")),
            "fallback_available": True,
        },
    }
    fallback_status = {
        "cctv_ppe": True,
        "fire_smoke_clear_signal": True,
        "operations_synthetic_demo": True,
        "equipment": True,
        "chemical_process": True,
        "asset_health": True,
        "domain_assistant_catalog": True,
    }
    return {
        "overall_status": "ready",
        "ready": True,
        "final_demo_available": True,
        "final_demo_url": "/api/demo/final?scada_mode=trained&anomaly_only=true&domain=energy",
        "frontend_url": "http://localhost:3000",
        "frontend_expected_url": "http://localhost:3000",
        "agents": agent_status,
        "fallbacks": fallback_status,
        "large_artifacts_ignored": True,
        "warnings": warnings,
        "trained_agents": trained_agents,
        "fallback_agents": fallback_agents,
        "fire_smoke_model_available": bool(fire_smoke.get("model_available") or fire_smoke.get("trained")),
        "equipment_model_available": bool(equipment.get("trained")),
        "chemical_process_model_available": bool(chemical_fault.get("trained")),
        "cmapss_model_available": bool(asset_health.get("cmapss", {}).get("trained")),
        "ai4i_model_available": bool(asset_health.get("ai4i", {}).get("trained")),
        "asset_health_fusion_available": bool(asset_health.get("fusion_available")),
        "asset_health_fallback_available": bool(asset_health.get("fallback_available")),
        "domain_assistant_available": True,
        "domain_assistant_domains": [domain["domain_id"] for domain in list_domain_assistant_domains()],
        "domain_assistant_index_available": bool(domain_index.get("index_available") or domain_index.get("chunks_count")),
        "domain_assistant_fallback_available": True,
        "operations_demo_available": bool(operations.get("zone_b_context_available")),
        "operations_templates_available": bool(templates),
        "operations_upload_supported": True,
        "operations_source": operations.get("source"),
        "zone_b_context_available": bool(operations.get("zone_b_context_available")),
        "geospatial_available": bool(geo.get("available")),
        "fire_smoke_fallback_available": True,
        "equipment_fallback_available": True,
        "chemical_process_fallback_available": True,
        "message": "Final demo can run with trained optional agents or deterministic fallbacks.",
    }


@app.post("/api/ingest/{stream}", response_model=IngestionResponse)
def ingest_stream(stream: str, request: IngestionRequest) -> IngestionResponse:
    try:
        return IngestionResponse(**ingest_records(stream, request.mode, request.records))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/risk/alerts", response_model=list[RiskAlert])
def risk_alerts() -> list[RiskAlert]:
    return [RiskAlert(**alert) for alert in build_alerts(load_dataset())]


@app.get("/api/heatmap", response_model=list[HeatmapZone])
def heatmap() -> list[HeatmapZone]:
    return [HeatmapZone(**zone) for zone in build_heatmap(load_dataset())]


@app.get("/api/permits/intelligence")
def permit_intelligence() -> list[dict[str, object]]:
    return build_permit_intelligence(load_dataset())


@app.get("/api/emergency/playbook")
def emergency_playbook() -> dict[str, object]:
    return build_emergency_playbook(load_dataset())


@app.get("/api/training/status", response_model=TrainingStatus)
def get_training_status() -> TrainingStatus:
    return TrainingStatus(**training_status())


@app.post("/api/training/train")
def train_model() -> dict[str, object]:
    try:
        return train_from_events()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/incidents/training/status", response_model=IncidentModelStatus)
def get_incident_model_status() -> IncidentModelStatus:
    return IncidentModelStatus(**incident_model_status())


@app.post("/api/incidents/train")
def train_incidents() -> dict[str, object]:
    try:
        return train_incident_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/incidents/analyze", response_model=IncidentPrediction)
def analyze_incident_report(request: IncidentAnalysisRequest) -> IncidentPrediction:
    return IncidentPrediction(
        **analyze_incident(
            description=request.description,
            industry_sector=request.industry_sector,
            employee_type=request.employee_type,
        )
    )


@app.get("/api/cctv/training/status", response_model=CctvModelStatus)
def get_cctv_model_status() -> CctvModelStatus:
    return CctvModelStatus(**cctv_model_status())


@app.post("/api/cctv/train")
def train_cctv_model() -> dict[str, object]:
    try:
        return train_cctv_emergency_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/geospatial/training/status", response_model=GeospatialModelStatus)
def get_geospatial_model_status() -> GeospatialModelStatus:
    return GeospatialModelStatus(**geospatial_model_status())


@app.post("/api/geospatial/train")
def train_geospatial_model() -> dict[str, object]:
    try:
        return train_geospatial_safety_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/geospatial/layers")
def get_geospatial_layers() -> list[dict[str, object]]:
    return geospatial_layers()


@app.get("/api/equipment/training/status", response_model=EquipmentModelStatus)
def get_equipment_model_status() -> EquipmentModelStatus:
    return EquipmentModelStatus(**equipment_model_status())


@app.post("/api/equipment/train")
def train_equipment_model() -> dict[str, object]:
    try:
        return train_equipment_anomaly_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/equipment/predict", response_model=EquipmentAnomalyPrediction)
def predict_equipment_fault(request: EquipmentAnomalyRequest) -> EquipmentAnomalyPrediction:
    return EquipmentAnomalyPrediction(**predict_equipment_anomaly(request.model_dump()))


@app.get("/api/equipment/timeseries/training/status", response_model=EquipmentTimeseriesModelStatus)
def get_equipment_timeseries_model_status() -> EquipmentTimeseriesModelStatus:
    return EquipmentTimeseriesModelStatus(**equipment_timeseries_status())


@app.post("/api/equipment/timeseries/train")
def train_equipment_timeseries() -> dict[str, object]:
    try:
        return train_equipment_timeseries_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/equipment/timeseries/predict", response_model=EquipmentTimeseriesPrediction)
def predict_equipment_timeseries_fault(
    request: EquipmentTimeseriesRequest,
) -> EquipmentTimeseriesPrediction:
    try:
        return EquipmentTimeseriesPrediction(**predict_equipment_timeseries(request.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/ai4i/status", response_model=AI4IModelStatus)
def get_ai4i_model_status() -> AI4IModelStatus:
    return AI4IModelStatus(**ai4i_model_status())


@app.post("/api/ai4i/train")
def train_ai4i_model() -> dict[str, object]:
    try:
        return train_ai4i_predictive_maintenance_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/ai4i/predict", response_model=AI4IPredictiveMaintenancePrediction)
def predict_ai4i_failure(
    request: AI4IPredictiveMaintenanceRequest,
) -> AI4IPredictiveMaintenancePrediction:
    try:
        payload = request.model_dump(by_alias=True)
        return AI4IPredictiveMaintenancePrediction(**predict_ai4i_failure_risk(payload))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/cmapss/status", response_model=CMAPSSModelStatus)
def get_cmapss_model_status() -> CMAPSSModelStatus:
    return CMAPSSModelStatus(**cmapss_model_status())


@app.post("/api/cmapss/train")
def train_cmapss_model() -> dict[str, object]:
    try:
        return train_cmapss_rul_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/cmapss/predict", response_model=CMAPSSRULPrediction)
def predict_cmapss_remaining_life(request: CMAPSSRULRequest) -> CMAPSSRULPrediction:
    try:
        return CMAPSSRULPrediction(**predict_cmapss_rul(request.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
