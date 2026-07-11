# Architecture

ZeroHarm AI is a trainable industrial safety intelligence platform foundation for ET AI Hackathon 2026 Problem Statement 1.

## Current Components

- `frontend/`: Next.js operational dashboard for safety officers and plant leadership
- `backend/`: FastAPI service with risk, heatmap, permit, emergency, and training endpoints
- `data/`: JSON data contracts and synthetic plant records shaped for real site exports
- `backend/artifacts/`: generated model artifacts after training
- `docs/`: architecture, API, and demo planning notes

## Data Flow

1. IoT/SCADA, permit, worker badge, equipment, shift log, and incident files land in `data/`.
2. Backend loaders normalize those records into an in-memory operational snapshot.
3. The compound risk engine correlates sensor abnormalities, active permits, maintenance state, worker exposure, shift handover, and incident history.
4. API endpoints expose alerts, heatmap zones, permit recommendations, and emergency playbook steps.
5. The training endpoint reads labeled historical events from `data/training/safety_events.json` and writes `backend/artifacts/risk_model.json`.
6. The incident intelligence trainer reads Kaggle accident descriptions from `data/training/kaggle/` and writes `backend/artifacts/incident_intelligence_model.json`.
7. The CCTV dataset trainer validates local YOLO fire/smoke labels and writes `backend/artifacts/cctv_emergency_model.json`.
8. The geospatial trainer converts plant zones and operational overlays into `backend/artifacts/geospatial_safety_model.json`.
9. The equipment anomaly trainer learns a fault classifier from equipment sensor snapshots and writes `backend/artifacts/equipment_anomaly_model.json`.
10. The equipment time-series trainer builds rolling-window asset features and writes `backend/artifacts/equipment_timeseries_model.json`.

## Production Path

- Replace JSON files with streaming connectors or scheduled ETL jobs.
- Add a database or lakehouse for historical retention.
- Replace the baseline trainer with supervised models once enough labeled data is available.
- Add RAG over incident reports, OISD guidance, Factory Act requirements, and DGMS standards.
- Add CCTV/video analytics as a separate inference service feeding worker exposure and unsafe-condition events.
- Train a YOLO fire/smoke detector from the validated CCTV dataset once Ultralytics/PyTorch is added.
- Replace the lightweight incident text classifier with a larger model once more labeled site incidents are available.
- Replace normalized demo coordinates with CAD/GIS plant layouts or indoor positioning coordinates.
- Replace the baseline equipment classifier with gradient boosting or time-series anomaly detection when real maintenance history is available.
- Feed real timestamped asset history into `data/training/equipment_history/equipment_history.csv` to model failure lead time and maintenance urgency.
