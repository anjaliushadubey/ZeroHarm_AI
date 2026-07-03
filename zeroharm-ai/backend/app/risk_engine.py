from __future__ import annotations

import json
from typing import Any

from app.config import MODEL_ARTIFACT

DEFAULT_THRESHOLDS = {
    "elevated_gas_ppm": 35.0,
    "critical_gas_ppm": 60.0,
    "elevated_h2s_ppm": 10.0,
    "critical_h2s_ppm": 20.0,
    "elevated_lel_percent": 10.0,
    "critical_lel_percent": 40.0,
    "pressure_delta_kpa": 12.0,
    "max_workers_per_zone": 8,
}

DEFAULT_WEIGHTS = {
    "gas": 28,
    "permit_overlap": 22,
    "maintenance": 16,
    "worker_exposure": 14,
    "shift_handover": 10,
    "incident_history": 10,
}


def load_model_config() -> dict[str, Any]:
    if not MODEL_ARTIFACT.exists():
        return {"thresholds": DEFAULT_THRESHOLDS, "feature_weights": DEFAULT_WEIGHTS}

    with MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        model = json.load(file)

    learned_thresholds = model.get("thresholds", {})
    thresholds = DEFAULT_THRESHOLDS.copy()
    for key, default_value in DEFAULT_THRESHOLDS.items():
        learned_value = learned_thresholds.get(key)
        if isinstance(learned_value, int | float):
            thresholds[key] = min(default_value, float(learned_value))

    return {
        "thresholds": thresholds,
        "feature_weights": {**DEFAULT_WEIGHTS, **model.get("feature_weights", {})},
    }


def _gas_thresholds(sensor_type: str, thresholds: dict[str, float]) -> tuple[float, float]:
    if sensor_type == "h2s_ppm":
        return thresholds["elevated_h2s_ppm"], thresholds["critical_h2s_ppm"]
    if sensor_type == "lel_percent":
        return thresholds["elevated_lel_percent"], thresholds["critical_lel_percent"]
    return thresholds["elevated_gas_ppm"], thresholds["critical_gas_ppm"]


def _gas_signals(
    sensors: list[dict[str, Any]],
    thresholds: dict[str, float],
) -> tuple[list[str], list[str]]:
    elevated: list[str] = []
    critical: list[str] = []

    for sensor in sensors:
        if sensor["type"] not in {"co_ppm", "h2s_ppm", "lel_percent"}:
            continue

        value = float(sensor["value"])
        warning_limit, critical_limit = _gas_thresholds(sensor["type"], thresholds)
        label = f"{sensor['sensor_id']} {value:g} {sensor['unit']}"

        if value >= critical_limit:
            critical.append(label)
        elif value >= warning_limit:
            elevated.append(label)

    return elevated, critical


def build_alerts(dataset: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    model = load_model_config()
    thresholds = model["thresholds"]
    weights = model["feature_weights"]

    alerts = []
    zones = {zone["zone_id"]: zone for zone in dataset["zones"]}

    for zone_id, zone in zones.items():
        zone_sensors = [sensor for sensor in dataset["sensors"] if sensor["zone_id"] == zone_id]
        active_permits = [
            permit
            for permit in dataset["permits"]
            if permit["zone_id"] == zone_id and permit["status"] == "active"
        ]
        workers = [worker for worker in dataset["workers"] if worker["zone_id"] == zone_id]
        equipment = [
            item
            for item in dataset["equipment"]
            if item["zone_id"] == zone_id and item["status"] in {"maintenance", "fault"}
        ]
        incidents = [
            incident
            for incident in dataset["incidents"]
            if incident["zone_id"] == zone_id and incident["severity"] in {"high", "critical"}
        ]
        handover = any(log.get("handover_risk") == "elevated" for log in dataset["shift_logs"])

        pressure_values = [
            float(sensor["value"])
            for sensor in zone_sensors
            if sensor["type"] == "pressure_kpa"
        ]

        elevated_gas, critical_gas = _gas_signals(zone_sensors, thresholds)
        max_pressure_delta = max((abs(value - 101.3) for value in pressure_values), default=0.0)
        hot_or_confined = any(
            permit["permit_type"] in {"hot_work", "confined_space"} for permit in active_permits
        )

        score = int(zone.get("baseline_risk_score", 0))
        factors: list[str] = []
        actions: list[str] = []

        if critical_gas:
            score += weights["gas"] + 12
            factors.append(f"Critical gas signal detected: {', '.join(critical_gas)}")
            actions.append("Stop work and dispatch gas-testing team immediately.")
        elif elevated_gas:
            score += weights["gas"]
            factors.append(f"Elevated gas signal detected: {', '.join(elevated_gas)}")
            actions.append("Increase sensor watch frequency and notify area safety officer.")

        if hot_or_confined and (elevated_gas or critical_gas):
            score += weights["permit_overlap"]
            factors.append("Active high-risk permit overlaps with abnormal process condition")
            actions.append("Hold permit execution until isolation and atmospheric checks are confirmed.")

        if equipment:
            score += weights["maintenance"]
            factors.append("Maintenance or equipment fault is active in the zone")
            actions.append("Validate lockout-tagout and maintenance isolation boundaries.")

        if workers and (elevated_gas or critical_gas or zone.get("hazard_class") == "red"):
            score += weights["worker_exposure"]
            factors.append(f"{len(workers)} worker badge(s) currently present in hazard area")
            actions.append("Confirm worker location, PPE compliance, and evacuation route readiness.")

        if max_pressure_delta >= thresholds["pressure_delta_kpa"]:
            score += 10
            factors.append(f"Pressure deviation of {max_pressure_delta:.1f} kPa from normal baseline")
            actions.append("Ask panel operator to verify SCADA trend and upstream valve state.")

        if handover:
            score += weights["shift_handover"]
            factors.append("Shift handover risk is elevated")
            actions.append("Require supervisor acknowledgement before continuing simultaneous operations.")

        if incidents:
            score += weights["incident_history"]
            factors.append("Prior high-severity incident or near miss exists for this zone")
            actions.append("Review incident pattern notes before permit approval.")

        score = min(score, 100)
        if score < 45:
            continue

        severity = "critical" if score >= 80 else "high" if score >= 65 else "medium"
        alerts.append(
            {
                "alert_id": f"risk-{zone_id.lower()}",
                "zone_id": zone_id,
                "zone_name": zone["name"],
                "severity": severity,
                "risk_score": score,
                "title": f"{severity.title()} compound risk in {zone['name']}",
                "factors": factors,
                "recommended_actions": actions,
            }
        )

    return sorted(alerts, key=lambda alert: alert["risk_score"], reverse=True)


def build_heatmap(dataset: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    alerts_by_zone = {alert["zone_id"]: alert for alert in build_alerts(dataset)}
    heatmap = []

    for zone in dataset["zones"]:
        zone_id = zone["zone_id"]
        workers = [worker for worker in dataset["workers"] if worker["zone_id"] == zone_id]
        permits = [
            permit
            for permit in dataset["permits"]
            if permit["zone_id"] == zone_id and permit["status"] == "active"
        ]
        sensors = [sensor for sensor in dataset["sensors"] if sensor["zone_id"] == zone_id]
        alert = alerts_by_zone.get(zone_id)
        score = alert["risk_score"] if alert else int(zone.get("baseline_risk_score", 20))
        status = alert["severity"] if alert else "normal"

        heatmap.append(
            {
                "zone_id": zone_id,
                "name": zone["name"],
                "hazard_class": zone["hazard_class"],
                "risk_score": score,
                "active_workers": len(workers),
                "active_permits": len(permits),
                "sensor_count": len(sensors),
                "status": status,
            }
        )

    return sorted(heatmap, key=lambda zone: zone["risk_score"], reverse=True)


def build_permit_intelligence(dataset: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    alerts_by_zone = {alert["zone_id"]: alert for alert in build_alerts(dataset)}
    output = []

    for permit in dataset["permits"]:
        alert = alerts_by_zone.get(permit["zone_id"])
        output.append(
            {
                "permit_id": permit["permit_id"],
                "permit_type": permit["permit_type"],
                "zone_id": permit["zone_id"],
                "status": permit["status"],
                "risk_status": alert["severity"] if alert else "normal",
                "recommendation": "pause_and_review" if alert and alert["risk_score"] >= 65 else "continue_with_controls",
                "reason": alert["title"] if alert else "No compound risk overlap detected",
            }
        )

    return output


def build_emergency_playbook(dataset: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    alerts = build_alerts(dataset)
    top_alert = alerts[0] if alerts else None

    if not top_alert:
        return {
            "status": "standby",
            "message": "No emergency trigger is active.",
            "steps": ["Continue monitoring live sensors and active permits."],
        }

    return {
        "status": "ready" if top_alert["severity"] != "critical" else "trigger_recommended",
        "zone_id": top_alert["zone_id"],
        "zone_name": top_alert["zone_name"],
        "message": f"Emergency workflow prepared for {top_alert['zone_name']}.",
        "steps": [
            "Freeze affected permits and maintenance work.",
            "Notify area controller, safety officer, and incident commander.",
            "Move exposed workers to the mapped evacuation route.",
            "Preserve sensor, permit, and shift log evidence.",
            "Generate preliminary incident report for regulatory review.",
        ],
    }
