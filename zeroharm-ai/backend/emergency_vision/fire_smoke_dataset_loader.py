from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

DEFAULT_ARCHIVE = PROJECT_ROOT / "data" / "raw" / "fire_smoke" / "archive.zip"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "fire_smoke"
DATASET_DIR = PROCESSED_DIR / "CCTV_Fire_Smoke_Emergency_Detection_Dataset"
FIXED_YAML = PROCESSED_DIR / "fire_smoke.yaml"


def _resolve_archive(path: str | None = None) -> Path:
    return Path(path or os.getenv("FIRE_SMOKE_ARCHIVE_PATH") or DEFAULT_ARCHIVE).resolve()


def _extract_if_needed(archive: Path) -> Path:
    if not archive.exists():
        raise FileNotFoundError(f"Fire/smoke archive not found: {archive}")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    if archive.is_dir():
        return archive
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(PROCESSED_DIR)
    return DATASET_DIR


def _image_files(images_dir: Path) -> list[Path]:
    return sorted([p for p in images_dir.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"}])


def _ensure_split(dataset_dir: Path) -> None:
    images_dir = dataset_dir / "images"
    labels_dir = dataset_dir / "labels"
    if (images_dir / "train").exists() and (images_dir / "val").exists():
        return
    images = _image_files(images_dir)
    random.Random(42).shuffle(images)
    split_at = max(1, int(len(images) * 0.8))
    for subset, subset_images in {"train": images[:split_at], "val": images[split_at:]}.items():
        (images_dir / subset).mkdir(parents=True, exist_ok=True)
        (labels_dir / subset).mkdir(parents=True, exist_ok=True)
        for image in subset_images:
            label = labels_dir / f"{image.stem}.txt"
            target_image = images_dir / subset / image.name
            target_label = labels_dir / subset / label.name
            if not target_image.exists():
                shutil.copy2(image, target_image)
            if label.exists() and not target_label.exists():
                shutil.copy2(label, target_label)


def prepare_fire_smoke_dataset(archive_path: str | None = None) -> dict[str, Any]:
    dataset_dir = _extract_if_needed(_resolve_archive(archive_path))
    if not (dataset_dir / "images").exists() or not (dataset_dir / "labels").exists():
        raise FileNotFoundError(f"Expected images/ and labels/ inside {dataset_dir}")
    if not (dataset_dir / "data.yaml").exists():
        raise FileNotFoundError(f"Expected data.yaml inside {dataset_dir}")
    _ensure_split(dataset_dir)
    yaml_text = "\n".join(
        [
            f"path: {dataset_dir.as_posix()}",
            "train: images/train",
            "val: images/val",
            "nc: 2",
            "names:",
            "  0: fire",
            "  1: smoke",
            "",
        ]
    )
    FIXED_YAML.write_text(yaml_text, encoding="utf-8")
    summary = {
        "prepared": True,
        "dataset_dir": str(dataset_dir),
        "fixed_yaml": str(FIXED_YAML),
        "classes": ["fire", "smoke"],
        "train_images": len(_image_files(dataset_dir / "images" / "train")),
        "val_images": len(_image_files(dataset_dir / "images" / "val")),
        "note": "YAML corrected to nc: 2 for fire and smoke.",
    }
    (PROCESSED_DIR / "fire_smoke_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def fire_smoke_dataset_status() -> dict[str, Any]:
    summary_path = PROCESSED_DIR / "fire_smoke_summary.json"
    if summary_path.exists():
        return json.loads(summary_path.read_text(encoding="utf-8"))
    return {"prepared": False, "fallback_available": True, "message": "Fire/smoke dataset not prepared yet."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-path", default=None)
    args = parser.parse_args()
    print(json.dumps(prepare_fire_smoke_dataset(args.archive_path), indent=2))


if __name__ == "__main__":
    main()
