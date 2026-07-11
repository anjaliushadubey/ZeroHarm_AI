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
DEFAULT_ARCHIVE = RAW_DIR / "CMAPSSData.zip"
SUMMARY_PATH = PROCESSED_DIR / "cmapss_summary.json"
VALID_DATASETS = ("FD001", "FD002", "FD003", "FD004")
SETTING_COLUMNS = ["operational_setting_1", "operational_setting_2", "operational_setting_3"]
SENSOR_COLUMNS = [f"sensor_{index}" for index in range(1, 22)]
CMAPSS_COLUMNS = ["unit_number", "time_cycles", *SETTING_COLUMNS, *SENSOR_COLUMNS]
FAULT_NOTES = {
    "FD001": "one condition, one fault mode",
    "FD002": "six conditions, one fault mode",
    "FD003": "one condition, two fault modes",
    "FD004": "six conditions, two fault modes",
}
KNOWN_OPERATING_CONDITIONS = {"FD001": 1, "FD002": 6, "FD003": 1, "FD004": 6}


def _archive_path(archive_path: str | None = None) -> Path:
    configured = archive_path or os.getenv("CMAPSS_ARCHIVE_PATH")
    return Path(configured).expanduser().resolve() if configured else DEFAULT_ARCHIVE


def _find_member(archive: zipfile.ZipFile, file_name: str) -> str:
    for member in archive.namelist():
        if Path(member).name == file_name:
            return member
    raise FileNotFoundError(f"{file_name} not found in CMAPSS archive.")


def _read_txt_member(archive: zipfile.ZipFile, file_name: str) -> pd.DataFrame:
    member = _find_member(archive, file_name)
    with archive.open(member) as file:
        df = pd.read_csv(file, sep=r"\s+", header=None)
    df = df.dropna(axis=1, how="all")
    if df.shape[1] != len(CMAPSS_COLUMNS):
        raise ValueError(f"{file_name} expected {len(CMAPSS_COLUMNS)} columns, found {df.shape[1]}.")
    df.columns = CMAPSS_COLUMNS
    return df


def load_cmapss_datasets(archive_path: str | None = None) -> dict[str, Any]:
    path = _archive_path(archive_path)
    if not path.exists():
        raise FileNotFoundError(f"CMAPSS archive not found: {path}")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {
        "source_path": str(path),
        "sensors_count": len(SENSOR_COLUMNS),
        "operating_conditions": {},
        "fault_mode_notes": FAULT_NOTES,
        "splits": {},
    }
    with zipfile.ZipFile(path) as archive:
        for dataset in VALID_DATASETS:
            train = _read_txt_member(archive, f"train_{dataset}.txt")
            max_cycle = train.groupby("unit_number")["time_cycles"].transform("max")
            train["rul"] = max_cycle - train["time_cycles"]
            train["capped_rul"] = train["rul"].clip(upper=125)
            output_path = PROCESSED_DIR / f"cmapss_train_{dataset}.parquet"
            train.to_parquet(output_path, index=False)

            test_rows = len(_read_txt_member(archive, f"test_{dataset}.txt"))
            rul_member = _find_member(archive, f"RUL_{dataset}.txt")
            with archive.open(rul_member) as file:
                rul_rows = len(pd.read_csv(file, sep=r"\s+", header=None).dropna(how="all"))

            conditions = KNOWN_OPERATING_CONDITIONS[dataset]
            summary["operating_conditions"][dataset] = int(conditions)
            summary["splits"][dataset] = {
                "train_rows": int(len(train)),
                "test_rows": int(test_rows),
                "rul_rows": int(rul_rows),
                "units": int(train["unit_number"].nunique()),
                "processed_train_path": str(output_path),
            }

    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def cmapss_summary() -> dict[str, Any]:
    if SUMMARY_PATH.exists():
        return json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    return {"loaded": False, "message": "CMAPSS data has not been loaded yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-path")
    args = parser.parse_args()
    print(json.dumps(load_cmapss_datasets(args.archive_path), indent=2))


if __name__ == "__main__":
    main()
