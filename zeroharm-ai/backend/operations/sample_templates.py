from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_DIR = PROJECT_ROOT / "data" / "templates"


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


def generate_operation_templates() -> dict[str, str]:
    TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)
    plant_zones = [
        {"zone_id": "ZONE_B", "zone_name": "Coke Oven Battery Area", "zone_type": "hazardous_process", "hazard_level": "critical", "coordinates": [[25, 0], [55, 0], [55, 28], [25, 28]], "nearby_equipment": ["FAN-22"], "escape_route": "North exit", "muster_point": "ZONE_E", "max_occupancy": 8, "gas_hazard": True, "hot_work_allowed": True, "confined_space": False, "notes": "Demo hazardous area"},
        {"zone_id": "ZONE_E", "zone_name": "Muster Point", "zone_type": "safe_assembly", "hazard_level": "low", "coordinates": [[60, 40], [90, 40], [90, 64], [60, 64]], "nearby_equipment": [], "escape_route": "Assembly", "muster_point": "ZONE_E", "max_occupancy": 200, "gas_hazard": False, "hot_work_allowed": False, "confined_space": False, "notes": "Emergency assembly"},
    ]
    plant_template = TEMPLATE_DIR / "plant_zones_template.json"
    try:
        plant_template.write_text(json.dumps(plant_zones, indent=2), encoding="utf-8")
    except PermissionError:
        if not plant_template.exists():
            raise
    _write_csv(TEMPLATE_DIR / "permit_to_work_template.csv", [
        {"permit_id": "PTW-1029", "zone_id": "ZONE_B", "equipment_id": "PIPE-B-14", "permit_type": "hot_work", "start_time": "2026-07-07T10:05:00", "end_time": "2026-07-07T12:05:00", "status": "active", "contractor": "Welding Team A", "issuer": "Shift Engineer", "approver": "Safety Officer", "gas_test_required": True, "gas_test_status": "valid", "isolation_required": True, "isolation_status": "verified", "ppe_required": "helmet;gloves;goggles", "simultaneous_operation_risk": "high", "remarks": "Continuous gas watch required."},
        {"permit_id": "PTW-1030", "zone_id": "ZONE_C", "equipment_id": "TANK-07", "permit_type": "confined_space", "start_time": "2026-07-07T09:45:00", "end_time": "2026-07-07T11:45:00", "status": "active", "contractor": "Inspection Team", "issuer": "Area Owner", "approver": "Safety Officer", "gas_test_required": True, "gas_test_status": "repeat_required", "isolation_required": True, "isolation_status": "verified", "ppe_required": "respirator;harness", "simultaneous_operation_risk": "medium", "remarks": "Repeat oxygen check."},
    ])
    _write_csv(TEMPLATE_DIR / "shift_handover_template.csv", [
        {"shift_id": "A", "timestamp": "2026-07-07T10:13:00", "operator": "Operator Rao", "zone_id": "ZONE_B", "equipment_id": "FAN-22", "note": "Gas smell near coke oven battery.", "unresolved_risk": True, "follow_up_required": True, "severity_hint": "high"},
        {"shift_id": "A", "timestamp": "2026-07-07T09:58:00", "operator": "Operator Sen", "zone_id": "ZONE_C", "equipment_id": "TANK-07", "note": "Repeat oxygen check required.", "unresolved_risk": True, "follow_up_required": True, "severity_hint": "medium"},
    ])
    _write_csv(TEMPLATE_DIR / "worker_locations_template.csv", [
        {"worker_id": "W-201", "worker_name": "Amit Sharma", "role": "welder", "employer_type": "contractor", "timestamp": "2026-07-07T10:11:00", "zone_id": "ZONE_B", "x": 34, "y": 12, "ppe_status": "no_helmet", "active_permit_id": "PTW-1029", "authorized_for_zone": True},
        {"worker_id": "W-202", "worker_name": "Neha Verma", "role": "fire_watch", "employer_type": "contractor", "timestamp": "2026-07-07T10:11:00", "zone_id": "ZONE_B", "x": 38, "y": 16, "ppe_status": "ok", "active_permit_id": "PTW-1029", "authorized_for_zone": True},
    ])
    _write_csv(TEMPLATE_DIR / "equipment_registry_template.csv", [
        {"equipment_id": "FAN-22", "equipment_name": "Coke Oven Ventilation Fan", "equipment_type": "ventilation_fan", "zone_id": "ZONE_B", "criticality": "critical", "status": "under_maintenance", "last_maintenance_date": "2026-07-01", "next_maintenance_due": "2026-07-08", "health_score": 38, "related_sensors": "CO-B-01;LEL-B-01"},
        {"equipment_id": "TANK-07", "equipment_name": "Storage Tank 07", "equipment_type": "tank", "zone_id": "ZONE_C", "criticality": "high", "status": "inspection_due", "last_maintenance_date": "2026-06-18", "next_maintenance_due": "2026-07-09", "health_score": 58, "related_sensors": "OXY-C-01"},
    ])
    _write_csv(TEMPLATE_DIR / "maintenance_work_orders_template.csv", [
        {"work_order_id": "WO-7781", "equipment_id": "FAN-22", "zone_id": "ZONE_B", "work_type": "ventilation_repair", "status": "under_maintenance", "priority": "high", "assigned_team": "Mechanical Reliability", "start_time": "2026-07-07T10:07:00", "expected_end_time": "2026-07-07T13:00:00", "remarks": "Bearing vibration high; airflow below design.", "isolation_required": True, "permit_id": "PTW-1029"},
        {"work_order_id": "WO-7782", "equipment_id": "TANK-07", "zone_id": "ZONE_C", "work_type": "inspection", "status": "open", "priority": "medium", "assigned_team": "Inspection", "start_time": "2026-07-07T09:40:00", "expected_end_time": "2026-07-07T12:00:00", "remarks": "Tank entry support.", "isolation_required": True, "permit_id": "PTW-1030"},
    ])
    readme_path = TEMPLATE_DIR / "README.md"
    try:
        readme_path.write_text(
            "# Operational Data Templates\n\n"
            "Use these CSV/JSON files to replace synthetic demo records with plant data. Required columns identify zones, permits, workers, equipment, work orders, timestamps, status, and notes. "
            "Common aliases such as permit_no, area, start, finish, comments, and asset_id are auto-mapped by the backend.\n",
            encoding="utf-8",
        )
    except PermissionError:
        if not readme_path.exists():
            raise
    return {path.name: str(path) for path in sorted(TEMPLATE_DIR.glob("*_template.*"))}


if __name__ == "__main__":
    print(json.dumps(generate_operation_templates(), indent=2))
