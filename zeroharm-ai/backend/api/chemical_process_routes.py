from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from chemical_process.chemical_fault_agent import chemical_fault_status, demo_chemical_process_signal, predict_chemical_fault, train_chemical_fault_model
from chemical_process.chemical_process_api_models import ChemicalLoadRequest, ChemicalPredictRequest
from chemical_process.chemical_process_loader import chemical_process_summary, load_chemical_process_dataset
from chemical_process.chemical_time_to_fault_agent import time_to_fault_status, train_time_to_fault_model

router = APIRouter(prefix="/api/chemical-process", tags=["Chemical Process"])


@router.post("/load")
def load(request: ChemicalLoadRequest | None = None) -> dict[str, Any]:
    try:
        return load_chemical_process_dataset(request.archive_path if request else None)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train-fault")
def train_fault() -> dict[str, Any]:
    try:
        return train_chemical_fault_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train-time-to-fault")
def train_time_to_fault() -> dict[str, Any]:
    try:
        return train_time_to_fault_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/summary")
def summary() -> dict[str, Any]:
    return chemical_process_summary()


@router.get("/demo-signal/{zone_id}")
def demo_signal(zone_id: str) -> dict[str, Any]:
    return demo_chemical_process_signal(zone_id)


@router.post("/predict")
def predict(request: ChemicalPredictRequest) -> dict[str, Any]:
    try:
        return predict_chemical_fault(request.input_data)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/status")
def status() -> dict[str, Any]:
    return {"fault": chemical_fault_status(), "time_to_fault": time_to_fault_status()}
