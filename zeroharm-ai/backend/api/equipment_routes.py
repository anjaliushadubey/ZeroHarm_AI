from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from equipment.equipment_anomaly_agent import equipment_model_status, predict_equipment_fault, predict_zone_equipment_risk, train_equipment_anomaly_model
from equipment.equipment_api_models import EquipmentLoadRequest, EquipmentPredictRequest
from equipment.equipment_dataset_loader import equipment_summary, load_equipment_dataset

router = APIRouter(prefix="/api/equipment", tags=["Equipment Anomaly"])


@router.post("/load")
def load(request: EquipmentLoadRequest | None = None) -> dict[str, Any]:
    try:
        return load_equipment_dataset(request.archive_path if request else None)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train")
def train() -> dict[str, Any]:
    try:
        return train_equipment_anomaly_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/summary")
def summary() -> dict[str, Any]:
    return equipment_summary()


@router.post("/predict")
def predict(request: EquipmentPredictRequest) -> dict[str, Any]:
    try:
        return predict_equipment_fault(request.input_data)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/demo-signal/{zone_id}")
def demo_signal(zone_id: str) -> dict[str, Any]:
    return predict_zone_equipment_risk(zone_id)


@router.get("/status")
def status() -> dict[str, Any]:
    return equipment_model_status()
