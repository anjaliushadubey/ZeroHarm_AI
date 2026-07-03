from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
TRAINING_DIR = DATA_DIR / "training"
ARTIFACT_DIR = PROJECT_ROOT / "backend" / "artifacts"
MODEL_ARTIFACT = ARTIFACT_DIR / "risk_model.json"

APP_NAME = "ZeroHarm AI"
APP_VERSION = "0.2.0"
