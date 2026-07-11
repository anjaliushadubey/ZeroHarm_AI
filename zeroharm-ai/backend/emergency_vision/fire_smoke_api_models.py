from __future__ import annotations

from pydantic import BaseModel


class FireSmokePrepareRequest(BaseModel):
    archive_path: str | None = None


class FireSmokeDetectRequest(BaseModel):
    image_path: str
    camera_id: str = "CAM_ZONE_B_02"
    zone_id: str = "ZONE_B"


class FireSmokeVideoRequest(BaseModel):
    video_path: str
    camera_id: str = "CAM_ZONE_B_02"
    zone_id: str = "ZONE_B"
    frame_skip: int = 10
