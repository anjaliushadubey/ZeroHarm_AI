from pydantic import BaseModel, Field


class StatusResponse(BaseModel):
    project: str
    version: str
    message: str
    status: str


class RiskAlert(BaseModel):
    alert_id: str
    zone_id: str
    zone_name: str
    severity: str
    risk_score: int = Field(ge=0, le=100)
    title: str
    factors: list[str]
    recommended_actions: list[str]


class HeatmapZone(BaseModel):
    zone_id: str
    name: str
    hazard_class: str
    risk_score: int = Field(ge=0, le=100)
    active_workers: int
    active_permits: int
    sensor_count: int
    status: str


class TrainingStatus(BaseModel):
    trained: bool
    artifact_path: str
    source_records: int = 0
    message: str


class IncidentAnalysisRequest(BaseModel):
    description: str = Field(min_length=10)
    industry_sector: str | None = None
    employee_type: str | None = None


class IncidentPrediction(BaseModel):
    predicted_critical_risk: str
    critical_risk_confidence: float = Field(ge=0, le=1)
    predicted_potential_level: str
    potential_level_confidence: float = Field(ge=0, le=1)
    recommended_controls: list[str]
    similar_incidents: list[dict[str, str]]


class IncidentModelStatus(BaseModel):
    trained: bool
    artifact_path: str
    source_records: int = 0
    accuracy: dict[str, float] = {}
    message: str


class CctvModelStatus(BaseModel):
    trained: bool
    artifact_path: str
    image_count: int = 0
    label_count: int = 0
    classes: dict[str, int] = {}
    detector_trained: bool = False
    best_weights_path: str | None = None
    metrics: dict[str, float] = {}
    message: str


class GeospatialModelStatus(BaseModel):
    trained: bool
    artifact_path: str
    zone_count: int = 0
    layer_count: int = 0
    message: str


class EquipmentModelStatus(BaseModel):
    trained: bool
    artifact_path: str
    source_records: int = 0
    accuracy: float | None = None
    recall_faulty: float | None = None
    message: str


class EquipmentAnomalyRequest(BaseModel):
    temperature: float
    pressure: float
    vibration: float
    humidity: float
    equipment: str
    location: str


class EquipmentAnomalyPrediction(BaseModel):
    faulty_probability: float = Field(ge=0, le=1)
    predicted_faulty: bool
    risk_level: str
    drivers: list[str]
    recommended_actions: list[str]


class EquipmentTimeseriesModelStatus(BaseModel):
    trained: bool
    artifact_path: str
    source_records: int = 0
    training_windows: int = 0
    accuracy: float | None = None
    recall_failure: float | None = None
    horizon_hours: int = 24
    message: str


class EquipmentHistoryReading(BaseModel):
    timestamp: str | None = None
    temperature: float
    pressure: float
    vibration: float
    humidity: float


class EquipmentTimeseriesRequest(BaseModel):
    equipment_id: str
    equipment: str
    location: str
    readings: list[EquipmentHistoryReading] = Field(min_length=3)


class EquipmentTimeseriesPrediction(BaseModel):
    failure_probability: float = Field(ge=0, le=1)
    predicted_failure_within_horizon: bool
    horizon_hours: int
    risk_level: str
    trend_drivers: list[str]
    recommended_actions: list[str]


class AI4IPredictiveMaintenanceRequest(BaseModel):
    type: str = Field(alias="Type")
    air_temperature_k: float = Field(alias="Air temperature [K]")
    process_temperature_k: float = Field(alias="Process temperature [K]")
    rotational_speed_rpm: float = Field(alias="Rotational speed [rpm]")
    torque_nm: float = Field(alias="Torque [Nm]")
    tool_wear_min: float = Field(alias="Tool wear [min]")


class AI4IPredictiveMaintenancePrediction(BaseModel):
    failure_probability: float = Field(ge=0, le=1)
    risk_level: str
    prediction: int
    recommended_action: str
    model: str


class AI4IModelStatus(BaseModel):
    trained: bool
    artifact_path: str
    metrics_path: str
    metrics: dict | None


class CMAPSSRULRequest(BaseModel):
    time_in_cycles: float
    operational_setting_1: float
    operational_setting_2: float
    operational_setting_3: float
    sensor_1: float
    sensor_2: float
    sensor_3: float
    sensor_4: float
    sensor_5: float
    sensor_6: float
    sensor_7: float
    sensor_8: float
    sensor_9: float
    sensor_10: float
    sensor_11: float
    sensor_12: float
    sensor_13: float
    sensor_14: float
    sensor_15: float
    sensor_16: float
    sensor_17: float
    sensor_18: float
    sensor_19: float
    sensor_20: float
    sensor_21: float


class CMAPSSRULPrediction(BaseModel):
    estimated_rul_cycles: float
    rul_risk_level: str
    failure_probability_proxy: float = Field(ge=0, le=1)
    recommended_action: str
    model: str


class CMAPSSModelStatus(BaseModel):
    trained: bool
    artifact_path: str
    metrics_path: str
    metrics: dict | None


class IngestionRequest(BaseModel):
    mode: str = Field(default="append", pattern="^(append|replace)$")
    records: list[dict] = Field(min_length=1)


class IngestionResponse(BaseModel):
    stream: str
    mode: str
    accepted_records: int
    total_records: int
    target_file: str
