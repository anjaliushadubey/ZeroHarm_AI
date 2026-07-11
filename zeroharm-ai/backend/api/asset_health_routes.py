from __future__ import annotations

from fastapi import APIRouter, HTTPException

from asset_health.ai4i_failure_agent import predict_failure_modes, predict_machine_failure, train_ai4i_failure_models
from asset_health.ai4i_loader import ai4i_summary, load_ai4i_dataset
from asset_health.asset_health_api_models import FailurePredictionRequest, LoadArchiveRequest, RulPredictionRequest, TrainCmapssRequest
from asset_health.asset_health_fusion_agent import asset_health_status, get_asset_health_signal
from asset_health.cmapss_loader import cmapss_summary, load_cmapss_datasets
from asset_health.cmapss_rul_agent import predict_rul, train_cmapss_rul_model

router = APIRouter(prefix="/api/asset-health", tags=["Asset Health"])


@router.post("/load-cmapss")
def load_cmapss(request: LoadArchiveRequest | None = None) -> dict[str, object]:
    try:
        return load_cmapss_datasets(request.archive_path if request else None)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train-cmapss")
def train_cmapss(request: TrainCmapssRequest | None = None) -> dict[str, object]:
    request = request or TrainCmapssRequest()
    try:
        return train_cmapss_rul_model(request.dataset, train_all=request.train_all)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/load-ai4i")
def load_ai4i(request: LoadArchiveRequest | None = None) -> dict[str, object]:
    try:
        return load_ai4i_dataset(request.archive_path if request else None)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train-ai4i")
def train_ai4i() -> dict[str, object]:
    try:
        return train_ai4i_failure_models()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/status")
def status() -> dict[str, object]:
    return {**asset_health_status(), "cmapss_summary": cmapss_summary(), "ai4i_summary": ai4i_summary()}


@router.get("/demo-signal/{zone_id}")
def demo_signal(zone_id: str) -> dict[str, object]:
    return get_asset_health_signal("FAN-22" if zone_id == "ZONE_B" else "PUMP-11", zone_id, {"gas_rising": zone_id == "ZONE_B", "hot_work": zone_id == "ZONE_B", "scada_anomaly": zone_id == "ZONE_B"})


@router.get("/asset/{asset_id}")
def asset_signal(asset_id: str) -> dict[str, object]:
    zone_id = "ZONE_B" if asset_id == "FAN-22" else "ZONE_A"
    return get_asset_health_signal(asset_id, zone_id, {"gas_rising": asset_id == "FAN-22", "hot_work": asset_id == "FAN-22", "scada_anomaly": asset_id == "FAN-22"})


@router.post("/predict-rul")
def predict_asset_rul(request: RulPredictionRequest) -> dict[str, object]:
    try:
        return predict_rul({"asset_id": request.asset_id, **request.features})
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/predict-failure")
def predict_asset_failure(request: FailurePredictionRequest) -> dict[str, object]:
    try:
        payload = {"asset_id": request.asset_id, **request.features}
        failure = predict_machine_failure(payload)
        modes = predict_failure_modes(payload)
        return {**failure, **modes}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

