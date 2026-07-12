from __future__ import annotations

from typing import Any

from sklearn.metrics.pairwise import cosine_similarity

from domain_assistant.domain_catalog import get_domain
from domain_assistant.domain_index_builder import load_domain_index
from domain_assistant.domain_mode_manager import validate_domain

TRUST_BOOST = {
    "official_government": 0.08,
    "official_investigation": 0.07,
    "public_regulatory": 0.06,
    "uploaded_user_doc": 0.05,
    "historical_incident_dataset": 0.04,
    "historical_seed": 0.03,
    "fallback_catalog": 0.01,
}


def _keyword_boost(text: str, domain_id: str) -> float:
    domain = get_domain(domain_id)
    q = text.lower()
    matches = sum(1 for keyword in domain.get("hazard_keywords", []) if keyword.lower() in q)
    return min(matches * 0.015, 0.09)


def search_domain_knowledge(query: str, domain_id: str | None = None, top_k: int = 8, trust_filter: str | None = None) -> dict[str, Any]:
    domain_id = validate_domain(domain_id)
    vectorizer, matrix, chunks = load_domain_index()
    filtered = [chunk for chunk in chunks if chunk.get("domain_id") in {domain_id, "global"}]
    if len(filtered) < 2:
        filtered = [chunk for chunk in chunks if chunk.get("domain_id") == domain_id] or chunks
    if trust_filter:
        filtered = [chunk for chunk in filtered if chunk.get("trust_level") == trust_filter]
    if not filtered:
        return {"domain_id": domain_id, "query": query, "results": []}
    if vectorizer is None or matrix is None:
        results = filtered[:top_k]
        for chunk in results:
            chunk["score"] = 0.25
            chunk["text_preview"] = str(chunk.get("text", ""))[:320]
            chunk["why_relevant"] = [domain_id]
        return {"domain_id": domain_id, "query": query, "results": results}
    texts = [str(chunk.get("text") or "") for chunk in filtered]
    local_matrix = vectorizer.transform(texts)
    query_vector = vectorizer.transform([query])
    scores = cosine_similarity(query_vector, local_matrix)[0]
    ranked: list[dict[str, Any]] = []
    for score, chunk in zip(scores, filtered):
        adjusted = float(score) + TRUST_BOOST.get(str(chunk.get("trust_level")), 0.0) + _keyword_boost(query + " " + str(chunk.get("text")), domain_id)
        item = dict(chunk)
        item["score"] = round(min(adjusted, 1.0), 4)
        item["text_preview"] = str(chunk.get("text") or "")[:420]
        item["why_relevant"] = [keyword for keyword in get_domain(domain_id).get("hazard_keywords", []) if keyword.lower() in (query + " " + str(chunk.get("text"))).lower()][:5]
        ranked.append(item)
    ranked.sort(key=lambda item: item["score"], reverse=True)
    return {"domain_id": domain_id, "query": query, "results": ranked[:top_k]}


def search_domain_incidents(query: str, domain_id: str | None = None, top_k: int = 5) -> dict[str, Any]:
    results = search_domain_knowledge(query, domain_id, top_k=top_k * 2)["results"]
    incidents = [item for item in results if item.get("source_type") in {"historical_seed", "incident_dataset", "official_investigation"}]
    return {"domain_id": validate_domain(domain_id), "query": query, "results": incidents[:top_k]}


def get_domain_sources(domain_id: str | None = None) -> list[dict[str, Any]]:
    domain_id = validate_domain(domain_id)
    return search_domain_knowledge("", domain_id, top_k=50)["results"]


def get_domain_summary(domain_id: str | None = None) -> dict[str, Any]:
    domain_id = validate_domain(domain_id)
    domain = get_domain(domain_id)
    results = search_domain_knowledge(" ".join(domain.get("hazard_keywords", [])[:8]), domain_id, top_k=20)["results"]
    return {
        "domain": domain,
        "source_count": len({item.get("source_title") for item in results}),
        "chunks_available": len(results),
        "example_questions": domain.get("example_questions", []),
        "top_sources": [
            {"source_title": item.get("source_title"), "source_url": item.get("source_url"), "trust_level": item.get("trust_level")}
            for item in results[:5]
        ],
    }
