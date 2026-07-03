from pydantic import BaseModel, Field


class StatusResponse(BaseModel):
    project: str
    version: str
    message: str
    status: str


class RiskAlert(BaseModel):
    alert_id: str
    zone_id: str
    zone_name: str
    severity: str
    risk_score: int = Field(ge=0, le=100)
    title: str
    factors: list[str]
    recommended_actions: list[str]


class HeatmapZone(BaseModel):
    zone_id: str
    name: str
    hazard_class: str
    risk_score: int = Field(ge=0, le=100)
    active_workers: int
    active_permits: int
    sensor_count: int
    status: str


class TrainingStatus(BaseModel):
    trained: bool
    artifact_path: str
    source_records: int = 0
    message: str
