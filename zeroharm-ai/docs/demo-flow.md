# Demo Flow

1. Open the ZeroHarm AI dashboard and show the plant-wide risk posture.
2. Highlight the compound alert in Coke Oven Battery 4 where gas, pressure, hot work, maintenance, worker exposure, handover, and incident history overlap.
3. Inspect the heatmap to show which zones have the highest operational risk.
4. Review permit intelligence and show the recommendation to pause high-risk simultaneous operations.
5. Open the emergency response section and walk through the first ten minutes of coordinated action.
6. Call `POST /api/training/train` to show how real labeled site data creates a model artifact.
7. Call `POST /api/incidents/analyze` with a new incident narrative to show critical-risk prediction, potential severity, similar cases, and prevention controls.
8. Show the trained YOLO fire/smoke detector metrics and sample inference output.
9. Call `POST /api/geospatial/train` and show how plant zones become risk-ranked geospatial layers.
10. Call `POST /api/equipment/predict` to show equipment fault probability and maintenance actions.
11. Call `POST /api/equipment/timeseries/predict` to show 24-hour failure risk from a rising sensor trend.
12. Explain the production path: live connectors, historical store, supervised model, RAG compliance layer, and CCTV analytics.
