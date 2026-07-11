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

from scada.scada_model_metadata import write_scada_model_metadata
from scada.tep_data_loader import load_tep_dataset

MODEL_DIR = PROJECT_ROOT / "models" / "scada"
CLASSIFIER_PATH = MODEL_DIR / "scada_fault_classifier.pkl"
CLASSIFIER_META_PATH = MODEL_DIR / "scada_fault_classifier_meta.json"
_CACHED_CLASSIFIER: tuple[RandomForestClassifier, dict[str, Any]] | None = None


def save_classifier(model: RandomForestClassifier, meta: dict[str, Any]) -> None:
    global _CACHED_CLASSIFIER
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, CLASSIFIER_PATH)
    CLASSIFIER_META_PATH.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    _CACHED_CLASSIFIER = (model, meta)
    write_scada_model_metadata()


def load_classifier() -> tuple[RandomForestClassifier, dict[str, Any]]:
    global _CACHED_CLASSIFIER
    if _CACHED_CLASSIFIER is not None:
        return _CACHED_CLASSIFIER
    if not CLASSIFIER_PATH.exists() or not CLASSIFIER_META_PATH.exists():
        raise FileNotFoundError("SCADA fault classifier is not trained.")
    _CACHED_CLASSIFIER = (
        joblib.load(CLASSIFIER_PATH),
        json.loads(CLASSIFIER_META_PATH.read_text(encoding="utf-8")),
    )
    return _CACHED_CLASSIFIER


def train_fault_classifier() -> dict[str, Any]:
    loaded = load_tep_dataset("faulty_train")
    df: pd.DataFrame = loaded["df"]
    feature_columns: list[str] = loaded["feature_columns"]
    label_column = loaded["label_column"]
    if not label_column:
        return {"trained": False, "message": "No fault label column detected. Only anomaly model will be used."}
    train_df = df[feature_columns + [label_column]].dropna()
    if len(train_df) > 100000:
        train_df = train_df.sample(100000, random_state=42)
    x_train, x_test, y_train, y_test = train_test_split(
        train_df[feature_columns],
        train_df[label_column].astype(str),
        test_size=0.2,
        random_state=42,
        stratify=train_df[label_column].astype(str) if train_df[label_column].nunique() > 1 else None,
    )
    model = RandomForestClassifier(n_estimators=160, random_state=42, n_jobs=-1, class_weight="balanced")
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    meta = {
        "trained": True,
        "model": "random_forest_scada_fault_classifier",
        "rows": int(len(train_df)),
        "feature_count": len(feature_columns),
        "feature_columns": feature_columns,
        "label_column": label_column,
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "classes": sorted([str(item) for item in train_df[label_column].unique()]),
        "model_path": str(CLASSIFIER_PATH),
    }
    save_classifier(model, meta)
    return meta


def predict_fault_type(df: pd.DataFrame) -> dict[str, Any]:
    model, meta = load_classifier()
    feature_columns = meta.get("feature_columns") or [column for column in df.select_dtypes(include="number").columns]
    prepared = df.reindex(columns=feature_columns).fillna(0)
    probabilities = model.predict_proba(prepared)[0] if hasattr(model, "predict_proba") else []
    prediction = str(model.predict(prepared)[0])
    top_faults = []
    if len(probabilities):
        for class_name, probability in sorted(zip(model.classes_, probabilities), key=lambda item: item[1], reverse=True)[:5]:
            top_faults.append({"fault": f"Fault_{class_name}", "confidence": round(float(probability), 4)})
    return {
        "predicted_fault": f"Fault_{prediction}",
        "fault_confidence": top_faults[0]["confidence"] if top_faults else None,
        "top_faults": top_faults,
    }


def scada_classifier_status() -> dict[str, Any]:
    if CLASSIFIER_META_PATH.exists():
        return json.loads(CLASSIFIER_META_PATH.read_text(encoding="utf-8"))
    return {"trained": CLASSIFIER_PATH.exists(), "message": "SCADA fault classifier not trained yet."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    args = parser.parse_args()
    if args.train:
        print(train_fault_classifier())
