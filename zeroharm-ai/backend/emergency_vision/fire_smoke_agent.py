from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from emergency_vision.fire_smoke_risk_scoring import score_fire_smoke_risk
from emergency_vision.train_fire_smoke_yolo import MODEL_DIR, fire_smoke_model_status

WEIGHTS_PATH = MODEL_DIR / "fire_smoke_yolo" / "weights" / "best.pt"


def demo_fire_smoke_signal(zone_id: str = "ZONE_B") -> dict[str, Any]:
    risk = score_fire_smoke_risk(False, False)
    message = "no_visible_fire_or_smoke_yet"
    return {
        "camera_id": f"CAM_{zone_id}_02",
        "zone_id": zone_id,
        "timestamp": "2026-07-07T10:13:00",
        "source": "fire_smoke_demo_fallback",
        "fire_detected": False,
        "smoke_detected": False,
        "detections": [],
        **risk,
        "status": message,
        "message": message,
    }


def _predict_image(image_path: str) -> list[dict[str, Any]]:
    if not WEIGHTS_PATH.exists():
        return []
    from ultralytics import YOLO
    model = YOLO(str(WEIGHTS_PATH))
    results = model(image_path, verbose=False)
    detections: list[dict[str, Any]] = []
    for result in results:
        names = result.names or {}
        for box in result.boxes or []:
            cls = int(box.cls[0])
            detections.append(
                {
                    "class_name": str(names.get(cls, cls)).lower(),
                    "confidence": round(float(box.conf[0]), 4),
                    "bbox": [round(float(x), 2) for x in box.xyxy[0].tolist()],
                }
            )
    return detections


def _format_detection(camera_id: str, zone_id: str, detections: list[dict[str, Any]]) -> dict[str, Any]:
    fire = any(item["class_name"] == "fire" and item["confidence"] >= 0.35 for item in detections)
    smoke = any(item["class_name"] == "smoke" and item["confidence"] >= 0.35 for item in detections)
    risk = score_fire_smoke_risk(fire, smoke, zone_type="hazardous_process")
    status = "visible_fire_or_smoke_detected" if fire or smoke else "no_visible_fire_or_smoke_yet"
    return {
        "camera_id": camera_id,
        "zone_id": zone_id,
        "timestamp": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "source": "fire_smoke_yolo",
        "fire_detected": fire,
        "smoke_detected": smoke,
        "detections": detections,
        **risk,
        "status": status,
        "message": status,
        "model_status": fire_smoke_model_status(),
    }


def detect_fire_smoke_image(image_path: str, camera_id: str, zone_id: str) -> dict[str, Any]:
    if not Path(image_path).exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    if not WEIGHTS_PATH.exists():
        signal = demo_fire_smoke_signal(zone_id)
        signal["camera_id"] = camera_id
        signal["note"] = "No trained fire/smoke weights found; returned preventive demo clear signal."
        return signal
    return _format_detection(camera_id, zone_id, _predict_image(image_path))


def detect_fire_smoke_frame(frame: Any, camera_id: str, zone_id: str) -> dict[str, Any]:
    if frame is None or not WEIGHTS_PATH.exists():
        signal = demo_fire_smoke_signal(zone_id)
        signal["camera_id"] = camera_id
        return signal
    import tempfile
    import cv2
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as handle:
        path = handle.name
    cv2.imwrite(path, frame)
    return detect_fire_smoke_image(path, camera_id, zone_id)


def process_fire_smoke_video(video_path: str, camera_id: str, zone_id: str, frame_skip: int = 10) -> dict[str, Any]:
    if not Path(video_path).exists() or not WEIGHTS_PATH.exists():
        return {"video_path": video_path, "events": [demo_fire_smoke_signal(zone_id)], "frames_processed": 0}
    import cv2
    capture = cv2.VideoCapture(video_path)
    events = []
    frame_index = 0
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        if frame_index % max(1, frame_skip) == 0:
            events.append(detect_fire_smoke_frame(frame, camera_id, zone_id))
        frame_index += 1
    capture.release()
    return {"video_path": video_path, "frames_processed": len(events), "events": events}
