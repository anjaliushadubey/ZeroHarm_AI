from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import APP_NAME, APP_VERSION
from app.data_loader import load_dataset
from app.risk_engine import (
    build_alerts,
    build_emergency_playbook,
    build_heatmap,
    build_permit_intelligence,
)
from app.schemas import HeatmapZone, RiskAlert, StatusResponse, TrainingStatus
from app.training import train_from_events, training_status

app = FastAPI(
    title="ZeroHarm AI API",
    description="Industrial safety intelligence API for zero-harm operations.",
    version=APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
        "training": training_status(),
    }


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
