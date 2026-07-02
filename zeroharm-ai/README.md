# ZeroHarm AI

ZeroHarm AI is a hackathon MVP for ET AI Hackathon 2026 Problem Statement 1: AI-Powered Industrial Safety Intelligence for Zero-Harm Operations.

Current status: Initial setup only. The project contains a runnable frontend placeholder, a minimal FastAPI backend, starter data files, and planning docs.

## Tech Stack

- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: Python, FastAPI, Uvicorn
- Data: Mock JSON starter files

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

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000` by default.

## Next Planned Features

- Mock industrial sensor ingestion
- Compound safety risk scoring
- Plant zone heatmap visualization
- Permit and work order intelligence
- Emergency response playbook assistant
- Demo-ready synthetic scenarios
