from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from chemical_process.chemical_process_feature_engineering import FEATURE_COLUMNS, engineer_chemical_features
from chemical_process.chemical_process_loader import DEMO_SAMPLE_PATH, PARQUET_PATH, load_chemical_process_dataset
from chemical_process.chemical_process_risk_scoring import score_chemical_process_risk

MODEL_DIR = PROJECT_ROOT / "models" / "chemical_process"
MODEL_PATH = MODEL_DIR / "chemical_fault_classifier.pkl"
FEATURES_PATH = MODEL_DIR / "chemical_feature_columns.json"
METADATA_PATH = MODEL_DIR / "chemical_model_metadata.json"
_CACHED: tuple[RandomForestClassifier, dict[str, Any]] | None = None


def _training_frame() -> pd.DataFrame:
    if not PARQUET_PATH.exists():
        load_chemical_process_dataset()
    return pd.read_parquet(PARQUET_PATH)


def train_chemical_fault_model() -> dict[str, Any]:
    global _CACHED
    df = engineer_chemical_features(_training_frame())
    df = df[df.get("fault_type").notna()] if "fault_type" in df.columns else df
    if len(df) > 120000:
        df = df.sample(120000, random_state=42)
    y = pd.to_numeric(df["fault_type"], errors="coerce").fillna(0).astype(int)
    x = df[FEATURE_COLUMNS]
    stratify = y if y.value_counts().min() >= 2 and y.nunique() > 1 else None
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42, stratify=stratify)
    model = RandomForestClassifier(n_estimators=120, random_state=42, n_jobs=-1, class_weight="balanced")
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    metadata = {
        "trained": True,
        "model": "random_forest_chemical_fault_classifier",
        "rows": int(len(df)),
        "feature_count": len(FEATURE_COLUMNS),
        "classes": sorted([int(c) for c in model.classes_]),
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "model_path": str(MODEL_PATH),
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    FEATURES_PATH.write_text(json.dumps(FEATURE_COLUMNS, indent=2), encoding="utf-8")
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    _CACHED = (model, metadata)
    return metadata


def _load_model() -> tuple[RandomForestClassifier, dict[str, Any]]:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Chemical fault classifier is not trained.")
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8")) if METADATA_PATH.exists() else {}
    _CACHED = (joblib.load(MODEL_PATH), metadata)
    return _CACHED


def predict_chemical_fault(input_data: dict[str, Any]) -> dict[str, Any]:
    model, _ = _load_model()
    df = engineer_chemical_features(pd.DataFrame([input_data]))
    probabilities = model.predict_proba(df[FEATURE_COLUMNS])[0]
    index = int(probabilities.argmax())
    fault_type = int(model.classes_[index])
    confidence = round(float(probabilities[index]), 4)
    risk = score_chemical_process_risk(
        fault_type,
        confidence,
        pressure_deviation=float(df.iloc[0].get("reactor_pressure_deviation", 0.0)),
        gas_rising=True,
    )
    return {"reactor_id": input_data.get("reactor_id", "A_R1"), "fault_type": fault_type, "fault_confidence": confidence, **risk}


def demo_chemical_process_signal(zone_id: str = "ZONE_B") -> dict[str, Any]:
    risk = score_chemical_process_risk(2, 0.78, predicted_time_to_fault_min=42, gas_rising=True)
    return {
        "reactor_id": "A_R1",
        "zone_id": zone_id,
        "source": "chemical_process_demo_fallback",
        "fault_type": 2,
        "fault_confidence": 0.78,
        "predicted_time_to_fault_min": 42,
        "lead_time_bucket": "less_than_1_hour",
        **risk,
    }


def chemical_fault_status() -> dict[str, Any]:
    if METADATA_PATH.exists():
        return json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return {"trained": False, "fallback_available": True, "message": "Chemical fault model not trained yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    args = parser.parse_args()
    if args.train:
        print(json.dumps(train_chemical_fault_model(), indent=2))


if __name__ == "__main__":
    main()
