# Data Contracts

The current data folder contains synthetic records shaped like real industrial safety data. Replace these files with site exports or ingestion outputs as the platform matures.

## Operational Files

- `sensors.json`: latest IoT/SCADA measurements with `sensor_id`, `zone_id`, `type`, `value`, `unit`, `status`, and `timestamp`
- `permits.json`: permit-to-work records with `permit_id`, `permit_type`, `zone_id`, `equipment_id`, `status`, validity window, and controls
- `workers.json`: worker or badge location snapshots with `worker_id`, role, `zone_id`, shift, PPE flag, and `last_seen`
- `equipment_status.json`: equipment process and maintenance state
- `shift_logs.json`: supervisor notes and handover risk
- `incident_reports.json`: historical incidents and near misses
- `plant_zones.json`: plant layout and hazard metadata

## Training File

`training/safety_events.json` is a labeled event dataset for the baseline trainer. Each row represents a historical operating condition and whether an incident or near miss occurred.

For real data, keep the same field names and add many more labeled records. The current trainer creates `backend/artifacts/risk_model.json`; future versions can replace this with a supervised ML model or streaming feature store.

`training/kaggle/IHMStefanini_industrial_safety_and_health_database_with_accidents_description.csv` is used for the Incident Pattern Intelligence model. It trains a text baseline that predicts:

- `Critical Risk`
- `Potential Accident Level`

The generated artifact is `backend/artifacts/incident_intelligence_model.json`.

`training/cctv_fire_smoke/` is used for the CCTV Emergency Detection module. The extracted image dataset is ignored by Git because it is large, but the backend can validate it locally and generate `backend/artifacts/cctv_emergency_model.json`.

The Kaggle geospatial notebook in Downloads is not copied into the repo because it is a tutorial, not a plant dataset. Its concepts are reflected in the backend geospatial trainer, which generates `backend/artifacts/geospatial_safety_model.json` from our plant-zone and operational data.

`training/equipment_anomaly/equipment_anomaly_data.csv` trains the Equipment Anomaly model. It contains temperature, pressure, vibration, humidity, equipment type, location, and the `faulty` target label. The generated artifact is `backend/artifacts/equipment_anomaly_model.json`.

`training/equipment_history/equipment_history.csv` is the real-life upgrade path for predictive maintenance. It should contain timestamped readings per `equipment_id` and a `failure_within_24h` label. The generated artifact is `backend/artifacts/equipment_timeseries_model.json`. If this file is missing, the trainer creates demo rolling histories from the equipment anomaly CSV.
