from __future__ import annotations

import json
from datetime import datetime, timezone
from statistics import quantiles
from typing import Any

from app.config import MODEL_ARTIFACT, TRAINING_DIR
from app.data_loader import write_json_file


def _percentile(values: list[float], fallback: float, bucket: int) -> float:
    if len(values) < 2:
        return fallback

    cuts = quantiles(values, n=100, method="inclusive")
    return float(cuts[bucket - 1])


def training_status() -> dict[str, Any]:
    if not MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(MODEL_ARTIFACT),
            "source_records": 0,
            "message": "No trained model artifact exists yet.",
        }

    with MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    return {
        "trained": True,
        "artifact_path": str(MODEL_ARTIFACT),
        "source_records": int(artifact.get("source_records", 0)),
        "message": "Risk model artifact is available.",
    }


def train_from_events(filename: str = "safety_events.json") -> dict[str, Any]:
    source_path = TRAINING_DIR / filename
    if not source_path.exists():
        raise FileNotFoundError(f"Training file not found: {source_path}")

    with source_path.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not isinstance(events, list) or not events:
        raise ValueError("Training data must be a non-empty JSON array")

    incident_events = [event for event in events if event.get("incident_occurred")]
    risk_events = incident_events or events
    gas_values = [float(event.get("gas_ppm", 0)) for event in risk_events]
    pressure_deltas = [abs(float(event.get("pressure_kpa", 101.3)) - 101.3) for event in risk_events]

    base_rate = len(incident_events) / len(events)
    boolean_features = [
        "active_hot_work",
        "active_confined_space",
        "maintenance_active",
        "worker_exposure",
        "shift_handover",
        "prior_incident_zone",
    ]
    feature_weights: dict[str, int] = {}

    for feature in boolean_features:
        matching = [event for event in events if event.get(feature)]
        if not matching:
            feature_weights[feature] = 5
            continue

        incident_rate = len([event for event in matching if event.get("incident_occurred")]) / len(matching)
        lift = max(0.0, incident_rate - base_rate)
        feature_weights[feature] = max(5, min(26, round(8 + lift * 40)))

    artifact = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "source_file": str(source_path),
        "source_records": len(events),
        "positive_incident_records": len(incident_events),
        "thresholds": {
            "elevated_gas_ppm": round(max(25.0, _percentile(gas_values, 35.0, 70)), 2),
            "critical_gas_ppm": round(max(50.0, _percentile(gas_values, 60.0, 90)), 2),
            "pressure_delta_kpa": round(max(8.0, _percentile(pressure_deltas, 12.0, 75)), 2),
            "max_workers_per_zone": 8,
        },
        "feature_weights": {
            "gas": 28,
            "permit_overlap": max(feature_weights["active_hot_work"], feature_weights["active_confined_space"]),
            "maintenance": feature_weights["maintenance_active"],
            "worker_exposure": feature_weights["worker_exposure"],
            "shift_handover": feature_weights["shift_handover"],
            "incident_history": feature_weights["prior_incident_zone"],
        },
        "notes": "Pure-Python baseline trainer. Replace with supervised ML when enough labeled site data is available.",
    }

    write_json_file(MODEL_ARTIFACT, artifact)
    return artifact
