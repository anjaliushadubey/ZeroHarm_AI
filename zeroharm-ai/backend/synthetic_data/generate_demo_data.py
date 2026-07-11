from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEMO_DATA_DIR = PROJECT_ROOT / "data" / "demo"
BASE_TIME = datetime(2026, 7, 7, 10, 0, 0)


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_demo_payloads() -> dict[str, Any]:
    zones = [
        {
            "zone_id": "ZONE_A",
            "zone_name": "Utility Corridor",
            "zone_type": "normal",
            "hazard_level": "low",
            "coordinates": [[0, 0], [20, 0], [20, 18], [0, 18]],
            "nearby_equipment": ["PUMP-11"],
            "escape_route": "Route A to Muster Point E",
            "muster_point": "ZONE_E",
        },
        {
            "zone_id": "ZONE_B",
            "zone_name": "Coke Oven Battery Area",
            "zone_type": "hazardous_gas",
            "hazard_level": "critical",
            "coordinates": [[25, 0], [55, 0], [55, 28], [25, 28]],
            "nearby_equipment": ["FAN-22", "CO-B-01", "LEL-B-01"],
            "escape_route": "North exit to Muster Point E",
            "muster_point": "ZONE_E",
        },
        {
            "zone_id": "ZONE_C",
            "zone_name": "Tank Confined Space",
            "zone_type": "confined_space",
            "hazard_level": "high",
            "coordinates": [[60, 0], [88, 0], [88, 26], [60, 26]],
            "nearby_equipment": ["VALVE-07", "OXY-C-01"],
            "escape_route": "East stairway to Muster Point E",
            "muster_point": "ZONE_E",
        },
        {
            "zone_id": "ZONE_D",
            "zone_name": "Maintenance Workshop",
            "zone_type": "maintenance",
            "hazard_level": "medium",
            "coordinates": [[0, 36], [32, 36], [32, 62], [0, 62]],
            "nearby_equipment": ["PANEL-02"],
            "escape_route": "South gate to Muster Point E",
            "muster_point": "ZONE_E",
        },
        {
            "zone_id": "ZONE_E",
            "zone_name": "Muster Point",
            "zone_type": "muster",
            "hazard_level": "low",
            "coordinates": [[60, 40], [90, 40], [90, 64], [60, 64]],
            "nearby_equipment": [],
            "escape_route": "Final assembly area",
            "muster_point": "ZONE_E",
        },
    ]

    gas_rows: list[dict[str, Any]] = []
    for minute, co_value, lel_value in [(0, 30, 5), (3, 35, 8), (6, 40, 12), (9, 44, 15), (10, 48, 18)]:
        timestamp = (BASE_TIME + timedelta(minutes=minute)).isoformat()
        gas_rows.append({"timestamp": timestamp, "zone_id": "ZONE_B", "sensor_id": "CO-B-01", "sensor_type": "CO", "gas_type": "CO", "value": co_value, "threshold": 50, "trend": "rising", "status": "below_threshold_rising", "gas_risk_score": round(0.44 + minute * 0.025, 2)})
        gas_rows.append({"timestamp": timestamp, "zone_id": "ZONE_B", "sensor_id": "LEL-B-01", "sensor_type": "LEL", "gas_type": "LEL", "value": lel_value, "threshold": 20, "trend": "rising", "status": "below_threshold_rising", "gas_risk_score": round(0.40 + minute * 0.026, 2)})
    gas_rows.extend(
        [
            {"timestamp": (BASE_TIME + timedelta(minutes=10)).isoformat(), "zone_id": "ZONE_C", "sensor_id": "OXY-C-01", "sensor_type": "oxygen", "gas_type": "O2", "value": 19.1, "threshold": 19.5, "trend": "dropping", "status": "watch", "gas_risk_score": 0.48},
            {"timestamp": (BASE_TIME + timedelta(minutes=10)).isoformat(), "zone_id": "ZONE_A", "sensor_id": "GAS-A-01", "sensor_type": "VOC", "gas_type": "normal", "value": 3.0, "threshold": 25, "trend": "stable", "status": "normal", "gas_risk_score": 0.08},
            {"timestamp": (BASE_TIME + timedelta(minutes=10)).isoformat(), "zone_id": "ZONE_D", "sensor_id": "GAS-D-01", "sensor_type": "VOC", "gas_type": "normal", "value": 4.2, "threshold": 25, "trend": "stable", "status": "normal", "gas_risk_score": 0.09},
            {"timestamp": (BASE_TIME + timedelta(minutes=10)).isoformat(), "zone_id": "ZONE_E", "sensor_id": "GAS-E-01", "sensor_type": "VOC", "gas_type": "normal", "value": 2.1, "threshold": 25, "trend": "stable", "status": "normal", "gas_risk_score": 0.05},
        ]
    )

    permits = [
        {"permit_id": "PTW-1029", "zone_id": "ZONE_B", "equipment_id": "PIPE-B-14", "permit_type": "hot_work", "start_time": "2026-07-07T10:05:00", "end_time": "2026-07-07T12:05:00", "status": "active", "contractor": "Welding Team A", "gas_test_required": True, "isolation_required": True},
        {"permit_id": "PTW-1030", "zone_id": "ZONE_C", "equipment_id": "TANK-07", "permit_type": "confined_space", "start_time": "2026-07-07T09:45:00", "end_time": "2026-07-07T11:45:00", "status": "active", "contractor": "Inspection Team", "gas_test_required": True, "isolation_required": True},
        {"permit_id": "PTW-1031", "zone_id": "ZONE_D", "equipment_id": "PANEL-02", "permit_type": "electrical", "start_time": "2026-07-07T09:30:00", "end_time": "2026-07-07T13:00:00", "status": "active", "contractor": "Electrical Team", "gas_test_required": False, "isolation_required": True},
    ]
    maintenance = [
        {"equipment_id": "FAN-22", "zone_id": "ZONE_B", "equipment_type": "ventilation_fan", "health_score": 38, "status": "under_maintenance", "last_maintenance": "2026-07-01", "remarks": "Bearing vibration high; airflow below design."},
        {"equipment_id": "PUMP-11", "zone_id": "ZONE_A", "equipment_type": "pump", "health_score": 88, "status": "normal", "last_maintenance": "2026-06-22", "remarks": "Normal operating condition."},
        {"equipment_id": "VALVE-07", "zone_id": "ZONE_C", "equipment_type": "valve", "health_score": 58, "status": "abnormal", "last_maintenance": "2026-06-28", "remarks": "Minor actuator lag observed."},
    ]
    shift_logs = [
        {"timestamp": "2026-07-07T10:12:00", "shift_id": "A", "operator": "Operator Rao", "zone_id": "ZONE_B", "note": "Slight gas smell noticed near coke oven battery, monitor during hot work.", "unresolved_risk": True},
        {"timestamp": "2026-07-07T09:55:00", "shift_id": "A", "operator": "Operator Sen", "zone_id": "ZONE_C", "note": "Tank entry requires repeat oxygen check.", "unresolved_risk": True},
    ]
    workers = [
        {"timestamp": "2026-07-07T10:10:00", "worker_id": "W-201", "role": "welder", "zone_id": "ZONE_B", "x": 34, "y": 12, "ppe_status": "no_helmet"},
        {"timestamp": "2026-07-07T10:10:00", "worker_id": "W-202", "role": "fire_watch", "zone_id": "ZONE_B", "x": 38, "y": 16, "ppe_status": "ok"},
        {"timestamp": "2026-07-07T10:06:00", "worker_id": "W-301", "role": "inspector", "zone_id": "ZONE_C", "x": 68, "y": 10, "ppe_status": "ok"},
        {"timestamp": "2026-07-07T10:03:00", "worker_id": "W-101", "role": "technician", "zone_id": "ZONE_A", "x": 8, "y": 6, "ppe_status": "ok"},
    ]
    scenario = {
        "scenario_name": "Coke Oven Compound Risk",
        "timeline": [
            "10:00 - CO starts rising in ZONE_B",
            "10:05 - Hot work permit PTW-1029 active in ZONE_B",
            "10:07 - Ventilation fan FAN-22 under maintenance",
            "10:10 - CCTV detects 2 workers in ZONE_B",
            "10:11 - PPE violation no_helmet detected",
            "10:12 - Shift note mentions gas smell",
            "10:13 - SafeTwin AI marks ZONE_B critical",
        ],
        "expected_output": {
            "zone_id": "ZONE_B",
            "severity": "critical",
            "compound_risk_score": 0.94,
            "recommended_action": [
                "Pause hot work permit PTW-1029",
                "Evacuate workers from Zone B",
                "Notify safety officer",
                "Inspect ventilation fan FAN-22",
                "Continue gas monitoring",
            ],
        },
    }
    return {
        "zones": zones,
        "gas_sensor_stream": gas_rows,
        "permit_logs": permits,
        "maintenance_logs": maintenance,
        "shift_logs": shift_logs,
        "worker_locations": workers,
        "demo_scenario": scenario,
    }


def generate_demo_data() -> dict[str, str]:
    payloads = build_demo_payloads()
    _write_json(BASE_DIR / "plant_zones.json", payloads["zones"])
    _write_csv(BASE_DIR / "gas_sensor_stream.csv", payloads["gas_sensor_stream"])
    _write_csv(DEMO_DATA_DIR / "gas_sensor_stream.csv", payloads["gas_sensor_stream"])
    _write_csv(BASE_DIR / "permit_logs.csv", payloads["permit_logs"])
    _write_csv(BASE_DIR / "maintenance_logs.csv", payloads["maintenance_logs"])
    _write_csv(BASE_DIR / "shift_logs.csv", payloads["shift_logs"])
    _write_csv(BASE_DIR / "worker_locations.csv", payloads["worker_locations"])
    _write_json(BASE_DIR / "demo_scenario.json", payloads["demo_scenario"])
    return {name: str(BASE_DIR / filename) for name, filename in {
        "plant_zones": "plant_zones.json",
        "gas_sensor_stream": "gas_sensor_stream.csv",
        "demo_gas_sensor_stream": str(DEMO_DATA_DIR / "gas_sensor_stream.csv"),
        "permit_logs": "permit_logs.csv",
        "maintenance_logs": "maintenance_logs.csv",
        "shift_logs": "shift_logs.csv",
        "worker_locations": "worker_locations.csv",
        "demo_scenario": "demo_scenario.json",
    }.items()}


if __name__ == "__main__":
    print(json.dumps(generate_demo_data(), indent=2))
