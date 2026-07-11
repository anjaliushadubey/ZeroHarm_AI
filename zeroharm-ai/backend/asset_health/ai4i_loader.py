from __future__ import annotations

import argparse
import json
import os
import sys
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "asset_health"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "asset_health"
DEFAULT_ARCHIVE = RAW_DIR / "ai4i_predictive_maintenance.zip"
CLEAN_CSV = PROCESSED_DIR / "ai4i_clean.csv"
SUMMARY_PATH = PROCESSED_DIR / "ai4i_summary.json"
FAILURE_MODE_COLUMNS = ["twf", "hdf", "pwf", "osf", "rnf"]


def _archive_path(archive_path: str | None = None) -> Path:
    configured = archive_path or os.getenv("AI4I_ARCHIVE_PATH")
    return Path(configured).expanduser().resolve() if configured else DEFAULT_ARCHIVE


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    mapping = {
        "Type": "product_type",
        "Air temperature [K]": "air_temperature_k",
        "Process temperature [K]": "process_temperature_k",
        "Rotational speed [rpm]": "rotational_speed_rpm",
        "Torque [Nm]": "torque_nm",
        "Tool wear [min]": "tool_wear_min",
        "Machine failure": "machine_failure",
        "TWF": "twf",
        "HDF": "hdf",
        "PWF": "pwf",
        "OSF": "osf",
        "RNF": "rnf",
        "UDI": "udi",
        "Product ID": "product_id",
    }
    return df.rename(columns=mapping)


def load_ai4i_dataset(archive_path: str | None = None) -> dict[str, Any]:
    path = _archive_path(archive_path)
    if not path.exists():
        raise FileNotFoundError(f"AI4I archive not found: {path}")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as archive:
        selected = next((name for name in archive.namelist() if Path(name).name.lower() == "ai4i2020.csv"), None)
        if not selected:
            raise FileNotFoundError("ai4i2020.csv not found in AI4I archive.")
        with archive.open(selected) as file:
            df = pd.read_csv(file)

    df = _normalize_columns(df)
    required = [
        "product_type",
        "air_temperature_k",
        "process_temperature_k",
        "rotational_speed_rpm",
        "torque_nm",
        "tool_wear_min",
        "machine_failure",
        *FAILURE_MODE_COLUMNS,
    ]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"AI4I dataset missing required columns: {missing}")
    df[required].to_csv(CLEAN_CSV, index=False)
    summary = {
        "source_path": str(path),
        "total_rows": int(len(df)),
        "machine_failure_distribution": {str(k): int(v) for k, v in df["machine_failure"].value_counts().sort_index().to_dict().items()},
        "failure_mode_counts": {column.upper(): int(df[column].sum()) for column in FAILURE_MODE_COLUMNS},
        "product_type_distribution": {str(k): int(v) for k, v in df["product_type"].value_counts().to_dict().items()},
        "clean_path": str(CLEAN_CSV),
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def ai4i_summary() -> dict[str, Any]:
    if SUMMARY_PATH.exists():
        return json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    return {"loaded": False, "message": "AI4I data has not been loaded yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-path")
    args = parser.parse_args()
    print(json.dumps(load_ai4i_dataset(args.archive_path), indent=2))


if __name__ == "__main__":
    main()

