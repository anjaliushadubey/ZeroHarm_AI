from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from scada.scada_risk_scoring import calculate_process_risk
from scada.tep_data_loader import load_tep_dataset
from scada.scada_model_metadata import write_scada_model_metadata

MODEL_DIR = PROJECT_ROOT / "models" / "scada"
MODEL_PATH = MODEL_DIR / "scada_anomaly_model.pkl"
SCALER_PATH = MODEL_DIR / "scada_scaler.pkl"
FEATURES_PATH = MODEL_DIR / "scada_feature_columns.json"
METRICS_PATH = MODEL_DIR / "scada_anomaly_metrics.json"
_CACHED_MODEL: tuple[IsolationForest, StandardScaler, list[str]] | None = None


def save_model(model: IsolationForest, scaler: StandardScaler, feature_columns: list[str], metrics: dict[str, Any]) -> None:
    global _CACHED_MODEL
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    FEATURES_PATH.write_text(json.dumps(feature_columns, indent=2), encoding="utf-8")
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    _CACHED_MODEL = (model, scaler, feature_columns)
    write_scada_model_metadata()


def load_model() -> tuple[IsolationForest, StandardScaler, list[str]]:
    global _CACHED_MODEL
    if _CACHED_MODEL is not None:
        return _CACHED_MODEL
    if not MODEL_PATH.exists() or not SCALER_PATH.exists() or not FEATURES_PATH.exists():
        raise FileNotFoundError("SCADA anomaly model is not trained.")
    _CACHED_MODEL = (
        joblib.load(MODEL_PATH),
        joblib.load(SCALER_PATH),
        json.loads(FEATURES_PATH.read_text(encoding="utf-8")),
    )
    return _CACHED_MODEL


def train_scada_anomaly_model() -> dict[str, Any]:
    loaded = load_tep_dataset("faultfree_train")
    df: pd.DataFrame = loaded["df"]
    feature_columns: list[str] = loaded["feature_columns"]
    if not feature_columns:
        raise ValueError("No numeric TEP feature columns detected.")
    sample_df = df[feature_columns].dropna()
    if len(sample_df) > 80000:
        sample_df = sample_df.sample(80000, random_state=42)
    scaler = StandardScaler()
    scaled = scaler.fit_transform(sample_df)
    model = IsolationForest(n_estimators=160, contamination=0.03, random_state=42, n_jobs=-1)
    model.fit(scaled)
    train_raw_scores = -model.decision_function(scaled)
    metrics = {
        "trained": True,
        "model": "isolation_forest_scada_anomaly",
        "train_rows": int(len(sample_df)),
        "feature_count": len(feature_columns),
        "score_calibration": {
            "p05": round(float(np.percentile(train_raw_scores, 5)), 6),
            "p50": round(float(np.percentile(train_raw_scores, 50)), 6),
            "p95": round(float(np.percentile(train_raw_scores, 95)), 6),
            "p99": round(float(np.percentile(train_raw_scores, 99)), 6),
        },
        "model_path": str(MODEL_PATH),
        "scaler_path": str(SCALER_PATH),
        "feature_columns_path": str(FEATURES_PATH),
    }
    save_model(model, scaler, feature_columns, metrics)
    return metrics


def predict_scada_anomaly(df: pd.DataFrame) -> list[dict[str, Any]]:
    model, scaler, feature_columns = load_model()
    prepared = df.reindex(columns=feature_columns).fillna(0)
    scaled = scaler.transform(prepared)
    raw_scores = -model.decision_function(scaled)
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8")) if METRICS_PATH.exists() else {}
    calibration = metrics.get("score_calibration", {})
    low = float(calibration.get("p05", np.min(raw_scores)))
    high = float(calibration.get("p99", np.max(raw_scores)))
    denom = max(high - low, 1e-9)
    risk_scores = np.clip((raw_scores - low) / denom, 0, 1)
    predictions = model.predict(scaled)
    outputs = []
    for index, risk_score in enumerate(risk_scores):
        is_anomaly = bool(predictions[index] == -1 or risk_score >= 0.55)
        risk = calculate_process_risk(float(risk_score), is_anomaly)
        outputs.append({
            "timestamp": str(df.iloc[index].get("timestamp", df.iloc[index].get("sample", index))),
            "anomaly_score": round(float(risk_score), 4),
            "is_anomaly": is_anomaly,
            "severity": risk["severity"],
        })
    return outputs


def scada_anomaly_status() -> dict[str, Any]:
    if METRICS_PATH.exists():
        return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    return {"trained": MODEL_PATH.exists(), "message": "SCADA anomaly model not trained yet."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    args = parser.parse_args()
    if args.train:
        print(train_scada_anomaly_model())
