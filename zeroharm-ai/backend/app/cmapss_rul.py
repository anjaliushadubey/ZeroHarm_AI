from __future__ import annotations

import json
import zipfile
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import HTTPException
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app.config import CMAPSS_DATASET_ZIP, CMAPSS_METRICS_ARTIFACT, CMAPSS_MODEL_ARTIFACT
from app.data_loader import write_json_file

VALID_SPLITS = {"FD001", "FD002", "FD003", "FD004"}
SETTING_COLUMNS = [
    "operational_setting_1",
    "operational_setting_2",
    "operational_setting_3",
]
SENSOR_COLUMNS = [f"sensor_{index}" for index in range(1, 22)]
CMAPSS_COLUMNS = ["unit_number", "time_in_cycles", *SETTING_COLUMNS, *SENSOR_COLUMNS]
FEATURE_COLUMNS = ["time_in_cycles", *SETTING_COLUMNS, *SENSOR_COLUMNS]
TARGET = "capped_rul"


def _validate_split(split_name: str) -> str:
    split = split_name.upper()
    if split not in VALID_SPLITS:
        raise ValueError(f"Invalid CMAPSS split '{split_name}'. Expected one of {sorted(VALID_SPLITS)}")
    return split


def load_cmapss_split(split_name: str = "FD001") -> pd.DataFrame:
    split = _validate_split(split_name)
    train_file = f"train_{split}.txt"

    if not CMAPSS_DATASET_ZIP.exists():
        raise FileNotFoundError(f"CMAPSS dataset zip not found: {CMAPSS_DATASET_ZIP}")

    with zipfile.ZipFile(CMAPSS_DATASET_ZIP) as archive:
        if train_file not in archive.namelist():
            raise FileNotFoundError(f"{train_file} not found inside {CMAPSS_DATASET_ZIP}")
        with archive.open(train_file) as file:
            dataset = pd.read_csv(file, sep=r"\s+", header=None)

    if dataset.shape[1] != len(CMAPSS_COLUMNS):
        raise ValueError(
            f"{train_file} should have {len(CMAPSS_COLUMNS)} columns, found {dataset.shape[1]}"
        )

    dataset.columns = CMAPSS_COLUMNS
    return dataset


def prepare_cmapss_training_data(split_name: str = "FD001") -> tuple[pd.DataFrame, pd.Series, dict[str, Any]]:
    dataset = load_cmapss_split(split_name)
    max_cycles = dataset.groupby("unit_number")["time_in_cycles"].transform("max")
    dataset = dataset.copy()
    dataset["rul"] = max_cycles - dataset["time_in_cycles"]
    dataset[TARGET] = dataset["rul"].clip(upper=125)

    missing_values = {column: int(value) for column, value in dataset.isna().sum().to_dict().items()}
    profile = {
        "dataset_used": f"train_{_validate_split(split_name)}.txt",
        "shape": [int(dataset.shape[0]), int(dataset.shape[1])],
        "unit_count": int(dataset["unit_number"].nunique()),
        "min_cycle": int(dataset["time_in_cycles"].min()),
        "max_cycle": int(dataset["time_in_cycles"].max()),
        "target_min": float(dataset[TARGET].min()),
        "target_max": float(dataset[TARGET].max()),
        "target_mean": round(float(dataset[TARGET].mean()), 4),
        "missing_values": missing_values,
        "feature_columns": FEATURE_COLUMNS,
        "excluded_columns": ["unit_number", "rul", TARGET],
    }

    return dataset[FEATURE_COLUMNS], dataset[TARGET], profile


def _build_pipeline(model: object) -> Pipeline:
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("regressor", model),
        ]
    )


def _evaluate_regressor(name: str, pipeline: Pipeline, x_test: pd.DataFrame, y_test: pd.Series) -> dict[str, Any]:
    predictions = pipeline.predict(x_test)
    mse = mean_squared_error(y_test, predictions)
    return {
        "model_name": name,
        "mae": round(float(mean_absolute_error(y_test, predictions)), 4),
        "rmse": round(float(np.sqrt(mse)), 4),
        "r2": round(float(r2_score(y_test, predictions)), 4),
    }


def _best_model_name(results: dict[str, dict[str, Any]]) -> str:
    return min(
        results,
        key=lambda name: (
            float(results[name]["rmse"]),
            float(results[name]["mae"]),
            -float(results[name]["r2"]),
        ),
    )


def train_cmapss_rul_model(split_name: str = "FD001") -> dict[str, Any]:
    split = _validate_split(split_name)
    x, y, profile = prepare_cmapss_training_data(split)
    if x.empty:
        raise ValueError("CMAPSS training data has no usable rows")

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=42,
    )

    candidates = {
        "random_forest": _build_pipeline(
            RandomForestRegressor(random_state=42, n_estimators=150, n_jobs=-1)
        ),
        "gradient_boosting": _build_pipeline(
            GradientBoostingRegressor(random_state=42)
        ),
    }

    model_results: dict[str, dict[str, Any]] = {}
    for name, pipeline in candidates.items():
        pipeline.fit(x_train, y_train)
        model_results[name] = _evaluate_regressor(name, pipeline, x_test, y_test)

    selected_model = _best_model_name(model_results)
    CMAPSS_MODEL_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(candidates[selected_model], CMAPSS_MODEL_ARTIFACT)

    summary = {
        "trained": True,
        "model": "cmapss_rul",
        "dataset_used": profile["dataset_used"],
        "train_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "feature_count": int(len(FEATURE_COLUMNS)),
        "selected_model": selected_model,
        "model_results": model_results,
        "target_type": "remaining_useful_life_cycles",
        "artifact_path": str(CMAPSS_MODEL_ARTIFACT),
        "metrics_path": str(CMAPSS_METRICS_ARTIFACT),
        "dataset_profile": profile,
        "selection_rule": "lowest RMSE, then MAE, then highest R2",
        "notes": "CMAPSS is a regression RUL model. It estimates remaining useful life cycles, which can be translated into maintenance urgency but is not a direct safety-risk classifier.",
    }
    write_json_file(CMAPSS_METRICS_ARTIFACT, summary)
    return summary


def cmapss_model_status() -> dict[str, Any]:
    if not CMAPSS_MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(CMAPSS_MODEL_ARTIFACT),
            "metrics_path": str(CMAPSS_METRICS_ARTIFACT),
            "metrics": None,
        }

    metrics = None
    if CMAPSS_METRICS_ARTIFACT.exists():
        with CMAPSS_METRICS_ARTIFACT.open("r", encoding="utf-8") as file:
            metrics = json.load(file)

    return {
        "trained": True,
        "artifact_path": str(CMAPSS_MODEL_ARTIFACT),
        "metrics_path": str(CMAPSS_METRICS_ARTIFACT),
        "metrics": metrics,
    }


def _risk_response(estimated_rul: float) -> tuple[str, str]:
    if estimated_rul <= 15:
        return "CRITICAL", "Stop or derate asset and schedule immediate maintenance."
    if estimated_rul <= 40:
        return "HIGH", "Plan maintenance soon and increase monitoring frequency."
    if estimated_rul <= 80:
        return "MEDIUM", "Continue operation with condition-based monitoring."
    return "LOW", "Normal operation."


def predict_cmapss_rul(payload: dict[str, Any]) -> dict[str, Any]:
    if not CMAPSS_MODEL_ARTIFACT.exists():
        raise HTTPException(
            status_code=400,
            detail="CMAPSS RUL model not trained yet. Run POST /api/cmapss/train first.",
        )

    missing_features = [feature for feature in FEATURE_COLUMNS if feature not in payload]
    if missing_features:
        raise ValueError(f"Missing CMAPSS prediction fields: {missing_features}")

    sample = pd.DataFrame([{feature: float(payload[feature]) for feature in FEATURE_COLUMNS}])
    model = joblib.load(CMAPSS_MODEL_ARTIFACT)
    estimated_rul = max(0.0, float(model.predict(sample)[0]))
    risk_level, recommended_action = _risk_response(estimated_rul)
    probability_proxy = max(0.0, min(1.0, 1 - estimated_rul / 125))

    return {
        "estimated_rul_cycles": round(estimated_rul, 2),
        "rul_risk_level": risk_level,
        "failure_probability_proxy": round(probability_proxy, 4),
        "recommended_action": recommended_action,
        "model": "cmapss_rul",
    }
