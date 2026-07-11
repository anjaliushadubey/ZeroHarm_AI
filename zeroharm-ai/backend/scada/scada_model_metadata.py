from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "models" / "scada"
METADATA_PATH = MODEL_DIR / "scada_model_metadata.json"
ANOMALY_METRICS_PATH = MODEL_DIR / "scada_anomaly_metrics.json"
CLASSIFIER_META_PATH = MODEL_DIR / "scada_fault_classifier_meta.json"
ANOMALY_MODEL_PATH = MODEL_DIR / "scada_anomaly_model.pkl"
SCALER_PATH = MODEL_DIR / "scada_scaler.pkl"
CLASSIFIER_PATH = MODEL_DIR / "scada_fault_classifier.pkl"


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _file_size(path: Path) -> int:
    return path.stat().st_size if path.exists() else 0


def build_scada_model_metadata() -> dict[str, Any]:
    anomaly = _read_json(ANOMALY_METRICS_PATH)
    classifier = _read_json(CLASSIFIER_META_PATH)
    previous = _read_json(METADATA_PATH)
    trained_at = previous.get("trained_at") or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    return {
        "source_dataset": "Tennessee Eastman Process",
        "trained_at": trained_at,
        "anomaly_model": {
            "model": anomaly.get("model"),
            "training_rows": anomaly.get("train_rows"),
            "feature_count": anomaly.get("feature_count"),
            "score_calibration": anomaly.get("score_calibration"),
            "model_size_bytes": _file_size(ANOMALY_MODEL_PATH),
            "scaler_size_bytes": _file_size(SCALER_PATH),
        },
        "fault_classifier": {
            "model": classifier.get("model"),
            "training_rows": classifier.get("rows"),
            "feature_count": classifier.get("feature_count"),
            "fault_classes": classifier.get("classes", []),
            "classifier_accuracy": classifier.get("accuracy"),
            "model_size_bytes": _file_size(CLASSIFIER_PATH),
        },
        "artifact_sizes": {
            "scada_anomaly_model.pkl": _file_size(ANOMALY_MODEL_PATH),
            "scada_scaler.pkl": _file_size(SCALER_PATH),
            "scada_fault_classifier.pkl": _file_size(CLASSIFIER_PATH),
            "scada_anomaly_metrics.json": _file_size(ANOMALY_METRICS_PATH),
            "scada_fault_classifier_meta.json": _file_size(CLASSIFIER_META_PATH),
        },
    }


def write_scada_model_metadata() -> dict[str, Any]:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    metadata = build_scada_model_metadata()
    metadata["trained_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def read_scada_model_metadata() -> dict[str, Any]:
    if METADATA_PATH.exists():
        return _read_json(METADATA_PATH)
    return build_scada_model_metadata()
