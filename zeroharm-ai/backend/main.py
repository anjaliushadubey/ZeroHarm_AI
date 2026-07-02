from fastapi import FastAPI

app = FastAPI(
    title="ZeroHarm AI API",
    description="Starter API for the ZeroHarm AI hackathon MVP.",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/status")
def status() -> dict[str, str]:
    return {
        "project": "ZeroHarm AI",
        "message": "Backend starter API is running.",
        "status": "initial_setup",
    }
