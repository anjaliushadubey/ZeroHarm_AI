# Equipment History Training Data

Place real timestamped equipment history here:

```text
data/training/equipment_history/equipment_history.csv
```

Required columns:

```text
timestamp,equipment_id,equipment,location,temperature,pressure,vibration,humidity,failure_within_24h
```

If this file is missing, the backend creates a deterministic demo history from `data/training/equipment_anomaly/equipment_anomaly_data.csv`. That is useful for MVP demonstration, but real deployment should use actual asset timelines.
