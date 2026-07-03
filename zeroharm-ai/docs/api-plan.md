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
