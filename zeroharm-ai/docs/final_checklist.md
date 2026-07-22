# Final Submission Checklist

## Backend

- [ ] FastAPI import OK.
- [ ] Backend starts.
- [ ] `/api/health/final-demo` OK.
- [ ] `/api/demo/final?scada_mode=trained&anomaly_only=true&domain=energy` OK.
- [ ] `/api/domain-assistant/status` OK.
- [ ] `/api/operations/zone-context/ZONE_B` OK.

## Frontend

- [ ] `npm install` works.
- [ ] `npx tsc --noEmit --incremental false` passes.
- [ ] `npm run dev` works.
- [ ] Dashboard loads.
- [ ] Domain Assistant page loads.

## Git

- [ ] No large raw data tracked.
- [ ] No model `.pkl` tracked.
- [ ] No `.pt` model tracked.
- [ ] No `.parquet` data tracked.
- [ ] No `.pip-cache` tracked.
- [ ] `.gitignore` protects generated data/model artifacts.
- [ ] README commands tested.

## Demo

- [ ] Score is about `0.96`.
- [ ] Severity is `critical`.
- [ ] Fire is `false`.
- [ ] Smoke is `false`.
- [ ] Message is `no_visible_fire_or_smoke_yet`.
- [ ] Operational data notice is visible.
- [ ] Domain mode is visible.
- [ ] Recommended actions are visible.

