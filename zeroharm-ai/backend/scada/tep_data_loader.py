from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow.parquet as pq

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "tep"
SPLIT_FILES = {
    "faultfree_train": "tep_faultfree_training.parquet",
    "faultfree_test": "tep_faultfree_testing.parquet",
    "faulty_train": "tep_faulty_training.parquet",
    "faulty_test": "tep_faulty_testing.parquet",
}
LABEL_CANDIDATES = {"faultnumber", "fault_number", "fault_id", "fault", "label", "class"}
METADATA_CANDIDATES = {"faultnumber", "simulationrun", "sample", "fault_id", "label", "time", "timestamp", "fault", "class"}


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(column).strip().replace(" ", "_") for column in df.columns]
    return df


def load_tep_dataset(split: str) -> dict[str, Any]:
    if split not in SPLIT_FILES:
        raise ValueError(f"Unsupported split {split}. Use one of {sorted(SPLIT_FILES)}.")
    path = PROCESSED_DIR / SPLIT_FILES[split]
    if not path.exists():
        raise FileNotFoundError(f"Processed TEP file not found: {path}. Convert .RData first.")
    df = _normalize_columns(pd.read_parquet(path))
    lower_map = {column.lower(): column for column in df.columns}
    label_column = next((lower_map[name] for name in LABEL_CANDIDATES if name in lower_map), None)
    metadata_columns = [lower_map[name] for name in METADATA_CANDIDATES if name in lower_map]
    feature_columns = [
        column for column in df.select_dtypes(include="number").columns
        if column not in metadata_columns and column != label_column
    ]
    return {
        "df": df,
        "feature_columns": feature_columns,
        "label_column": label_column,
        "metadata_columns": metadata_columns,
        "path": str(path),
    }


def load_tep_sample(split: str, sample_index: int) -> dict[str, Any]:
    if split not in SPLIT_FILES:
        raise ValueError(f"Unsupported split {split}. Use one of {sorted(SPLIT_FILES)}.")
    path = PROCESSED_DIR / SPLIT_FILES[split]
    if not path.exists():
        raise FileNotFoundError(f"Processed TEP file not found: {path}. Convert .RData first.")

    parquet = pq.ParquetFile(path)
    total_rows = parquet.metadata.num_rows
    if total_rows <= 0:
        raise ValueError(f"Processed TEP file is empty: {path}.")

    target_index = max(0, min(int(sample_index), total_rows - 1))
    rows_seen = 0
    row_group_index = 0
    row_offset = target_index
    for index in range(parquet.num_row_groups):
        row_group_rows = parquet.metadata.row_group(index).num_rows
        if rows_seen + row_group_rows > target_index:
            row_group_index = index
            row_offset = target_index - rows_seen
            break
        rows_seen += row_group_rows

    row_group = _normalize_columns(parquet.read_row_group(row_group_index).to_pandas())
    row = row_group.iloc[[row_offset]].copy()
    lower_map = {column.lower(): column for column in row_group.columns}
    label_column = next((lower_map[name] for name in LABEL_CANDIDATES if name in lower_map), None)
    metadata_columns = [lower_map[name] for name in METADATA_CANDIDATES if name in lower_map]
    feature_columns = [
        column for column in row_group.select_dtypes(include="number").columns
        if column not in metadata_columns and column != label_column
    ]
    return {
        "df": row,
        "feature_columns": feature_columns,
        "label_column": label_column,
        "metadata_columns": metadata_columns,
        "path": str(path),
        "sample_index": target_index,
        "total_rows": total_rows,
    }
