from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from incidents.industrial_safety_loader import CLEAN_CSV_PATH, load_and_clean_incidents
from incidents.incident_cleaner import clean_text

MODEL_DIR = PROJECT_ROOT / "models" / "incidents"
VECTORIZER_PATH = MODEL_DIR / "incident_text_vectorizer.pkl"
POTENTIAL_MODEL_PATH = MODEL_DIR / "potential_level_classifier.pkl"
CRITICAL_MODEL_PATH = MODEL_DIR / "critical_risk_classifier.pkl"
METADATA_PATH = MODEL_DIR / "incident_classifier_metadata.json"
_CACHED_CLASSIFIERS: tuple[TfidfVectorizer, LogisticRegression, LogisticRegression, dict[str, Any]] | None = None


def _load_training_df() -> pd.DataFrame:
    if not CLEAN_CSV_PATH.exists():
        load_and_clean_incidents()
    df = pd.read_csv(CLEAN_CSV_PATH).fillna("")
    return df[df["incident_text"].astype(str).str.strip().ne("")]


def _train_single_model(x, y: pd.Series) -> tuple[LogisticRegression, dict[str, Any]]:
    stratify = y if y.value_counts().min() >= 2 and y.nunique() > 1 else None
    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y.astype(str),
        test_size=0.25,
        random_state=42,
        stratify=stratify,
    )
    model = LogisticRegression(max_iter=1500, class_weight="balanced")
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    report = classification_report(y_test, predictions, output_dict=True, zero_division=0)
    return model, {
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "classification_report": report,
        "train_rows": int(x_train.shape[0]),
        "test_rows": int(x_test.shape[0]),
        "classes": sorted([str(item) for item in model.classes_]),
    }


def train_incident_classifiers() -> dict[str, Any]:
    global _CACHED_CLASSIFIERS
    df = _load_training_df()
    if len(df) < 20:
        raise ValueError("Not enough incident records with text to train classifiers.")
    vectorizer = TfidfVectorizer(max_features=6000, ngram_range=(1, 2), stop_words="english")
    x = vectorizer.fit_transform(df["incident_text"].astype(str))
    potential_model, potential_metrics = _train_single_model(x, df["potential_accident_level"])
    critical_model, critical_metrics = _train_single_model(x, df["critical_risk"])

    metadata = {
        "trained": True,
        "source_dataset": "Industrial Safety and Health Analytics accident dataset",
        "records": int(len(df)),
        "note": "Small-dataset text classifiers are supporting intelligence; final safety decision is made by compound risk rules.",
        "potential_level": potential_metrics,
        "critical_risk": critical_metrics,
        "vectorizer_path": str(VECTORIZER_PATH),
        "potential_model_path": str(POTENTIAL_MODEL_PATH),
        "critical_model_path": str(CRITICAL_MODEL_PATH),
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(potential_model, POTENTIAL_MODEL_PATH)
    joblib.dump(critical_model, CRITICAL_MODEL_PATH)
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    _CACHED_CLASSIFIERS = (vectorizer, potential_model, critical_model, metadata)
    return metadata


def _load_classifiers() -> tuple[TfidfVectorizer, LogisticRegression, LogisticRegression, dict[str, Any]]:
    global _CACHED_CLASSIFIERS
    if _CACHED_CLASSIFIERS is not None:
        return _CACHED_CLASSIFIERS
    if not VECTORIZER_PATH.exists() or not POTENTIAL_MODEL_PATH.exists() or not CRITICAL_MODEL_PATH.exists():
        train_incident_classifiers()
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8")) if METADATA_PATH.exists() else {}
    _CACHED_CLASSIFIERS = (
        joblib.load(VECTORIZER_PATH),
        joblib.load(POTENTIAL_MODEL_PATH),
        joblib.load(CRITICAL_MODEL_PATH),
        metadata,
    )
    return _CACHED_CLASSIFIERS


def _predict_with_confidence(model: LogisticRegression, vector) -> tuple[str, float]:
    prediction = str(model.predict(vector)[0])
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(vector)[0]
        confidence = float(max(probabilities))
    else:
        confidence = 0.0
    return prediction, round(confidence, 4)


def predict_incident_risk(text: str) -> dict[str, Any]:
    vectorizer, potential_model, critical_model, metadata = _load_classifiers()
    vector = vectorizer.transform([clean_text(text)])
    potential_level, potential_confidence = _predict_with_confidence(potential_model, vector)
    critical_risk, critical_confidence = _predict_with_confidence(critical_model, vector)
    return {
        "predicted_potential_level": potential_level,
        "potential_level_confidence": potential_confidence,
        "predicted_critical_risk": critical_risk,
        "critical_risk_confidence": critical_confidence,
        "explanation": f"The description resembles {critical_risk} incidents with potential severity level {potential_level}. This is supporting intelligence, not the final safety decision.",
        "model_note": metadata.get("note"),
    }


def incident_classifier_status() -> dict[str, Any]:
    if METADATA_PATH.exists():
        return json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return {"trained": False, "message": "Incident classifiers have not been trained yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    parser.add_argument("--predict", default="")
    args = parser.parse_args()
    if args.train:
        print(json.dumps(train_incident_classifiers(), indent=2))
    elif args.predict:
        print(json.dumps(predict_incident_risk(args.predict), indent=2))


if __name__ == "__main__":
    main()
