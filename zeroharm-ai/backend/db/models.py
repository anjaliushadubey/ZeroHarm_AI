from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CctvSafetyEvent:
    camera_id: str
    zone_id: str
    timestamp: str
    persons_detected: int
    violation_type: str | None
    confidence: float | None
    bbox: str | None
    severity: str
    risk_score: float
    image_path: str | None
    annotated_image_path: str | None
    raw_detections_json: str
