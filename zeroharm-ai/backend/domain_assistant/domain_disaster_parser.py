from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DISASTER_PATH = PROJECT_ROOT / "data" / "domain_knowledge" / "raw" / "disasters" / "industrial_disasters.txt"
PROCESSED_DIR = PROJECT_ROOT / "data" / "domain_knowledge" / "processed"
DISASTER_JSON_PATH = PROCESSED_DIR / "domain_disasters.json"
DISASTER_SUMMARY_PATH = PROCESSED_DIR / "domain_disasters_summary.json"

DOMAIN_KEYWORDS = {
    "defense": ["explosive", "ammunition", "blast", "munition", "propellant"],
    "energy": ["refinery", "oil", "gas", "pipeline", "platform", "tank", "power"],
    "food": ["grain", "flour", "sugar", "ammonia", "food", "beverage"],
    "manufacturing": ["factory", "steel", "boiler", "manufacturing", "plant"],
    "mining": ["mine", "mining", "methane", "coal", "tailings"],
    "chemical_other": ["chemical", "chlorine", "ammonium", "fertilizer", "toxic", "runaway"],
}


def infer_domain(text: str) -> str:
    lower = text.lower()
    scores = {
        domain_id: sum(1 for keyword in keywords if keyword in lower)
        for domain_id, keywords in DOMAIN_KEYWORDS.items()
    }
    return max(scores, key=scores.get) if max(scores.values() or [0]) > 0 else "chemical_other"


def parse_disaster_seed(path: Path = RAW_DISASTER_PATH) -> dict[str, Any]:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        summary = {
            "available": False,
            "records": 0,
            "message": "No uploaded industrial_disasters.txt seed file found. Domain assistant will use catalog and official-source manifest fallback.",
        }
        DISASTER_SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return summary

    lines = [line.strip("- \t") for line in path.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()]
    records = []
    for index, line in enumerate(lines, start=1):
        records.append(
            {
                "incident_id": f"seed-disaster-{index}",
                "domain_id": infer_domain(line),
                "title": line[:90],
                "description": line,
                "source": "uploaded industrial disaster seed list",
                "trust_level": "historical_seed",
            }
        )
    DISASTER_JSON_PATH.write_text(json.dumps(records, indent=2), encoding="utf-8")
    summary = {
        "available": True,
        "records": len(records),
        "domains": sorted({record["domain_id"] for record in records}),
        "processed_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }
    DISASTER_SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def load_disaster_documents() -> list[dict[str, Any]]:
    if not DISASTER_JSON_PATH.exists():
        parse_disaster_seed()
    if not DISASTER_JSON_PATH.exists():
        return []
    records = json.loads(DISASTER_JSON_PATH.read_text(encoding="utf-8"))
    return [
        {
            "doc_id": record["incident_id"],
            "domain_id": record["domain_id"],
            "text": record["description"],
            "source_title": record["source"],
            "source_url": "",
            "source_type": "historical_seed",
            "trust_level": "historical_seed",
            "metadata": {"section_heading": record["title"]},
        }
        for record in records
    ]

