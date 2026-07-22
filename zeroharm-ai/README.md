# ZeroHarm AI / SafeTwin AI

ZeroHarm AI is a hackathon MVP for ET AI Hackathon 2026 Problem Statement 1: AI-Powered Industrial Safety Intelligence for Zero-Harm Operations.

SafeTwin AI is the demo/product angle inside this repo: a compound industrial risk intelligence platform for zero-harm operations. It is not just PPE detection. CCTV is one signal that is fused with gas, permit-to-work, maintenance, shift handover, worker location, zone layout, and incident/compliance knowledge.

Current status: feature-complete hackathon submission prototype. The project contains a runnable frontend dashboard, a FastAPI backend, trained/supporting intelligence agents, synthetic plant data shaped for real-world ingestion, and final presentation docs.

## Final Hackathon Submission Guide

### One-Line Pitch

SafeTwin AI catches compound weak signals before they become threshold alarms.

### Problem Statement

Industrial plants have SCADA, CCTV, permits, maintenance logs, shift notes, and incident reports, but these tools are siloed. Threshold alarms can miss dangerous combinations until it is too late.

### Key Features

- Compound risk engine for zone-level criticality.
- Final Coke Oven demo with score around `0.96`, severity `critical`, and `no_visible_fire_or_smoke_yet`.
- SCADA, gas, CCTV/PPE, fire/smoke, equipment, chemical process, asset health, incident, operations, and domain-assistant evidence.
- Operational Data Layer with synthetic demo records plus CSV/JSON upload templates.
- Domain-Aware Safety Assistant for defense, energy, food, manufacturing, mining, and chemical_other.

### Architecture

```text
Data Sources
  -> Agent Layer
  -> Operational Context Layer
  -> Incident + Domain Knowledge Layer
  -> Compound Risk Engine
  -> Explanation + Recommended Actions
  -> Dashboard + Assistant
```

### Datasets Used

- Tennessee Eastman Process: SCADA/process anomaly.
- UCI Gas Sensor Array Drift: gas-pattern learning.
- Construction-PPE: CCTV/PPE safety signal.
- Industrial Safety accident archive: incident pattern intelligence.
- Fire/smoke CCTV dataset: optional emergency vision channel.
- Equipment anomaly dataset: equipment fault prediction.
- Chemical process time-series: reactor fault and time-to-fault.
- NASA C-MAPSS: remaining useful life prediction.
- AI4I 2020: machine failure and failure-mode prediction.
- Synthetic operational records: permit-to-work, shifts, workers, plant zones, equipment registry, and work orders.

### Operational Data Honesty

Permit-to-work logs, shift handovers, worker indoor location, plant layout, and work orders are usually proprietary plant records. SafeTwin uses realistic synthetic records for the demo and supports real replacement through templates, validation, column mapping, and upload endpoints.

### How to use SafeTwin AI as an industry user

1. Select the industry mode that matches the plant or operation.
2. Choose the synthetic demo data or upload schema-compatible plant data.
3. Review the zone risk dashboard for emerging and critical conditions.
4. Open the critical zone details to inspect permits, workers, equipment, logs, and sensor evidence.
5. Ask the Domain Safety Assistant for context-specific decision support.
6. Follow and acknowledge the recommended action checklist with the shift safety officer.
7. Preserve or export the audit timeline and supporting evidence for investigation and handover.

### Domain-Aware Assistant

The Domain Assistant uses a public/official source manifest, fallback domain catalog, incident intelligence, optional fetched public sources, and user uploads. If official web fetching has not been run, describe it as manifest + fallback + incident grounded, not fully fetched official-document grounded.

### Final Demo Commands

Backend:

```powershell
cd C:\ZeroHarm_AI\zeroharm-ai
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd C:\ZeroHarm_AI\zeroharm-ai\frontend
npm run dev
```

Final demo API:

```powershell
curl.exe "http://127.0.0.1:8000/api/demo/final?scada_mode=trained&anomaly_only=true&domain=energy"
```

Health:

```powershell
curl.exe "http://127.0.0.1:8000/api/health/final-demo"
```

Domain assistant:

```powershell
curl.exe http://127.0.0.1:8000/api/domain-assistant/status
```

Operations context:

```powershell
curl.exe http://127.0.0.1:8000/api/operations/zone-context/ZONE_B
```

### Core API Endpoints

- `GET /api/demo/final?scada_mode=trained&anomaly_only=true&domain=energy`
- `GET /api/health/final-demo`
- `GET /api/domain-assistant/status`
- `POST /api/domain-assistant/ask`
- `GET /api/operations/zone-context/ZONE_B`
- `GET /api/models/registry`

### Final Metrics

See `docs/demo_metrics.md` for training and demo metrics, including TEP, industrial incidents, equipment anomaly, chemical process, C-MAPSS, AI4I, and final demo framing.

### Limitations

- Operational plant records are synthetic for demo.
- Domain official-source fetching is optional and must be verified through `docs/domain_source_audit.md`.
- Supporting classifiers do not replace deterministic compound-risk rules.
- SafeTwin AI is decision support and does not replace certified safety officers or local law.

### Future Scope

- SAP PM, Maximo, EHS, historian, DCS, access-control, and indoor-location integrations.
- Site-specific standards ingestion.
- Role-based mobile alerting and evacuation workflow.

## Tech Stack

- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: Python, FastAPI, Uvicorn
- Data: JSON operational data contracts and labeled training events

## Folder Structure

```text
zeroharm-ai/
  frontend/
  backend/
  data/
  docs/
  README.md
  .gitignore
```

## Run Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Generate deterministic SafeTwin demo data:

```bash
python backend/synthetic_data/generate_demo_data.py
```

Train the Construction-PPE YOLO model. The dataset config is stored at `data/training/construction-ppe.yaml`:

```bash
python backend/vision/train_ppe_yolo.py
```

Alternative Ultralytics CLI:

```bash
yolo detect train data=data/training/construction-ppe.yaml model=yolov8n.pt epochs=30 imgsz=640 batch=16 project=models/ppe name=construction_ppe
```

Backend endpoints:

- `GET /health`
- `GET /api/status`
- `GET /api/dashboard`
- `GET /api/risk/alerts`
- `GET /api/heatmap`
- `GET /api/permits/intelligence`
- `GET /api/emergency/playbook`
- `GET /api/training/status`
- `POST /api/training/train`
- `GET /api/incidents/training/status`
- `POST /api/incidents/train`
- `POST /api/incidents/analyze`
- `GET /api/cctv/training/status`
- `POST /api/cctv/train`
- `GET /api/geospatial/training/status`
- `POST /api/geospatial/train`
- `GET /api/geospatial/layers`
- `GET /api/equipment/training/status`
- `POST /api/equipment/train`
- `POST /api/equipment/predict`
- `GET /api/equipment/timeseries/training/status`
- `POST /api/equipment/timeseries/train`
- `POST /api/equipment/timeseries/predict`
- `GET /api/ai4i/status`
- `POST /api/ai4i/train`
- `POST /api/ai4i/predict`
- `GET /api/cmapss/status`
- `POST /api/cmapss/train`
- `POST /api/cmapss/predict`
- `POST /api/ingest/{stream}`
- `GET /api/data/quality`
- `GET /api/models/registry`
- `GET /api/ops/readiness`
- `POST /api/cctv/detect-image`
- `POST /api/cctv/process-video`
- `GET /api/cctv/events`
- `GET /api/cctv/events/{zone_id}`
- `GET /api/risk/zone/{zone_id}`
- `POST /api/risk/evaluate`
- `POST /api/demo/generate-data`
- `GET /api/demo/scenario`
- `GET /api/demo/run`

SafeTwin demo API examples:

```bash
curl -X POST http://127.0.0.1:8000/api/demo/generate-data
curl http://127.0.0.1:8000/api/demo/scenario
curl http://127.0.0.1:8000/api/demo/run
curl http://127.0.0.1:8000/api/risk/zone/ZONE_B
curl http://127.0.0.1:8000/api/cctv/events
```

Upload a CCTV image once `python-multipart` and the PPE model are available:

```bash
curl -X POST http://127.0.0.1:8000/api/cctv/detect-image ^
  -F "file=@sample.jpg" ^
  -F "camera_id=CAM_ZONE_B_01" ^
  -F "zone_id=ZONE_B"
```

Demo storyline: Zone B has rising CO/LEL readings, active hot work permit `PTW-1029`, degraded ventilation fan `FAN-22`, a shift note about gas smell, and CCTV detects workers including a `no_helmet` violation. SafeTwin AI escalates this to critical risk and recommends evacuation, permit pause, fan inspection, continuous gas monitoring, and evidence preservation.

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000` by default.

Create `frontend/.env.local` when pointing to a different backend:

```bash
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

## Train With Real Data

Replace the files in `data/` with real plant exports using the same field names. Add labeled historical conditions to `data/training/safety_events.json`, then run the backend and call:

```bash
curl -X POST http://127.0.0.1:8000/api/training/train
```

This writes `backend/artifacts/risk_model.json`, which the compound risk engine uses for thresholds and feature weights.

Fetch the UCI Gas Sensor Array Drift at Different Concentrations dataset with `ucimlrepo`:

```bash
pip install ucimlrepo
python backend\data_sources\fetch_uci_gas_sensor.py
```

This writes:

```text
data/raw/gas_sensor_features.csv
data/raw/gas_sensor_targets.csv
```

If UCI is unavailable, place a Kaggle/OpenML/manual copy at those same paths and rerun downstream training from `data/raw/`.

Train the Gas/Sensor Intelligence Agent:

```bash
python backend\sensors\gas_sensor_agent.py
```

This writes:

```text
models/gas/gas_classifier.pkl
models/gas/gas_label_encoder.pkl
models/gas/gas_classifier_metrics.json
```

The UCI data is used for gas-pattern learning. Because real plant CO/LEL/O2 streams are site-specific, SafeTwin also generates deterministic synthetic plant gas streams at `data/demo/gas_sensor_stream.csv`. Those streams simulate Zone B CO rising from `30` to `48` below a `50` threshold and LEL rising from `5` to `18` below a `20` threshold. The gas signal then feeds the compound risk engine together with CCTV, permits, maintenance, worker presence, and shift logs.

Gas APIs:

```bash
curl http://127.0.0.1:8000/api/sensors/gas/latest
curl http://127.0.0.1:8000/api/sensors/gas/ZONE_B
curl -X POST http://127.0.0.1:8000/api/sensors/gas/train
```

## SCADA / Process Anomaly Agent Using Tennessee Eastman Process Dataset

SafeTwin AI uses the Tennessee Eastman Process dataset as the SCADA/process intelligence signal. `TEP_FaultFree_Training.RData` trains the normal fault-free process baseline. `TEP_Faulty_Training.RData` can train the optional fault classifier when labels are present. The output is a `process_risk_score` that feeds the same compound risk engine as gas, CCTV, permits, maintenance, worker location, and shift logs.

Do not commit the large TEP files or generated model artifacts. The repository ignores `data/raw/tep/`, `data/processed/tep/`, `models/scada/`, `*.RData`, `*.parquet`, and `*.pkl`. Generate them locally from the Dataverse download. Put the raw files under:

```text
data/raw/tep/
```

Or point to a local extracted folder or zip:

```bash
set TEP_RDATA_DIR=C:/Users/<your-name>/Downloads/dataverse_files
```

Convert RData to parquet:

```bash
python backend/scada/tep_rdata_converter.py --input-dir "C:/Users/<your-name>/Downloads/dataverse_files" --output-dir data/processed/tep
```

If `pyreadr` has issues with the large RData files, install R locally and use the fallback converter:

```bash
Rscript scripts/convert_tep_rdata_to_parquet.R "C:/Users/<your-name>/Downloads/dataverse_files" "data/processed/tep"
```

Train SCADA models:

```bash
python backend/scada/scada_anomaly_agent.py --train
python backend/scada/scada_fault_classifier.py --train
```

This generates local-only artifacts under `models/scada/`, including `scada_model_metadata.json`. The fault classifier can be large; in the current local run it is about `924 MB`, so the first classifier prediction may take a few seconds while the model is loaded. After first load, the backend caches the model in memory.

SCADA APIs:

```bash
curl -X POST http://127.0.0.1:8000/api/scada/convert-tep -H "Content-Type: application/json" -d "{\"input_dir\":\"C:/Users/<your-name>/Downloads/dataverse_files\"}"
curl -X POST http://127.0.0.1:8000/api/scada/train-anomaly
curl -X POST http://127.0.0.1:8000/api/scada/train-classifier
curl http://127.0.0.1:8000/api/scada/latest/ZONE_B
curl http://127.0.0.1:8000/api/scada/metadata
curl http://127.0.0.1:8000/api/demo/run
```

SCADA runtime modes:

```bash
curl http://127.0.0.1:8000/api/scada/latest/ZONE_B?mode=trained
curl "http://127.0.0.1:8000/api/scada/latest/ZONE_B?mode=trained&anomaly_only=true"
curl http://127.0.0.1:8000/api/scada/latest/ZONE_B?mode=demo
curl http://127.0.0.1:8000/api/demo/run?scada_mode=trained
curl "http://127.0.0.1:8000/api/demo/run?scada_mode=trained&anomaly_only=true"
curl http://127.0.0.1:8000/api/demo/run?scada_mode=demo
```

`mode=auto` is the default. It uses the trained TEP SCADA anomaly model when the model artifacts exist, and falls back to the deterministic demo signal if training has not been run. Use `anomaly_only=true` for lightweight dashboard calls; it skips loading the large fault classifier while still returning `process_risk_score` and `anomaly_score`. The hackathon demo therefore works even before the real TEP model is trained by using a deterministic mapped SCADA signal: high TEP process anomaly maps to Zone B, medium anomaly maps to Zone C, and normal baseline maps to utility/workshop zones.

## Industrial Safety Incident Intelligence Agent

The local `archive.zip` contains the Industrial Safety and Health Analytics accident dataset:

- `IHMStefanini_industrial_safety_and_health_database.csv`
- `IHMStefanini_industrial_safety_and_health_database_with_accidents_description.csv`

SafeTwin AI uses this dataset for historical incident retrieval, accident severity support, critical-risk classification, RAG-style incident explanation, and prevention recommendations. It is not used for SCADA or gas sensor training. The Incident Pattern Intelligence Agent compares the current compound-risk condition against historical accident descriptions and adds prevention-focused evidence to the final demo.

Place archive:

```bash
copy C:\Users\DELL\Downloads\archive.zip data\raw\incidents\archive.zip
```

Load and clean:

```bash
python backend/incidents/industrial_safety_loader.py --archive-path data/raw/incidents/archive.zip
```

Build retrieval index:

```bash
python backend/incidents/incident_retriever.py --build-index
```

Train supporting classifiers:

```bash
python backend/incidents/incident_risk_classifier.py --train
```

Run backend:

```bash
cd backend
uvicorn main:app --reload
```

Test:

```bash
curl.exe http://127.0.0.1:8000/api/incidents/summary
curl.exe "http://127.0.0.1:8000/api/demo/final?scada_mode=trained&anomaly_only=true"
```

The incident classifier is trained on a small dataset and is used as supporting intelligence only. The final safety decision remains controlled by the compound risk engine rules and live plant signals.

## Optional SafeTwin Intelligence Agents

These agents extend the final demo without changing the preventive storyline. In the main demo, the fire/smoke channel remains clear: `fire_detected=false`, `smoke_detected=false`, and the UI shows “No visible fire/smoke yet.” That makes the platform look preventive, because SafeTwin escalates risk from rising gas, active hot work, worker exposure, degraded ventilation, SCADA/chemical process anomaly, and incident history before visible emergency conditions begin.

Raw archives are local-only and ignored by Git:

```text
data/raw/fire_smoke/archive.zip
data/raw/equipment/archive.zip
data/raw/chemical_process/archive.zip
```

Prepare the optional fire/smoke YOLO dataset:

```bash
python backend/emergency_vision/fire_smoke_dataset_loader.py --archive-path data/raw/fire_smoke/archive.zip
```

This validates the image/label pairs and writes a corrected dataset config at:

```text
data/processed/fire_smoke/fire_smoke.yaml
```

The corrected config uses two classes:

```text
fire
smoke
```

Train the optional fire/smoke detector only when you want visual emergency detection:

```bash
python backend/emergency_vision/train_fire_smoke_yolo.py --epochs 30 --imgsz 640 --batch 16
```

Train the optional equipment anomaly agent:

```bash
python backend/equipment/equipment_dataset_loader.py --archive-path data/raw/equipment/archive.zip
python backend/equipment/equipment_anomaly_agent.py --train
```

Current local training result: `7,672` rows, accuracy `0.9831`, faulty recall `0.8497`.

Train the optional chemical process fault and time-to-fault agents:

```bash
python backend/chemical_process/chemical_process_loader.py --archive-path data/raw/chemical_process/archive.zip
python backend/chemical_process/chemical_fault_agent.py --train
python backend/chemical_process/chemical_time_to_fault_agent.py --train
```

Current local training result: chemical fault classifier accuracy `0.9975` on a `120,000` row training sample; time-to-fault regressor MAE `3.87` minutes on a `100,000` row training sample.

Optional agent APIs:

```bash
curl http://127.0.0.1:8000/api/fire-smoke/status
curl http://127.0.0.1:8000/api/fire-smoke/demo-signal/ZONE_B
curl http://127.0.0.1:8000/api/equipment/status
curl http://127.0.0.1:8000/api/equipment/demo-signal/ZONE_B
curl http://127.0.0.1:8000/api/chemical-process/status
curl http://127.0.0.1:8000/api/chemical-process/demo-signal/ZONE_B
curl http://127.0.0.1:8000/api/health/final-demo
```

The geospatial notebook is used only as a reference for thinking about zone layers. Production code uses deterministic plant-zone data from this repo, not the notebook’s Starbucks/learntools examples.

## Asset Health / Predictive Maintenance Intelligence

SafeTwin AI now has an Asset Health Intelligence Agent that strengthens the Maintenance Intelligence layer. It combines:

- Existing equipment anomaly signal
- NASA C-MAPSS Remaining Useful Life prediction
- AI4I 2020 machine failure and failure-mode prediction
- Synthetic maintenance logs for the final Coke Oven demo

C-MAPSS is used for Remaining Useful Life prediction. AI4I 2020 is used for machine failure probability and failure mode prediction. These datasets do not replace SCADA or chemical process models; their fused output is passed into the compound risk engine as `asset_health_signal`.

Place files:

```text
data/raw/asset_health/CMAPSSData.zip
data/raw/asset_health/ai4i_predictive_maintenance.zip
```

Load C-MAPSS:

```bash
python backend/asset_health/cmapss_loader.py --archive-path data/raw/asset_health/CMAPSSData.zip
```

Train C-MAPSS RUL:

```bash
python backend/asset_health/cmapss_rul_agent.py --train --dataset FD001
```

Load AI4I:

```bash
python backend/asset_health/ai4i_loader.py --archive-path data/raw/asset_health/ai4i_predictive_maintenance.zip
```

Train AI4I:

```bash
python backend/asset_health/ai4i_failure_agent.py --train
```

Test:

```bash
curl.exe http://127.0.0.1:8000/api/asset-health/status
curl.exe http://127.0.0.1:8000/api/asset-health/demo-signal/ZONE_B
```

Final demo:

```bash
curl.exe "http://127.0.0.1:8000/api/demo/final?scada_mode=trained&anomaly_only=true"
```

Current local Asset Health training results:

- AI4I rows: `10,000`
- AI4I machine failure minority count: `339`
- AI4I binary accuracy: `0.9795`
- AI4I failure recall: `0.4412`
- AI4I F1: `0.5941`
- C-MAPSS FD001 training rows: `16,504`
- C-MAPSS FD001 MAE: `10.8623` cycles
- C-MAPSS FD001 RMSE: `16.0292` cycles

Final FAN-22 demo signal:

```json
{
  "asset_id": "FAN-22",
  "predicted_rul_cycles": 42,
  "failure_probability": 0.82,
  "predicted_failure_modes": ["HDF", "OSF"],
  "maintenance_risk_score": 0.86,
  "severity": "high"
}
```

Train the Kaggle incident intelligence model:

```bash
curl -X POST http://127.0.0.1:8000/api/incidents/train
```

This writes `backend/artifacts/incident_intelligence_model.json`, which predicts critical risk, potential accident level, prevention controls, and similar historical incidents from an incident description.

Validate the local CCTV fire/smoke dataset and trained detector artifact:

```bash
curl -X POST http://127.0.0.1:8000/api/cctv/train
```

This writes `backend/artifacts/cctv_emergency_model.json` and links to the trained YOLO weights.

Current YOLOv8n CCTV detector:

- Weights: `backend/runs/cctv/fire_smoke_yolov8n/weights/best.pt`
- Precision: `0.9084`
- Recall: `0.9281`
- mAP50: `0.9395`
- mAP50-95: `0.5533`

Train the geospatial plant safety layer:

```bash
curl -X POST http://127.0.0.1:8000/api/geospatial/train
```

This writes `backend/artifacts/geospatial_safety_model.json`, which powers frontend-ready plant zone polygons, risk overlays, worker/permit density, adjacent-zone analysis, and evacuation route metadata.

Train the equipment anomaly model:

```bash
curl -X POST http://127.0.0.1:8000/api/equipment/train
```

This writes `backend/artifacts/equipment_anomaly_model.json`. Current holdout metrics are accuracy `0.9824` and faulty recall `0.8834`.

Train the time-series predictive maintenance model:

```bash
curl -X POST http://127.0.0.1:8000/api/equipment/timeseries/train
```

Real-life schema goes in `data/training/equipment_history/equipment_history.csv`:

```text
timestamp,equipment_id,equipment,location,temperature,pressure,vibration,humidity,failure_within_24h
```

Current demo-history model writes `backend/artifacts/equipment_timeseries_model.json` with accuracy `0.8066`, failure recall `1.0`, and a `24` hour prediction horizon.

## AI4I Predictive Maintenance Practice Module

The backend also supports the AI4I 2020 Predictive Maintenance Dataset as a clean real-data practice module for machine failure prediction. Place the dataset zip at `data/training/ai4i/ai4i+2020+predictive+maintenance+dataset.zip`, then train:

```bash
curl -X POST http://127.0.0.1:8000/api/ai4i/train
```

Check status and predict:

```bash
curl http://127.0.0.1:8000/api/ai4i/status
curl -X POST http://127.0.0.1:8000/api/ai4i/predict -H "Content-Type: application/json" -d @data/examples/ai4i_prediction_sample.json
```

This module uses `Type`, temperature, rotational speed, torque, and tool wear to predict `Machine failure`. It excludes `TWF`, `HDF`, `PWF`, `OSF`, and `RNF` because those are failure-type labels and would leak the answer.

## CMAPSS Remaining Useful Life Practice Module

The backend supports NASA CMAPSS as a real-data practice module for Remaining Useful Life regression. Place the dataset zip at `data/training/cmapss/CMAPSSData.zip`, then train:

```bash
curl -X POST http://127.0.0.1:8000/api/cmapss/train
```

Check status and predict:

```bash
curl http://127.0.0.1:8000/api/cmapss/status
curl -X POST http://127.0.0.1:8000/api/cmapss/predict -H "Content-Type: application/json" -d @data/examples/cmapss_prediction_sample.json
```

CMAPSS predicts estimated remaining useful life cycles from operating settings and 21 sensor values. It complements AI4I because AI4I is failure classification, while CMAPSS is degradation/RUL regression for maintenance planning.

## Real-Life Operations

Ingest plant data through:

```text
POST /api/ingest/{stream}
```

Supported streams include sensors, permits, workers, equipment status, shift logs, incidents, plant zones, safety events, and equipment history.

Operational checks:

```text
GET /api/data/quality
GET /api/models/registry
GET /api/ops/readiness
```

## Operational Data Layer

SafeTwin AI is honest about data availability:

- Public/real datasets power SCADA, gas sensor learning, CCTV/PPE, fire/smoke vision, equipment anomaly, chemical process, asset health, and incident intelligence.
- Plant operational records are usually proprietary: permit-to-work logs, shift handover logs, worker indoor/location movement, plant layouts, equipment registry, and live operations mapping.
- For the demo, SafeTwin AI generates realistic synthetic operational records.
- For real users, SafeTwin AI supports CSV/JSON upload, validation, safe defaults, and column mapping.

Generate synthetic operations data:

```bash
python backend/operations/synthetic_operations_generator.py
```

Start backend:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Generate via API:

```bash
curl.exe -X POST http://127.0.0.1:8000/api/operations/generate-demo
```

Get Zone B context:

```bash
curl.exe http://127.0.0.1:8000/api/operations/zone-context/ZONE_B
```

Final demo:

```bash
curl.exe "http://127.0.0.1:8000/api/demo/final?scada_mode=trained&anomaly_only=true"
```

Upload example:

```bash
curl.exe -X POST -F "file=@data/templates/permit_to_work_template.csv" http://127.0.0.1:8000/api/operations/upload/permit_to_work
```

The final demo response includes `operational_data_source: synthetic_operations_demo` and a notice explaining how real plant data can replace the demo records.

## Domain-Aware Safety Assistant

SafeTwin AI includes an industry-mode assistant for defense, energy, food, manufacturing, mining, and other chemical industries. It uses:

- Built-in domain hazard catalogs for deterministic fallback.
- A public/official source manifest covering OSHA, EPA RMP, CSB, MSHA, NIOSH, and ATF starting points.
- Optional web fetching when network access is available.
- Existing historical incident intelligence.
- Uploaded domain documents for plant-specific policy packs.

Build or refresh the local domain knowledge index:

```bash
python scripts/ingest_domain_knowledge.py --all --parse-disasters --build-index
```

Optionally fetch official/public sources first:

```bash
python scripts/ingest_domain_knowledge.py --domain energy --fetch-sources --build-index
```

Useful API checks:

```bash
curl.exe http://127.0.0.1:8000/api/domain-assistant/status
curl.exe http://127.0.0.1:8000/api/domain-assistant/domains
curl.exe "http://127.0.0.1:8000/api/demo/final?scada_mode=trained&anomaly_only=true&domain=energy"
```

The domain assistant is decision support, not a substitute for a certified safety officer or local legal requirements.

## Next Planned Features

- File upload and streaming ingestion endpoints
- Database or lakehouse storage for historical records
- Enterprise integrations for SAP PM, Maximo, EHS systems, historians, and access-control systems
- Deeper document ingestion for site-specific safety standards and audit packs
