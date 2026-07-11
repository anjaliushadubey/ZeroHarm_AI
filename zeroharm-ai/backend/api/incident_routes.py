from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from incidents.incident_api_models import (
    IncidentLoadRequest,
    IncidentPatternRequest,
    IncidentPredictRequest,
    IncidentSearchRequest,
)
from incidents.incident_pattern_agent import analyze_incident_pattern
from incidents.incident_retriever import build_incident_index, search_similar_incidents
from incidents.incident_risk_classifier import incident_classifier_status, predict_incident_risk, train_incident_classifiers
from incidents.industrial_safety_loader import load_and_clean_incidents, load_incident_summary

router = APIRouter(prefix="/api/incidents", tags=["Incident Pattern Intelligence"])


@router.post("/load")
def load_incidents(request: IncidentLoadRequest | None = None) -> dict[str, Any]:
    try:
        return load_and_clean_incidents(request.archive_path if request else None)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/build-index")
def build_index() -> dict[str, Any]:
    try:
        return build_incident_index()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train-classifiers")
def train_classifiers() -> dict[str, Any]:
    try:
        return train_incident_classifiers()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/summary")
def summary() -> dict[str, Any]:
    return load_incident_summary()


@router.get("/classifier-status")
def classifier_status() -> dict[str, Any]:
    return incident_classifier_status()


@router.post("/search")
def search(request: IncidentSearchRequest) -> dict[str, Any]:
    return search_similar_incidents(request.query, request.top_k)


@router.post("/analyze-pattern")
def analyze_pattern(request: IncidentPatternRequest) -> dict[str, Any]:
    payload = request.model_dump() if hasattr(request, "model_dump") else request.dict()
    return analyze_incident_pattern(payload)


@router.post("/predict")
def predict(request: IncidentPredictRequest) -> dict[str, Any]:
    return predict_incident_risk(request.text)
