from __future__ import annotations

import json
from typing import Any

from app.config import GEOSPATIAL_MODEL_ARTIFACT
from app.data_loader import load_dataset, write_json_file
from app.risk_engine import build_heatmap


def _zone_polygon(zone: dict[str, Any]) -> list[dict[str, float]]:
    x = float(zone["x"])
    y = float(zone["y"])
    width = float(zone["width"])
    height = float(zone["height"])
    return [
        {"x": x, "y": y},
        {"x": x + width, "y": y},
        {"x": x + width, "y": y + height},
        {"x": x, "y": y + height},
        {"x": x, "y": y},
    ]


def _centroid(zone: dict[str, Any]) -> dict[str, float]:
    return {
        "x": round(float(zone["x"]) + float(zone["width"]) / 2, 3),
        "y": round(float(zone["y"]) + float(zone["height"]) / 2, 3),
    }


def _distance(a: dict[str, float], b: dict[str, float]) -> float:
    return ((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2) ** 0.5


def _build_adjacency(zones: list[dict[str, Any]]) -> dict[str, list[str]]:
    centroids = {zone["zone_id"]: _centroid(zone) for zone in zones}
    adjacency: dict[str, list[str]] = {zone["zone_id"]: [] for zone in zones}

    for zone in zones:
        zone_id = zone["zone_id"]
        zone_radius = max(float(zone["width"]), float(zone["height"])) / 2
        for other in zones:
            other_id = other["zone_id"]
            if zone_id == other_id:
                continue

            other_radius = max(float(other["width"]), float(other["height"])) / 2
            if _distance(centroids[zone_id], centroids[other_id]) <= zone_radius + other_radius + 16:
                adjacency[zone_id].append(other_id)

    return adjacency


def train_geospatial_safety_model() -> dict[str, Any]:
    dataset = load_dataset()
    heatmap_by_zone = {zone["zone_id"]: zone for zone in build_heatmap(dataset)}
    adjacency = _build_adjacency(dataset["zones"])
    layers = []

    for zone in dataset["zones"]:
        zone_id = zone["zone_id"]
        heatmap = heatmap_by_zone.get(zone_id, {})
        area = float(zone["width"]) * float(zone["height"])
        worker_count = int(heatmap.get("active_workers", 0))
        permit_count = int(heatmap.get("active_permits", 0))
        sensor_count = int(heatmap.get("sensor_count", 0))

        layers.append(
            {
                "zone_id": zone_id,
                "name": zone["name"],
                "hazard_class": zone["hazard_class"],
                "area_type": zone["area_type"],
                "polygon": _zone_polygon(zone),
                "centroid": _centroid(zone),
                "area_units": round(area, 3),
                "risk_score": int(heatmap.get("risk_score", zone.get("baseline_risk_score", 0))),
                "status": heatmap.get("status", "normal"),
                "worker_density": round(worker_count / area, 4) if area else 0,
                "permit_density": round(permit_count / area, 4) if area else 0,
                "sensor_coverage": round(sensor_count / area, 4) if area else 0,
                "adjacent_zones": adjacency.get(zone_id, []),
                "evacuation_route": zone["evacuation_route"],
            }
        )

    artifact = {
        "model_type": "geospatial_safety_layer",
        "source": "plant_zones + workers + permits + sensors + heatmap",
        "zone_count": len(dataset["zones"]),
        "layer_count": len(layers),
        "coordinate_system": "normalized_plant_layout_0_100",
        "layers": sorted(layers, key=lambda layer: layer["risk_score"], reverse=True),
        "recommended_frontend_use": [
            "render zone polygons by risk_score",
            "show worker/permit density on hover",
            "highlight adjacent zones during emergency spread analysis",
            "use evacuation_route for response guidance",
        ],
        "notes": "Inspired by the Kaggle geospatial notebook concepts: point layers, polygon zones, joined attributes, filtering, and map visualization.",
    }
    write_json_file(GEOSPATIAL_MODEL_ARTIFACT, artifact)
    return artifact


def geospatial_model_status() -> dict[str, Any]:
    if not GEOSPATIAL_MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(GEOSPATIAL_MODEL_ARTIFACT),
            "zone_count": 0,
            "layer_count": 0,
            "message": "Geospatial safety layer has not been trained yet.",
        }

    with GEOSPATIAL_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    return {
        "trained": True,
        "artifact_path": str(GEOSPATIAL_MODEL_ARTIFACT),
        "zone_count": int(artifact.get("zone_count", 0)),
        "layer_count": int(artifact.get("layer_count", 0)),
        "message": "Geospatial safety layer is trained and available.",
    }


def geospatial_layers() -> list[dict[str, Any]]:
    if not GEOSPATIAL_MODEL_ARTIFACT.exists():
        train_geospatial_safety_model()

    with GEOSPATIAL_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    return artifact.get("layers", [])
