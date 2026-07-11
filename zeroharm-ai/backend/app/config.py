import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
TRAINING_DIR = DATA_DIR / "training"
ARTIFACT_DIR = PROJECT_ROOT / "backend" / "artifacts"
MODEL_ARTIFACT = ARTIFACT_DIR / "risk_model.json"
INCIDENT_MODEL_ARTIFACT = ARTIFACT_DIR / "incident_intelligence_model.json"
CCTV_MODEL_ARTIFACT = ARTIFACT_DIR / "cctv_emergency_model.json"
GEOSPATIAL_MODEL_ARTIFACT = ARTIFACT_DIR / "geospatial_safety_model.json"
EQUIPMENT_MODEL_ARTIFACT = ARTIFACT_DIR / "equipment_anomaly_model.json"
EQUIPMENT_TIMESERIES_MODEL_ARTIFACT = ARTIFACT_DIR / "equipment_timeseries_model.json"
KAGGLE_INCIDENT_CSV = (
    TRAINING_DIR
    / "kaggle"
    / "IHMStefanini_industrial_safety_and_health_database_with_accidents_description.csv"
)
CCTV_DATASET_DIR = TRAINING_DIR / "cctv_fire_smoke" / "CCTV_Fire_Smoke_Emergency_Detection_Dataset"
CCTV_DATA_YAML = CCTV_DATASET_DIR / "data.yaml"
CCTV_CORRECTED_YAML = CCTV_DATASET_DIR / "zeroharm_data.yaml"
CCTV_RUN_DIR = PROJECT_ROOT / "backend" / "runs" / "cctv" / "fire_smoke_yolov8n"
CCTV_BEST_WEIGHTS = CCTV_RUN_DIR / "weights" / "best.pt"
CCTV_RESULTS_CSV = CCTV_RUN_DIR / "results.csv"
EQUIPMENT_ANOMALY_CSV = TRAINING_DIR / "equipment_anomaly" / "equipment_anomaly_data.csv"
EQUIPMENT_HISTORY_CSV = TRAINING_DIR / "equipment_history" / "equipment_history.csv"
AI4I_DATASET_ZIP = TRAINING_DIR / "ai4i" / "ai4i+2020+predictive+maintenance+dataset.zip"
AI4I_MODEL_ARTIFACT = ARTIFACT_DIR / "ai4i_predictive_maintenance_model.joblib"
AI4I_METRICS_ARTIFACT = ARTIFACT_DIR / "ai4i_predictive_maintenance_metrics.json"
CMAPSS_DATASET_ZIP = TRAINING_DIR / "cmapss" / "CMAPSSData.zip"
CMAPSS_MODEL_ARTIFACT = ARTIFACT_DIR / "cmapss_rul_model.joblib"
CMAPSS_METRICS_ARTIFACT = ARTIFACT_DIR / "cmapss_rul_metrics.json"

APP_NAME = "ZeroHarm AI"
APP_VERSION = "0.2.0"
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001",
    ).split(",")
    if origin.strip()
]
