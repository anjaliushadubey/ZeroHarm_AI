from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from operations.column_mapping import apply_column_mapping
from operations.operations_loader import (
    load_all_operations,
    operations_summary,
)
from operations.operations_repository import (
    get_latest_operations_dataset,
    list_uploaded_operations_files,
    save_processed_operations,
    save_uploaded_operations_file,
)
from operations.operations_validator import validate_operations_entity
from operations.sample_templates import TEMPLATE_DIR, generate_operation_templates
from operations.synthetic_operations_generator import generate_synthetic_operations_data

router = APIRouter(prefix="/api/operations", tags=["Operations"])
SUPPORTED_ENTITIES = {
    "plant_zones",
    "permit_to_work",
    "shift_logs",
    "worker_locations",
    "equipment_registry",
    "maintenance_work_orders",
}


def _read_upload_dataframe(file_name: str, content: bytes, entity_type: str) -> pd.DataFrame:
    suffix = Path(file_name).suffix.lower()
    if suffix == ".json":
        payload = json.loads(content.decode("utf-8"))
        df = pd.DataFrame(payload)
    else:
        df = pd.read_csv(io.BytesIO(content))
    return apply_column_mapping(df, entity_type)


def _assert_entity(entity_type: str) -> None:
    if entity_type not in SUPPORTED_ENTITIES:
        raise HTTPException(status_code=404, detail=f"Unsupported operations entity: {entity_type}")


def _zone_context(zone_id: str, source: str = "demo") -> dict[str, Any]:
    data = load_all_operations(source)
    zone = next((item for item in data["plant_zones"] if item.get("zone_id") == zone_id), {})
    return {
        "zone_id": zone_id,
        "source": "user_uploaded_operations" if source == "user" else "synthetic_operations_demo",
        "zone": zone,
        "active_permits": [row for row in data["permit_to_work"] if row.get("zone_id") == zone_id and str(row.get("status", "")).lower() == "active"],
        "workers_present": [row for row in data["worker_locations"] if row.get("zone_id") == zone_id],
        "equipment": [row for row in data["equipment_registry"] if row.get("zone_id") == zone_id],
        "maintenance_work_orders": [row for row in data["maintenance_work_orders"] if row.get("zone_id") == zone_id],
        "recent_shift_logs": [row for row in data["shift_logs"] if row.get("zone_id") == zone_id],
    }


@router.get("/templates")
def templates() -> dict[str, Any]:
    templates = generate_operation_templates()
    return {
        "templates_available": True,
        "templates": [
            {"name": name, "path": path, "download_url": f"/api/operations/templates/{name}"}
            for name, path in templates.items()
        ],
        "readme": str(TEMPLATE_DIR / "README.md"),
    }


@router.get("/templates/{file_name}")
def download_template(file_name: str) -> FileResponse:
    templates = generate_operation_templates()
    path = templates.get(file_name)
    if not path:
        raise HTTPException(status_code=404, detail=f"Template not found: {file_name}")
    file_path = Path(path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Template file missing: {file_name}")
    media_type = "application/json" if file_path.suffix.lower() == ".json" else "text/csv"
    return FileResponse(path=file_path, filename=file_path.name, media_type=media_type)


@router.post("/generate-demo")
def generate_demo() -> dict[str, Any]:
    files = generate_synthetic_operations_data()
    return {"status": "generated", "source": "synthetic_operations_demo", "files": files, "summary": operations_summary("demo")}


@router.get("/demo-data")
def demo_data() -> dict[str, Any]:
    generate_synthetic_operations_data()
    return operations_summary("demo")


@router.post("/upload/{entity_type}")
async def upload_operations(entity_type: str, file: UploadFile = File(...)) -> dict[str, Any]:
    _assert_entity(entity_type)
    content = await file.read()
    try:
        df = _read_upload_dataframe(file.filename or "", content, entity_type)
        validation = validate_operations_entity(entity_type, df, load_all_operations("demo"))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    upload: dict[str, Any] = {"path": ""}
    processed_path = ""
    persistence_warning = ""
    if validation["valid"]:
        try:
            upload = save_uploaded_operations_file(entity_type, file.filename or f"{entity_type}.csv", content)
            processed_path = save_processed_operations(entity_type, df)
        except OSError as exc:
            persistence_warning = (
                "Upload validated, but the backend could not persist the file. "
                f"Check write permissions for operations upload storage. Detail: {exc}"
            )

    source = "upload_rejected"
    if validation["valid"] and persistence_warning:
        source = "upload_validated_not_persisted"
    elif validation["valid"]:
        source = "user_uploaded_operations"

    return {
        "entity_type": entity_type,
        "saved_upload_path": upload["path"],
        "processed_path": processed_path,
        "validation": validation,
        "source": source,
        "persistence_warning": persistence_warning,
    }


@router.post("/validate/{entity_type}")
async def validate_upload(entity_type: str, file: UploadFile = File(...)) -> dict[str, Any]:
    _assert_entity(entity_type)
    content = await file.read()
    try:
        df = _read_upload_dataframe(file.filename or "", content, entity_type)
        return validate_operations_entity(entity_type, df, load_all_operations("demo"))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/latest/{entity_type}")
def latest(entity_type: str) -> dict[str, Any]:
    _assert_entity(entity_type)
    data = load_all_operations("user").get(entity_type, [])
    source = "user_uploaded_operations" if get_latest_operations_dataset(entity_type) else "synthetic_operations_demo"
    return {"entity_type": entity_type, "source": source, "records": data[:500], "count": len(data)}


@router.get("/zone-context/{zone_id}")
def zone_context(zone_id: str) -> dict[str, Any]:
    return _zone_context(zone_id, "user" if list_uploaded_operations_files() else "demo")


@router.get("/final-demo-context/ZONE_B")
def final_demo_context_zone_b() -> dict[str, Any]:
    return _zone_context("ZONE_B", "demo")
