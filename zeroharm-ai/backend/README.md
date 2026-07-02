# ZeroHarm AI Backend

Minimal FastAPI backend for the ZeroHarm AI hackathon MVP.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Endpoints

- `GET /health` returns `{"status": "ok"}`
- `GET /api/status` returns basic project information
