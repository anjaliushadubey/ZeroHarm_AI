from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_WEB_DIR = PROJECT_ROOT / "data" / "domain_knowledge" / "raw" / "web"


def clean_text(text: str) -> str:
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"\s+", " ", text).strip()


def parse_text_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".html", ".htm", ".txt", ".md"}:
        return clean_text(path.read_text(encoding="utf-8", errors="ignore"))
    if suffix == ".json":
        return clean_text(json.dumps(json.loads(path.read_text(encoding="utf-8")), ensure_ascii=False))
    if suffix == ".csv":
        return clean_text(path.read_text(encoding="utf-8", errors="ignore"))
    if suffix == ".pdf":
        try:
            import pypdf  # type: ignore

            reader = pypdf.PdfReader(str(path))
            return clean_text(" ".join(page.extract_text() or "" for page in reader.pages))
        except Exception:
            return ""
    return ""


def fetched_document_from_source(source: dict[str, Any]) -> dict[str, Any] | None:
    source_id = str(source.get("source_id") or "")
    path = RAW_WEB_DIR / f"{source_id}.html"
    if not path.exists():
        return None
    text = parse_text_file(path)
    if not text:
        return None
    return {
        "doc_id": f"fetched-{source_id}",
        "domain_id": source.get("domain_ids", ["global"])[0],
        "text": text,
        "source_title": source.get("title"),
        "source_url": source.get("url"),
        "source_type": source.get("source_type", "official_source"),
        "trust_level": source.get("trust_level", "official_government"),
        "metadata": {
            "section_heading": "Fetched official/public source",
            "retrieved_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        },
    }

