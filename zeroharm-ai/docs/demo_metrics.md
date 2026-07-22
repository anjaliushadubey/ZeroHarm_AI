# SafeTwin AI Demo Metrics

## Final Demo Metrics

| Metric | Value |
|---|---:|
| TEP SCADA fault-free baseline rows | 80,000 |
| TEP fault-classifier training rows | 100,000 |
| TEP SCADA features | 52 |
| TEP fault classes | 20 |
| TEP fault classifier accuracy | 0.7595 |
| Industrial accident descriptions | 425 |
| Critical-risk classifier accuracy | 0.7570 |
| Potential-level classifier accuracy | 0.4579, supporting only |
| Equipment anomaly rows | 7,672 |
| Equipment anomaly accuracy | 0.9831 |
| Equipment faulty recall | 0.8497 |
| Chemical process rows | 777,600 |
| Chemical fault classifier accuracy | 0.9975 |
| Chemical time-to-fault MAE | 3.87 minutes |
| AI4I rows | 10,000 |
| AI4I failure recall | 0.4412, supporting only |
| C-MAPSS FD001 train rows | 16,504 |
| C-MAPSS RUL MAE | 10.8623 cycles |
| Final compound risk score | about 0.96 |
| Final severity | critical |
| Fire/smoke state | no visible fire/smoke yet |

Key proof: a threshold-only system would not escalate because gas readings are below hard alarm thresholds and no fire/smoke is visible. SafeTwin AI escalates because the combined context is dangerous.

## Industrial Safety Incident Intelligence

- Industrial Safety and Health Analytics accident archive loaded from `data/raw/incidents/archive.zip`.
- `425` accident descriptions were loaded from the dataset with accident narratives.
- Accident Level and Potential Accident Level are used for supporting risk learning.
- Critical Risk categories are used for the supporting critical-risk classifier.
- TF-IDF incident retrieval supports explainable prevention reasoning by returning similar historical accident cases.
- Final Coke Oven demo includes similar incident evidence alongside SCADA, gas, permit, maintenance, CCTV/PPE, worker-location, and shift-log signals.

The incident classifier is used as supporting intelligence, while final safety decision is made by compound risk rules.

## Optional Agent Evidence

- Fire/smoke dataset: prepared from `archive (3).zip` with corrected `fire` and `smoke` labels. Prepared split contains `192` train images and `48` validation images. The main final demo keeps this channel clear with `fire_detected=false` and `smoke_detected=false`.
- Equipment anomaly dataset: loaded from `archive (2).zip` with `7,672` rows and a `6,905` normal / `767` faulty split. The trained Random Forest equipment model reached accuracy `0.9831` and faulty recall `0.8497`. In the final Zone B scenario, FAN-22 contributes a high ventilation/degradation risk signal.
- Chemical process time-series dataset: loaded from `archive (1).zip` with `777,600` rows across `6` reactors and fault classes `0-4`. The trained chemical fault classifier reached accuracy `0.9975`; the trained time-to-fault regressor reached MAE `3.87` minutes. In the final Zone B scenario, it contributes a process instability signal before visible emergency conditions.
- Geospatial notebook: treated as a reference only. SafeTwin uses plant-zone data and generated GeoJSON overlays from this repo for the heatmap.

## Final Demo Framing

The winning demo remains preventive:

- Operational plant records are synthetic but realistic and schema-compatible.
- Rising CO and LEL remain below threshold but trend upward.
- Hot work permit and worker exposure are present in the same zone.
- Ventilation equipment is degraded.
- FAN-22 asset health intelligence predicts low remaining useful life, high machine failure probability, and likely HDF/OSF failure modes.
- SCADA/chemical process signals add process-risk context.
- Fire/smoke remains clear, so the system intervenes before a visible emergency.

## Asset Health Intelligence

- C-MAPSS datasets FD001-FD004 are available and loaded under the Asset Health pipeline.
- C-MAPSS is used for Remaining Useful Life prediction. FD001 local training used `16,504` train rows and produced MAE `10.8623` cycles and RMSE `16.0292` cycles.
- AI4I 2020 is used for machine failure and failure-mode prediction.
- AI4I rows: `10,000`.
- AI4I machine failure minority count: `339`.
- AI4I failure modes: `TWF`, `HDF`, `PWF`, `OSF`, `RNF`.
- AI4I local binary classifier metrics: accuracy `0.9795`, failure recall `0.4412`, precision `0.9091`, F1 `0.5941`.
- Asset Health Agent outputs predicted RUL, failure probability, predicted failure modes, and maintenance risk.
- Final FAN-22 signal: predicted RUL `42` cycles, failure probability `0.82`, failure modes `HDF` and `OSF`, maintenance risk score `0.86`, severity `high`.
- Final safety decision is still made by the compound risk engine, not by the asset model alone.

## Operational Data Layer

- Public/real datasets are used for SCADA, gas, CCTV/PPE, fire/smoke, equipment anomaly, chemical process, asset health, and incident intelligence.
- Operational plant records are proprietary in real plants, so the demo uses realistic synthetic records.
- Generated demo operations include at least `5` zones, `20` permit-to-work records, `50` shift logs, `100` worker location records, `30` equipment registry records, and `40` maintenance work orders.
- Zone B final context includes active permit `PTW-1029`, FAN-22 work order `WO-7781`, two workers present, gas-smell shift note, and Coke Oven Battery Area metadata.
- The platform is designed for real plant deployment through CSV/JSON uploads or future integration with SAP PM, Maximo, EHS, SCADA historians, and access-control systems.
- The demo proves the intelligence layer, while the ingestion layer allows real users to replace demo records.
