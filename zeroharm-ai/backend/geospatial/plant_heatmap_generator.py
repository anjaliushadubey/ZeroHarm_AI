from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from geospatial.plant_geospatial_utils import load_plant_zones, zone_polygon

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "geospatial"
GEOJSON_PATH = OUTPUT_DIR / "final_zone_risk.geojson"


def generate_zone_risk_geojson(zone_risks: dict[str, float] | None = None) -> dict[str, Any]:
    zone_risks = zone_risks or {"ZONE_B": 0.96, "ZONE_C": 0.64, "ZONE_A": 0.22, "ZONE_D": 0.18, "ZONE_E": 0.20}
    features = []
    for zone in load_plant_zones():
        zone_id = zone["zone_id"]
        risk = float(zone_risks.get(zone_id, zone.get("baseline_risk_score", 0) / 100))
        status = "critical" if risk >= 0.85 else "high" if risk >= 0.65 else "medium" if risk >= 0.35 else "normal"
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "zone_id": zone_id,
                    "name": zone.get("zone_name", zone.get("name", zone_id)),
                    "risk_score": round(risk, 2),
                    "status": status,
                },
                "geometry": {"type": "Polygon", "coordinates": [zone_polygon(zone)]},
            }
        )
    geojson = {"type": "FeatureCollection", "features": features}
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    GEOJSON_PATH.write_text(json.dumps(geojson, indent=2), encoding="utf-8")
    return geojson


def generate_simple_folium_map_if_dependencies_available() -> dict[str, Any]:
    geojson = generate_zone_risk_geojson()
    try:
        import folium  # type: ignore
    except ImportError:
        return {"geojson_path": str(GEOJSON_PATH), "folium_available": False}
    fmap = folium.Map(location=[0, 0], zoom_start=2)
    folium.GeoJson(geojson, name="SafeTwin zone risk").add_to(fmap)
    html_path = OUTPUT_DIR / "final_zone_risk_map.html"
    fmap.save(str(html_path))
    return {"geojson_path": str(GEOJSON_PATH), "folium_available": True, "map_path": str(html_path)}


def geospatial_status() -> dict[str, Any]:
    return {"available": GEOJSON_PATH.exists(), "geojson_path": str(GEOJSON_PATH), "fallback_available": True}
