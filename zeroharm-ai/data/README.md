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
