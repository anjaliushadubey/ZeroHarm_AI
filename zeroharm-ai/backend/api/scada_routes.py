from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import APIRouter, Body, HTTPException, Query

from scada.scada_anomaly_agent import predict_scada_anomaly, scada_anomaly_status, train_scada_anomaly_model
from scada.scada_demo_adapter import get_latest_scada_signal_for_zone
from scada.scada_fault_classifier import scada_classifier_status, train_fault_classifier
from scada.scada_model_metadata import read_scada_model_metadata
from scada.tep_rdata_converter import convert_tep_rdata

router = APIRouter(prefix="/api/scada", tags=["SCADA Process Intelligence"])


@router.post("/convert-tep")
def convert_tep(payload: dict[str, str] | None = Body(default=None)) -> dict[str, Any]:
    payload = payload or {}
    return convert_tep_rdata(payload.get("input_dir"), payload.get("output_dir"))


@router.post("/train-anomaly")
def train_anomaly() -> dict[str, Any]:
    try:
        return train_scada_anomaly_model()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train-classifier")
def train_classifier() -> dict[str, Any]:
    try:
        return train_fault_classifier()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/latest/{zone_id}")
def latest_scada(
    zone_id: str,
    mode: str = Query(default="auto", pattern="^(auto|trained|demo)$"),
    anomaly_only: bool = Query(default=False),
) -> dict[str, Any]:
    try:
        return get_latest_scada_signal_for_zone(zone_id, mode=mode, anomaly_only=anomaly_only)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/demo-signal/{zone_id}")
def demo_scada(zone_id: str) -> dict[str, Any]:
    return get_latest_scada_signal_for_zone(zone_id, mode="demo")


@router.get("/metadata")
def metadata() -> dict[str, Any]:
    return read_scada_model_metadata()


@router.post("/predict")
def predict_scada(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        if "rows" in payload:
            df = pd.DataFrame(payload["rows"])
        elif "path" in payload:
            path = Path(str(payload["path"]))
            df = pd.read_parquet(path) if path.suffix.lower() == ".parquet" else pd.read_csv(path)
        else:
            raise ValueError("Provide either JSON rows or a local CSV/parquet path.")
        return {"status": scada_anomaly_status(), "classifier": scada_classifier_status(), "predictions": predict_scada_anomaly(df)}
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
