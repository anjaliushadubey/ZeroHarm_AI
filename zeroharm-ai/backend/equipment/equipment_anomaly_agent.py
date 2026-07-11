from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from equipment.equipment_dataset_loader import CLEAN_CSV, load_equipment_dataset
from equipment.equipment_risk_scoring import score_equipment_risk

MODEL_DIR = PROJECT_ROOT / "models" / "equipment"
MODEL_PATH = MODEL_DIR / "equipment_fault_classifier.pkl"
PREPROCESSOR_PATH = MODEL_DIR / "equipment_preprocessor.pkl"
METADATA_PATH = MODEL_DIR / "equipment_model_metadata.json"
NUMERIC = ["temperature", "pressure", "vibration", "humidity"]
CATEGORICAL = ["equipment", "location"]
_CACHED: tuple[Pipeline, dict[str, Any]] | None = None


def train_equipment_anomaly_model() -> dict[str, Any]:
    global _CACHED
    if not CLEAN_CSV.exists():
        load_equipment_dataset()
    df = pd.read_csv(CLEAN_CSV)
    x = df[NUMERIC + CATEGORICAL]
    y = df["faulty"].astype(int)
    stratify = y if y.nunique() > 1 else None
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42, stratify=stratify)
    preprocessor = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)],
        remainder="passthrough",
    )
    model = RandomForestClassifier(n_estimators=160, random_state=42, class_weight="balanced", n_jobs=-1)
    pipeline = Pipeline([("preprocessor", preprocessor), ("model", model)])
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_test)
    metadata = {
        "trained": True,
        "model": "random_forest_equipment_fault_classifier",
        "rows": int(len(df)),
        "features": NUMERIC + CATEGORICAL,
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "recall_faulty": round(float(recall_score(y_test, predictions, zero_division=0)), 4),
        "model_path": str(MODEL_PATH),
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    joblib.dump(preprocessor, PREPROCESSOR_PATH)
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    _CACHED = (pipeline, metadata)
    return metadata


def _load_model() -> tuple[Pipeline, dict[str, Any]]:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Equipment fault classifier is not trained.")
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8")) if METADATA_PATH.exists() else {}
    _CACHED = (joblib.load(MODEL_PATH), metadata)
    return _CACHED


def predict_equipment_fault(input_data: dict[str, Any]) -> dict[str, Any]:
    pipeline, _ = _load_model()
    df = pd.DataFrame([input_data])
    probability = float(pipeline.predict_proba(df[NUMERIC + CATEGORICAL])[0][1])
    risk = score_equipment_risk(probability, str(input_data.get("equipment", "")))
    return {
        "equipment_id": input_data.get("equipment_id") or _asset_id(str(input_data.get("equipment", ""))),
        "equipment_type": str(input_data.get("equipment", "unknown")),
        "zone_id": input_data.get("zone_id", "UNKNOWN"),
        "fault_probability": round(probability, 4),
        **risk,
    }


def _asset_id(equipment: str) -> str:
    text = equipment.lower()
    if "pump" in text:
        return "PUMP-11"
    if "compressor" in text:
        return "COMP-08"
    if "turbine" in text:
        return "TURB-03"
    if "fan" in text:
        return "FAN-22"
    return "EQ-UNKNOWN"


def predict_zone_equipment_risk(zone_id: str) -> dict[str, Any]:
    if zone_id == "ZONE_B":
        return {
            "equipment_id": "FAN-22",
            "equipment_type": "ventilation_fan",
            "zone_id": "ZONE_B",
            "source": "equipment_demo_fallback",
            "fault_probability": 0.67,
            **score_equipment_risk(0.67, "ventilation_fan", gas_rising=True, active_permit=True),
        }
    return {
        "equipment_id": "PUMP-11",
        "equipment_type": "pump",
        "zone_id": zone_id,
        "source": "equipment_demo_fallback",
        "fault_probability": 0.18,
        **score_equipment_risk(0.18, "pump"),
    }


def equipment_model_status() -> dict[str, Any]:
    if METADATA_PATH.exists():
        return json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return {"trained": False, "fallback_available": True, "message": "Equipment anomaly model not trained yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    args = parser.parse_args()
    if args.train:
        print(json.dumps(train_equipment_anomaly_model(), indent=2))


if __name__ == "__main__":
    main()
