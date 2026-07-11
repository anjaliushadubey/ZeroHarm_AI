from __future__ import annotations

import json
import csv
from collections import Counter
from pathlib import Path
from typing import Any

from app.config import (
    CCTV_BEST_WEIGHTS,
    CCTV_CORRECTED_YAML,
    CCTV_DATASET_DIR,
    CCTV_MODEL_ARTIFACT,
    CCTV_RESULTS_CSV,
)
from app.data_loader import write_json_file

CLASS_NAMES = {
    "0": "fire",
    "1": "smoke",
}


def _dataset_paths() -> tuple[Path, Path]:
    images_dir = CCTV_DATASET_DIR / "images"
    labels_dir = CCTV_DATASET_DIR / "labels"
    if not images_dir.exists() or not labels_dir.exists():
        raise FileNotFoundError(f"CCTV dataset not found at {CCTV_DATASET_DIR}")
    return images_dir, labels_dir


def _read_labels(labels_dir: Path) -> tuple[Counter[str], int, list[str]]:
    class_counts: Counter[str] = Counter()
    box_count = 0
    problems: list[str] = []

    for label_file in sorted(labels_dir.glob("*.txt")):
        lines = label_file.read_text(encoding="utf-8", errors="replace").strip().splitlines()
        if not lines:
            problems.append(f"{label_file.name}: empty label file")
            continue

        for line_number, line in enumerate(lines, start=1):
            parts = line.split()
            if len(parts) != 5:
                problems.append(f"{label_file.name}:{line_number}: expected 5 YOLO fields")
                continue

            class_id = parts[0]
            if class_id not in CLASS_NAMES:
                problems.append(f"{label_file.name}:{line_number}: unknown class {class_id}")
                continue

            try:
                values = [float(value) for value in parts[1:]]
            except ValueError:
                problems.append(f"{label_file.name}:{line_number}: non-numeric bbox value")
                continue

            if any(value < 0 or value > 1 for value in values):
                problems.append(f"{label_file.name}:{line_number}: bbox values must be normalized 0-1")
                continue

            class_counts[class_id] += 1
            box_count += 1

    return class_counts, box_count, problems


def _write_corrected_yaml() -> None:
    dataset_path = str(CCTV_DATASET_DIR).replace("\\", "/")
    payload = "\n".join(
        [
            f"path: {dataset_path}",
            "train: images",
            "val: images",
            "nc: 2",
            "names:",
            "  0: fire",
            "  1: smoke",
            "",
        ]
    )
    CCTV_CORRECTED_YAML.write_text(payload, encoding="utf-8")


def train_cctv_emergency_model() -> dict[str, Any]:
    images_dir, labels_dir = _dataset_paths()
    image_files = sorted(
        [
            *images_dir.glob("*.png"),
            *images_dir.glob("*.jpg"),
            *images_dir.glob("*.jpeg"),
        ]
    )
    label_files = sorted(labels_dir.glob("*.txt"))
    class_counts, box_count, problems = _read_labels(labels_dir)
    _write_corrected_yaml()

    artifact = {
        "model_type": "yolo_dataset_manifest",
        "task": "cctv_fire_smoke_emergency_detection",
        "dataset_path": str(CCTV_DATASET_DIR),
        "data_yaml": str(CCTV_CORRECTED_YAML),
        "image_count": len(image_files),
        "label_count": len(label_files),
        "box_count": box_count,
        "classes": {CLASS_NAMES[key]: class_counts.get(key, 0) for key in CLASS_NAMES},
        "validation_problems": problems[:50],
        "ready_for_yolo_training": bool(image_files and label_files and not problems),
        "detector": _detector_training_summary(),
        "recommended_training_command": "yolo detect train data=data/training/cctv_fire_smoke/CCTV_Fire_Smoke_Emergency_Detection_Dataset/zeroharm_data.yaml model=yolov8n.pt epochs=30 imgsz=416 batch=4 device=cpu",
        "notes": "This artifact validates the CCTV fire/smoke YOLO dataset and links to trained detector weights when available.",
    }
    write_json_file(CCTV_MODEL_ARTIFACT, artifact)
    return artifact


def _detector_training_summary() -> dict[str, Any]:
    metrics: dict[str, float] = {}
    if CCTV_RESULTS_CSV.exists():
        with CCTV_RESULTS_CSV.open("r", encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))

        if rows:
            latest = rows[-1]
            metric_map = {
                "epoch": "epoch",
                "precision": "metrics/precision(B)",
                "recall": "metrics/recall(B)",
                "map50": "metrics/mAP50(B)",
                "map50_95": "metrics/mAP50-95(B)",
            }
            for public_key, csv_key in metric_map.items():
                raw_value = latest.get(csv_key, "").strip()
                if raw_value:
                    metrics[public_key] = round(float(raw_value), 4)

    return {
        "trained": CCTV_BEST_WEIGHTS.exists(),
        "best_weights_path": str(CCTV_BEST_WEIGHTS) if CCTV_BEST_WEIGHTS.exists() else None,
        "results_csv": str(CCTV_RESULTS_CSV) if CCTV_RESULTS_CSV.exists() else None,
        "metrics": metrics,
    }


def cctv_model_status() -> dict[str, Any]:
    detector = _detector_training_summary()
    if not CCTV_MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(CCTV_MODEL_ARTIFACT),
            "image_count": 0,
            "label_count": 0,
            "classes": {},
            "detector_trained": detector["trained"],
            "best_weights_path": detector["best_weights_path"],
            "metrics": detector["metrics"],
            "message": "CCTV emergency dataset has not been registered yet.",
        }

    with CCTV_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    return {
        "trained": bool(artifact.get("ready_for_yolo_training")),
        "artifact_path": str(CCTV_MODEL_ARTIFACT),
        "image_count": int(artifact.get("image_count", 0)),
        "label_count": int(artifact.get("label_count", 0)),
        "classes": artifact.get("classes", {}),
        "detector_trained": detector["trained"],
        "best_weights_path": detector["best_weights_path"],
        "metrics": detector["metrics"],
        "message": "CCTV emergency detector is trained." if detector["trained"] else "CCTV emergency dataset is validated and ready for YOLO detector training.",
    }
