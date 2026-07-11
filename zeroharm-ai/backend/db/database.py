from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "safetwin_events.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS cctv_safety_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                camera_id TEXT NOT NULL,
                zone_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                persons_detected INTEGER NOT NULL,
                violation_type TEXT,
                confidence REAL,
                bbox TEXT,
                severity TEXT,
                risk_score REAL,
                image_path TEXT,
                annotated_image_path TEXT,
                raw_detections_json TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
