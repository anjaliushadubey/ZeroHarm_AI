from __future__ import annotations

from typing import Any

import pandas as pd

REQUIRED_COLUMNS = {
    "plant_zones": {"zone_id", "zone_name", "zone_type", "hazard_level"},
    "permit_to_work": {"permit_id", "zone_id", "permit_type", "start_time", "end_time", "status"},
    "shift_logs": {"shift_id", "timestamp", "operator", "zone_id", "note"},
    "worker_locations": {"worker_id", "role", "timestamp", "zone_id", "ppe_status"},
    "equipment_registry": {"equipment_id", "equipment_name", "equipment_type", "zone_id", "status"},
    "maintenance_work_orders": {"work_order_id", "equipment_id", "zone_id", "work_type", "status", "start_time", "expected_end_time"},
}

OPTIONAL_DEFAULTS = {
    "gas_test_required": False,
    "gas_test_status": "not_required",
    "isolation_required": False,
    "isolation_status": "not_required",
    "unresolved_risk": False,
    "follow_up_required": False,
    "authorized_for_zone": True,
    "health_score": 100,
}


def fill_safe_defaults(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    for column, value in OPTIONAL_DEFAULTS.items():
        if column not in result.columns:
            result[column] = value
    return result


def validate_operations_entity(
    entity_type: str,
    df: pd.DataFrame,
    reference_data: dict[str, list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    reference_data = reference_data or {}
    result = fill_safe_defaults(df)
    errors: list[str] = []
    warnings: list[str] = []

    required = REQUIRED_COLUMNS.get(entity_type)
    if required is None:
        return {"valid": False, "errors": [f"Unsupported entity type: {entity_type}"], "warnings": warnings}
    missing = sorted(required - set(result.columns))
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")

    zone_ids = {str(row.get("zone_id")) for row in reference_data.get("plant_zones", []) if row.get("zone_id")}
    equipment_ids = {str(row.get("equipment_id")) for row in reference_data.get("equipment_registry", []) if row.get("equipment_id")}
    if zone_ids and "zone_id" in result.columns:
        invalid_zones = sorted({str(value) for value in result["zone_id"].dropna().unique() if str(value) not in zone_ids})
        if invalid_zones:
            errors.append(f"Unknown zone IDs: {', '.join(invalid_zones[:10])}")
    if entity_type == "maintenance_work_orders" and equipment_ids and "equipment_id" in result.columns:
        invalid_equipment = sorted({str(value) for value in result["equipment_id"].dropna().unique() if str(value) not in equipment_ids})
        if invalid_equipment:
            warnings.append(f"Unknown equipment IDs in work orders: {', '.join(invalid_equipment[:10])}")

    for column in ["timestamp", "start_time", "end_time", "expected_end_time"]:
        if column in result.columns:
            parsed = pd.to_datetime(result[column], errors="coerce")
            bad = int(parsed.isna().sum())
            if bad:
                errors.append(f"{column} has {bad} invalid timestamp value(s)")

    if {"start_time", "end_time"}.issubset(result.columns):
        start = pd.to_datetime(result["start_time"], errors="coerce")
        end = pd.to_datetime(result["end_time"], errors="coerce")
        bad_order = int((end <= start).fillna(False).sum())
        if bad_order:
            errors.append(f"{bad_order} permit row(s) have end_time not after start_time")
    if {"start_time", "expected_end_time"}.issubset(result.columns):
        start = pd.to_datetime(result["start_time"], errors="coerce")
        end = pd.to_datetime(result["expected_end_time"], errors="coerce")
        bad_order = int((end <= start).fillna(False).sum())
        if bad_order:
            errors.append(f"{bad_order} work order row(s) have expected_end_time not after start_time")

    if not errors and result.empty:
        warnings.append("File is structurally valid but contains no rows.")
    return {"valid": not errors, "errors": errors, "warnings": warnings}

