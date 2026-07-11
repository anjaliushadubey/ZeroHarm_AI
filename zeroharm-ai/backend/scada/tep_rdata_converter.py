from __future__ import annotations

import argparse
import os
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "tep"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "tep"
TEP_FILES = {
    "TEP_FaultFree_Training.RData": "tep_faultfree_training",
    "TEP_FaultFree_Testing.RData": "tep_faultfree_testing",
    "TEP_Faulty_Training.RData": "tep_faulty_training",
    "TEP_Faulty_Testing.RData": "tep_faulty_testing",
}


def _resolve_input(input_dir: str | None) -> Path:
    raw = input_dir or os.getenv("TEP_RDATA_DIR") or str(DEFAULT_INPUT_DIR)
    return Path(raw).expanduser().resolve()


def _candidate_files(input_path: Path, temp_dir: Path | None = None) -> dict[str, Path]:
    if input_path.is_file() and input_path.suffix.lower() == ".zip":
        if temp_dir is None:
            raise ValueError("temp_dir is required for zip input.")
        with zipfile.ZipFile(input_path) as archive:
            archive.extractall(temp_dir)
        root = temp_dir
    else:
        root = input_path
    return {name: root / name for name in TEP_FILES}


def _save_dataframe(frame: Any, base_name: str, object_name: str, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    suffix = "" if object_name in {"", base_name} else f"_{object_name}"
    path = output_dir / f"{base_name}{suffix}.parquet"
    frame.to_parquet(path, index=False)
    return path


def convert_tep_rdata(input_dir: str | None = None, output_dir: str | None = None) -> dict[str, Any]:
    try:
        import pyreadr
    except ImportError as exc:
        return {
            "status": "missing_dependency",
            "message": "pyreadr is not installed. Run pip install pyreadr, or use scripts/convert_tep_rdata_to_parquet.R.",
            "error": str(exc),
        }

    output_path = Path(output_dir or DEFAULT_OUTPUT_DIR).resolve()
    input_path = _resolve_input(input_dir)
    converted: list[dict[str, Any]] = []
    missing: list[str] = []

    try:
        with tempfile.TemporaryDirectory() as temp:
            candidates = _candidate_files(input_path, Path(temp))
            for file_name, base_name in TEP_FILES.items():
                rdata_path = candidates[file_name]
                if not rdata_path.exists():
                    missing.append(str(rdata_path))
                    continue
                print(f"Loading {rdata_path}")
                try:
                    result = pyreadr.read_r(str(rdata_path))
                except MemoryError:
                    converted.append({
                        "file": str(rdata_path),
                        "status": "memory_error",
                        "message": "File is too large for pyreadr conversion. Use the Rscript fallback.",
                    })
                    continue
                for object_name, frame in result.items():
                    if not hasattr(frame, "to_parquet"):
                        continue
                    saved = _save_dataframe(frame, base_name, str(object_name), output_path)
                    print(f"Object {object_name}: shape={getattr(frame, 'shape', None)} saved={saved}")
                    converted.append({
                        "file": str(rdata_path),
                        "object": str(object_name),
                        "shape": list(frame.shape),
                        "columns": [str(column) for column in frame.columns[:20]],
                        "saved_path": str(saved),
                    })
                    default_path = output_path / f"{base_name}.parquet"
                    if saved != default_path and not default_path.exists():
                        shutil.copyfile(saved, default_path)
    except Exception as exc:
        return {
            "status": "failed",
            "input": str(input_path),
            "output_dir": str(output_path),
            "message": "TEP conversion failed. If files are large, use the Rscript fallback.",
            "error": str(exc),
            "converted": converted,
            "missing": missing,
        }

    return {
        "status": "converted" if converted else "no_files_converted",
        "input": str(input_path),
        "output_dir": str(output_path),
        "converted": converted,
        "missing": missing,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default=None)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    args = parser.parse_args()
    print(convert_tep_rdata(args.input_dir, args.output_dir))


if __name__ == "__main__":
    main()
