from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class EquipmentLoadRequest(BaseModel):
    archive_path: str | None = None


class EquipmentPredictRequest(BaseModel):
    input_data: dict[str, Any]
