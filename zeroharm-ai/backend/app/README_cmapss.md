# CMAPSS Remaining Useful Life Practice Module

This module uses the NASA CMAPSS turbofan engine degradation dataset as a real-data practice module for ZeroHarm AI predictive maintenance.

CMAPSS is useful because it provides multivariate equipment time-series degradation data. The model predicts Remaining Useful Life (RUL) in cycles, which helps maintenance teams plan inspections, derating, shutdowns, and spare readiness before failure risk becomes operationally unsafe.

## AI4I vs CMAPSS

AI4I is a machine failure classification task: it predicts whether a machine is likely to fail.

CMAPSS is a regression task: it estimates how many operating cycles remain before end-of-life. It does not directly predict safety risk, but low RUL can drive safety controls because degraded assets are more likely to create process instability, emergency maintenance, permit conflicts, or production interruptions.

## Dataset Location

```text
data/training/cmapss/CMAPSSData.zip
```

The default training file is:

```text
train_FD001.txt
```

The zip also contains FD002, FD003, FD004 train/test files, RUL files, a readme, and the damage propagation PDF. The first backend version trains on FD001 by default.

## Columns

Each row has 26 columns:

```text
unit_number
time_in_cycles
operational_setting_1
operational_setting_2
operational_setting_3
sensor_1 ... sensor_21
```

The model uses:

```text
time_in_cycles
operational_setting_1
operational_setting_2
operational_setting_3
sensor_1 ... sensor_21
```

It does not use `unit_number` as a predictive feature.

## Target Creation

For each `unit_number`, the loader finds the maximum cycle for that unit.

```text
rul = max_cycle_for_unit - current time_in_cycles
capped_rul = min(rul, 125)
```

The model trains on `capped_rul` to keep extreme long-life values from dominating the regression task.

## Train

```bash
curl -X POST http://127.0.0.1:8000/api/cmapss/train
```

This trains:

```text
RandomForestRegressor
GradientBoostingRegressor
```

The best model is selected by lowest RMSE, then MAE, then highest R2. Artifacts are written to:

```text
backend/artifacts/cmapss_rul_model.joblib
backend/artifacts/cmapss_rul_metrics.json
```

## Status

```bash
curl http://127.0.0.1:8000/api/cmapss/status
```

## Predict

```bash
curl -X POST http://127.0.0.1:8000/api/cmapss/predict \
  -H "Content-Type: application/json" \
  -d '{
    "time_in_cycles": 120,
    "operational_setting_1": 0.0023,
    "operational_setting_2": 0.0003,
    "operational_setting_3": 100.0,
    "sensor_1": 518.67,
    "sensor_2": 642.35,
    "sensor_3": 1587.45,
    "sensor_4": 1400.21,
    "sensor_5": 14.62,
    "sensor_6": 21.61,
    "sensor_7": 553.90,
    "sensor_8": 2388.05,
    "sensor_9": 9062.20,
    "sensor_10": 1.30,
    "sensor_11": 47.50,
    "sensor_12": 521.80,
    "sensor_13": 2388.10,
    "sensor_14": 8138.62,
    "sensor_15": 8.42,
    "sensor_16": 0.03,
    "sensor_17": 392.0,
    "sensor_18": 2388.0,
    "sensor_19": 100.0,
    "sensor_20": 38.80,
    "sensor_21": 23.3552
  }'
```

Example response:

```json
{
  "estimated_rul_cycles": 42.5,
  "rul_risk_level": "HIGH",
  "failure_probability_proxy": 0.66,
  "recommended_action": "Plan maintenance soon and increase monitoring frequency.",
  "model": "cmapss_rul"
}
```
