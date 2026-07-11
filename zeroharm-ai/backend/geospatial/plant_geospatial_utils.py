from __future__ import annotations

from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEMO_DIR = PROJECT_ROOT / "backend" / "synthetic_data"


def load_plant_zones() -> list[dict[str, Any]]:
    try:
        from operations.operations_loader import load_plant_zones as load_operations_zones
        return load_operations_zones("demo")
    except Exception:
        import json
        path = DEMO_DIR / "plant_zones.json"
        if not path.exists():
            from synthetic_data.generate_demo_data import generate_demo_data
            generate_demo_data()
        return json.loads(path.read_text(encoding="utf-8"))


def assign_signal_to_zone(signal: dict[str, Any], zones: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    zones = zones or load_plant_zones()
    zone_id = signal.get("zone_id")
    zone = next((item for item in zones if item.get("zone_id") == zone_id), None)
    return {**signal, "zone": zone}


def zone_polygon(zone: dict[str, Any]) -> list[list[float]]:
    if isinstance(zone.get("coordinates"), list) and zone["coordinates"]:
        points = zone["coordinates"]
        return points + [points[0]] if points[0] != points[-1] else points
    x = float(zone.get("x", 0))
    y = float(zone.get("y", 0))
    width = float(zone.get("width", 10))
    height = float(zone.get("height", 10))
    return [[x, y], [x + width, y], [x + width, y + height], [x, y + height], [x, y]]
