from __future__ import annotations

from pydantic import BaseModel, Field


class LoadArchiveRequest(BaseModel):
    archive_path: str | None = None


class TrainCmapssRequest(BaseModel):
    dataset: str = "FD001"
    train_all: bool = Field(default=False, alias="all")


class RulPredictionRequest(BaseModel):
    asset_id: str = "FAN-22"
    features: dict[str, float]


class FailurePredictionRequest(BaseModel):
    asset_id: str = "FAN-22"
    features: dict[str, float | str]

