from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
FEATURES_PATH = RAW_DIR / "gas_sensor_features.csv"
TARGETS_PATH = RAW_DIR / "gas_sensor_targets.csv"
MODEL_DIR = PROJECT_ROOT / "models" / "gas"
MODEL_PATH = MODEL_DIR / "gas_classifier.pkl"
LABEL_ENCODER_PATH = MODEL_DIR / "gas_label_encoder.pkl"
METRICS_PATH = MODEL_DIR / "gas_classifier_metrics.json"


def load_gas_dataset() -> tuple[pd.DataFrame, pd.Series, str]:
    if not FEATURES_PATH.exists() or not TARGETS_PATH.exists():
        raise FileNotFoundError(
            "Gas sensor raw files are missing. Run backend/data_sources/fetch_uci_gas_sensor.py first."
        )
    features = pd.read_csv(FEATURES_PATH)
    targets = pd.read_csv(TARGETS_PATH)
    features = features.apply(lambda column: column.map(_parse_sparse_value))
    raw_target = targets.iloc[:, 0].astype(str)
    gas_class = raw_target.str.split(":", n=1).str[0]
    if gas_class.nunique() > 1:
        return features, gas_class, "uci_gas_class"

    concentration = raw_target.map(lambda value: float(value.split(":", 1)[1]) if ":" in value else float(value))
    labels = ["normal", "VOC_risk", "LEL_risk", "toxic_gas_risk"]
    target = pd.qcut(concentration, q=len(labels), labels=labels, duplicates="drop").astype(str)
    return features, target, "derived_concentration_hazard_bins"


def _parse_sparse_value(value: Any) -> float:
    if isinstance(value, str) and ":" in value:
        value = value.split(":", 1)[1]
    return float(value)


def train_gas_classifier() -> dict[str, Any]:
    features, target, target_strategy = load_gas_dataset()
    encoder = LabelEncoder()
    encoded_target = encoder.fit_transform(target.astype(str))
    class_counts = pd.Series(encoded_target).value_counts()
    stratify_target = encoded_target if int(class_counts.min()) >= 2 else None

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        encoded_target,
        test_size=0.2,
        random_state=42,
        stratify=stratify_target,
    )
    model = RandomForestClassifier(
        n_estimators=140,
        max_depth=None,
        random_state=42,
        n_jobs=-1,
        class_weight="balanced",
    )
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(
        y_test,
        predictions,
        target_names=[str(label) for label in encoder.classes_],
        output_dict=True,
        zero_division=0,
    )
    matrix = confusion_matrix(y_test, predictions).tolist()

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(encoder, LABEL_ENCODER_PATH)
    metrics = {
        "trained": True,
        "model": "random_forest_gas_classifier",
        "dataset": "UCI Gas Sensor Array Drift at Different Concentrations",
        "features_path": str(FEATURES_PATH),
        "targets_path": str(TARGETS_PATH),
        "model_path": str(MODEL_PATH),
        "label_encoder_path": str(LABEL_ENCODER_PATH),
        "rows": int(len(features)),
        "feature_count": int(features.shape[1]),
        "classes": [str(label) for label in encoder.classes_],
        "target_strategy": target_strategy,
        "rare_class_warning": None if stratify_target is not None else "Stratified split disabled because at least one target class has fewer than 2 samples.",
        "accuracy": round(float(accuracy), 4),
        "classification_report": report,
        "confusion_matrix": matrix,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Accuracy: {accuracy:.4f}")
    print(classification_report(y_test, predictions, target_names=[str(label) for label in encoder.classes_], zero_division=0))
    print("Confusion matrix:")
    print(confusion_matrix(y_test, predictions))
    return metrics


def gas_model_status() -> dict[str, Any]:
    if not METRICS_PATH.exists():
        return {
            "trained": MODEL_PATH.exists(),
            "model_path": str(MODEL_PATH),
            "message": "Gas classifier not trained yet. Run POST /api/sensors/gas/train.",
        }
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


def predict_gas_class(features: list[float]) -> dict[str, Any]:
    if not MODEL_PATH.exists() or not LABEL_ENCODER_PATH.exists():
        raise FileNotFoundError("Gas classifier model is not trained.")
    model = joblib.load(MODEL_PATH)
    encoder = joblib.load(LABEL_ENCODER_PATH)
    prediction = model.predict([features])[0]
    probabilities = model.predict_proba([features])[0] if hasattr(model, "predict_proba") else []
    probability = float(max(probabilities)) if len(probabilities) else None
    label = encoder.inverse_transform([prediction])[0]
    return {"predicted_gas_class": str(label), "confidence": probability}


if __name__ == "__main__":
    train_gas_classifier()
