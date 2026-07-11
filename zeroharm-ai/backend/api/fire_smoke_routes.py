from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from emergency_vision.fire_smoke_agent import demo_fire_smoke_signal, detect_fire_smoke_image, process_fire_smoke_video
from emergency_vision.fire_smoke_api_models import FireSmokeDetectRequest, FireSmokePrepareRequest, FireSmokeVideoRequest
from emergency_vision.fire_smoke_dataset_loader import fire_smoke_dataset_status, prepare_fire_smoke_dataset
from emergency_vision.train_fire_smoke_yolo import fire_smoke_model_status, train_fire_smoke_yolo

router = APIRouter(prefix="/api/fire-smoke", tags=["Fire Smoke CCTV"])


@router.post("/prepare-dataset")
def prepare_dataset(request: FireSmokePrepareRequest | None = None) -> dict[str, Any]:
    try:
        return prepare_fire_smoke_dataset(request.archive_path if request else None)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/train")
def train() -> dict[str, Any]:
    return train_fire_smoke_yolo()


@router.post("/detect-image")
def detect_image(request: FireSmokeDetectRequest) -> dict[str, Any]:
    try:
        return detect_fire_smoke_image(request.image_path, request.camera_id, request.zone_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/process-video")
def process_video(request: FireSmokeVideoRequest) -> dict[str, Any]:
    return process_fire_smoke_video(request.video_path, request.camera_id, request.zone_id, request.frame_skip)


@router.get("/demo-signal/{zone_id}")
def demo_signal(zone_id: str) -> dict[str, Any]:
    return demo_fire_smoke_signal(zone_id)


@router.get("/status")
def status() -> dict[str, Any]:
    return {"dataset": fire_smoke_dataset_status(), "model": fire_smoke_model_status()}
