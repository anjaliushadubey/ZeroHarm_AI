from __future__ import annotations

from typing import Any

from domain_assistant.domain_catalog import DEFAULT_DOMAIN, DOMAINS, get_domain, list_domains


def validate_domain(domain_id: str | None) -> str:
    return domain_id if domain_id in DOMAINS else DEFAULT_DOMAIN


def infer_domain_from_query(query: str) -> str:
    q = query.lower()
    for domain_id, domain in DOMAINS.items():
        if any(keyword.lower() in q for keyword in domain["hazard_keywords"]):
            return domain_id
    return DEFAULT_DOMAIN


def get_domain_context(domain_id: str | None) -> dict[str, Any]:
    return get_domain(validate_domain(domain_id))


def get_domain_risk_rules(domain_id: str | None) -> list[str]:
    return list(get_domain_context(domain_id).get("default_compound_rules", []))


def supported_domains() -> list[dict[str, Any]]:
    return list_domains()

