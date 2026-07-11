from __future__ import annotations

from fastapi import APIRouter

from api.demo_support import demo_inputs
from risk.compound_risk_engine import calculate_compound_risk

router = APIRouter(prefix="/api/risk", tags=["Compound Risk"])


@router.get("/zone/{zone_id}")
def get_zone_risk(zone_id: str) -> dict[str, object]:
    return calculate_compound_risk(zone_id, "2026-07-07T10:13:00", demo_inputs(zone_id))


@router.post("/evaluate")
def evaluate_risk(payload: dict[str, object]) -> dict[str, object]:
    zone_id = str(payload.get("zone_id") or "ZONE_B")
    timestamp = str(payload.get("timestamp") or "2026-07-07T10:13:00")
    inputs = payload.get("inputs") if isinstance(payload.get("inputs"), dict) else payload
    return calculate_compound_risk(zone_id, timestamp, inputs)  # type: ignore[arg-type]
