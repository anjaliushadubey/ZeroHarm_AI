from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

PermitType = Literal[
    "hot_work",
    "confined_space",
    "electrical_isolation",
    "work_at_height",
    "excavation",
    "line_breaking",
    "maintenance",
    "lifting",
]


class PlantZone(BaseModel):
    zone_id: str
    zone_name: str
    zone_type: str
    hazard_level: str
    coordinates: list[list[float]] = Field(default_factory=list)
    nearby_equipment: list[str] = Field(default_factory=list)
    escape_route: str = ""
    muster_point: str = ""
    max_occupancy: int = 0
    gas_hazard: bool = False
    hot_work_allowed: bool = False
    confined_space: bool = False
    notes: str = ""


class PermitToWork(BaseModel):
    permit_id: str
    zone_id: str
    equipment_id: str = ""
    permit_type: PermitType
    start_time: datetime
    end_time: datetime
    status: str
    contractor: str = ""
    issuer: str = ""
    approver: str = ""
    gas_test_required: bool = False
    gas_test_status: str = "not_required"
    isolation_required: bool = False
    isolation_status: str = "not_required"
    ppe_required: str = ""
    simultaneous_operation_risk: str = "low"
    remarks: str = ""


class ShiftHandoverLog(BaseModel):
    shift_id: str
    timestamp: datetime
    operator: str
    zone_id: str
    equipment_id: str = ""
    note: str
    unresolved_risk: bool = False
    follow_up_required: bool = False
    severity_hint: str = "low"


class WorkerLocation(BaseModel):
    worker_id: str
    worker_name: str = ""
    role: str
    employer_type: str = "employee"
    timestamp: datetime
    zone_id: str
    x: float = 0.0
    y: float = 0.0
    ppe_status: str = "ok"
    active_permit_id: str = ""
    authorized_for_zone: bool = True


class EquipmentRegistry(BaseModel):
    equipment_id: str
    equipment_name: str
    equipment_type: str
    zone_id: str
    criticality: str = "medium"
    status: str = "normal"
    last_maintenance_date: str = ""
    next_maintenance_due: str = ""
    health_score: float = 100.0
    related_sensors: list[str] = Field(default_factory=list)


class MaintenanceWorkOrder(BaseModel):
    work_order_id: str
    equipment_id: str
    zone_id: str
    work_type: str
    status: str
    priority: str = "medium"
    assigned_team: str = ""
    start_time: datetime
    expected_end_time: datetime
    remarks: str = ""
    isolation_required: bool = False
    permit_id: str = ""

