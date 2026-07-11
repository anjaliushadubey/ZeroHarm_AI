from __future__ import annotations

from typing import Any

RISK_KEYWORDS = ["gas smell", "leak", "abnormal", "smoke", "fume", "odor", "hot work"]


def detect_gas_trend(gas_rows: list[dict[str, Any]]) -> dict[str, Any]:
    rising = [
        row for row in gas_rows
        if str(row.get("trend", "")).lower() in {"rising", "dropping"} and str(row.get("status", "")).lower() != "normal"
    ]
    sensor_ids = list(dict.fromkeys([str(row.get("sensor_id")) for row in rising if row.get("sensor_id")]))
    factors = []
    threshold_crossed = False
    max_gas_risk = 0.0
    for row in rising:
        sensor_type = str(row.get("gas_type") or row.get("sensor_type", "sensor")).upper()
        trend = str(row.get("trend", "abnormal"))
        value = float(row.get("value", 0) or 0)
        threshold = float(row.get("threshold", 0) or 0)
        row_threshold_crossed = bool(threshold and value >= threshold)
        threshold_crossed = threshold_crossed or row_threshold_crossed
        max_gas_risk = max(max_gas_risk, float(row.get("gas_risk_score", 0) or 0))
        factors.append(f"{sensor_type} gas {trend}" if sensor_type in {"CO", "LEL", "H2S"} else f"{sensor_type} {trend}")
        if trend == "rising" and not row_threshold_crossed and threshold:
            factors.append(f"{sensor_type} below threshold but rising")
    score = 0.0
    if rising:
        score = max(0.38, max_gas_risk * 0.70) + min(0.18, len(rising) * 0.03)
    if threshold_crossed:
        score += 0.12
    return {
        "score": round(min(score, 0.62), 2),
        "factors": sorted(set(factors)),
        "sensor_ids": sensor_ids,
        "rising": bool(rising),
        "threshold_crossed": threshold_crossed,
        "max_gas_risk_score": round(max_gas_risk, 2),
    }


def detect_active_permits(permits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [permit for permit in permits if str(permit.get("status", "")).lower() == "active"]


def detect_unsafe_permit_overlap(permits: list[dict[str, Any]], gas_rising: bool) -> dict[str, Any]:
    active = detect_active_permits(permits)
    hot_work = [permit for permit in active if str(permit.get("permit_type")) == "hot_work"]
    confined = [permit for permit in active if str(permit.get("permit_type")) == "confined_space"]
    factors = []
    score = 0.0
    if hot_work and gas_rising:
        factors.extend([f"Hot work permit {permit['permit_id']} active in same zone" for permit in hot_work])
        score += 0.28
    elif active:
        score += 0.08
    if confined:
        factors.extend([f"Confined space permit {permit['permit_id']} active" for permit in confined])
        score += 0.10
    return {"score": round(min(score, 0.38), 2), "factors": factors, "permit_ids": [permit["permit_id"] for permit in active]}


def detect_maintenance_degradation(logs: list[dict[str, Any]], gas_rising: bool) -> dict[str, Any]:
    degraded = [
        log for log in logs
        if str(log.get("status", "")).lower() in {"under_maintenance", "abnormal", "degraded"} or float(log.get("health_score", 100)) < 50
    ]
    factors = [f"{log['equipment_id']} {str(log.get('status')).replace('_', ' ')}" for log in degraded]
    score = 0.0
    if degraded:
        score = 0.16
    if degraded and gas_rising:
        score += 0.14
        factors.append("Ventilation/equipment degradation overlaps with gas trend")
    return {"score": round(min(score, 0.30), 2), "factors": factors, "equipment_ids": [log["equipment_id"] for log in degraded]}


def detect_shift_log_risk_keywords(logs: list[dict[str, Any]]) -> dict[str, Any]:
    hits = []
    for log in logs:
        note = str(log.get("note", "")).lower()
        if any(keyword in note for keyword in RISK_KEYWORDS) or bool(log.get("unresolved_risk")):
            hits.append(log)
    return {
        "score": 0.12 if hits else 0.0,
        "factors": ["Shift log reported gas smell or unresolved abnormal condition"] if hits else [],
        "log_ids": [str(log.get("timestamp")) for log in hits],
    }


def detect_worker_presence(workers: list[dict[str, Any]], cctv: dict[str, Any] | None = None) -> dict[str, Any]:
    cctv_count = int((cctv or {}).get("persons_detected", 0) or 0)
    worker_count = max(len(workers), cctv_count)
    return {
        "score": 0.14 if worker_count else 0.0,
        "factors": [f"{worker_count} worker(s) present in zone"] if worker_count else [],
        "worker_count": worker_count,
    }


def detect_cctv_violation(cctv: dict[str, Any] | None) -> dict[str, Any]:
    if not cctv:
        return {"score": 0.0, "factors": [], "camera_ids": []}
    violations = cctv.get("ppe_violations", []) or []
    factors = [f"CCTV detected {violation.get('type', 'PPE violation')}" for violation in violations]
    return {
        "score": float(cctv.get("cctv_risk_score", 0.0) or 0.0) * 0.28,
        "factors": factors,
        "camera_ids": [cctv.get("camera_id")] if cctv.get("camera_id") else [],
    }
