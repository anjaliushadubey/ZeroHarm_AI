# AI4I Predictive Maintenance Practice Module

This module uses the AI4I 2020 Predictive Maintenance Dataset as a real-data practice dataset for the ZeroHarm AI Equipment Intelligence area.

AI4I is useful for machine failure prediction because it contains machine operating conditions and a binary machine failure label. It is not a complete plant safety intelligence dataset because it does not include permits, workers, zones, shift logs, gas sensors, incident reports, SOPs, or emergency response outcomes.

## Dataset Location

```text
data/training/ai4i/ai4i+2020+predictive+maintenance+dataset.zip
```

The zip must contain:

```text
ai4i2020.csv
```

## Features Used

The model uses only:

```text
Type
Air temperature [K]
Process temperature [K]
Rotational speed [rpm]
Torque [Nm]
Tool wear [min]
```

The target is:

```text
Machine failure
```

## Leakage Columns Excluded

These columns are excluded:

```text
TWF
HDF
PWF
OSF
RNF
```

They are failure-type labels, so using them as inputs would leak the answer and create an unrealistically strong model.

The module also ignores:

```text
UDI
Product ID
```

## Train

```bash
curl -X POST http://127.0.0.1:8000/api/ai4i/train
```

This trains Logistic Regression and Random Forest pipelines, evaluates both, selects the best model mainly by failure recall and f1, then writes:

```text
backend/artifacts/ai4i_predictive_maintenance_model.joblib
backend/artifacts/ai4i_predictive_maintenance_metrics.json
```

## Status

```bash
curl http://127.0.0.1:8000/api/ai4i/status
```

## Predict

```bash
curl -X POST http://127.0.0.1:8000/api/ai4i/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Type": "M",
    "Air temperature [K]": 298.1,
    "Process temperature [K]": 308.6,
    "Rotational speed [rpm]": 1551,
    "Torque [Nm]": 42.8,
    "Tool wear [min]": 120
  }'
```

Example response:

```json
{
  "failure_probability": 0.73,
  "risk_level": "HIGH",
  "prediction": 1,
  "recommended_action": "Schedule urgent inspection and monitor temperature/torque/tool wear closely.",
  "model": "ai4i_predictive_maintenance"
}
```
