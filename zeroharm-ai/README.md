# ZeroHarm AI

ZeroHarm AI is a hackathon MVP for ET AI Hackathon 2026 Problem Statement 1: AI-Powered Industrial Safety Intelligence for Zero-Harm Operations.

Current status: Trainable MVP platform foundation. The project contains a runnable frontend dashboard, a FastAPI backend, synthetic plant data shaped for real-world ingestion, and a baseline model training flow.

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

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000` by default.

## Train With Real Data

Replace the files in `data/` with real plant exports using the same field names. Add labeled historical conditions to `data/training/safety_events.json`, then run the backend and call:

```bash
curl -X POST http://127.0.0.1:8000/api/training/train
```

This writes `backend/artifacts/risk_model.json`, which the compound risk engine uses for thresholds and feature weights.

## Next Planned Features

- File upload and streaming ingestion endpoints
- Database or lakehouse storage for historical records
- Supervised incident and near-miss prediction model
- RAG over incident reports, OISD guidance, Factory Act, and DGMS standards
- CCTV analytics integration for unsafe acts and worker exposure
- Demo-ready synthetic scenarios
