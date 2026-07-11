from __future__ import annotations

import shutil
from pathlib import Path

from fastapi import APIRouter, Request

from db.cctv_events_repository import insert_cctv_event, list_cctv_events, list_cctv_events_by_zone
from vision.cctv_safety_agent import detect_ppe_image, process_video, sample_cctv_event

router = APIRouter(prefix="/api/cctv", tags=["CCTV Safety"])
UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads" / "cctv"


async def _save_upload(request: Request) -> tuple[Path | None, str, str, int]:
    try:
        form = await request.form()
    except Exception:
        return None, "CAM_ZONE_B_01", "ZONE_B", 10
    upload = form.get("file")
    camera_id = str(form.get("camera_id") or "CAM_ZONE_B_01")
    zone_id = str(form.get("zone_id") or "ZONE_B")
    frame_skip = int(form.get("frame_skip") or 10)
    if upload is None or not hasattr(upload, "file"):
        return None, camera_id, zone_id, frame_skip
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    output_path = UPLOAD_DIR / Path(str(upload.filename or "upload.bin")).name
    with output_path.open("wb") as handle:
        shutil.copyfileobj(upload.file, handle)
    return output_path, camera_id, zone_id, frame_skip


@router.post("/detect-image")
async def detect_image(request: Request) -> dict[str, object]:
    image_path, camera_id, zone_id, _ = await _save_upload(request)
    if image_path is None:
        event = sample_cctv_event()
        event["note"] = "No upload found. Returned deterministic demo CCTV event."
    else:
        event = detect_ppe_image(str(image_path), camera_id, zone_id)
        event["image_path"] = str(image_path)
    return insert_cctv_event(event)


@router.post("/process-video")
async def detect_video(request: Request) -> dict[str, object]:
    video_path, camera_id, zone_id, frame_skip = await _save_upload(request)
    if video_path is None:
        event = insert_cctv_event(sample_cctv_event())
        return {"note": "No upload found. Returned deterministic demo CCTV event.", "events": [event]}
    summary = process_video(str(video_path), camera_id, zone_id, frame_skip)
    for event in summary.get("events", []):
        insert_cctv_event(event)
    return summary


@router.get("/events")
def latest_events(limit: int = 50) -> list[dict[str, object]]:
    return list_cctv_events(limit)


@router.get("/events/{zone_id}")
def events_by_zone(zone_id: str, limit: int = 50) -> list[dict[str, object]]:
    return list_cctv_events_by_zone(zone_id, limit)
