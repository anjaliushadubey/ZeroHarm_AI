from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from domain_assistant.document_chunker import chunk_documents, write_chunks
from domain_assistant.domain_disaster_parser import parse_disaster_seed
from domain_assistant.domain_document_loader import load_domain_documents
from domain_assistant.domain_index_builder import build_domain_index
from domain_assistant.domain_mode_manager import validate_domain
from domain_assistant.source_manifest import write_manifest
from domain_assistant.web_source_fetcher import fetch_sources


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest SafeTwin domain knowledge sources.")
    parser.add_argument("--domain", default=None, help="Optional domain id.")
    parser.add_argument("--all", action="store_true", help="Ingest all domains.")
    parser.add_argument("--fetch-sources", action="store_true", help="Fetch official/public web sources if network is available.")
    parser.add_argument("--build-index", action="store_true", help="Build TF-IDF retrieval index.")
    parser.add_argument("--parse-disasters", action="store_true", help="Parse optional industrial_disasters.txt seed file.")
    args = parser.parse_args()

    write_manifest()
    domain_id = None if args.all else (validate_domain(args.domain) if args.domain else None)
    fetch_report = fetch_sources(domain_id=domain_id, force=False) if args.fetch_sources else {"skipped": True}
    disaster_report = parse_disaster_seed() if args.parse_disasters else {"skipped": True}
    docs = load_domain_documents()
    if domain_id:
        docs = [doc for doc in docs if doc.get("domain_id") == domain_id]
    chunks = chunk_documents(docs)
    write_chunks(chunks)
    index_report = build_domain_index(chunks) if args.build_index else {"index_built": False, "chunks_count": len(chunks)}
    print(json.dumps({"documents": len(docs), "chunks": len(chunks), "fetch": fetch_report, "disasters": disaster_report, "index": index_report}, indent=2))


if __name__ == "__main__":
    main()

