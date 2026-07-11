from __future__ import annotations

import re
from typing import Any

ROMAN_LEVELS = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}

KEYWORD_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("chemical", ("gas", "leak", "chemical", "acid", "solution", "sulphide", "sulfide", "toxic", "substance")),
    ("pressurized_system", ("pressure", "pressurized", "pressurised", "compressed", "hydraulic", "pneumatic")),
    ("maintenance", ("maintenance", "repair", "inspection", "cleaning", "unclog", "replace", "removal")),
    ("electrical", ("electric", "electrical", "energized", "voltage", "cable", "arc", "shock")),
    ("fall_height", ("fall", "height", "ladder", "scaffold", "platform", "roof")),
    ("vehicle_mobile_equipment", ("truck", "vehicle", "forklift", "loader", "mobile", "crane", "conveyor")),
    ("manual_tools", ("hammer", "wrench", "tool", "drill", "grinder", "saw")),
    ("ppe", ("helmet", "glove", "goggle", "face shield", "ppe", "boot", "mask")),
    ("confined_space", ("confined", "tank", "vessel", "silo", "inside", "entry")),
    ("fire_explosion", ("fire", "explosion", "ignite", "flame", "hot work", "welding", "spark")),
    ("mechanical_crushed", ("pressed", "crush", "pinch", "caught", "tighten", "jam", "mechanical")),
    ("pump_pipe_valve", ("pump", "pipe", "valve", "hose", "flange", "line")),
    ("ventilation", ("ventilation", "fan", "exhaust", "air flow", "airflow")),
    ("contractor_third_party", ("contractor", "third party", "third-party", "terceiro")),
]


def clean_text(value: Any) -> str:
    text = "" if value is None else str(value)
    text = re.sub(r"\s+", " ", text.replace("\u00a0", " ")).strip()
    return text


def normalize_accident_level(value: Any) -> str:
    text = clean_text(value).upper()
    return text if text in ROMAN_LEVELS else "Unknown"


def normalize_potential_level(value: Any) -> str:
    return normalize_accident_level(value)


def map_accident_level_to_score(value: Any) -> int:
    return ROMAN_LEVELS.get(normalize_accident_level(value), 0)


def extract_risk_keywords(*parts: Any) -> list[str]:
    text = " ".join(clean_text(part).lower() for part in parts)
    keywords = [label for label, tokens in KEYWORD_RULES if any(token in text for token in tokens)]
    return sorted(set(keywords))


def create_incident_text(row: dict[str, Any]) -> str:
    parts = [
        row.get("description", ""),
        row.get("critical_risk", ""),
        row.get("industry_sector", ""),
        row.get("employee_type", ""),
        " ".join(row.get("risk_keywords", []) or []),
    ]
    return clean_text(" ".join(clean_text(part) for part in parts if clean_text(part)))


def add_incident_features(row: dict[str, Any]) -> dict[str, Any]:
    updated = dict(row)
    updated["description"] = clean_text(updated.get("description"))
    updated["critical_risk"] = clean_text(updated.get("critical_risk")) or "Unknown"
    updated["accident_level"] = normalize_accident_level(updated.get("accident_level"))
    updated["potential_accident_level"] = normalize_potential_level(updated.get("potential_accident_level"))
    updated["accident_level_score"] = map_accident_level_to_score(updated["accident_level"])
    updated["potential_accident_level_score"] = map_accident_level_to_score(updated["potential_accident_level"])
    updated["severity_gap"] = updated["potential_accident_level_score"] - updated["accident_level_score"]
    updated["risk_keywords"] = extract_risk_keywords(
        updated.get("description"),
        updated.get("critical_risk"),
        updated.get("industry_sector"),
        updated.get("employee_type"),
    )
    updated["incident_text"] = create_incident_text(updated)
    return updated
