from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from chemical_process.chemical_process_feature_engineering import FEATURE_COLUMNS, engineer_chemical_features
from chemical_process.chemical_process_loader import PARQUET_PATH, load_chemical_process_dataset
from chemical_process.chemical_process_risk_scoring import chemical_severity

MODEL_DIR = PROJECT_ROOT / "models" / "chemical_process"
MODEL_PATH = MODEL_DIR / "chemical_time_to_fault_regressor.pkl"
METADATA_PATH = MODEL_DIR / "chemical_time_to_fault_metadata.json"
_CACHED: tuple[RandomForestRegressor, dict[str, Any]] | None = None


def train_time_to_fault_model() -> dict[str, Any]:
    global _CACHED
    if not PARQUET_PATH.exists():
        load_chemical_process_dataset()
    df = engineer_chemical_features(pd.read_parquet(PARQUET_PATH))
    if "time_to_fault_min" not in df.columns:
        return {"trained": False, "message": "time_to_fault_min column not available."}
    df = df[pd.to_numeric(df["time_to_fault_min"], errors="coerce").notna()]
    if len(df) < 50:
        return {"trained": False, "message": "Too few time-to-fault rows; deterministic fallback will be used."}
    if len(df) > 100000:
        df = df.sample(100000, random_state=42)
    y = pd.to_numeric(df["time_to_fault_min"], errors="coerce")
    x_train, x_test, y_train, y_test = train_test_split(df[FEATURE_COLUMNS], y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    metadata = {
        "trained": True,
        "model": "random_forest_time_to_fault_regressor",
        "rows": int(len(df)),
        "mae_minutes": round(float(mean_absolute_error(y_test, predictions)), 3),
        "model_path": str(MODEL_PATH),
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    _CACHED = (model, metadata)
    return metadata


def predict_time_to_fault(input_data: dict[str, Any]) -> dict[str, Any]:
    if not MODEL_PATH.exists():
        return demo_time_to_fault_signal()
    model = joblib.load(MODEL_PATH)
    df = engineer_chemical_features(pd.DataFrame([input_data]))
    minutes = float(model.predict(df[FEATURE_COLUMNS])[0])
    return _format_time_to_fault(minutes)


def _format_time_to_fault(minutes: float) -> dict[str, Any]:
    if minutes < 30:
        bucket = "less_than_30_minutes"
        severity = "critical"
    elif minutes < 60:
        bucket = "less_than_1_hour"
        severity = "high"
    else:
        bucket = "more_than_1_hour"
        severity = chemical_severity(0.35)
    return {
        "predicted_time_to_fault_min": round(minutes, 1),
        "lead_time_bucket": bucket,
        "severity": severity,
        "explanation": f"Predicted fault window is {bucket.replace('_', ' ')}.",
    }


def demo_time_to_fault_signal() -> dict[str, Any]:
    return _format_time_to_fault(42)


def time_to_fault_status() -> dict[str, Any]:
    if METADATA_PATH.exists():
        return json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return {"trained": False, "fallback_available": True, "message": "Time-to-fault model not trained yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    args = parser.parse_args()
    if args.train:
        print(json.dumps(train_time_to_fault_model(), indent=2))


if __name__ == "__main__":
    main()
