# Domain Assistant

The Domain-Aware Safety Assistant adds industry context for:

- defense
- energy
- food
- manufacturing
- mining
- chemical_other

It uses a public/official source manifest, optional web fetching, uploaded user documents, the existing incident dataset, and a built-in SafeTwin fallback catalog. Network access is optional; the assistant can answer from the manifest and catalog until official documents are fetched locally.

Useful commands:

```powershell
python scripts\ingest_domain_knowledge.py --all --parse-disasters --build-index
python scripts\ingest_domain_knowledge.py --domain energy --fetch-sources --build-index
```

