from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = PROJECT_ROOT / "data" / "domain_knowledge" / "source_manifest.json"

GLOBAL_DOMAINS = ["defense", "energy", "food", "manufacturing", "mining", "chemical_other"]


def _source(source_id: str, domain_ids: list[str], title: str, url: str, source_type: str, trust_level: str, max_child_links: int = 0, keywords: list[str] | None = None) -> dict[str, Any]:
    return {
        "source_id": source_id,
        "domain_ids": domain_ids,
        "title": title,
        "url": url,
        "source_type": source_type,
        "trust_level": trust_level,
        "fetch_strategy": "html_page" if max_child_links == 0 else "official_directory",
        "max_child_links": max_child_links,
        "allowed_child_url_patterns": keywords or [],
        "blocked_url_patterns": ["login", "subscribe", "cart", "store"],
    }


def source_manifest() -> list[dict[str, Any]]:
    return [
        _source("osha_psm", GLOBAL_DOMAINS, "OSHA Process Safety Management", "https://www.osha.gov/process-safety-management", "html_page", "official_government"),
        _source("osha_confined", GLOBAL_DOMAINS, "OSHA Confined Spaces", "https://www.osha.gov/confined-spaces", "html_page", "official_government"),
        _source("osha_loto", GLOBAL_DOMAINS, "OSHA Control of Hazardous Energy / Lockout Tagout", "https://www.osha.gov/control-hazardous-energy", "html_page", "official_government"),
        _source("osha_ppe", GLOBAL_DOMAINS, "OSHA Personal Protective Equipment", "https://www.osha.gov/personal-protective-equipment", "html_page", "official_government"),
        _source("epa_rmp", ["energy", "food", "chemical_other"], "EPA Risk Management Program", "https://www.epa.gov/rmp", "html_page", "official_government"),
        _source("csb_investigations", GLOBAL_DOMAINS, "CSB Investigations", "https://www.csb.gov/investigations/", "investigation_index", "official_investigation", 30, ["investigation", "explosion", "fire", "release", "refinery", "ammonia", "dust", "chemical", "oil", "gas"]),
        _source("osha_oil_gas", ["energy"], "OSHA Oil and Gas Extraction", "https://www.osha.gov/oil-and-gas-extraction", "html_page", "official_government"),
        _source("osha_grain", ["food"], "OSHA Grain Handling", "https://www.osha.gov/grain-handling", "html_page", "official_government"),
        _source("osha_combustible_dust", ["food", "manufacturing", "chemical_other"], "OSHA Combustible Dust", "https://www.osha.gov/combustible-dust", "html_page", "official_government"),
        _source("niosh_mining", ["mining"], "CDC NIOSH Mining", "https://www.cdc.gov/niosh/mining/", "official_directory", "official_government", 10, ["mining", "methane", "ventilation", "dust", "roof", "fire"]),
        _source("msha_materials", ["mining"], "MSHA Safety and Health Materials", "https://www.msha.gov/safety-and-health/safety-and-health-materials", "official_directory", "official_government", 10, ["safety", "health", "mine", "dust", "ventilation"]),
        _source("msha_main", ["mining"], "MSHA Main Site", "https://www.msha.gov/", "html_page", "official_government"),
        _source("atf_explosives", ["defense"], "ATF Explosives", "https://www.atf.gov/explosives", "html_page", "official_government"),
    ]


def write_manifest() -> Path:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(source_manifest(), indent=2), encoding="utf-8")
    return MANIFEST_PATH


def load_manifest() -> list[dict[str, Any]]:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    write_manifest()
    return source_manifest()

