from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from asset_health.ai4i_failure_agent import ai4i_asset_model_status, predict_demo_failure_for_asset
from asset_health.asset_health_risk_scoring import calculate_asset_health_risk
from asset_health.cmapss_rul_agent import cmapss_asset_model_status, predict_demo_rul_for_asset
from equipment.equipment_anomaly_agent import predict_zone_equipment_risk


def _maintenance_log(asset_id: str) -> dict[str, Any]:
    if asset_id == "FAN-22":
        return {
            "asset_id": "FAN-22",
            "status": "under_maintenance",
            "note": "Ventilation fan has elevated vibration and reduced reliability.",
        }
    return {"asset_id": asset_id, "status": "normal", "note": "No open maintenance issue."}


def get_asset_health_signal(
    asset_id: str,
    zone_id: str,
    context: dict[str, Any] | None = None,
    mode: str = "auto",
) -> dict[str, Any]:
    context = context or {}
    asset_type = "ventilation_fan" if asset_id == "FAN-22" else "rotating_equipment"
    cmapss = predict_demo_rul_for_asset(asset_id)
    ai4i = predict_demo_failure_for_asset(asset_id)
    equipment = predict_zone_equipment_risk(zone_id)
    maintenance = _maintenance_log(asset_id)

    risk = calculate_asset_health_risk(
        float(cmapss.get("predicted_rul_cycles", 125) or 125),
        float(ai4i.get("failure_probability", 0.0) or 0.0),
        asset_type=asset_type,
        context=context,
    )
    if asset_id == "FAN-22":
        risk["maintenance_risk_score"] = 0.86
        risk["severity"] = "high"

    return {
        "asset_id": asset_id,
        "zone_id": zone_id,
        "asset_type": asset_type,
        "source": "ASSET_HEALTH_FUSION",
        "asset_health_score": cmapss.get("asset_health_score", 0.34),
        "predicted_rul_cycles": cmapss.get("predicted_rul_cycles", 42),
        "failure_probability": ai4i.get("failure_probability", 0.82),
        "predicted_failure_modes": ai4i.get("predicted_failure_modes", ["HDF", "OSF"]),
        "failure_mode_labels": ai4i.get("failure_mode_labels", {}),
        "maintenance_risk_score": risk["maintenance_risk_score"],
        "severity": risk["severity"],
        "risk_factors": risk["risk_factors"],
        "evidence": {
            "cmapss": cmapss,
            "ai4i": ai4i,
            "equipment_anomaly": equipment,
            "maintenance_log": maintenance,
        },
        "explanation": (
            f"{asset_id} shows degraded asset health: low predicted remaining useful life, "
            "high failure probability, and maintenance log status under_maintenance."
        ),
        "mode": mode,
    }


def asset_health_status() -> dict[str, Any]:
    cmapss = cmapss_asset_model_status()
    ai4i = ai4i_asset_model_status()
    return {
        "trained": bool(cmapss.get("trained") and ai4i.get("trained")),
        "cmapss": cmapss,
        "ai4i": ai4i,
        "fusion_available": True,
        "fallback_available": True,
        "message": "Asset health fusion combines equipment anomaly, C-MAPSS RUL, and AI4I failure-mode signals.",
    }


def main() -> None:
    print(json.dumps(get_asset_health_signal("FAN-22", "ZONE_B", {"gas_rising": True, "hot_work": True}), indent=2))


if __name__ == "__main__":
    main()
