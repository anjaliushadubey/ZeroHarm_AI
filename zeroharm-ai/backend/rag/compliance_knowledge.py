from __future__ import annotations

COMPLIANCE_SNIPPETS = [
    {
        "tags": ["hot work", "gas", "lel", "co"],
        "note": "Hot work should not continue when flammable gas risk or abnormal gas trend is present.",
    },
    {
        "tags": ["confined", "oxygen", "ppe"],
        "note": "Confined space work requires atmospheric testing, attendant readiness, and PPE compliance.",
    },
    {
        "tags": ["permit", "simultaneous"],
        "note": "Unsafe simultaneous operations should be paused until the area owner revalidates the permit.",
    },
    {
        "tags": ["evidence", "cctv", "sensor"],
        "note": "Sensor and CCTV evidence should be preserved for investigation and prevention reporting.",
    },
    {
        "tags": ["worker", "gas", "evacuate"],
        "note": "Evacuation should be initiated when worker presence overlaps with rising hazardous gas conditions.",
    },
]


def get_relevant_compliance_notes(risk_factors: list[str]) -> list[str]:
    text = " ".join(risk_factors).lower()
    notes = [
        item["note"]
        for item in COMPLIANCE_SNIPPETS
        if any(tag in text for tag in item["tags"])
    ]
    return notes or ["Apply stop-work authority when combined plant conditions create unacceptable safety risk."]
