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

## Training Real Data

Replace the JSON files in `../data/` with real site exports that preserve the documented field names. Add labeled historical operating conditions to `../data/training/safety_events.json`, then call:

```bash
curl -X POST http://127.0.0.1:8000/api/training/train
```

The trainer writes `artifacts/risk_model.json`. This is a lightweight baseline artifact designed for the hackathon MVP; it can later be replaced with a supervised ML model.
