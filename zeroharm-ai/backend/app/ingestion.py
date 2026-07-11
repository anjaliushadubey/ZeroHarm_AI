from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import DATA_DIR, TRAINING_DIR
from app.data_loader import load_json_file, write_json_file

JSON_STREAMS = {
    "sensors": "sensors.json",
    "permits": "permits.json",
    "workers": "workers.json",
    "equipment_status": "equipment_status.json",
    "shift_logs": "shift_logs.json",
    "incident_reports": "incident_reports.json",
    "plant_zones": "plant_zones.json",
    "safety_events": "training/safety_events.json",
}

CSV_STREAMS = {
    "equipment_history": {
        "path": TRAINING_DIR / "equipment_history" / "equipment_history.csv",
        "fields": [
            "timestamp",
            "equipment_id",
            "equipment",
            "location",
            "temperature",
            "pressure",
            "vibration",
            "humidity",
            "failure_within_24h",
        ],
    }
}

REQUIRED_FIELDS = {
    "sensors": {"sensor_id", "zone_id", "type", "value", "unit", "timestamp"},
    "permits": {"permit_id", "permit_type", "zone_id", "equipment_id", "status"},
    "workers": {"worker_id", "role", "zone_id", "last_seen"},
    "equipment_status": {"equipment_id", "zone_id", "name", "status", "process_state"},
    "shift_logs": {"shift_id", "area", "supervisor", "handover_risk", "notes"},
    "incident_reports": {"incident_id", "zone_id", "type", "severity", "date", "summary"},
    "plant_zones": {"zone_id", "name", "hazard_class", "x", "y", "width", "height"},
    "safety_events": {"event_id", "zone_id", "incident_occurred"},
    "equipment_history": set(CSV_STREAMS["equipment_history"]["fields"]),
}


def _validate_records(stream: str, records: list[dict[str, Any]]) -> None:
    required = REQUIRED_FIELDS.get(stream)
    if not required:
        raise ValueError(f"Unsupported ingestion stream: {stream}")

    problems = []
    for index, record in enumerate(records):
        missing = sorted(required - set(record.keys()))
        if missing:
            problems.append(f"record {index}: missing {', '.join(missing)}")

    if problems:
        preview = "; ".join(problems[:5])
        raise ValueError(f"Invalid {stream} payload: {preview}")


def _write_json_stream(stream: str, mode: str, records: list[dict[str, Any]]) -> dict[str, Any]:
    filename = JSON_STREAMS[stream]
    path = DATA_DIR / filename
    existing = [] if mode == "replace" else load_json_file(filename)
    payload = [*existing, *records]
    write_json_file(path, payload)
    return {
        "stream": stream,
        "mode": mode,
        "accepted_records": len(records),
        "total_records": len(payload),
        "target_file": str(path),
    }


def _write_csv_stream(stream: str, mode: str, records: list[dict[str, Any]]) -> dict[str, Any]:
    config = CSV_STREAMS[stream]
    path: Path = config["path"]
    fields: list[str] = config["fields"]
    path.parent.mkdir(parents=True, exist_ok=True)
    existing_rows: list[dict[str, Any]] = []

    if mode == "append" and path.exists():
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            existing_rows = list(csv.DictReader(file))

    payload = [*existing_rows, *records]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in payload:
            writer.writerow({field: row.get(field, "") for field in fields})

    return {
        "stream": stream,
        "mode": mode,
        "accepted_records": len(records),
        "total_records": len(payload),
        "target_file": str(path),
    }


def ingest_records(stream: str, mode: str, records: list[dict[str, Any]]) -> dict[str, Any]:
    _validate_records(stream, records)

    for record in records:
        record.setdefault("ingested_at", datetime.now(timezone.utc).isoformat())

    if stream in JSON_STREAMS:
        return _write_json_stream(stream, mode, records)
    if stream in CSV_STREAMS:
        return _write_csv_stream(stream, mode, records)

    raise ValueError(f"Unsupported ingestion stream: {stream}")


def data_quality_report() -> dict[str, Any]:
    report = {"streams": {}, "ready": True}

    for stream, filename in JSON_STREAMS.items():
        records = load_json_file(filename)
        required = REQUIRED_FIELDS[stream]
        missing_count = sum(1 for record in records if required - set(record.keys()))
        report["streams"][stream] = {
            "records": len(records),
            "required_fields": sorted(required),
            "records_with_missing_fields": missing_count,
        }
        if missing_count:
            report["ready"] = False

    for stream, config in CSV_STREAMS.items():
        path: Path = config["path"]
        if not path.exists():
            report["streams"][stream] = {
                "records": 0,
                "required_fields": config["fields"],
                "records_with_missing_fields": 0,
                "note": "optional real-life history file not present",
            }
            continue

        with path.open("r", encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        required = REQUIRED_FIELDS[stream]
        missing_count = sum(1 for row in rows if required - set(row.keys()))
        report["streams"][stream] = {
            "records": len(rows),
            "required_fields": sorted(required),
            "records_with_missing_fields": missing_count,
        }
        if missing_count:
            report["ready"] = False

    return report
