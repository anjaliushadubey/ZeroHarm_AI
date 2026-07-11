from __future__ import annotations

import json
import zipfile
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import HTTPException
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app.config import AI4I_DATASET_ZIP, AI4I_METRICS_ARTIFACT, AI4I_MODEL_ARTIFACT
from app.data_loader import write_json_file

CSV_NAME = "ai4i2020.csv"
TARGET = "Machine failure"
CATEGORICAL_FEATURES = ["Type"]
NUMERIC_FEATURES = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]
FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES
LEAKAGE_COLUMNS = ["TWF", "HDF", "PWF", "OSF", "RNF"]
IGNORED_COLUMNS = ["UDI", "Product ID"] + LEAKAGE_COLUMNS


def _one_hot_encoder() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def load_ai4i_dataset() -> pd.DataFrame:
    if not AI4I_DATASET_ZIP.exists():
        raise FileNotFoundError(f"AI4I dataset zip not found: {AI4I_DATASET_ZIP}")

    with zipfile.ZipFile(AI4I_DATASET_ZIP) as archive:
        if CSV_NAME not in archive.namelist():
            raise FileNotFoundError(f"{CSV_NAME} not found inside {AI4I_DATASET_ZIP}")
        with archive.open(CSV_NAME) as file:
            dataset = pd.read_csv(file)

    missing_columns = [column for column in FEATURES + [TARGET] if column not in dataset.columns]
    if missing_columns:
        raise ValueError(f"AI4I dataset is missing required columns: {missing_columns}")

    return dataset


def _dataset_profile(dataset: pd.DataFrame) -> dict[str, Any]:
    target_distribution = dataset[TARGET].value_counts().sort_index().to_dict()
    return {
        "shape": [int(dataset.shape[0]), int(dataset.shape[1])],
        "columns": list(dataset.columns),
        "missing_values": {column: int(value) for column, value in dataset.isna().sum().to_dict().items()},
        "target_distribution": {str(key): int(value) for key, value in target_distribution.items()},
        "used_features": FEATURES,
        "ignored_columns": IGNORED_COLUMNS,
        "leakage_columns_excluded": LEAKAGE_COLUMNS,
    }


def _build_pipeline(model: object) -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            ("type", _one_hot_encoder(), CATEGORICAL_FEATURES),
            ("numeric", "passthrough", NUMERIC_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", model),
        ]
    )


def _evaluate_model(name: str, pipeline: Pipeline, x_test: pd.DataFrame, y_test: pd.Series) -> dict[str, Any]:
    predictions = pipeline.predict(x_test)
    if hasattr(pipeline, "predict_proba"):
        probabilities = pipeline.predict_proba(x_test)[:, 1]
    else:
        probabilities = np.asarray(predictions, dtype=float)

    return {
        "model_name": name,
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "precision": round(float(precision_score(y_test, predictions, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, predictions, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, predictions, zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test, predictions).astype(int).tolist(),
        "classification_report": classification_report(y_test, predictions, zero_division=0, output_dict=True),
        "mean_failure_probability": round(float(np.mean(probabilities)), 4),
    }


def _best_model_name(metrics: dict[str, dict[str, Any]]) -> str:
    return max(
        metrics,
        key=lambda name: (
            float(metrics[name]["recall"]),
            float(metrics[name]["f1"]),
            float(metrics[name]["precision"]),
        ),
    )


def train_ai4i_predictive_maintenance_model() -> dict[str, Any]:
    dataset = load_ai4i_dataset()
    dataset = dataset.dropna(subset=FEATURES + [TARGET]).copy()
    if dataset.empty:
        raise ValueError("AI4I dataset has no usable rows after dropping missing required values")

    x = dataset[FEATURES]
    y = dataset[TARGET].astype(int)
    if y.nunique() < 2:
        raise ValueError("AI4I dataset target must contain both normal and failure examples")

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    candidates = {
        "logistic_regression": _build_pipeline(
            LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
        ),
        "random_forest": _build_pipeline(
            RandomForestClassifier(class_weight="balanced", random_state=42, n_estimators=250)
        ),
    }

    metrics: dict[str, dict[str, Any]] = {}
    for name, pipeline in candidates.items():
        pipeline.fit(x_train, y_train)
        metrics[name] = _evaluate_model(name, pipeline, x_test, y_test)

    selected_name = _best_model_name(metrics)
    selected_pipeline = candidates[selected_name]
    AI4I_MODEL_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(selected_pipeline, AI4I_MODEL_ARTIFACT)

    summary = {
        "trained": True,
        "model": "ai4i_predictive_maintenance",
        "selected_model": selected_name,
        "artifact_path": str(AI4I_MODEL_ARTIFACT),
        "metrics_path": str(AI4I_METRICS_ARTIFACT),
        "dataset_profile": _dataset_profile(dataset),
        "train_records": int(len(x_train)),
        "test_records": int(len(x_test)),
        "selection_rule": "highest failure-class recall, then f1, then precision",
        "metrics": metrics,
    }
    write_json_file(AI4I_METRICS_ARTIFACT, summary)
    return summary


def ai4i_model_status() -> dict[str, Any]:
    if not AI4I_MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(AI4I_MODEL_ARTIFACT),
            "metrics_path": str(AI4I_METRICS_ARTIFACT),
            "metrics": None,
        }

    metrics = None
    if AI4I_METRICS_ARTIFACT.exists():
        with AI4I_METRICS_ARTIFACT.open("r", encoding="utf-8") as file:
            metrics = json.load(file)

    return {
        "trained": True,
        "artifact_path": str(AI4I_MODEL_ARTIFACT),
        "metrics_path": str(AI4I_METRICS_ARTIFACT),
        "metrics": metrics,
    }


def _risk_response(probability: float) -> tuple[str, str]:
    if probability >= 0.75:
        return "CRITICAL", "Stop machine and perform immediate maintenance inspection."
    if probability >= 0.50:
        return "HIGH", "Schedule urgent inspection and monitor temperature/torque/tool wear closely."
    if probability >= 0.25:
        return "MEDIUM", "Continue operation with increased monitoring."
    return "LOW", "Normal operation."


def predict_ai4i_failure_risk(payload: dict[str, Any]) -> dict[str, Any]:
    if not AI4I_MODEL_ARTIFACT.exists():
        raise HTTPException(
            status_code=400,
            detail="AI4I model not trained yet. Run POST /api/ai4i/train first.",
        )

    missing_features = [feature for feature in FEATURES if feature not in payload]
    if missing_features:
        raise ValueError(f"Missing AI4I prediction fields: {missing_features}")

    sample = pd.DataFrame([{feature: payload[feature] for feature in FEATURES}])
    model = joblib.load(AI4I_MODEL_ARTIFACT)
    prediction = int(model.predict(sample)[0])
    probability = float(model.predict_proba(sample)[0][1])
    risk_level, recommended_action = _risk_response(probability)

    return {
        "failure_probability": round(probability, 4),
        "risk_level": risk_level,
        "prediction": prediction,
        "recommended_action": recommended_action,
        "model": "ai4i_predictive_maintenance",
    }
