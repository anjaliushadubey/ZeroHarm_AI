from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from vision.drawing_utils import save_annotated_image
from vision.ppe_risk_scoring import score_ppe_risk

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "ppe" / "construction_ppe" / "weights" / "best.pt"
ANNOTATED_DIR = PROJECT_ROOT / "backend" / "outputs" / "annotated_frames"
PPE_CLASSES = {"helmet", "gloves", "vest", "boots", "goggles"}
PPE_VIOLATIONS = {"no_helmet", "no_goggle", "no_gloves", "no_boots"}


def _model_path() -> Path:
    return Path(os.getenv("PPE_MODEL_PATH", str(DEFAULT_MODEL_PATH)))


def _clean_error(camera_id: str, zone_id: str) -> dict[str, Any]:
    return {
        "camera_id": camera_id,
        "zone_id": zone_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "persons_detected": 0,
        "detected_ppe": [],
        "ppe_violations": [],
        "bounding_boxes": [],
        "cctv_risk_score": 0.0,
        "severity": "none",
        "explanation": f"PPE model not found at {_model_path()}. Train it with python backend/vision/train_ppe_yolo.py.",
        "model_available": False,
    }


def _load_model():
    model_path = _model_path()
    if not model_path.exists():
        return None
    try:
        from ultralytics import YOLO
    except ImportError:
        return None
    return YOLO(str(model_path))


def _result_to_event(result: Any, camera_id: str, zone_id: str, image_path: str | None = None) -> dict[str, Any]:
    names = result.names
    boxes: list[dict[str, Any]] = []
    detected_ppe: set[str] = set()
    violations: list[dict[str, Any]] = []
    persons_detected = 0

    for detected in result.boxes:
        class_id = int(detected.cls[0])
        class_name = str(names[class_id])
        confidence = round(float(detected.conf[0]), 4)
        bbox = [round(float(value), 2) for value in detected.xyxy[0].tolist()]
        box = {"class_name": class_name, "confidence": confidence, "bbox": bbox}
        boxes.append(box)
        if class_name == "Person":
            persons_detected += 1
        if class_name in PPE_CLASSES:
            detected_ppe.add(class_name)
        if class_name in PPE_VIOLATIONS:
            violations.append({"type": class_name, "confidence": confidence, "bbox": bbox})

    risk = score_ppe_risk(persons_detected, violations, zone_type="hazardous" if zone_id.upper().endswith("B") else "normal")
    annotated_path = save_annotated_image(image_path, boxes, ANNOTATED_DIR) if image_path else None
    explanation = (
        f"CCTV detected {persons_detected} workers and {len(violations)} PPE violation(s) in {zone_id}."
        if boxes
        else f"No PPE objects detected in {zone_id}."
    )

    return {
        "camera_id": camera_id,
        "zone_id": zone_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "persons_detected": persons_detected,
        "detected_ppe": sorted(detected_ppe),
        "ppe_violations": violations,
        "bounding_boxes": boxes,
        "cctv_risk_score": risk["score"],
        "severity": risk["severity"],
        "explanation": explanation,
        "annotated_image_path": annotated_path,
        "model_available": True,
    }


def detect_ppe_image(image_path: str, camera_id: str, zone_id: str) -> dict[str, Any]:
    model = _load_model()
    if model is None:
        return _clean_error(camera_id, zone_id)
    results = model.predict(source=image_path, verbose=False)
    return _result_to_event(results[0], camera_id, zone_id, image_path=image_path)


def detect_ppe_frame(frame: Any, camera_id: str, zone_id: str) -> dict[str, Any]:
    model = _load_model()
    if model is None:
        return _clean_error(camera_id, zone_id)
    results = model.predict(source=frame, verbose=False)
    return _result_to_event(results[0], camera_id, zone_id)


def process_video(video_path: str, camera_id: str, zone_id: str, frame_skip: int = 10) -> dict[str, Any]:
    try:
        import cv2
    except ImportError:
        return {"error": "opencv-python is required for video processing."}

    model = _load_model()
    if model is None:
        return _clean_error(camera_id, zone_id) | {"frames_processed": 0, "events": []}

    capture = cv2.VideoCapture(video_path)
    frame_index = 0
    events: list[dict[str, Any]] = []
    while capture.isOpened():
        ok, frame = capture.read()
        if not ok:
            break
        if frame_index % max(1, frame_skip) == 0:
            events.append(detect_ppe_frame(frame, camera_id, zone_id))
        frame_index += 1
    capture.release()

    max_score = max([event.get("cctv_risk_score", 0.0) for event in events] or [0.0])
    return {
        "camera_id": camera_id,
        "zone_id": zone_id,
        "video_path": video_path,
        "frames_processed": len(events),
        "max_cctv_risk_score": max_score,
        "events": events,
    }


def sample_cctv_event() -> dict[str, Any]:
    violations = [{"type": "no_helmet", "confidence": 0.91, "bbox": [120, 80, 260, 420]}]
    risk = score_ppe_risk(2, violations, zone_type="hazardous")
    return {
        "camera_id": "CAM_ZONE_B_01",
        "zone_id": "ZONE_B",
        "timestamp": "2026-07-07T10:11:00",
        "persons_detected": 2,
        "detected_ppe": ["vest"],
        "ppe_violations": violations,
        "bounding_boxes": [
            {"class_name": "Person", "confidence": 0.94, "bbox": [100, 60, 280, 450]},
            {"class_name": "Person", "confidence": 0.89, "bbox": [330, 72, 480, 440]},
        ],
        "cctv_risk_score": risk["score"],
        "severity": risk["severity"],
        "explanation": "CCTV detected 2 workers and 1 no_helmet violation in Zone B.",
        "model_available": _model_path().exists(),
    }


def ppe_model_status() -> dict[str, Any]:
    model_path = _model_path()
    return {
        "trained": model_path.exists(),
        "detector_trained": model_path.exists(),
        "task": "construction_ppe_detection",
        "classes": ["helmet", "gloves", "vest", "boots", "goggles", "none", "Person", "no_helmet", "no_goggle", "no_gloves", "no_boots"],
        "model_path": str(model_path),
        "dataset_config": os.getenv("PPE_DATA_YAML", "data/training/construction-ppe.yaml"),
        "message": "PPE detector is available." if model_path.exists() else "PPE detector not trained yet. Demo route uses a deterministic sample CCTV event.",
    }
