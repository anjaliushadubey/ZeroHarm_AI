from __future__ import annotations

from pydantic import BaseModel, Field


class IncidentLoadRequest(BaseModel):
    archive_path: str | None = None


class IncidentSearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)


class IncidentPatternRequest(BaseModel):
    risk_factors: list[str]
    permit_type: str | None = None
    zone_type: str | None = None
    equipment: list[str] = Field(default_factory=list)
    gas_status: str | None = None


class IncidentPredictRequest(BaseModel):
    text: str
