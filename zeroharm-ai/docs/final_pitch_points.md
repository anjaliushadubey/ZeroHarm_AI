# Final Pitch Points

## One-Line Pitch

SafeTwin AI catches compound weak signals before they become threshold alarms.

## Problem

Industrial safety data is fragmented across SCADA, CCTV, permits, maintenance, shift logs, worker movement, and incident reports. Existing dashboards usually show each signal separately and often escalate only after a threshold is crossed.

## Why Existing SCADA/PPE Dashboards Fail

- SCADA alarms focus on individual thresholds.
- PPE dashboards detect unsafe acts but do not understand plant context.
- Permit systems do not continuously reason over live gas, workers, and equipment health.
- Maintenance tools predict faults but rarely connect them to active work and exposure.
- Incident reports are not used in real time during operations.

## Why SafeTwin AI Is Different

SafeTwin AI fuses weak signals into one explainable zone-level risk decision. It can escalate when gas is still below threshold because the surrounding context is dangerous.

## Technical Innovation

- Multi-agent evidence layer across SCADA, gas, CCTV, equipment, chemical process, asset health, incidents, operations, and domains.
- Deterministic compound-risk rules to avoid demo-only black-box behavior.
- Trained public-data agents where data exists.
- Honest operational-data layer for proprietary plant records.
- Domain-aware assistant for industry-specific reasoning.

## Datasets Used

- Tennessee Eastman Process: SCADA/process anomaly.
- UCI Gas Sensor Array Drift: gas-pattern learning.
- Construction-PPE: CCTV/PPE signal.
- Industrial Safety accident archive: incident retrieval and supporting classifiers.
- Fire/smoke CCTV dataset: optional emergency vision channel.
- Equipment anomaly dataset: equipment fault signal.
- Chemical process time-series: process fault and time-to-fault.
- NASA C-MAPSS: remaining useful life.
- AI4I 2020: machine failure and failure modes.
- Synthetic operational data: PTW, shift logs, workers, zones, equipment registry, maintenance work orders.

## Domain-Aware Assistant

Supports defense, energy, food, manufacturing, mining, and chemical_other modes. It uses a public source manifest, fallback catalog, incident context, optional user uploads, and live SafeTwin risk context.

## Operational Data Layer

Permit-to-work, shift handover, worker location, plant layout, equipment registry, and work orders are usually proprietary. SafeTwin uses synthetic schema-compatible records for demo and supports real CSV/JSON replacement.

## Final Demo Story

Zone B has SCADA anomaly, CO/LEL rising below threshold, hot work active, FAN-22 degraded, workers present, PPE issue, gas-smell shift note, and historical/domain patterns. SafeTwin marks the zone critical before visible fire or smoke appears.

## Business Impact

- Earlier intervention before threshold alarms.
- Better permit governance.
- Reduced false negatives from siloed monitoring.
- Explainable safety actions for operators and safety officers.
- Faster incident-prevention reporting.

## Scalability

The upload/template layer can be replaced with SAP PM, Maximo, EHS, SCADA historians, access-control systems, indoor location systems, and plant DCS/IoT streams.

## Limitations

- Operational records are synthetic for demo.
- Some domain sources are configured through a manifest and require fetch/upload for full-text grounding.
- Some classifiers are supporting intelligence, not final decision-makers.
- Final safety decisions must be verified by certified plant safety personnel.

## Future Scope

- Real historian integration.
- Live permit-system integration.
- Role-based alerting.
- Full document RAG over site standards.
- Mobile evacuation workflow.

