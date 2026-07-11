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

from incidents.incident_cleaner import add_incident_features, clean_text

DEFAULT_ARCHIVE_PATH = PROJECT_ROOT / "data" / "raw" / "incidents" / "archive.zip"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "incidents"
CLEAN_CSV_PATH = PROCESSED_DIR / "industrial_safety_incidents_clean.csv"
SUMMARY_PATH = PROCESSED_DIR / "incident_summary.json"
PREFERRED_CSV = "IHMStefanini_industrial_safety_and_health_database_with_accidents_description.csv"
FALLBACK_CSV = "IHMStefanini_industrial_safety_and_health_database.csv"

COLUMN_MAP = {
    "data": "date",
    "countries": "country",
    "local": "local",
    "industry sector": "industry_sector",
    "accident level": "accident_level",
    "potential accident level": "potential_accident_level",
    "genre": "gender",
    "employee or third party": "employee_type",
    "employee ou terceiro": "employee_type",
    "critical risk": "critical_risk",
    "risco critico": "critical_risk",
    "description": "description",
}


def _archive_path(path: str | None = None) -> Path:
    raw = path or os.getenv("INCIDENT_ARCHIVE_PATH") or str(DEFAULT_ARCHIVE_PATH)
    return Path(raw).expanduser().resolve()


def _read_csv(path: Path) -> pd.DataFrame:
    for encoding in ("utf-8-sig", "utf-8", "latin1"):
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path)


def _csv_from_archive(archive_path: Path, temp_dir: Path) -> Path:
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        selected = next((name for name in names if Path(name).name == PREFERRED_CSV), None)
        selected = selected or next((name for name in names if Path(name).name == FALLBACK_CSV), None)
        if not selected:
            raise FileNotFoundError(f"No expected industrial safety CSV found in {archive_path}")
        archive.extract(selected, temp_dir)
        return temp_dir / selected


def _source_csv(path: Path, temp_dir: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"Incident archive or CSV not found: {path}")
    if path.is_file() and path.suffix.lower() == ".zip":
        return _csv_from_archive(path, temp_dir)
    if path.is_file() and path.suffix.lower() == ".csv":
        return path
    if path.is_dir():
        preferred = path / PREFERRED_CSV
        fallback = path / FALLBACK_CSV
        if preferred.exists():
            return preferred
        if fallback.exists():
            return fallback
    raise FileNotFoundError(f"Unsupported incident data path: {path}")


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed: dict[str, str] = {}
    for column in df.columns:
        normalized = clean_text(column).lower()
        if normalized.startswith("unnamed"):
            continue
        renamed[column] = COLUMN_MAP.get(normalized, normalized.replace(" ", "_"))
    df = df.rename(columns=renamed)
    columns = [
        "date",
        "country",
        "local",
        "industry_sector",
        "accident_level",
        "potential_accident_level",
        "gender",
        "employee_type",
        "critical_risk",
        "description",
    ]
    for column in columns:
        if column not in df.columns:
            df[column] = ""
    return df[columns]


def _summary(df: pd.DataFrame, source_path: Path) -> dict[str, Any]:
    return {
        "source_path": str(source_path),
        "cleaned_path": str(CLEAN_CSV_PATH),
        "total_records": int(len(df)),
        "records_with_description": int(df["description"].fillna("").astype(str).str.strip().ne("").sum()),
        "accident_level_distribution": df["accident_level"].value_counts(dropna=False).to_dict(),
        "potential_accident_level_distribution": df["potential_accident_level"].value_counts(dropna=False).to_dict(),
        "critical_risk_distribution": df["critical_risk"].value_counts(dropna=False).head(30).to_dict(),
        "industry_sector_distribution": df["industry_sector"].value_counts(dropna=False).to_dict(),
    }


def load_and_clean_incidents(archive_path: str | None = None) -> dict[str, Any]:
    source = _archive_path(archive_path)
    with tempfile.TemporaryDirectory() as temp:
        csv_path = _source_csv(source, Path(temp))
        raw_df = _read_csv(csv_path)
        normalized = _normalize_columns(raw_df)

    records = [add_incident_features(row) for row in normalized.fillna("").to_dict("records")]
    df = pd.DataFrame(records)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_CSV_PATH, index=False)
    summary = _summary(df, source)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def load_incident_summary() -> dict[str, Any]:
    if SUMMARY_PATH.exists():
        return json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if DEFAULT_ARCHIVE_PATH.exists() or os.getenv("INCIDENT_ARCHIVE_PATH"):
        return load_and_clean_incidents()
    return {
        "total_records": 0,
        "records_with_description": 0,
        "message": "Industrial safety incident dataset has not been loaded yet.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-path", default=None)
    args = parser.parse_args()
    print(json.dumps(load_and_clean_incidents(args.archive_path), indent=2))


if __name__ == "__main__":
    main()
