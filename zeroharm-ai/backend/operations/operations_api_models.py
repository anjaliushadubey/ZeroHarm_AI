from __future__ import annotations

from pydantic import BaseModel


class OperationsValidationResponse(BaseModel):
    valid: bool
    errors: list[str]
    warnings: list[str]


class OperationsUploadResponse(BaseModel):
    entity_type: str
    saved_upload_path: str
    processed_path: str
    validation: OperationsValidationResponse

