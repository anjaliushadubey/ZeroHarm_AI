# Domain Assistant Source Audit

## Summary

- Total chunks indexed: `433`.
- Domains indexed: `chemical_other`, `defense`, `energy`, `food`, `manufacturing`, `mining`.
- Internet fetch report: not present.
- Internet fetch availability during this run: skipped/not verified.

## Chunks Per Domain

| Domain | Chunks |
|---|---:|
| chemical_other | 30 |
| defense | 6 |
| energy | 17 |
| food | 9 |
| manufacturing | 116 |
| mining | 255 |

## Source Types Used

| Source Type | Chunks | Notes |
|---|---:|---|
| html_page | 34 | Official/public source manifest entries, not fetched full-text pages in this run. |
| investigation_index | 6 | CSB investigation manifest entries, not fetched full investigation pages in this run. |
| official_directory | 2 | NIOSH/MSHA-style public directory manifest entries. |
| incident_dataset | 391 | Existing Industrial Safety accident dataset chunks. |

## Trust Levels

| Trust Level | Chunks |
|---|---:|
| official_government | 36 |
| official_investigation | 6 |
| historical_incident_dataset | 391 |

## Official Source Fetch Status

No `data/domain_knowledge/reports/source_fetch_report.json` file was found during final audit, so official web fetching was skipped or not available in this run.

The assistant supports official-source ingestion through the source manifest and currently uses catalog/incident fallback knowledge for demo. It should not be described as fully grounded in fetched official documents unless `scripts/ingest_domain_knowledge.py --fetch-sources` is run successfully and the fetch report confirms fetched pages.

## Limitations

- Some chunks with official source URLs are manifest-derived citations, not fetched full-text source pages.
- Historical incident chunks are supporting intelligence and should not be treated as regulatory text.
- Uploaded disaster seed list was not present during audit.
- The assistant is decision support only and does not replace certified safety officers or local legal requirements.

