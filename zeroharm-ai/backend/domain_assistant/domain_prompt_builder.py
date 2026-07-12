from __future__ import annotations

from typing import Any


DISCLAIMER = "Decision-support only. Verify with certified safety officer and applicable local regulations before acting."


def build_domain_prompt_context(domain: dict[str, Any], question: str, chunks: list[dict[str, Any]], zone_context: dict[str, Any] | None = None, risk_context: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "domain_name": domain["display_name"],
        "question": question,
        "typical_hazards": domain.get("hazard_keywords", []),
        "retrieved_evidence": chunks,
        "zone_context": zone_context or {},
        "risk_context": risk_context or {},
        "limitations": [DISCLAIMER],
    }

