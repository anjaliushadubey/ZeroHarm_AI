from __future__ import annotations

from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
FEATURES_PATH = RAW_DIR / "gas_sensor_features.csv"
TARGETS_PATH = RAW_DIR / "gas_sensor_targets.csv"
DATASET_ID = 270


def _manual_fallback() -> dict[str, object]:
    if FEATURES_PATH.exists() and TARGETS_PATH.exists():
        return {
            "status": "fallback_existing_files",
            "features_path": str(FEATURES_PATH),
            "targets_path": str(TARGETS_PATH),
            "message": "Using existing manually supplied gas sensor CSV files under data/raw/.",
        }

    candidates = sorted(RAW_DIR.glob("*gas*sensor*.csv")) if RAW_DIR.exists() else []
    return {
        "status": "fetch_failed_manual_copy_required",
        "features_path": str(FEATURES_PATH),
        "targets_path": str(TARGETS_PATH),
        "manual_candidates": [str(path) for path in candidates],
        "message": (
            "UCI fetch failed and expected files were not found. Place a Kaggle/OpenML/manual copy as "
            "data/raw/gas_sensor_features.csv and data/raw/gas_sensor_targets.csv."
        ),
    }


def fetch_uci_gas_sensor_dataset() -> dict[str, object]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    try:
        from ucimlrepo import fetch_ucirepo
    except ImportError as exc:
        fallback = _manual_fallback()
        fallback["error"] = f"ucimlrepo is not installed: {exc}"
        return fallback

    try:
        dataset = fetch_ucirepo(id=DATASET_ID)
        features = dataset.data.features
        targets = dataset.data.targets
        if features is None or targets is None:
            raise ValueError("UCI dataset returned empty features or targets.")
        features.to_csv(FEATURES_PATH, index=False)
        targets.to_csv(TARGETS_PATH, index=False)
        return {
            "status": "fetched",
            "dataset_id": DATASET_ID,
            "features_shape": list(features.shape),
            "targets_shape": list(targets.shape),
            "features_path": str(FEATURES_PATH),
            "targets_path": str(TARGETS_PATH),
        }
    except Exception as exc:
        fallback = _manual_fallback()
        fallback["error"] = str(exc)
        return fallback


if __name__ == "__main__":
    import json

    print(json.dumps(fetch_uci_gas_sensor_dataset(), indent=2))
