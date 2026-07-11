import json
from pathlib import Path
from typing import Any

from app.config import DATA_DIR


def load_json_file(filename: str) -> list[dict[str, Any]]:
    path = DATA_DIR / filename
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    if isinstance(payload, list):
        return payload

    raise ValueError(f"{path} must contain a JSON array")


def load_dataset() -> dict[str, list[dict[str, Any]]]:
    return {
        "sensors": load_json_file("sensors.json"),
        "permits": load_json_file("permits.json"),
        "workers": load_json_file("workers.json"),
        "equipment": load_json_file("equipment_status.json"),
        "shift_logs": load_json_file("shift_logs.json"),
        "incidents": load_json_file("incident_reports.json"),
        "zones": load_json_file("plant_zones.json"),
    }


def write_json_file(path: Path, payload: dict[str, Any] | list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)
        file.write("\n")
