from __future__ import annotations

from typing import Mapping

import pandas as pd

ALIASES: dict[str, dict[str, str]] = {
    "permit_to_work": {
        "permit_no": "permit_id",
        "permit_number": "permit_id",
        "area": "zone_id",
        "zone": "zone_id",
        "work_type": "permit_type",
        "type": "permit_type",
        "start": "start_time",
        "finish": "end_time",
        "contractor_name": "contractor",
        "comments": "remarks",
        "comment": "remarks",
    },
    "shift_logs": {
        "area": "zone_id",
        "zone": "zone_id",
        "comments": "note",
        "remarks": "note",
        "handover_note": "note",
    },
    "worker_locations": {
        "worker": "worker_id",
        "name": "worker_name",
        "area": "zone_id",
        "zone": "zone_id",
        "permit_no": "active_permit_id",
    },
    "plant_zones": {
        "area": "zone_id",
        "area_name": "zone_name",
        "zone": "zone_id",
        "name": "zone_name",
    },
    "equipment_registry": {
        "asset_id": "equipment_id",
        "asset_name": "equipment_name",
        "asset_type": "equipment_type",
        "area": "zone_id",
        "zone": "zone_id",
    },
    "maintenance_work_orders": {
        "wo_id": "work_order_id",
        "asset_id": "equipment_id",
        "area": "zone_id",
        "zone": "zone_id",
        "work_type": "work_type",
        "finish": "expected_end_time",
        "comments": "remarks",
    },
}


def _normalize(column: str) -> str:
    return column.strip().lower().replace(" ", "_").replace("-", "_")


def apply_column_mapping(df: pd.DataFrame, entity_type: str, mapping: Mapping[str, str] | None = None) -> pd.DataFrame:
    result = df.copy()
    aliases = {**ALIASES.get(entity_type, {}), **(dict(mapping) if mapping else {})}
    rename: dict[str, str] = {}
    for column in result.columns:
        normalized = _normalize(str(column))
        rename[column] = aliases.get(normalized, normalized)
    return result.rename(columns=rename)

