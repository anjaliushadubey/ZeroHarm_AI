from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from synthetic_data.generate_demo_data import BASE_DIR, generate_demo_data
from scada.scada_demo_adapter import get_latest_scada_signal_for_zone
from vision.cctv_safety_agent import sample_cctv_event
from chemical_process.chemical_fault_agent import demo_chemical_process_signal
from emergency_vision.fire_smoke_agent import demo_fire_smoke_signal
from equipment.equipment_anomaly_agent import predict_zone_equipment_risk
from asset_health.asset_health_fusion_agent import get_asset_health_signal
from operations.operations_loader import (
    load_maintenance_work_orders,
    load_permit_logs,
    load_plant_zones,
    load_shift_logs,
    load_worker_locations,
)
from operations.synthetic_operations_generator import generate_synthetic_operations_data


def demo_fire_smoke_clear_signal(zone_id: str = "ZONE_B") -> dict[str, Any]:
    return demo_fire_smoke_signal(zone_id)


def ensure_demo_data() -> None:
    if not (BASE_DIR / "demo_scenario.json").exists():
        generate_demo_data()
    generate_synthetic_operations_data()


def read_json(name: str) -> Any:
    ensure_demo_data()
    return json.loads((BASE_DIR / name).read_text(encoding="utf-8"))


def read_csv(name: str) -> list[dict[str, Any]]:
    ensure_demo_data()
    with (BASE_DIR / name).open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def demo_inputs(zone_id: str = "ZONE_B", scada_mode: str | None = None, anomaly_only: bool = False) -> dict[str, Any]:
    zones = load_plant_zones("demo")
    zone = next((item for item in zones if item["zone_id"] == zone_id), {"zone_name": zone_id})
    scada_signal = get_latest_scada_signal_for_zone(zone_id, mode=scada_mode, anomaly_only=anomaly_only)
    zone_workers = [row for row in load_worker_locations("demo") if row["zone_id"] == zone_id]
    current_workers = [row for row in zone_workers if row.get("active_permit_id") == "PTW-1029"] if zone_id == "ZONE_B" else zone_workers[:5]
    asset_health_signal = get_asset_health_signal(
        "FAN-22" if zone_id == "ZONE_B" else "PUMP-11",
        zone_id,
        {
            "gas_rising": zone_id == "ZONE_B",
            "hot_work": zone_id == "ZONE_B",
            "scada_anomaly": bool(scada_signal.get("is_anomaly") or float(scada_signal.get("process_risk_score", 0.0) or 0.0) >= 0.65),
        },
    )
    return {
        "zone_name": zone.get("zone_name", zone_id),
        "operational_data_source": "synthetic_operations_demo",
        "zone_context": zone,
        "gas": [row for row in read_csv("gas_sensor_stream.csv") if row["zone_id"] == zone_id],
        "permits": [row for row in load_permit_logs("demo") if row["zone_id"] == zone_id],
        "maintenance": [row for row in load_maintenance_work_orders("demo") if row["zone_id"] == zone_id],
        "workers": current_workers,
        "shift_logs": [row for row in load_shift_logs("demo") if row["zone_id"] == zone_id],
        "scada": scada_signal,
        "cctv": sample_cctv_event() if zone_id == "ZONE_B" else None,
        "fire_smoke_signal": demo_fire_smoke_clear_signal(zone_id),
        "equipment_anomaly_signal": predict_zone_equipment_risk(zone_id),
        "asset_health_signal": asset_health_signal,
        "chemical_process_signal": demo_chemical_process_signal(zone_id),
    }
