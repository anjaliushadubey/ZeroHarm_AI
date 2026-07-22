# 3-Minute Demo Script

## 0:00-0:20 Problem

Industrial plants already have SCADA alarms, CCTV, permit systems, maintenance tools, shift logs, and incident reports. The problem is that these systems work in silos. Many serious incidents begin before a single threshold alarm fires.

## 0:20-0:50 Platform Overview

SafeTwin AI is a compound-risk intelligence layer. It fuses SCADA, gas trends, CCTV/PPE, permits, maintenance, asset health, shift notes, historical incidents, operational context, and industry-specific domain knowledge into one explainable zone-level decision.

The key line is simple: SafeTwin AI catches compound weak signals before they become threshold alarms.

## 0:50-1:50 Final Coke Oven Demo

Now I run the final Coke Oven demo for Zone B.

The system shows a critical risk score around `0.96`. Notice that this is preventive: fire is false, smoke is false, and the message says `no_visible_fire_or_smoke_yet`.

The live evidence is:

- SCADA process anomaly from the trained TEP baseline.
- CO and LEL gas are rising but still below threshold.
- Hot work permit `PTW-1029` is active.
- FAN-22 ventilation health is degraded.
- Workers are present in the zone.
- CCTV/PPE evidence supports worker exposure.
- Shift handover mentions gas smell near the coke oven battery.
- Historical incident intelligence finds similar high-potential patterns.

A threshold-only SCADA dashboard may not escalate yet because the gas values are still below hard limits. SafeTwin escalates because the combination is dangerous.

## 1:50-2:30 Evidence And Domain Assistant

The Domain Assistant is set to energy/oil-gas mode. It adds domain context around hot work, gas testing, ignition control, pressure systems, ventilation, isolation, and evacuation.

The incident intelligence card shows similar historical accident patterns and prevention priorities. The operational data card is honest: permit, shift, worker, and plant-layout records are synthetic demo records because real plant operational records are proprietary, but they are schema-compatible and replaceable through CSV/JSON uploads.

## 2:30-2:50 Business Impact

SafeTwin AI helps safety teams reduce false negatives, pause unsafe permits earlier, connect maintenance risk to live exposure, and generate evidence-backed prevention actions before visible emergency conditions appear.

## 2:50-3:00 Closing

SafeTwin AI is not another dashboard. It is a real-time industrial safety intelligence layer for zero-harm operations, designed to catch compound risk before it becomes an accident.

