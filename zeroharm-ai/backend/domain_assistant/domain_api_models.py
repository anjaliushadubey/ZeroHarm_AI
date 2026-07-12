from __future__ import annotations

from pydantic import BaseModel


class DomainFetchRequest(BaseModel):
    domain_id: str | None = None
    force: bool = False


class DomainIngestRequest(BaseModel):
    domain_id: str | None = None
    fetch_sources: bool = False
    parse_uploaded_disasters: bool = True
    include_existing_incidents: bool = True
    build_index: bool = True


class DomainSearchRequest(BaseModel):
    query: str
    domain_id: str | None = None
    top_k: int = 5


class DomainAskRequest(BaseModel):
    question: str
    domain_id: str = "manufacturing"
    zone_id: str | None = None
    include_current_risk: bool = True
    top_k: int = 8

