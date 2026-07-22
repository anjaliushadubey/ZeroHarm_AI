from __future__ import annotations

from datetime import datetime, timedelta, timezone
from threading import Lock
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.data_loader import load_json_file, load_runtime_permits, write_runtime_permits
from api.auth_routes import AuthUser, require_supervisor

router = APIRouter(prefix="/api/permits", tags=["Permit to Work"])
_permit_lock = Lock()


class PermitCreateRequest(BaseModel):
    permit_type: Literal["hot_work", "confined_space", "electrical_isolation", "work_at_height", "maintenance"]
    zone_id: str = Field(min_length=2, max_length=80)
    equipment_id: str = Field(default="", max_length=120)
    issued_to: str = Field(min_length=2, max_length=120)
    duration_hours: float = Field(default=4, gt=0, le=24)
    controls: list[str] = Field(default_factory=list)

    @field_validator("zone_id", "equipment_id", "issued_to")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class PermitExtendRequest(BaseModel):
    hours: float = Field(gt=0, le=12)
    approved_by: str = Field(min_length=2, max_length=120)


class PermitSuspendRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=500)
    suspended_by: str = Field(min_length=2, max_length=120)


def _load_permits() -> list[dict[str, Any]]:
    return load_runtime_permits()


def _find_permit(permits: list[dict[str, Any]], permit_id: str) -> dict[str, Any]:
    permit = next((item for item in permits if item.get("permit_id") == permit_id), None)
    if permit is None:
        raise HTTPException(status_code=404, detail=f"Permit not found: {permit_id}")
    return permit


def _new_permit_id(permits: list[dict[str, Any]], now: datetime) -> str:
    prefix = f"PTW-{now.year}-"
    sequences = []
    for item in permits:
        permit_id = str(item.get("permit_id", ""))
        if permit_id.startswith(prefix):
            try:
                sequences.append(int(permit_id.rsplit("-", 1)[-1]))
            except ValueError:
                pass
    return f"{prefix}{max(sequences, default=1000) + 1:04d}"


@router.post("", status_code=201)
def create_permit(request: PermitCreateRequest, user: AuthUser = Depends(require_supervisor)) -> dict[str, Any]:
    zones = load_json_file("plant_zones.json")
    if not any(zone.get("zone_id") == request.zone_id for zone in zones):
        raise HTTPException(status_code=422, detail=f"Unknown plant zone: {request.zone_id}")
    now = datetime.now(timezone.utc)
    with _permit_lock:
        permits = _load_permits()
        permit = {
            "permit_id": _new_permit_id(permits, now),
            "permit_type": request.permit_type,
            "zone_id": request.zone_id,
            "equipment_id": request.equipment_id,
            "status": "active",
            "issued_to": request.issued_to,
            "valid_from": now.isoformat(),
            "valid_to": (now + timedelta(hours=request.duration_hours)).isoformat(),
            "controls": request.controls,
            "audit_log": [{"action": "created", "at": now.isoformat(), "actor": user.username, "issued_to": request.issued_to}],
        }
        permits.append(permit)
        write_runtime_permits(permits)
    return {"status": "created", "permit": permit}


@router.patch("/{permit_id}/extend")
def extend_permit(permit_id: str, request: PermitExtendRequest, user: AuthUser = Depends(require_supervisor)) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    with _permit_lock:
        permits = _load_permits()
        permit = _find_permit(permits, permit_id)
        if permit.get("status") != "active":
            raise HTTPException(status_code=409, detail="Only active permits can be extended.")
        try:
            current_end = datetime.fromisoformat(str(permit["valid_to"]))
        except (KeyError, ValueError) as exc:
            raise HTTPException(status_code=409, detail="Permit has no valid expiry timestamp.") from exc
        permit["valid_to"] = (max(current_end, now) + timedelta(hours=request.hours)).isoformat()
        permit.setdefault("audit_log", []).append({"action": "extended", "hours": request.hours, "at": now.isoformat(), "actor": user.username, "approved_by": request.approved_by})
        write_runtime_permits(permits)
    return {"status": "extended", "permit": permit}


@router.patch("/{permit_id}/suspend")
def suspend_permit(permit_id: str, request: PermitSuspendRequest, user: AuthUser = Depends(require_supervisor)) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    with _permit_lock:
        permits = _load_permits()
        permit = _find_permit(permits, permit_id)
        if permit.get("status") != "active":
            raise HTTPException(status_code=409, detail="Only active permits can be suspended.")
        permit["status"] = "suspended"
        permit["suspension_reason"] = request.reason
        permit["suspended_at"] = now.isoformat()
        permit.setdefault("audit_log", []).append({"action": "suspended", "reason": request.reason, "at": now.isoformat(), "actor": user.username, "reported_by": request.suspended_by})
        write_runtime_permits(permits)
    return {"status": "suspended", "permit": permit}
