from __future__ import annotations

from typing import Any


def citation_from_chunk(chunk: dict[str, Any]) -> dict[str, str]:
    return {
        "source_title": str(chunk.get("source_title") or "SafeTwin domain catalog"),
        "source_url": str(chunk.get("source_url") or ""),
        "chunk_id": str(chunk.get("chunk_id") or chunk.get("doc_id") or ""),
        "snippet": str(chunk.get("text") or chunk.get("text_preview") or "")[:260],
    }


def unique_citations(chunks: list[dict[str, Any]], limit: int = 6) -> list[dict[str, str]]:
    seen: set[tuple[str, str]] = set()
    citations: list[dict[str, str]] = []
    for chunk in chunks:
        citation = citation_from_chunk(chunk)
        key = (citation["source_title"], citation["chunk_id"])
        if key in seen:
            continue
        seen.add(key)
        citations.append(citation)
        if len(citations) >= limit:
            break
    return citations

