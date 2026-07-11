from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OPERATIONS_DIR = PROJECT_ROOT / "data" / "demo" / "operations"
BASE_TIME = datetime(2026, 7, 7, 10, 0, 0)
ZONES = ["ZONE_A", "ZONE_B", "ZONE_C", "ZONE_D", "ZONE_E"]


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except PermissionError:
        if not path.exists():
            raise


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    except PermissionError:
        if not path.exists():
            raise


def build_plant_zones() -> list[dict[str, Any]]:
    return [
        {"zone_id": "ZONE_A", "zone_name": "Utility Zone", "zone_type": "utility", "hazard_level": "low", "coordinates": [[0, 0], [20, 0], [20, 18], [0, 18]], "nearby_equipment": ["PUMP-11", "COMP-08"], "escape_route": "Route A to Muster Point", "muster_point": "ZONE_E", "max_occupancy": 12, "gas_hazard": False, "hot_work_allowed": True, "confined_space": False, "notes": "Normal utility services area."},
        {"zone_id": "ZONE_B", "zone_name": "Coke Oven Battery Area", "zone_type": "hazardous_process", "hazard_level": "critical", "coordinates": [[25, 0], [55, 0], [55, 28], [25, 28]], "nearby_equipment": ["FAN-22", "PIPE-B-14", "CO-B-01", "LEL-B-01"], "escape_route": "North exit to Muster Point", "muster_point": "ZONE_E", "max_occupancy": 8, "gas_hazard": True, "hot_work_allowed": True, "confined_space": False, "notes": "Coke oven gas and hot work controls required."},
        {"zone_id": "ZONE_C", "zone_name": "Storage Tank Confined Space", "zone_type": "confined_space", "hazard_level": "high", "coordinates": [[60, 0], [88, 0], [88, 26], [60, 26]], "nearby_equipment": ["TANK-07", "OXY-C-01", "VALVE-07"], "escape_route": "East stairway to Muster Point", "muster_point": "ZONE_E", "max_occupancy": 4, "gas_hazard": True, "hot_work_allowed": False, "confined_space": True, "notes": "Oxygen and rescue checks required."},
        {"zone_id": "ZONE_D", "zone_name": "Maintenance Workshop", "zone_type": "workshop", "hazard_level": "medium", "coordinates": [[0, 36], [32, 36], [32, 62], [0, 62]], "nearby_equipment": ["PANEL-02", "BENCH-04"], "escape_route": "South gate to Muster Point", "muster_point": "ZONE_E", "max_occupancy": 20, "gas_hazard": False, "hot_work_allowed": True, "confined_space": False, "notes": "Normal maintenance activities."},
        {"zone_id": "ZONE_E", "zone_name": "Muster Point", "zone_type": "safe_assembly", "hazard_level": "low", "coordinates": [[60, 40], [90, 40], [90, 64], [60, 64]], "nearby_equipment": [], "escape_route": "Final assembly area", "muster_point": "ZONE_E", "max_occupancy": 200, "gas_hazard": False, "hot_work_allowed": False, "confined_space": False, "notes": "Emergency assembly area."},
    ]


def build_equipment_registry() -> list[dict[str, Any]]:
    rows = [
        {"equipment_id": "FAN-22", "equipment_name": "Coke Oven Ventilation Fan", "equipment_type": "ventilation_fan", "zone_id": "ZONE_B", "criticality": "critical", "status": "under_maintenance", "last_maintenance_date": "2026-07-01", "next_maintenance_due": "2026-07-08", "health_score": 38, "related_sensors": "CO-B-01;LEL-B-01;VIB-FAN-22"},
        {"equipment_id": "PIPE-B-14", "equipment_name": "Coke Oven Gas Line", "equipment_type": "process_pipe", "zone_id": "ZONE_B", "criticality": "high", "status": "active", "last_maintenance_date": "2026-06-20", "next_maintenance_due": "2026-08-01", "health_score": 72, "related_sensors": "CO-B-01"},
        {"equipment_id": "TANK-07", "equipment_name": "Storage Tank 07", "equipment_type": "tank", "zone_id": "ZONE_C", "criticality": "high", "status": "inspection_due", "last_maintenance_date": "2026-06-18", "next_maintenance_due": "2026-07-09", "health_score": 58, "related_sensors": "OXY-C-01"},
    ]
    types = ["pump", "compressor", "motor", "panel", "valve", "fan"]
    for idx in range(27):
        zone = ZONES[idx % len(ZONES)]
        rows.append({
            "equipment_id": f"EQ-{idx + 1:03d}",
            "equipment_name": f"{types[idx % len(types)].title()} {idx + 1:03d}",
            "equipment_type": types[idx % len(types)],
            "zone_id": zone,
            "criticality": ["low", "medium", "high"][idx % 3],
            "status": "normal" if idx % 7 else "watch",
            "last_maintenance_date": f"2026-06-{(idx % 25) + 1:02d}",
            "next_maintenance_due": f"2026-07-{(idx % 20) + 8:02d}",
            "health_score": 91 - (idx % 35),
            "related_sensors": f"S-{zone}-{idx + 1:02d}",
        })
    return rows


def build_permits() -> list[dict[str, Any]]:
    rows = [
        {"permit_id": "PTW-1029", "zone_id": "ZONE_B", "equipment_id": "PIPE-B-14", "permit_type": "hot_work", "start_time": "2026-07-07T10:05:00", "end_time": "2026-07-07T12:05:00", "status": "active", "contractor": "Welding Team A", "issuer": "Shift Engineer Mehta", "approver": "Safety Officer Rao", "gas_test_required": True, "gas_test_status": "valid_at_start", "isolation_required": True, "isolation_status": "verified", "ppe_required": "helmet;gloves;goggles;FR_jacket", "simultaneous_operation_risk": "high", "remarks": "Welding near coke oven battery; continuous gas watch required."},
        {"permit_id": "PTW-1030", "zone_id": "ZONE_C", "equipment_id": "TANK-07", "permit_type": "confined_space", "start_time": "2026-07-07T09:45:00", "end_time": "2026-07-07T11:45:00", "status": "active", "contractor": "Inspection Team", "issuer": "Area Owner Sen", "approver": "Safety Officer Rao", "gas_test_required": True, "gas_test_status": "repeat_required", "isolation_required": True, "isolation_status": "verified", "ppe_required": "harness;gas_detector;respirator", "simultaneous_operation_risk": "medium", "remarks": "Oxygen trending low; standby rescue team required."},
    ]
    permit_types = ["maintenance", "electrical_isolation", "work_at_height", "lifting", "line_breaking", "excavation", "hot_work"]
    for idx in range(18):
        zone = ZONES[idx % len(ZONES)]
        start = BASE_TIME - timedelta(minutes=80 - idx * 5)
        rows.append({
            "permit_id": f"PTW-{1100 + idx}",
            "zone_id": zone,
            "equipment_id": f"EQ-{idx + 1:03d}",
            "permit_type": permit_types[idx % len(permit_types)],
            "start_time": start.isoformat(),
            "end_time": (start + timedelta(hours=2 + idx % 3)).isoformat(),
            "status": "active" if idx % 4 != 0 else "closed",
            "contractor": ["Mechanical Team", "Electrical Team", "Civil Team"][idx % 3],
            "issuer": f"Issuer {idx % 5 + 1}",
            "approver": f"Approver {idx % 4 + 1}",
            "gas_test_required": zone in {"ZONE_B", "ZONE_C"},
            "gas_test_status": "valid" if zone != "ZONE_C" else "watch",
            "isolation_required": idx % 2 == 0,
            "isolation_status": "verified" if idx % 2 == 0 else "not_required",
            "ppe_required": "helmet;gloves;goggles",
            "simultaneous_operation_risk": ["low", "medium", "high"][idx % 3],
            "remarks": "Routine work package with area controls.",
        })
    return rows


def build_shift_logs() -> list[dict[str, Any]]:
    rows = [
        {"shift_id": "A", "timestamp": "2026-07-07T10:13:00", "operator": "Operator Rao", "zone_id": "ZONE_B", "equipment_id": "FAN-22", "note": "Gas smell near coke oven battery; FAN-22 airflow still weak during hot work.", "unresolved_risk": True, "follow_up_required": True, "severity_hint": "high"},
        {"shift_id": "A", "timestamp": "2026-07-07T09:58:00", "operator": "Operator Sen", "zone_id": "ZONE_C", "equipment_id": "TANK-07", "note": "Confined space entry requires repeat oxygen reading before continuation.", "unresolved_risk": True, "follow_up_required": True, "severity_hint": "medium"},
    ]
    notes = ["normal rounds complete", "minor housekeeping issue", "permit board checked", "no abnormal smell", "equipment vibration normal"]
    for idx in range(48):
        zone = ZONES[idx % len(ZONES)]
        rows.append({
            "shift_id": ["A", "B", "C"][idx % 3],
            "timestamp": (BASE_TIME - timedelta(minutes=240 - idx * 6)).isoformat(),
            "operator": f"Operator {idx % 9 + 1}",
            "zone_id": zone,
            "equipment_id": "FAN-22" if zone == "ZONE_B" and idx % 9 == 0 else f"EQ-{idx % 30 + 1:03d}",
            "note": notes[idx % len(notes)],
            "unresolved_risk": idx % 13 == 0,
            "follow_up_required": idx % 11 == 0,
            "severity_hint": ["low", "medium", "low", "watch"][idx % 4],
        })
    return rows


def build_worker_locations() -> list[dict[str, Any]]:
    rows = [
        {"worker_id": "W-201", "worker_name": "Amit Sharma", "role": "welder", "employer_type": "contractor", "timestamp": "2026-07-07T10:11:00", "zone_id": "ZONE_B", "x": 34, "y": 12, "ppe_status": "no_helmet", "active_permit_id": "PTW-1029", "authorized_for_zone": True},
        {"worker_id": "W-202", "worker_name": "Neha Verma", "role": "fire_watch", "employer_type": "contractor", "timestamp": "2026-07-07T10:11:00", "zone_id": "ZONE_B", "x": 38, "y": 16, "ppe_status": "ok", "active_permit_id": "PTW-1029", "authorized_for_zone": True},
    ]
    roles = ["operator", "technician", "inspector", "rigger", "electrician"]
    for idx in range(98):
        zone = ZONES[idx % len(ZONES)]
        rows.append({
            "worker_id": f"W-{300 + idx}",
            "worker_name": f"Worker {idx + 1}",
            "role": roles[idx % len(roles)],
            "employer_type": "contractor" if idx % 3 == 0 else "employee",
            "timestamp": (BASE_TIME + timedelta(minutes=idx % 15)).isoformat(),
            "zone_id": zone,
            "x": (idx * 7) % 90,
            "y": (idx * 5) % 65,
            "ppe_status": "ok" if idx % 17 else "missing_gloves",
            "active_permit_id": f"PTW-{1100 + idx % 18}" if idx % 4 == 0 else "",
            "authorized_for_zone": idx % 19 != 0,
        })
    return rows


def build_work_orders() -> list[dict[str, Any]]:
    rows = [
        {"work_order_id": "WO-7781", "equipment_id": "FAN-22", "zone_id": "ZONE_B", "work_type": "ventilation_repair", "status": "under_maintenance", "priority": "high", "assigned_team": "Mechanical Reliability", "start_time": "2026-07-07T10:07:00", "expected_end_time": "2026-07-07T13:00:00", "remarks": "Bearing vibration high; airflow below design.", "isolation_required": True, "permit_id": "PTW-1029"}
    ]
    for idx in range(39):
        zone = ZONES[idx % len(ZONES)]
        start = BASE_TIME - timedelta(minutes=120 - idx * 4)
        rows.append({
            "work_order_id": f"WO-{8000 + idx}",
            "equipment_id": f"EQ-{idx % 30 + 1:03d}",
            "zone_id": zone,
            "work_type": ["inspection", "lubrication", "calibration", "repair"][idx % 4],
            "status": "open" if idx % 5 else "closed",
            "priority": ["low", "medium", "high"][idx % 3],
            "assigned_team": ["Mechanical", "Electrical", "Instrumentation"][idx % 3],
            "start_time": start.isoformat(),
            "expected_end_time": (start + timedelta(hours=2)).isoformat(),
            "remarks": "Routine maintenance work order.",
            "isolation_required": idx % 2 == 0,
            "permit_id": f"PTW-{1100 + idx % 18}" if idx % 3 == 0 else "",
        })
    return rows


def generate_synthetic_operations_data() -> dict[str, str]:
    payloads = {
        "plant_zones": build_plant_zones(),
        "permit_to_work": build_permits(),
        "shift_logs": build_shift_logs(),
        "worker_locations": build_worker_locations(),
        "equipment_registry": build_equipment_registry(),
        "maintenance_work_orders": build_work_orders(),
    }
    _write_json(OPERATIONS_DIR / "plant_zones.json", payloads["plant_zones"])
    _write_csv(OPERATIONS_DIR / "permit_to_work_logs.csv", payloads["permit_to_work"])
    _write_csv(OPERATIONS_DIR / "shift_handover_logs.csv", payloads["shift_logs"])
    _write_csv(OPERATIONS_DIR / "worker_locations.csv", payloads["worker_locations"])
    _write_csv(OPERATIONS_DIR / "equipment_registry.csv", payloads["equipment_registry"])
    _write_csv(OPERATIONS_DIR / "maintenance_work_orders.csv", payloads["maintenance_work_orders"])
    return {
        "plant_zones": str(OPERATIONS_DIR / "plant_zones.json"),
        "permit_to_work": str(OPERATIONS_DIR / "permit_to_work_logs.csv"),
        "shift_logs": str(OPERATIONS_DIR / "shift_handover_logs.csv"),
        "worker_locations": str(OPERATIONS_DIR / "worker_locations.csv"),
        "equipment_registry": str(OPERATIONS_DIR / "equipment_registry.csv"),
        "maintenance_work_orders": str(OPERATIONS_DIR / "maintenance_work_orders.csv"),
    }


if __name__ == "__main__":
    print(json.dumps(generate_synthetic_operations_data(), indent=2))
