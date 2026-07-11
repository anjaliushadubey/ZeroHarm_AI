from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from operations.column_mapping import apply_column_mapping
from operations.synthetic_operations_generator import OPERATIONS_DIR, generate_synthetic_operations_data

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "operations"
ENTITY_FILES = {
    "plant_zones": ("plant_zones.json", "json"),
    "permit_to_work": ("permit_to_work_logs.csv", "csv"),
    "shift_logs": ("shift_handover_logs.csv", "csv"),
    "worker_locations": ("worker_locations.csv", "csv"),
    "equipment_registry": ("equipment_registry.csv", "csv"),
    "maintenance_work_orders": ("maintenance_work_orders.csv", "csv"),
}


def _source_path(entity_type: str, source: str = "demo") -> Path:
    if entity_type not in ENTITY_FILES:
        raise ValueError(f"Unsupported operations entity: {entity_type}")
    filename, _ = ENTITY_FILES[entity_type]
    if source == "user":
        csv_path = PROCESSED_DIR / f"{entity_type}.csv"
        json_path = PROCESSED_DIR / f"{entity_type}.json"
        return json_path if json_path.exists() else csv_path
    return OPERATIONS_DIR / filename


def _ensure_demo() -> None:
    if not (OPERATIONS_DIR / "permit_to_work_logs.csv").exists():
        generate_synthetic_operations_data()


def _load_entity(entity_type: str, source: str = "demo") -> pd.DataFrame:
    if source == "demo":
        _ensure_demo()
    path = _source_path(entity_type, source)
    if not path.exists():
        if source == "user":
            return _load_entity(entity_type, "demo")
        raise FileNotFoundError(f"Operations file not found: {path}")
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        df = pd.DataFrame(data)
    else:
        df = pd.read_csv(path)
    return apply_column_mapping(df, entity_type)


def _records(entity_type: str, source: str = "demo") -> list[dict[str, Any]]:
    return _load_entity(entity_type, source).fillna("").to_dict(orient="records")


def load_plant_zones(source: str = "demo") -> list[dict[str, Any]]:
    return _records("plant_zones", source)


def load_permit_logs(source: str = "demo") -> list[dict[str, Any]]:
    return _records("permit_to_work", source)


def load_shift_logs(source: str = "demo") -> list[dict[str, Any]]:
    return _records("shift_logs", source)


def load_worker_locations(source: str = "demo") -> list[dict[str, Any]]:
    return _records("worker_locations", source)


def load_equipment_registry(source: str = "demo") -> list[dict[str, Any]]:
    return _records("equipment_registry", source)


def load_maintenance_work_orders(source: str = "demo") -> list[dict[str, Any]]:
    return _records("maintenance_work_orders", source)


def load_all_operations(source: str = "demo") -> dict[str, list[dict[str, Any]]]:
    return {
        "plant_zones": load_plant_zones(source),
        "permit_to_work": load_permit_logs(source),
        "shift_logs": load_shift_logs(source),
        "worker_locations": load_worker_locations(source),
        "equipment_registry": load_equipment_registry(source),
        "maintenance_work_orders": load_maintenance_work_orders(source),
    }


def operations_summary(source: str = "demo") -> dict[str, Any]:
    data = load_all_operations(source)
    return {
        "source": "user_uploaded_operations" if source == "user" else "synthetic_operations_demo",
        "counts": {name: len(records) for name, records in data.items()},
        "zone_b_context_available": any(zone.get("zone_id") == "ZONE_B" for zone in data["plant_zones"]),
    }

