from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from domain_assistant.domain_mode_manager import validate_domain
from domain_assistant.source_manifest import load_manifest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_WEB_DIR = PROJECT_ROOT / "data" / "domain_knowledge" / "raw" / "web"
REPORT_DIR = PROJECT_ROOT / "data" / "domain_knowledge" / "reports"


def _safe_name(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in value)[:90]


def fetch_source(source: dict[str, Any], force: bool = False, timeout: int = 12) -> dict[str, Any]:
    RAW_WEB_DIR.mkdir(parents=True, exist_ok=True)
    source_id = str(source.get("source_id") or _safe_name(str(source.get("title", "source"))))
    out_path = RAW_WEB_DIR / f"{source_id}.html"
    if out_path.exists() and not force:
        return {"source_id": source_id, "status": "cached", "path": str(out_path), "url": source.get("url")}

    request = urllib.request.Request(
        str(source.get("url")),
        headers={"User-Agent": "SafeTwinAI/1.0 domain knowledge fetcher"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            content = response.read()
        out_path.write_bytes(content)
        return {
            "source_id": source_id,
            "status": "fetched",
            "path": str(out_path),
            "url": source.get("url"),
            "bytes": len(content),
        }
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {
            "source_id": source_id,
            "status": "failed",
            "url": source.get("url"),
            "error": str(exc),
        }


def fetch_sources(domain_id: str | None = None, force: bool = False) -> dict[str, Any]:
    selected_domain = validate_domain(domain_id) if domain_id else None
    manifest = load_manifest()
    selected = [
        source
        for source in manifest
        if selected_domain is None or selected_domain in source.get("domain_ids", []) or "global" in source.get("domain_ids", [])
    ]
    timeout = int(os.getenv("DOMAIN_FETCH_TIMEOUT_SECONDS", "12"))
    results = [fetch_source(source, force=force, timeout=timeout) for source in selected]
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "domain_id": selected_domain or "all",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "requested_sources": len(selected),
        "fetched": sum(1 for item in results if item.get("status") == "fetched"),
        "cached": sum(1 for item in results if item.get("status") == "cached"),
        "failed": sum(1 for item in results if item.get("status") == "failed"),
        "results": results,
        "network_optional": True,
    }
    (REPORT_DIR / "source_fetch_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report

