from __future__ import annotations

import json
from typing import Any

from db.database import get_connection, init_db


def insert_cctv_event(event: dict[str, Any]) -> dict[str, Any]:
    try:
        init_db()
        violations = event.get("ppe_violations", []) or [{}]
        first_violation = violations[0] if violations else {}
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO cctv_safety_events (
                    camera_id, zone_id, timestamp, persons_detected, violation_type,
                    confidence, bbox, severity, risk_score, image_path, annotated_image_path,
                    raw_detections_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.get("camera_id"),
                    event.get("zone_id"),
                    event.get("timestamp"),
                    int(event.get("persons_detected", 0) or 0),
                    first_violation.get("type"),
                    first_violation.get("confidence"),
                    json.dumps(first_violation.get("bbox")) if first_violation.get("bbox") else None,
                    event.get("severity"),
                    float(event.get("cctv_risk_score", 0.0) or 0.0),
                    event.get("image_path"),
                    event.get("annotated_image_path"),
                    json.dumps(event),
                ),
            )
            event["id"] = cursor.lastrowid
    except Exception as exc:
        event["storage_warning"] = f"CCTV event was not persisted: {exc}"
    return event


def _rows_to_dicts(rows: list[Any]) -> list[dict[str, Any]]:
    return [dict(row) for row in rows]


def list_cctv_events(limit: int = 50) -> list[dict[str, Any]]:
    try:
        init_db()
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM cctv_safety_events ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return _rows_to_dicts(rows)
    except Exception:
        return []


def list_cctv_events_by_zone(zone_id: str, limit: int = 50) -> list[dict[str, Any]]:
    try:
        init_db()
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM cctv_safety_events WHERE zone_id = ? ORDER BY id DESC LIMIT ?",
                (zone_id, limit),
            ).fetchall()
        return _rows_to_dicts(rows)
    except Exception:
        return []
