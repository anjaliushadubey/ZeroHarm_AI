# SafeTwin AI Final Architecture

## 1. Problem

Industrial plants already have SCADA screens, CCTV feeds, permit-to-work systems, maintenance logs, shift handovers, and incident records. The problem is that these systems are siloed. A normal alarm often triggers only after one signal crosses a fixed threshold, while real accidents usually emerge from combinations of weak signals.

Example: gas is rising but still below threshold, hot work is active nearby, ventilation health is degraded, workers are present, and a shift note mentions gas smell. A threshold-only dashboard may still look normal.

## 2. Solution

SafeTwin AI is a compound-risk intelligence layer for zero-harm operations. It fuses live signals, operational records, predictive maintenance, incident history, and domain-specific safety knowledge into one zone-level decision with explanation and recommended action.

Core idea:

> SafeTwin AI catches compound weak signals before they become threshold alarms.

## 3. Architecture

```text
Data Sources
  -> Agent Layer
  -> Operational Context Layer
  -> Incident + Domain Knowledge Layer
  -> Compound Risk Engine
  -> Explanation + Recommended Actions
  -> Dashboard + Assistant
```

## 4. Agent Layer

- SCADA Process Agent: Tennessee Eastman Process trained anomaly/fault signal.
- Gas Sensor Agent: gas-pattern learning plus plant-specific CO/LEL/O2 demo stream.
- CCTV PPE Agent: worker/PPE evidence.
- Fire/Smoke Agent: optional emergency vision channel; final demo keeps it clear.
- Equipment Anomaly Agent: equipment fault signal.
- Chemical Process Agent: reactor fault and time-to-fault signal.
- Asset Health Agent: C-MAPSS RUL and AI4I failure/failure-mode intelligence.
- Incident Pattern Agent: similar accident retrieval and prevention context.
- Operational Data Layer: synthetic but schema-compatible PTW, shift, worker, equipment, maintenance, and zone records with upload support.
- Domain-Aware Safety Assistant: defense, energy, food, manufacturing, mining, and chemical_other modes.
- Compound Risk Engine: deterministic fusion and explanation layer.

## 5. Final Demo

Scenario: Zone B Coke Oven Compound Risk.

Signals:

- SCADA process anomaly is detected.
- CO and LEL gas are rising but below alarm thresholds.
- Hot work permit `PTW-1029` is active.
- FAN-22 ventilation asset health is degraded.
- Workers are present in Zone B.
- CCTV/PPE evidence supports worker exposure.
- Shift handover note mentions gas smell.
- Historical incident intelligence shows high-potential patterns.
- Energy/oil-gas domain mode adds hot-work, gas-testing, ignition-control, and ventilation context.
- Fire and smoke remain clear: `no_visible_fire_or_smoke_yet`.

Decision:

- Compound risk score: about `0.96`.
- Severity: `critical`.
- Action: pause permit, evacuate Zone B, inspect FAN-22, verify gas testing/ventilation, and preserve evidence.

## 6. Deployment Honesty

- Real public datasets are used where public data exists: SCADA/process, gas sensing, CCTV/PPE, equipment anomaly, chemical process, asset health, and incident intelligence.
- Proprietary plant operational records are synthetic for the demo but realistic and schema-compatible.
- Real users can replace synthetic operational records through CSV/JSON uploads and column mapping.
- Domain documents come from a public official/source manifest, optional web fetching, incident intelligence, and user uploads.
- The domain assistant is decision support and does not replace certified safety officers or local legal requirements.

