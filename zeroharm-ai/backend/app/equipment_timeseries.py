from __future__ import annotations

import csv
import json
import math
from collections import Counter
from datetime import datetime, timedelta
from statistics import mean, pstdev
from typing import Any

from app.config import (
    EQUIPMENT_ANOMALY_CSV,
    EQUIPMENT_HISTORY_CSV,
    EQUIPMENT_TIMESERIES_MODEL_ARTIFACT,
)
from app.data_loader import write_json_file

NUMERIC_SIGNALS = ["temperature", "pressure", "vibration", "humidity"]
WINDOW_SIZE = 6
HORIZON_HOURS = 24
MIN_STD = 1e-6


def _parse_timestamp(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return datetime.fromisoformat(value)


def _load_actual_history() -> list[dict[str, Any]]:
    rows = []
    with EQUIPMENT_HISTORY_CSV.open("r", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            target_raw = row.get("failure_within_24h", row.get("faulty", "0"))
            rows.append(
                {
                    "timestamp": _parse_timestamp(row["timestamp"]),
                    "equipment_id": row["equipment_id"],
                    "equipment": row["equipment"],
                    "location": row["location"],
                    "temperature": float(row["temperature"]),
                    "pressure": float(row["pressure"]),
                    "vibration": float(row["vibration"]),
                    "humidity": float(row["humidity"]),
                    "target": int(float(target_raw)),
                }
            )
    return rows


def _load_demo_history() -> list[dict[str, Any]]:
    if not EQUIPMENT_ANOMALY_CSV.exists():
        raise FileNotFoundError(f"Equipment anomaly CSV not found: {EQUIPMENT_ANOMALY_CSV}")

    rows = []
    counters: dict[tuple[str, str], int] = {}
    base_time = datetime(2026, 1, 1, 0, 0, 0)

    with EQUIPMENT_ANOMALY_CSV.open("r", encoding="utf-8-sig", newline="") as file:
        for index, row in enumerate(csv.DictReader(file)):
            key = (row["equipment"], row["location"])
            counters[key] = counters.get(key, 0) + 1
            asset_number = counters[key] % 8
            equipment_code = row["equipment"][:3].upper()
            location_code = row["location"].replace(" ", "")[:3].upper()
            equipment_id = f"{equipment_code}-{location_code}-{asset_number:02d}"

            rows.append(
                {
                    "timestamp": base_time + timedelta(hours=index),
                    "equipment_id": equipment_id,
                    "equipment": row["equipment"],
                    "location": row["location"],
                    "temperature": float(row["temperature"]),
                    "pressure": float(row["pressure"]),
                    "vibration": float(row["vibration"]),
                    "humidity": float(row["humidity"]),
                    "target": int(float(row["faulty"])),
                }
            )

    return rows


def _load_history() -> tuple[list[dict[str, Any]], str]:
    if EQUIPMENT_HISTORY_CSV.exists():
        rows = _load_actual_history()
        source_mode = "actual_equipment_history"
    else:
        rows = _load_demo_history()
        source_mode = "derived_demo_history_from_snapshot_dataset"

    if not rows:
        raise ValueError("No equipment history rows available")

    return rows, source_mode


def _group_by_asset(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(row["equipment_id"], []).append(row)

    for equipment_id in grouped:
        grouped[equipment_id].sort(key=lambda item: item["timestamp"])

    return grouped


def _future_failure(sequence: list[dict[str, Any]], index: int, horizon_steps: int) -> int:
    future = sequence[index + 1 : index + 1 + horizon_steps]
    return int(any(row["target"] for row in future))


def _window_features(window: list[dict[str, Any]], equipment: str, location: str) -> dict[str, Any]:
    features: dict[str, Any] = {
        "equipment": equipment,
        "location": location,
    }

    for signal in NUMERIC_SIGNALS:
        values = [float(row[signal]) for row in window]
        features[f"{signal}_current"] = values[-1]
        features[f"{signal}_mean"] = mean(values)
        features[f"{signal}_max"] = max(values)
        features[f"{signal}_std"] = pstdev(values) if len(values) > 1 else 0.0
        features[f"{signal}_delta"] = values[-1] - values[0]
        features[f"{signal}_slope"] = (values[-1] - values[0]) / max(1, len(values) - 1)

    return features


def _build_windows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    windows = []
    grouped = _group_by_asset(rows)
    horizon_steps = HORIZON_HOURS

    for equipment_id, sequence in grouped.items():
        if len(sequence) < WINDOW_SIZE + 1:
            continue

        for index in range(WINDOW_SIZE - 1, len(sequence) - 1):
            window = sequence[index - WINDOW_SIZE + 1 : index + 1]
            features = _window_features(window, sequence[index]["equipment"], sequence[index]["location"])
            features["equipment_id"] = equipment_id
            features["target"] = _future_failure(sequence, index, horizon_steps)
            windows.append(features)

    return windows


def _feature_names(windows: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    numeric = sorted(
        key
        for key in windows[0]
        if key not in {"target", "equipment", "location", "equipment_id"}
    )
    categorical = ["equipment", "location"]
    return numeric, categorical


def _train_model(windows: list[dict[str, Any]]) -> dict[str, Any]:
    numeric_features, categorical_features = _feature_names(windows)
    class_rows = {
        "0": [row for row in windows if row["target"] == 0],
        "1": [row for row in windows if row["target"] == 1],
    }
    total = len(windows)
    numeric_stats: dict[str, dict[str, dict[str, float]]] = {}
    categorical_counts: dict[str, dict[str, dict[str, int]]] = {}

    for label, items in class_rows.items():
        numeric_stats[label] = {}
        categorical_counts[label] = {}

        for feature in numeric_features:
            values = [float(row[feature]) for row in items] or [0.0]
            numeric_stats[label][feature] = {
                "mean": mean(values),
                "std": max(pstdev(values), MIN_STD),
            }

        for feature in categorical_features:
            categorical_counts[label][feature] = dict(Counter(str(row[feature]) for row in items))

    return {
        "class_priors": {
            label: len(items) / total if total else 0.0 for label, items in class_rows.items()
        },
        "class_counts": {label: len(items) for label, items in class_rows.items()},
        "numeric_features": numeric_features,
        "categorical_features": categorical_features,
        "numeric_stats": numeric_stats,
        "categorical_counts": categorical_counts,
        "categorical_values": {
            feature: sorted({str(row[feature]) for row in windows}) for feature in categorical_features
        },
    }


def _gaussian_log_probability(value: float, stats: dict[str, float]) -> float:
    std = max(stats["std"], MIN_STD)
    variance = std**2
    return -0.5 * math.log(2 * math.pi * variance) - ((value - stats["mean"]) ** 2) / (2 * variance)


def _predict_with_model(model: dict[str, Any], features: dict[str, Any]) -> dict[str, Any]:
    log_scores: dict[str, float] = {}

    for label in ["0", "1"]:
        prior = max(float(model["class_priors"].get(label, 0.0)), 1e-12)
        log_score = math.log(prior)

        for feature in model["numeric_features"]:
            log_score += _gaussian_log_probability(
                float(features.get(feature, 0.0)),
                model["numeric_stats"][label][feature],
            )

        for feature in model["categorical_features"]:
            counts = model["categorical_counts"][label][feature]
            class_count = int(model["class_counts"][label])
            vocabulary_size = max(1, len(model["categorical_values"][feature]))
            count = counts.get(str(features.get(feature, "")), 0)
            log_score += math.log((count + 1) / (class_count + vocabulary_size))

        log_scores[label] = log_score

    max_log = max(log_scores.values())
    exp_scores = {label: math.exp(value - max_log) for label, value in log_scores.items()}
    total = sum(exp_scores.values()) or 1.0
    return {
        "failure_probability": round(exp_scores["1"] / total, 4),
        "predicted_failure_within_horizon": exp_scores["1"] / total >= 0.35,
    }


def _evaluate(windows: list[dict[str, Any]]) -> dict[str, float | int]:
    train_windows = [row for index, row in enumerate(windows) if index % 5 != 0]
    test_windows = [row for index, row in enumerate(windows) if index % 5 == 0]
    model = _train_model(train_windows)
    correct = 0
    failure_total = 0
    failure_found = 0

    for row in test_windows:
        prediction = _predict_with_model(model, row)
        predicted = prediction["predicted_failure_within_horizon"]
        actual = bool(row["target"])

        if predicted == actual:
            correct += 1
        if actual:
            failure_total += 1
            if predicted:
                failure_found += 1

    return {
        "accuracy": round(correct / len(test_windows), 4) if test_windows else 0.0,
        "recall_failure": round(failure_found / failure_total, 4) if failure_total else 0.0,
        "test_windows": len(test_windows),
    }


def _trend_drivers(features: dict[str, Any]) -> list[str]:
    drivers = []
    for signal in NUMERIC_SIGNALS:
        slope = float(features.get(f"{signal}_slope", 0.0))
        delta = float(features.get(f"{signal}_delta", 0.0))
        if abs(delta) > 0:
            direction = "rising" if delta > 0 else "falling"
            drivers.append(f"{signal} is {direction} across the recent window (delta {delta:.2f}, slope {slope:.2f}).")

    return drivers[:4] or ["No strong trend detected; risk comes from the combined recent pattern."]


def train_equipment_timeseries_model() -> dict[str, Any]:
    rows, source_mode = _load_history()
    windows = _build_windows(rows)
    if not windows:
        raise ValueError("Not enough equipment history to build time-series windows")

    model = _train_model(windows)
    evaluation = _evaluate(windows)
    artifact = {
        "model_type": "rolling_window_predictive_maintenance_classifier",
        "source_mode": source_mode,
        "source_file": str(EQUIPMENT_HISTORY_CSV if EQUIPMENT_HISTORY_CSV.exists() else EQUIPMENT_ANOMALY_CSV),
        "source_records": len(rows),
        "training_windows": len(windows),
        "window_size": WINDOW_SIZE,
        "horizon_hours": HORIZON_HOURS,
        "target": "failure_within_24h",
        "evaluation": evaluation,
        "model": model,
        "required_real_history_schema": [
            "timestamp",
            "equipment_id",
            "equipment",
            "location",
            "temperature",
            "pressure",
            "vibration",
            "humidity",
            "failure_within_24h",
        ],
        "notes": "Uses rolling-window trend features. If data/training/equipment_history/equipment_history.csv exists, it trains from actual asset history; otherwise it builds a deterministic demo history from the anomaly dataset.",
    }
    write_json_file(EQUIPMENT_TIMESERIES_MODEL_ARTIFACT, artifact)
    return artifact


def equipment_timeseries_status() -> dict[str, Any]:
    if not EQUIPMENT_TIMESERIES_MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(EQUIPMENT_TIMESERIES_MODEL_ARTIFACT),
            "source_records": 0,
            "training_windows": 0,
            "accuracy": None,
            "recall_failure": None,
            "horizon_hours": HORIZON_HOURS,
            "message": "Equipment time-series model has not been trained yet.",
        }

    with EQUIPMENT_TIMESERIES_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    evaluation = artifact.get("evaluation", {})
    return {
        "trained": True,
        "artifact_path": str(EQUIPMENT_TIMESERIES_MODEL_ARTIFACT),
        "source_records": int(artifact.get("source_records", 0)),
        "training_windows": int(artifact.get("training_windows", 0)),
        "accuracy": evaluation.get("accuracy"),
        "recall_failure": evaluation.get("recall_failure"),
        "horizon_hours": int(artifact.get("horizon_hours", HORIZON_HOURS)),
        "message": "Equipment time-series predictive maintenance model is trained.",
    }


def predict_equipment_timeseries(payload: dict[str, Any]) -> dict[str, Any]:
    if not EQUIPMENT_TIMESERIES_MODEL_ARTIFACT.exists():
        train_equipment_timeseries_model()

    with EQUIPMENT_TIMESERIES_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    readings = payload["readings"][-WINDOW_SIZE:]
    if len(readings) < 3:
        raise ValueError("At least 3 recent readings are required")

    window = [
        {
            "temperature": float(reading["temperature"]),
            "pressure": float(reading["pressure"]),
            "vibration": float(reading["vibration"]),
            "humidity": float(reading["humidity"]),
        }
        for reading in readings
    ]
    features = _window_features(window, payload["equipment"], payload["location"])
    prediction = _predict_with_model(artifact["model"], features)
    probability = prediction["failure_probability"]

    if probability >= 0.7:
        risk_level = "critical"
        actions = [
            "Plan controlled shutdown or standby asset handover.",
            "Inspect vibration, pressure, and thermal condition before next operating cycle.",
        ]
    elif probability >= 0.35:
        risk_level = "watch"
        actions = [
            "Schedule inspection within the prediction horizon.",
            "Increase monitoring frequency and compare against maintenance history.",
        ]
    else:
        risk_level = "normal"
        actions = ["Continue routine monitoring and keep trend history flowing."]

    return {
        **prediction,
        "horizon_hours": int(artifact.get("horizon_hours", HORIZON_HOURS)),
        "risk_level": risk_level,
        "trend_drivers": _trend_drivers(features),
        "recommended_actions": actions,
    }
