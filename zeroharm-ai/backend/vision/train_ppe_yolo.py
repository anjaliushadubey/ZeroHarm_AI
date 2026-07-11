from __future__ import annotations

import os
from pathlib import Path


def train_ppe_yolo() -> dict[str, object]:
    data_yaml = os.getenv("PPE_DATA_YAML", "data/training/construction-ppe.yaml")
    base_model = os.getenv("PPE_MODEL_BASE", "yolov8n.pt")
    project = os.getenv("PPE_TRAIN_PROJECT", "models/ppe")
    name = os.getenv("PPE_TRAIN_NAME", "construction_ppe")
    epochs = int(os.getenv("PPE_EPOCHS", "30"))
    imgsz = int(os.getenv("PPE_IMGSZ", "640"))
    batch = int(os.getenv("PPE_BATCH", "16"))

    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("Ultralytics is not installed. Run: pip install ultralytics") from exc

    print(f"[PPE] dataset={data_yaml}")
    print(f"[PPE] model={base_model} epochs={epochs} imgsz={imgsz} batch={batch}")

    model = YOLO(base_model)
    results = model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        project=project,
        name=name,
    )
    best_path = Path(project) / name / "weights" / "best.pt"
    return {
        "trained": best_path.exists(),
        "dataset": data_yaml,
        "base_model": base_model,
        "best_weights_path": str(best_path),
        "results": str(getattr(results, "save_dir", "")),
    }


if __name__ == "__main__":
    try:
        print(train_ppe_yolo())
    except Exception as exc:
        print(f"[PPE] training failed: {exc}")
        raise
