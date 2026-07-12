# Domain-Aware Safety Assistant

SafeTwin AI supports domain-specific safety reasoning for:

- defense
- energy
- food
- manufacturing
- mining
- chemical_other

The assistant combines a built-in hazard catalog, a public/official source manifest, the existing incident intelligence layer, optional uploaded plant documents, and current Zone B risk context.

Important behavior:

- It works without internet using the fallback catalog and existing incident data.
- Official/public web fetching is optional and writes local fetched pages under ignored `data/domain_knowledge/raw/web/`.
- Uploaded documents are treated as user-provided context and are not overclaimed as official.
- Domain context enriches final demo evidence and recommendations without changing the established `0.96` compound risk score.

Useful commands:

```powershell
python scripts\ingest_domain_knowledge.py --all --parse-disasters --build-index
python scripts\ingest_domain_knowledge.py --domain energy --fetch-sources --build-index
curl.exe http://127.0.0.1:8000/api/domain-assistant/status
curl.exe "http://127.0.0.1:8000/api/demo/final?scada_mode=trained&anomaly_only=true&domain=energy"
```

