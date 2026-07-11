# API Plan

## Implemented MVP API

- `GET /health`: service health check
- `GET /api/status`: app metadata
- `GET /api/dashboard`: summary KPIs, top alerts, highest-risk zones, and training status
- `GET /api/risk/alerts`: compound risk alerts with contributing factors and actions
- `GET /api/heatmap`: zone-level plant safety heatmap data
- `GET /api/permits/intelligence`: permit risk review recommendations
- `GET /api/emergency/playbook`: emergency response steps for the highest-risk condition
- `GET /api/training/status`: current baseline model artifact status
- `POST /api/training/train`: train baseline thresholds and feature weights from labeled safety events
- `GET /api/incidents/training/status`: Kaggle incident intelligence model status
- `POST /api/incidents/train`: train critical-risk and potential-severity text models from Kaggle incident descriptions
- `POST /api/incidents/analyze`: analyze a new incident description and return predicted critical risk, potential accident level, controls, and similar incidents
- `GET /api/cctv/training/status`: CCTV emergency dataset registration status
- `POST /api/cctv/train`: validate/register local YOLO fire/smoke labels and write the CCTV model artifact
- `GET /api/geospatial/training/status`: geospatial safety layer status
- `POST /api/geospatial/train`: build zone polygons, centroids, density overlays, adjacency, and evacuation route metadata
- `GET /api/geospatial/layers`: frontend-ready geospatial plant safety layers
- `GET /api/equipment/training/status`: equipment anomaly model status
- `POST /api/equipment/train`: train equipment fault classifier from temperature, pressure, vibration, humidity, equipment type, and location
- `POST /api/equipment/predict`: predict equipment fault probability and maintenance actions
- `GET /api/equipment/timeseries/training/status`: rolling-window predictive maintenance model status
- `POST /api/equipment/timeseries/train`: train from real asset history when available, otherwise demo-derived history
- `POST /api/equipment/timeseries/predict`: predict failure within a 24-hour horizon from recent equipment readings
- `POST /api/ingest/{stream}`: append or replace operational records for supported data streams
- `GET /api/data/quality`: validate record counts and required fields
- `GET /api/models/registry`: model artifact readiness and metrics
- `GET /api/ops/readiness`: combined data/model readiness signal

## Real Data Integration Plan

- `POST /api/ingest/sensors`: ingest IoT or SCADA sensor batches
- `POST /api/ingest/permits`: ingest permit-to-work exports
- `POST /api/ingest/workers`: ingest worker badge or location snapshots
- `POST /api/ingest/equipment`: ingest equipment and maintenance state
- `POST /api/ingest/incidents`: ingest near-miss and incident reports
- `POST /api/rag/index`: index regulatory and incident documents

## Model Roadmap

- Baseline: threshold and feature-weight artifact from labeled JSON
- Next: supervised classifier for near-miss probability
- Later: streaming anomaly detection, graph-based equipment-permit-risk relationships, and RAG compliance explanations
- Incident intelligence: Naive Bayes text baseline over Kaggle industrial incident narratives, replaceable with TF-IDF, transformer embeddings, or RAG over larger incident corpora
- CCTV emergency detection: validated YOLO fire/smoke dataset manifest, ready for Ultralytics/PyTorch detector training when the CV stack is added
- Geospatial safety layer: plant-zone polygon and overlay artifact inspired by the Kaggle geospatial notebook, using our own plant data rather than notebook retail data
- Equipment anomaly: Gaussian Naive Bayes baseline for predictive maintenance and abnormal equipment state detection
- Equipment time series: rolling-window predictive maintenance classifier using recent mean, max, standard deviation, delta, and slope features per asset
