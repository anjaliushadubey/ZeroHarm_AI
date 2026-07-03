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

## Production Path

- Replace JSON files with streaming connectors or scheduled ETL jobs.
- Add a database or lakehouse for historical retention.
- Replace the baseline trainer with supervised models once enough labeled data is available.
- Add RAG over incident reports, OISD guidance, Factory Act requirements, and DGMS standards.
- Add CCTV/video analytics as a separate inference service feeding worker exposure and unsafe-condition events.
