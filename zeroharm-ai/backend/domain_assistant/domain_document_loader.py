from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from domain_assistant.document_parser import fetched_document_from_source
from domain_assistant.domain_catalog import get_domain, list_domains
from domain_assistant.domain_disaster_parser import load_disaster_documents
from domain_assistant.source_manifest import load_manifest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INCIDENT_INDEX_PATH = PROJECT_ROOT / "data" / "processed" / "incidents" / "incident_index.csv"


def _retrieved_at() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def manifest_stub_documents() -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []
    for source in load_manifest():
        source_text = (
            f"{source.get('title')} is a configured public safety source for SafeTwin domain assistance. "
            f"Source type: {source.get('source_type')}. Trust level: {source.get('trust_level')}. "
            "Use it for citations and fetch the full page when network access is available."
        )
        for domain_id in source.get("domain_ids", []):
            if domain_id == "global":
                for domain in list_domains():
                    docs.append(_manifest_doc(source, domain["domain_id"], source_text))
            else:
                docs.append(_manifest_doc(source, domain_id, source_text))
    return docs


def _manifest_doc(source: dict[str, Any], domain_id: str, text: str) -> dict[str, Any]:
    domain = get_domain(domain_id)
    return {
        "doc_id": f"manifest-{source.get('source_id')}-{domain_id}",
        "domain_id": domain_id,
        "text": (
            f"{text} Relevant {domain['display_name']} hazards: {', '.join(domain.get('hazard_keywords', [])[:8])}. "
            f"Relevant controls: {', '.join(domain.get('required_controls', [])[:6])}."
        ),
        "source_title": source.get("title"),
        "source_url": source.get("url"),
        "source_type": source.get("source_type"),
        "trust_level": source.get("trust_level", "official_government"),
        "metadata": {"section_heading": "Official/public source manifest", "retrieved_at": _retrieved_at()},
    }


def fetched_documents() -> list[dict[str, Any]]:
    docs = []
    for source in load_manifest():
        doc = fetched_document_from_source(source)
        if not doc:
            continue
        for domain_id in source.get("domain_ids", []):
            copy = dict(doc)
            copy["domain_id"] = domain_id
            copy["doc_id"] = f"{doc['doc_id']}-{domain_id}"
            docs.append(copy)
    return docs


def incident_dataset_documents(limit: int = 250) -> list[dict[str, Any]]:
    if not INCIDENT_INDEX_PATH.exists():
        return []
    docs: list[dict[str, Any]] = []
    with INCIDENT_INDEX_PATH.open("r", encoding="utf-8", errors="ignore", newline="") as handle:
        reader = csv.DictReader(handle)
        for index, row in enumerate(reader):
            if index >= limit:
                break
            text = " ".join(
                str(row.get(key, ""))
                for key in ["incident_text", "description", "critical_risk", "risk_keywords", "industry_sector"]
                if row.get(key)
            )
            if not text.strip():
                continue
            domain_id = _infer_domain_from_incident(text)
            docs.append(
                {
                    "doc_id": f"incident-dataset-{index}",
                    "domain_id": domain_id,
                    "text": text,
                    "source_title": "Industrial Safety and Health Analytics accident dataset",
                    "source_url": "",
                    "source_type": "incident_dataset",
                    "trust_level": "historical_incident_dataset",
                    "metadata": {"section_heading": str(row.get("critical_risk", "Historical incident")), "retrieved_at": _retrieved_at()},
                }
            )
    return docs


def _infer_domain_from_incident(text: str) -> str:
    lower = text.lower()
    if any(word in lower for word in ["mine", "mining", "coal"]):
        return "mining"
    if any(word in lower for word in ["oil", "gas", "refinery", "pipeline", "hydrocarbon"]):
        return "energy"
    if any(word in lower for word in ["food", "grain", "ammonia", "flour"]):
        return "food"
    if any(word in lower for word in ["explosive", "ammunition", "blast"]):
        return "defense"
    if any(word in lower for word in ["chemical", "toxic", "chlorine", "fertilizer"]):
        return "chemical_other"
    return "manufacturing"


def load_domain_documents(include_existing_incidents: bool = True, include_disasters: bool = True) -> list[dict[str, Any]]:
    docs = manifest_stub_documents()
    docs.extend(fetched_documents())
    if include_disasters:
        docs.extend(load_disaster_documents())
    if include_existing_incidents:
        docs.extend(incident_dataset_documents())
    return docs

