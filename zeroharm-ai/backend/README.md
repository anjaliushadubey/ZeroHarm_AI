# ZeroHarm AI Backend

FastAPI backend for the ZeroHarm AI industrial safety intelligence MVP.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Endpoints

- `GET /health` returns `{"status": "ok"}`
- `GET /api/status` returns project information
- `GET /api/dashboard` returns dashboard summary data
- `GET /api/risk/alerts` returns compound risk alerts
- `GET /api/heatmap` returns zone-level safety heatmap data
- `GET /api/permits/intelligence` returns permit risk review output
- `GET /api/emergency/playbook` returns emergency response steps for the top risk
- `GET /api/training/status` returns model artifact status
- `POST /api/training/train` trains the baseline risk model from `data/training/safety_events.json`
- `GET /api/incidents/training/status` returns Kaggle-trained incident model status
- `POST /api/incidents/train` trains the incident intelligence model from the Kaggle CSV
- `POST /api/incidents/analyze` predicts critical risk and potential accident level from an incident description
- `GET /api/cctv/training/status` returns CCTV fire/smoke dataset training status
- `POST /api/cctv/train` validates and registers the CCTV YOLO dataset
- `GET /api/geospatial/training/status` returns plant geospatial layer status
- `POST /api/geospatial/train` trains the geospatial safety layer from plant zones and live overlays
- `GET /api/geospatial/layers` returns zone polygons, centroids, risk scores, density metrics, adjacency, and evacuation routes
- `GET /api/equipment/training/status` returns equipment fault model status
- `POST /api/equipment/train` trains the equipment anomaly model
- `POST /api/equipment/predict` predicts equipment fault probability from sensor context
- `GET /api/equipment/timeseries/training/status` returns predictive maintenance model status
- `POST /api/equipment/timeseries/train` trains the rolling-window equipment history model
- `POST /api/equipment/timeseries/predict` predicts failure risk within the next 24 hours from recent readings
- `POST /api/ingest/{stream}` ingests real operational records into supported data streams
- `GET /api/data/quality` validates current data contract readiness
- `GET /api/models/registry` returns all trained model statuses
- `GET /api/ops/readiness` returns platform readiness for field/demo use

## Training Real Data

Replace the JSON files in `../data/` with real site exports that preserve the documented field names. Add labeled historical operating conditions to `../data/training/safety_events.json`, then call:

```bash
curl -X POST http://127.0.0.1:8000/api/training/train
```

The trainer writes `artifacts/risk_model.json`. This is a lightweight baseline artifact designed for the hackathon MVP; it can later be replaced with a supervised ML model.

## Train Incident Intelligence

The Kaggle industrial safety dataset is stored at:

```text
../data/training/kaggle/IHMStefanini_industrial_safety_and_health_database_with_accidents_description.csv
```

Train the incident model:

```bash
curl -X POST http://127.0.0.1:8000/api/incidents/train
```

Analyze a new incident:

```bash
curl -X POST http://127.0.0.1:8000/api/incidents/analyze ^
  -H "Content-Type: application/json" ^
  -d "{\"description\":\"During maintenance on a pressurized chemical line, a flange uncoupled and liquid sprayed toward a worker near the pump.\",\"industry_sector\":\"Mining\",\"employee_type\":\"Employee\"}"
```

## Train CCTV Emergency Detector

The CCTV fire/smoke dataset is local-only because the images are large:

```text
../data/training/cctv_fire_smoke/CCTV_Fire_Smoke_Emergency_Detection_Dataset/
```

Validate/register it:

```bash
curl -X POST http://127.0.0.1:8000/api/cctv/train
```

This writes `artifacts/cctv_emergency_model.json` and a corrected YOLO config at `zeroharm_data.yaml`.

The detector was trained with YOLOv8n for 30 epochs on CPU. Current best weights:

```text
runs/cctv/fire_smoke_yolov8n/weights/best.pt
```

Latest validation metrics:

- Precision: `0.9084`
- Recall: `0.9281`
- mAP50: `0.9395`
- mAP50-95: `0.5533`

Run a sample prediction:

```bash
.venv-cv\Scripts\yolo detect predict ^
  model="runs\cctv\fire_smoke_yolov8n\weights\best.pt" ^
  source="..\data\training\cctv_fire_smoke\CCTV_Fire_Smoke_Emergency_Detection_Dataset\images\fire_detected_var10_img1.png" ^
  imgsz=416 conf=0.25
```

## Train Geospatial Safety Layer

The geospatial layer uses the same concepts as the Kaggle geospatial notebook: point layers, polygon zones, joined attributes, filtering, and map visualization.

```bash
curl -X POST http://127.0.0.1:8000/api/geospatial/train
```

This writes `artifacts/geospatial_safety_model.json`.

## Train Equipment Anomaly Model

The equipment anomaly dataset is stored at:

```text
../data/training/equipment_anomaly/equipment_anomaly_data.csv
```

Train it:

```bash
curl -X POST http://127.0.0.1:8000/api/equipment/train
```

Current holdout metrics:

- Accuracy: `0.9824`
- Faulty recall: `0.8834`

Sample prediction:

```bash
curl -X POST http://127.0.0.1:8000/api/equipment/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"temperature\":92,\"pressure\":65,\"vibration\":4.8,\"humidity\":72,\"equipment\":\"Compressor\",\"location\":\"Houston\"}"
```

## Train Time-Series Predictive Maintenance

For real-life use, add:

```text
../data/training/equipment_history/equipment_history.csv
```

Required schema:

```text
timestamp,equipment_id,equipment,location,temperature,pressure,vibration,humidity,failure_within_24h
```

Train:

```bash
curl -X POST http://127.0.0.1:8000/api/equipment/timeseries/train
```

If no real history CSV exists, the backend trains a demo rolling-window model from the equipment anomaly dataset. Current demo-history metrics:

- Accuracy: `0.8066`
- Failure recall: `1.0`
- Horizon: `24` hours

## Ingest Real Plant Data

Example sensor ingestion:

```bash
curl -X POST http://127.0.0.1:8000/api/ingest/sensors ^
  -H "Content-Type: application/json" ^
  -d "{\"mode\":\"append\",\"records\":[{\"sensor_id\":\"GAS-CO-999\",\"zone_id\":\"Z-COB-01\",\"type\":\"co_ppm\",\"value\":55,\"unit\":\"ppm\",\"status\":\"warning\",\"timestamp\":\"2026-07-03T10:00:00+05:30\"}]}"
```

Check platform readiness:

```bash
curl http://127.0.0.1:8000/api/ops/readiness
```
