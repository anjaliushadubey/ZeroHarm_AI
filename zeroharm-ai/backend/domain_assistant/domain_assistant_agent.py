from __future__ import annotations

from typing import Any

from api.demo_support import demo_inputs
from domain_assistant.domain_catalog import get_domain
from domain_assistant.domain_citation_utils import unique_citations
from domain_assistant.domain_mode_manager import validate_domain
from domain_assistant.domain_prompt_builder import DISCLAIMER, build_domain_prompt_context
from domain_assistant.domain_retriever import search_domain_incidents, search_domain_knowledge
from operations.operations_loader import load_all_operations
from risk.compound_risk_engine import calculate_compound_risk


def _zone_context(zone_id: str | None) -> dict[str, Any]:
    if not zone_id:
        return {}
    data = load_all_operations("demo")
    return {
        "zone": next((item for item in data["plant_zones"] if item.get("zone_id") == zone_id), {}),
        "active_permits": [row for row in data["permit_to_work"] if row.get("zone_id") == zone_id and str(row.get("status", "")).lower() == "active"],
        "workers_present": [row for row in data["worker_locations"] if row.get("zone_id") == zone_id],
        "maintenance_work_orders": [row for row in data["maintenance_work_orders"] if row.get("zone_id") == zone_id],
        "recent_shift_logs": [row for row in data["shift_logs"] if row.get("zone_id") == zone_id],
    }


def _risk_context(zone_id: str | None) -> dict[str, Any]:
    if not zone_id:
        return {}
    inputs = demo_inputs(zone_id, scada_mode="auto", anomaly_only=True)
    return calculate_compound_risk(zone_id, "2026-07-07T10:13:00", inputs)


def _domain_answer_text(domain: dict[str, Any], question: str, evidence: list[dict[str, Any]], risk_context: dict[str, Any]) -> str:
    hazards = ", ".join(domain.get("hazard_keywords", [])[:6])
    actions = domain.get("recommended_actions", [])[:4]
    risk_sentence = ""
    if risk_context:
        risk_sentence = (
            f" Current SafeTwin context shows {risk_context.get('severity')} risk "
            f"with score {risk_context.get('compound_risk_score')} in {risk_context.get('zone_name', risk_context.get('zone_id'))}."
        )
    evidence_sentence = " ".join(str(item.get("text_preview") or item.get("text") or "")[:220] for item in evidence[:2])
    return (
        f"In {domain['display_name']} mode, this question is evaluated against domain hazards such as {hazards}.{risk_sentence} "
        f"The most relevant evidence indicates: {evidence_sentence or 'use the built-in domain catalog until official documents are fetched.'} "
        f"Recommended actions: {'; '.join(actions)}. {DISCLAIMER}"
    )


def answer_domain_question(question: str, domain_id: str = "manufacturing", zone_id: str | None = None, include_current_risk: bool = True, top_k: int = 8) -> dict[str, Any]:
    domain_id = validate_domain(domain_id)
    domain = get_domain(domain_id)
    retrieval = search_domain_knowledge(question, domain_id, top_k=top_k)
    incidents = search_domain_incidents(question, domain_id, top_k=5)
    zone_context = _zone_context(zone_id)
    risk_context = _risk_context(zone_id) if include_current_risk and zone_id else {}
    context = build_domain_prompt_context(domain, question, retrieval["results"], zone_context, risk_context)
    citations = unique_citations(retrieval["results"], limit=6)
    return {
        "domain_id": domain_id,
        "domain_name": domain["display_name"],
        "question": question,
        "answer": _domain_answer_text(domain, question, retrieval["results"], risk_context),
        "hazards_considered": domain.get("hazard_keywords", [])[:10],
        "similar_historical_incidents": incidents["results"][:3],
        "recommended_actions": domain.get("recommended_actions", []),
        "citations": citations,
        "data_used": {
            "official_documents": any(item.get("trust_level") in {"official_government", "public_regulatory"} for item in retrieval["results"]),
            "official_investigations": any(item.get("trust_level") == "official_investigation" for item in retrieval["results"]),
            "historical_seed_disasters": any(item.get("trust_level") == "historical_seed" for item in retrieval["results"]),
            "operational_context": bool(zone_context),
            "compound_risk_context": bool(risk_context),
        },
        "context": context,
        "limitations": [DISCLAIMER],
    }

