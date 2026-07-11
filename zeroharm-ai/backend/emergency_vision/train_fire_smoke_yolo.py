from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from emergency_vision.fire_smoke_dataset_loader import FIXED_YAML, prepare_fire_smoke_dataset

MODEL_DIR = PROJECT_ROOT / "models" / "fire_smoke"


def train_fire_smoke_yolo(epochs: int = 30, imgsz: int = 640, batch: int = 16, model_name: str = "yolov8n.pt") -> dict[str, object]:
    if not FIXED_YAML.exists():
        prepare_fire_smoke_dataset()
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        return {"trained": False, "message": "Ultralytics is not installed.", "error": str(exc)}
    model = YOLO(model_name)
    result = model.train(
        data=str(FIXED_YAML),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        project=str(MODEL_DIR),
        name="fire_smoke_yolo",
        exist_ok=True,
    )
    best = MODEL_DIR / "fire_smoke_yolo" / "weights" / "best.pt"
    return {"trained": best.exists(), "best_weights": str(best), "results": str(result)}


def fire_smoke_model_status() -> dict[str, object]:
    best = MODEL_DIR / "fire_smoke_yolo" / "weights" / "best.pt"
    return {
        "trained": best.exists(),
        "model_available": best.exists(),
        "best_weights": str(best),
        "fallback_available": True,
        "message": "Fire/smoke model available." if best.exists() else "Fire/smoke model not trained; demo fallback reports no visible fire/smoke yet.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    args = parser.parse_args()
    print(json.dumps(train_fire_smoke_yolo(args.epochs, args.imgsz, args.batch), indent=2))


if __name__ == "__main__":
    main()
