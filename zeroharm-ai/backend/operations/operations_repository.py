from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads" / "operations"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "operations"


def _safe_suffix(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    return suffix if suffix in {".csv", ".json"} else ".csv"


def save_uploaded_operations_file(entity_type: str, filename: str, content: bytes) -> dict[str, Any]:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = UPLOAD_DIR / f"{entity_type}_{timestamp}{_safe_suffix(filename)}"
    path.write_bytes(content)
    manifest = list_uploaded_operations_files()
    return {"entity_type": entity_type, "path": str(path), "uploaded_files": manifest}


def list_uploaded_operations_files() -> list[dict[str, Any]]:
    if not UPLOAD_DIR.exists():
        return []
    return [
        {
            "name": path.name,
            "path": str(path),
            "size_bytes": path.stat().st_size,
            "modified_at": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
        }
        for path in sorted(UPLOAD_DIR.glob("*"), key=lambda item: item.stat().st_mtime, reverse=True)
        if path.is_file()
    ]


def get_latest_operations_dataset(entity_type: str | None = None) -> dict[str, Any]:
    files = list_uploaded_operations_files()
    if entity_type:
        files = [item for item in files if Path(item["name"]).name.startswith(f"{entity_type}_")]
    return files[0] if files else {}


def save_processed_operations(entity_type: str, df: pd.DataFrame) -> str:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = PROCESSED_DIR / f"{entity_type}.json" if entity_type == "plant_zones" else PROCESSED_DIR / f"{entity_type}.csv"
    if path.suffix == ".json":
        path.write_text(json.dumps(df.fillna("").to_dict(orient="records"), indent=2), encoding="utf-8")
    else:
        df.to_csv(path, index=False)
    return str(path)


def load_processed_operations(entity_type: str) -> pd.DataFrame:
    json_path = PROCESSED_DIR / f"{entity_type}.json"
    csv_path = PROCESSED_DIR / f"{entity_type}.csv"
    if json_path.exists():
        return pd.DataFrame(json.loads(json_path.read_text(encoding="utf-8")))
    if csv_path.exists():
        return pd.read_csv(csv_path)
    return pd.DataFrame()

