from __future__ import annotations

import csv
import json
import math
from collections import Counter
from statistics import mean, pstdev
from typing import Any

from app.config import EQUIPMENT_ANOMALY_CSV, EQUIPMENT_MODEL_ARTIFACT
from app.data_loader import write_json_file

NUMERIC_FEATURES = ["temperature", "pressure", "vibration", "humidity"]
CATEGORICAL_FEATURES = ["equipment", "location"]
MIN_STD = 1e-6


def _load_rows() -> list[dict[str, Any]]:
    if not EQUIPMENT_ANOMALY_CSV.exists():
        raise FileNotFoundError(f"Equipment anomaly CSV not found: {EQUIPMENT_ANOMALY_CSV}")

    rows = []
    with EQUIPMENT_ANOMALY_CSV.open("r", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            rows.append(
                {
                    "temperature": float(row["temperature"]),
                    "pressure": float(row["pressure"]),
                    "vibration": float(row["vibration"]),
                    "humidity": float(row["humidity"]),
                    "equipment": row["equipment"],
                    "location": row["location"],
                    "faulty": int(float(row["faulty"])),
                }
            )

    if not rows:
        raise ValueError("Equipment anomaly CSV has no usable rows")

    return rows


def _train_model(rows: list[dict[str, Any]]) -> dict[str, Any]:
    class_rows = {
        "0": [row for row in rows if row["faulty"] == 0],
        "1": [row for row in rows if row["faulty"] == 1],
    }
    total = len(rows)
    numeric_stats: dict[str, dict[str, dict[str, float]]] = {}
    categorical_counts: dict[str, dict[str, dict[str, int]]] = {}

    for label, items in class_rows.items():
        numeric_stats[label] = {}
        categorical_counts[label] = {}

        for feature in NUMERIC_FEATURES:
            values = [row[feature] for row in items]
            numeric_stats[label][feature] = {
                "mean": mean(values),
                "std": max(pstdev(values), MIN_STD),
            }

        for feature in CATEGORICAL_FEATURES:
            categorical_counts[label][feature] = dict(Counter(row[feature] for row in items))

    return {
        "class_priors": {label: len(items) / total for label, items in class_rows.items()},
        "class_counts": {label: len(items) for label, items in class_rows.items()},
        "numeric_stats": numeric_stats,
        "categorical_counts": categorical_counts,
        "categorical_values": {
            feature: sorted({row[feature] for row in rows}) for feature in CATEGORICAL_FEATURES
        },
    }


def _gaussian_log_probability(value: float, feature_stats: dict[str, float]) -> float:
    std = max(feature_stats["std"], MIN_STD)
    variance = std**2
    return -0.5 * math.log(2 * math.pi * variance) - ((value - feature_stats["mean"]) ** 2) / (2 * variance)


def _predict_with_model(model: dict[str, Any], sample: dict[str, Any]) -> dict[str, Any]:
    log_scores: dict[str, float] = {}

    for label in ["0", "1"]:
        log_score = math.log(max(float(model["class_priors"][label]), 1e-12))

        for feature in NUMERIC_FEATURES:
            log_score += _gaussian_log_probability(
                float(sample[feature]),
                model["numeric_stats"][label][feature],
            )

        for feature in CATEGORICAL_FEATURES:
            counts = model["categorical_counts"][label][feature]
            class_count = int(model["class_counts"][label])
            vocabulary_size = max(1, len(model["categorical_values"][feature]))
            count = counts.get(str(sample[feature]), 0)
            log_score += math.log((count + 1) / (class_count + vocabulary_size))

        log_scores[label] = log_score

    max_log = max(log_scores.values())
    exp_scores = {label: math.exp(value - max_log) for label, value in log_scores.items()}
    total = sum(exp_scores.values()) or 1.0
    faulty_probability = exp_scores["1"] / total

    return {
        "faulty_probability": round(faulty_probability, 4),
        "predicted_faulty": faulty_probability >= 0.35,
    }


def _evaluate(rows: list[dict[str, Any]]) -> dict[str, float | int]:
    train_rows = [row for index, row in enumerate(rows) if index % 5 != 0]
    test_rows = [row for index, row in enumerate(rows) if index % 5 == 0]
    model = _train_model(train_rows)
    correct = 0
    faulty_total = 0
    faulty_found = 0

    for row in test_rows:
        prediction = _predict_with_model(model, row)
        predicted_faulty = prediction["predicted_faulty"]
        actual_faulty = bool(row["faulty"])

        if predicted_faulty == actual_faulty:
            correct += 1
        if actual_faulty:
            faulty_total += 1
            if predicted_faulty:
                faulty_found += 1

    return {
        "accuracy": round(correct / len(test_rows), 4),
        "recall_faulty": round(faulty_found / faulty_total, 4) if faulty_total else 0.0,
        "test_records": len(test_rows),
    }


def _feature_drivers(model: dict[str, Any], sample: dict[str, Any]) -> list[str]:
    drivers = []
    faulty_stats = model["numeric_stats"]["1"]
    normal_stats = model["numeric_stats"]["0"]

    for feature in NUMERIC_FEATURES:
        value = float(sample[feature])
        normal_mean = normal_stats[feature]["mean"]
        normal_std = normal_stats[feature]["std"]
        faulty_mean = faulty_stats[feature]["mean"]

        if abs(value - normal_mean) >= normal_std:
            direction = "above" if value > normal_mean else "below"
            drivers.append(
                f"{feature} is {direction} normal baseline and near faulty profile mean {faulty_mean:.2f}"
            )

    if not drivers:
        drivers.append("No single sensor is extreme; probability comes from combined feature pattern.")

    return drivers[:4]


def train_equipment_anomaly_model() -> dict[str, Any]:
    rows = _load_rows()
    model = _train_model(rows)
    evaluation = _evaluate(rows)
    artifact = {
        "model_type": "gaussian_naive_bayes_equipment_fault_classifier",
        "source_file": str(EQUIPMENT_ANOMALY_CSV),
        "source_records": len(rows),
        "features": NUMERIC_FEATURES + CATEGORICAL_FEATURES,
        "target": "faulty",
        "evaluation": evaluation,
        "model": model,
        "notes": "Dependency-free baseline for equipment fault probability from sensor and equipment context.",
    }
    write_json_file(EQUIPMENT_MODEL_ARTIFACT, artifact)
    return artifact


def equipment_model_status() -> dict[str, Any]:
    if not EQUIPMENT_MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(EQUIPMENT_MODEL_ARTIFACT),
            "source_records": 0,
            "accuracy": None,
            "recall_faulty": None,
            "message": "Equipment anomaly model has not been trained yet.",
        }

    with EQUIPMENT_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    evaluation = artifact.get("evaluation", {})
    return {
        "trained": True,
        "artifact_path": str(EQUIPMENT_MODEL_ARTIFACT),
        "source_records": int(artifact.get("source_records", 0)),
        "accuracy": evaluation.get("accuracy"),
        "recall_faulty": evaluation.get("recall_faulty"),
        "message": "Equipment anomaly model is trained and available.",
    }


def predict_equipment_anomaly(sample: dict[str, Any]) -> dict[str, Any]:
    if not EQUIPMENT_MODEL_ARTIFACT.exists():
        train_equipment_anomaly_model()

    with EQUIPMENT_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    model = artifact["model"]
    prediction = _predict_with_model(model, sample)
    probability = prediction["faulty_probability"]

    if probability >= 0.7:
        risk_level = "critical"
        actions = [
            "Stop equipment and inspect before restart.",
            "Create urgent maintenance work order and verify isolation controls.",
        ]
    elif probability >= 0.35:
        risk_level = "watch"
        actions = [
            "Schedule maintenance inspection during current shift.",
            "Increase vibration, pressure, and temperature monitoring frequency.",
        ]
    else:
        risk_level = "normal"
        actions = ["Continue routine monitoring."]

    return {
        **prediction,
        "risk_level": risk_level,
        "drivers": _feature_drivers(model, sample),
        "recommended_actions": actions,
    }
