from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

DEFAULT_ARCHIVE = PROJECT_ROOT / "data" / "raw" / "equipment" / "archive.zip"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "equipment"
CLEAN_CSV = PROCESSED_DIR / "equipment_anomaly_clean.csv"
SUMMARY_JSON = PROCESSED_DIR / "equipment_summary.json"


def _resolve(path: str | None = None) -> Path:
    return Path(path or os.getenv("EQUIPMENT_ANOMALY_ARCHIVE_PATH") or DEFAULT_ARCHIVE).resolve()


def _source_csv(path: Path, temp_dir: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"Equipment archive/CSV not found: {path}")
    if path.suffix.lower() == ".csv":
        return path
    with zipfile.ZipFile(path) as zf:
        selected = next((n for n in zf.namelist() if Path(n).name == "equipment_anomaly_data.csv"), None)
        if not selected:
            raise FileNotFoundError("equipment_anomaly_data.csv not found in archive.")
        zf.extract(selected, temp_dir)
        return temp_dir / selected


def load_equipment_dataset(archive_path: str | None = None) -> dict[str, Any]:
    source = _resolve(archive_path)
    with tempfile.TemporaryDirectory() as temp:
        csv_path = _source_csv(source, Path(temp))
        df = pd.read_csv(csv_path)
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    required = ["temperature", "pressure", "vibration", "humidity", "equipment", "location", "faulty"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing equipment columns: {missing}")
    for col in ["temperature", "pressure", "vibration", "humidity", "faulty"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())
    df["equipment"] = df["equipment"].astype(str).str.strip()
    df["location"] = df["location"].astype(str).str.strip()
    df["faulty"] = df["faulty"].astype(int)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df[required].to_csv(CLEAN_CSV, index=False)
    summary = {
        "source_path": str(source),
        "cleaned_path": str(CLEAN_CSV),
        "total_rows": int(len(df)),
        "faulty_distribution": df["faulty"].value_counts().to_dict(),
        "equipment_distribution": df["equipment"].value_counts().to_dict(),
        "location_distribution": df["location"].value_counts().to_dict(),
    }
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def equipment_summary() -> dict[str, Any]:
    if SUMMARY_JSON.exists():
        return json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    return {"loaded": False, "fallback_available": True, "message": "Equipment dataset not loaded yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-path", default=None)
    args = parser.parse_args()
    print(json.dumps(load_equipment_dataset(args.archive_path), indent=2))


if __name__ == "__main__":
    main()
