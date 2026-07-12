from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer

from domain_assistant.document_chunker import catalog_fallback_chunks, load_chunks, write_chunks

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INDEX_DIR = PROJECT_ROOT / "data" / "domain_knowledge" / "indexes"
VECTORIZER_PATH = INDEX_DIR / "domain_tfidf_vectorizer.pkl"
MATRIX_PATH = INDEX_DIR / "domain_tfidf_matrix.pkl"
METADATA_PATH = INDEX_DIR / "domain_chunk_metadata.jsonl"
REPORT_PATH = INDEX_DIR / "domain_index_report.json"


def build_domain_index(chunks: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    chunks = chunks or load_chunks()
    if not chunks:
        chunks = catalog_fallback_chunks()
        write_chunks(chunks)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=12000)
    matrix = vectorizer.fit_transform([str(chunk.get("text") or "") for chunk in chunks])
    VECTORIZER_PATH.write_bytes(pickle.dumps(vectorizer))
    MATRIX_PATH.write_bytes(pickle.dumps(matrix))
    METADATA_PATH.write_text("\n".join(json.dumps(chunk, ensure_ascii=False) for chunk in chunks) + "\n", encoding="utf-8")
    domains = sorted({str(chunk.get("domain_id")) for chunk in chunks if chunk.get("domain_id")})
    report = {"index_available": True, "chunks_count": len(chunks), "domains_indexed": domains}
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def load_domain_index() -> tuple[Any | None, Any | None, list[dict[str, Any]]]:
    if not (VECTORIZER_PATH.exists() and MATRIX_PATH.exists() and METADATA_PATH.exists()):
        try:
            build_domain_index()
        except Exception:
            return None, None, catalog_fallback_chunks()
    try:
        vectorizer = pickle.loads(VECTORIZER_PATH.read_bytes())
        matrix = pickle.loads(MATRIX_PATH.read_bytes())
        metadata = [json.loads(line) for line in METADATA_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
        return vectorizer, matrix, metadata
    except Exception:
        chunks = catalog_fallback_chunks()
        return None, None, chunks


def domain_index_status() -> dict[str, Any]:
    if REPORT_PATH.exists():
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    else:
        report = {"index_available": False, "chunks_count": len(load_chunks()), "domains_indexed": []}
    report["vectorizer_available"] = VECTORIZER_PATH.exists()
    report["matrix_available"] = MATRIX_PATH.exists()
    return report
