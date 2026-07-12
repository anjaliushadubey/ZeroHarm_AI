from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, HTTPException, UploadFile

from domain_assistant.document_chunker import CHUNK_PATH, chunk_documents, write_chunks
from domain_assistant.document_parser import parse_text_file
from domain_assistant.domain_api_models import DomainAskRequest, DomainFetchRequest, DomainIngestRequest, DomainSearchRequest
from domain_assistant.domain_assistant_agent import answer_domain_question
from domain_assistant.domain_catalog import list_domains
from domain_assistant.domain_document_loader import load_domain_documents
from domain_assistant.domain_index_builder import build_domain_index, domain_index_status
from domain_assistant.domain_mode_manager import get_domain_context, validate_domain
from domain_assistant.domain_retriever import get_domain_summary, search_domain_knowledge
from domain_assistant.source_manifest import load_manifest, write_manifest
from domain_assistant.web_source_fetcher import fetch_sources

router = APIRouter(prefix="/api/domain-assistant", tags=["Domain Assistant"])

PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOAD_DIR = PROJECT_ROOT / "data" / "domain_knowledge" / "raw" / "uploads"


@router.get("/domains")
def domains() -> dict[str, Any]:
    return {"domains": list_domains(), "default_domain": "manufacturing"}


@router.get("/sources")
def sources() -> dict[str, Any]:
    return {"manifest_path": str(write_manifest()), "sources": load_manifest()}


@router.post("/fetch-sources")
def fetch_domain_sources(request: DomainFetchRequest) -> dict[str, Any]:
    return fetch_sources(domain_id=request.domain_id, force=request.force)


@router.post("/ingest")
def ingest_domain_knowledge(request: DomainIngestRequest) -> dict[str, Any]:
    fetch_report = fetch_sources(request.domain_id, force=False) if request.fetch_sources else {"skipped": True}
    docs = load_domain_documents(
        include_existing_incidents=request.include_existing_incidents,
        include_disasters=request.parse_uploaded_disasters,
    )
    if request.domain_id:
        domain_id = validate_domain(request.domain_id)
        docs = [doc for doc in docs if doc.get("domain_id") == domain_id]
    chunks = chunk_documents(docs)
    write_chunks(chunks)
    index_report = build_domain_index(chunks) if request.build_index else {"index_built": False, "chunks_count": len(chunks)}
    return {"status": "ingested", "documents": len(docs), "chunks": len(chunks), "fetch_report": fetch_report, "index": index_report}


@router.post("/build-index")
def build_index() -> dict[str, Any]:
    docs = load_domain_documents()
    chunks = chunk_documents(docs)
    write_chunks(chunks)
    return build_domain_index(chunks)


@router.get("/status")
def status() -> dict[str, Any]:
    return {
        "available": True,
        "domains": [domain["domain_id"] for domain in list_domains()],
        "manifest_sources": len(load_manifest()),
        "chunks_available": CHUNK_PATH.exists(),
        "index": domain_index_status(),
        "network_fetch_optional": True,
    }


@router.get("/domain/{domain_id}/summary")
def domain_summary(domain_id: str) -> dict[str, Any]:
    return get_domain_summary(domain_id)


@router.post("/search")
def search(request: DomainSearchRequest) -> dict[str, Any]:
    return search_domain_knowledge(request.query, request.domain_id, top_k=request.top_k)


@router.post("/ask")
def ask(request: DomainAskRequest) -> dict[str, Any]:
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="question is required")
    return answer_domain_question(
        question=request.question,
        domain_id=request.domain_id,
        zone_id=request.zone_id,
        include_current_risk=request.include_current_risk,
        top_k=request.top_k,
    )


@router.post("/upload-doc/{domain_id}")
async def upload_domain_document(domain_id: str, file: UploadFile = File(...)) -> dict[str, Any]:
    validated_domain = validate_domain(domain_id)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = "".join(ch if ch.isalnum() or ch in {"-", "_", "."} else "_" for ch in file.filename or "uploaded_document")
    target = UPLOAD_DIR / safe_name
    content = await file.read()
    target.write_bytes(content)
    text = parse_text_file(target)
    if not text:
        return {"status": "uploaded_not_parsed", "domain_id": validated_domain, "path": str(target), "message": "File uploaded, but no parseable text was found."}
    doc = {
        "doc_id": f"uploaded-{target.stem}",
        "domain_id": validated_domain,
        "text": text,
        "source_title": file.filename,
        "source_url": "",
        "source_type": "uploaded_user_doc",
        "trust_level": "uploaded_user_doc",
        "metadata": {"section_heading": "Uploaded domain document"},
    }
    existing = []
    if CHUNK_PATH.exists():
        from domain_assistant.document_chunker import load_chunks

        existing = load_chunks()
    chunks = [*existing, *chunk_documents([doc])]
    write_chunks(chunks)
    build_domain_index(chunks)
    return {"status": "uploaded_indexed", "domain_id": validated_domain, "path": str(target), "chunks_total": len(chunks)}


@router.get("/domain/{domain_id}/context")
def domain_context(domain_id: str) -> dict[str, Any]:
    return get_domain_context(domain_id)

