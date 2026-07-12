from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from domain_assistant.domain_catalog import list_domains

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "domain_knowledge" / "processed"
CHUNK_PATH = PROCESSED_DIR / "chunks" / "domain_chunks.jsonl"


def _words(text: str) -> list[str]:
    return re.findall(r"\S+", text)


def chunk_text(text: str, size: int = 140, overlap: int = 30) -> list[str]:
    words = _words(text)
    if not words:
        return []
    chunks = []
    step = max(1, size - overlap)
    for index in range(0, len(words), step):
        chunks.append(" ".join(words[index : index + size]))
        if index + size >= len(words):
            break
    return chunks


def catalog_fallback_chunks() -> list[dict[str, Any]]:
    retrieved_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    chunks: list[dict[str, Any]] = []
    for domain in list_domains():
        text = (
            f"{domain['display_name']} hazards include {', '.join(domain['hazard_keywords'])}. "
            f"Critical risk patterns include {', '.join(domain['critical_risk_patterns'])}. "
            f"Recommended actions include {', '.join(domain['recommended_actions'])}. "
            "Decision-support only. Verify with certified safety officer and applicable local regulations before acting."
        )
        chunks.append(
            {
                "chunk_id": f"catalog-{domain['domain_id']}-0",
                "doc_id": f"catalog-{domain['domain_id']}",
                "domain_id": domain["domain_id"],
                "text": text,
                "source_title": f"SafeTwin Domain Catalog: {domain['display_name']}",
                "source_url": "",
                "source_type": "fallback_catalog",
                "trust_level": "fallback_catalog",
                "section_heading": "Built-in domain fallback",
                "retrieved_at": retrieved_at,
            }
        )
    return chunks


def write_chunks(chunks: list[dict[str, Any]], path: Path = CHUNK_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(chunk, ensure_ascii=False) for chunk in chunks) + "\n", encoding="utf-8")
    return path


def load_chunks(path: Path = CHUNK_PATH) -> list[dict[str, Any]]:
    if not path.exists():
        write_chunks(catalog_fallback_chunks(), path)
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def chunk_documents(documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []
    for doc in documents:
        for idx, text in enumerate(chunk_text(str(doc.get("text") or ""))):
            chunks.append(
                {
                    "chunk_id": f"{doc.get('doc_id')}-{idx}",
                    "doc_id": doc.get("doc_id"),
                    "domain_id": doc.get("domain_id"),
                    "text": text,
                    "source_title": doc.get("source_title"),
                    "source_url": doc.get("source_url"),
                    "source_type": doc.get("source_type"),
                    "trust_level": doc.get("trust_level"),
                    "section_heading": doc.get("metadata", {}).get("section_heading", ""),
                    "retrieved_at": doc.get("metadata", {}).get("retrieved_at", datetime.now(timezone.utc).isoformat()),
                }
            )
    return chunks

