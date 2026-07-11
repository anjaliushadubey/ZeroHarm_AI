# Real-Life Platform Setup

ZeroHarm AI is now structured around live operational ingestion, model registry status, readiness checks, and API-backed dashboard rendering.

## Runtime Services

- Backend API: FastAPI on `http://127.0.0.1:8000`
- Frontend dashboard: Next.js on `http://localhost:3000`
- Model artifacts: `backend/artifacts/`
- Local training datasets: `data/training/`

## Ingestion Streams

Use `POST /api/ingest/{stream}` with:

```json
{
  "mode": "append",
  "records": []
}
```

Supported streams:

- `sensors`
- `permits`
- `workers`
- `equipment_status`
- `shift_logs`
- `incident_reports`
- `plant_zones`
- `safety_events`
- `equipment_history`

Use `mode: "replace"` for a full snapshot reload.

## Readiness

Use:

```text
GET /api/ops/readiness
GET /api/data/quality
GET /api/models/registry
```

These endpoints show whether data contracts are valid, required models are trained, and the platform is ready for demo or field trial use.

## Real Equipment History

For production predictive maintenance, provide:

```text
data/training/equipment_history/equipment_history.csv
```

Schema:

```text
timestamp,equipment_id,equipment,location,temperature,pressure,vibration,humidity,failure_within_24h
```

## Frontend API Configuration

Create `frontend/.env.local`:

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

The dashboard fetches live backend data and falls back to a safe static view if the backend is offline.
