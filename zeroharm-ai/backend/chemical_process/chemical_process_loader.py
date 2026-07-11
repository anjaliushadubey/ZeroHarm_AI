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

DEFAULT_ARCHIVE = PROJECT_ROOT / "data" / "raw" / "chemical_process" / "archive.zip"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "chemical_process"
PARQUET_PATH = PROCESSED_DIR / "chemical_process_timeseries.parquet"
DEMO_SAMPLE_PATH = PROCESSED_DIR / "chemical_process_demo_sample.parquet"
SUMMARY_JSON = PROCESSED_DIR / "chemical_process_summary.json"


def _resolve(path: str | None = None) -> Path:
    return Path(path or os.getenv("CHEMICAL_PROCESS_ARCHIVE_PATH") or DEFAULT_ARCHIVE).resolve()


def _source_csv(path: Path, temp_dir: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"Chemical process archive/CSV not found: {path}")
    if path.suffix.lower() == ".csv":
        return path
    with zipfile.ZipFile(path) as zf:
        selected = next((n for n in zf.namelist() if Path(n).name == "chemical_process_timeseries.csv"), None)
        if not selected:
            raise FileNotFoundError("chemical_process_timeseries.csv not found in archive.")
        zf.extract(selected, temp_dir)
        return temp_dir / selected


def load_chemical_process_dataset(archive_path: str | None = None, chunksize: int = 100000) -> dict[str, Any]:
    source = _resolve(archive_path)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    chunks: list[pd.DataFrame] = []
    total_rows = 0
    fault_counts: dict[str, int] = {}
    regimes: set[str] = set()
    reactors: set[str] = set()
    missing: dict[str, int] = {}
    with tempfile.TemporaryDirectory() as temp:
        csv_path = _source_csv(source, Path(temp))
        for chunk in pd.read_csv(csv_path, chunksize=chunksize):
            chunk.columns = [str(c).strip().lower() for c in chunk.columns]
            total_rows += len(chunk)
            if len(chunks) < 12:
                chunks.append(chunk)
            for key, value in chunk.get("fault_type", pd.Series(dtype=object)).value_counts(dropna=False).to_dict().items():
                fault_counts[str(key)] = fault_counts.get(str(key), 0) + int(value)
            regimes.update(str(item) for item in chunk.get("operating_regime", pd.Series(dtype=object)).dropna().unique())
            reactors.update(str(item) for item in chunk.get("reactor_id", pd.Series(dtype=object)).dropna().unique())
            for col, value in chunk.isna().sum().to_dict().items():
                missing[col] = missing.get(col, 0) + int(value)
    df = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
    if df.empty:
        raise ValueError("No chemical process rows loaded.")
    df.to_parquet(PARQUET_PATH, index=False)
    df.head(5000).to_parquet(DEMO_SAMPLE_PATH, index=False)
    summary = {
        "source_path": str(source),
        "parquet_path": str(PARQUET_PATH),
        "demo_sample_path": str(DEMO_SAMPLE_PATH),
        "total_rows": int(total_rows),
        "processed_rows_sampled": int(len(df)),
        "number_of_reactors": len(reactors),
        "operating_regimes": sorted(regimes),
        "fault_type_distribution": fault_counts,
        "missing_value_summary": missing,
    }
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def chemical_process_summary() -> dict[str, Any]:
    if SUMMARY_JSON.exists():
        return json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    return {"loaded": False, "fallback_available": True, "message": "Chemical process dataset not loaded yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-path", default=None)
    args = parser.parse_args()
    print(json.dumps(load_chemical_process_dataset(args.archive_path), indent=2))


if __name__ == "__main__":
    main()
