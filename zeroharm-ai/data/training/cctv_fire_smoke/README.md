# CCTV Fire/Smoke Dataset

This folder is for the local CCTV fire and smoke YOLO dataset from `archive (3).zip`.

The extracted image and label files are intentionally ignored by Git because the dataset is large. Keep it locally at:

```text
data/training/cctv_fire_smoke/CCTV_Fire_Smoke_Emergency_Detection_Dataset/
```

The backend validator writes:

```text
data/training/cctv_fire_smoke/CCTV_Fire_Smoke_Emergency_Detection_Dataset/zeroharm_data.yaml
backend/artifacts/cctv_emergency_model.json
```

Use this dataset for the CCTV Emergency Detection module:

- Fire detection
- Smoke detection
- Visual emergency trigger support

The local detector has been trained with Ultralytics YOLOv8n on CPU.

Best weights:

```text
backend/runs/cctv/fire_smoke_yolov8n/weights/best.pt
```

Validation metrics:

- Precision: `0.9084`
- Recall: `0.9281`
- mAP50: `0.9395`
- mAP50-95: `0.5533`
