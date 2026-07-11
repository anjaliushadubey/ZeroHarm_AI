from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class ChemicalLoadRequest(BaseModel):
    archive_path: str | None = None


class ChemicalPredictRequest(BaseModel):
    input_data: dict[str, Any]
