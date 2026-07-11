from __future__ import annotations

from fastapi import APIRouter, HTTPException

from api.demo_support import read_csv
from sensors.gas_risk_scoring import build_gas_safety_signal
from sensors.gas_sensor_agent import gas_model_status, train_gas_classifier

router = APIRouter(prefix="/api/sensors/gas", tags=["Gas Sensor Intelligence"])


def _latest_by_sensor(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    latest: dict[str, dict[str, object]] = {}
    for row in rows:
        sensor_id = str(row.get("sensor_id"))
        if sensor_id not in latest or str(row.get("timestamp")) > str(latest[sensor_id].get("timestamp")):
            latest[sensor_id] = row
    return list(latest.values())


def _row_to_signal(row: dict[str, object]) -> dict[str, object]:
    gas_type = str(row.get("gas_type") or row.get("sensor_type") or "normal")
    return build_gas_safety_signal(
        zone_id=str(row.get("zone_id")),
        sensor_id=str(row.get("sensor_id")),
        gas_type=gas_type,
        value=float(row.get("value", 0) or 0),
        threshold=float(row.get("threshold", 0) or 0),
        trend=str(row.get("trend", "stable")),
        predicted_gas_class=gas_type,
        timestamp=str(row.get("timestamp")),
    ) | {
        "status": row.get("status"),
        "source": "synthetic_plant_stream",
    }


@router.get("/latest")
def latest_gas_signals() -> dict[str, object]:
    rows = read_csv("gas_sensor_stream.csv")
    signals = [_row_to_signal(row) for row in _latest_by_sensor(rows)]
    return {
        "model": gas_model_status(),
        "signals": signals,
        "warning_count": len([signal for signal in signals if signal["trend"] == "rising" and not signal["threshold_crossed"]]),
    }


@router.get("/{zone_id}")
def gas_signals_for_zone(zone_id: str) -> dict[str, object]:
    rows = [row for row in read_csv("gas_sensor_stream.csv") if str(row.get("zone_id")) == zone_id]
    if not rows:
        raise HTTPException(status_code=404, detail=f"No gas signals found for {zone_id}")
    return {
        "zone_id": zone_id,
        "model": gas_model_status(),
        "signals": [_row_to_signal(row) for row in rows],
        "latest": [_row_to_signal(row) for row in _latest_by_sensor(rows)],
    }


@router.post("/train")
def train_gas_model() -> dict[str, object]:
    try:
        return train_gas_classifier()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
