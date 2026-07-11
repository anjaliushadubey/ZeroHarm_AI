from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from typing import Any

from app.config import INCIDENT_MODEL_ARTIFACT, KAGGLE_INCIDENT_CSV
from app.data_loader import write_json_file

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_/-]{1,}")

STOP_WORDS = {
    "about",
    "after",
    "again",
    "against",
    "also",
    "and",
    "area",
    "between",
    "during",
    "from",
    "into",
    "later",
    "made",
    "that",
    "the",
    "then",
    "this",
    "through",
    "while",
    "with",
    "work",
    "worker",
    "was",
    "were",
}

CONTROL_LIBRARY = {
    "Pressurized Systems": [
        "Depressurize and verify zero energy before intervention.",
        "Require pressure isolation signoff and leak test before restart.",
    ],
    "Chemical substances": [
        "Confirm chemical compatibility, eyewash/shower availability, and spill response readiness.",
        "Require face shield, gloves, and containment controls before handling.",
    ],
    "Pressurized Systems / Chemical Substances": [
        "Stop transfer activity until pressure and chemical exposure controls are both verified.",
        "Keep emergency shower, spill kit, and isolation valves immediately accessible.",
    ],
    "Manual Tools": [
        "Inspect tool condition and enforce correct body positioning before task start.",
        "Add supervisor check for high-force manual work.",
    ],
    "Pressed": [
        "Identify pinch points and add physical blocking before hands enter the line of fire.",
        "Use mechanical aids instead of direct hand force where possible.",
    ],
    "Fall": [
        "Verify fall arrest, edge protection, and access route before work at height.",
        "Pause work if surface condition or lighting is poor.",
    ],
    "Vehicles and Mobile Equipment": [
        "Separate pedestrian and mobile equipment routes.",
        "Require spotter, reverse alarm, and exclusion zone controls.",
    ],
    "Machine Protection": [
        "Verify guards and interlocks before operation.",
        "Lock out equipment before clearing jams or performing maintenance.",
    ],
    "Projection": [
        "Use face protection and establish exclusion zones for flying-object risk.",
        "Check stored energy before striking, cutting, or pressurized release.",
    ],
}


def _tokenize(*parts: str | None) -> list[str]:
    text = " ".join(part or "" for part in parts).lower()
    return [token for token in TOKEN_RE.findall(text) if token not in STOP_WORDS]


def _load_rows() -> list[dict[str, str]]:
    if not KAGGLE_INCIDENT_CSV.exists():
        raise FileNotFoundError(f"Kaggle incident CSV not found: {KAGGLE_INCIDENT_CSV}")

    with KAGGLE_INCIDENT_CSV.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    cleaned = []
    for row in rows:
        description = row.get("Description", "").strip()
        if not description:
            continue

        cleaned.append(
            {
                "date": row.get("Data", ""),
                "industry_sector": row.get("Industry Sector", ""),
                "accident_level": row.get("Accident Level", ""),
                "potential_level": row.get("Potential Accident Level", ""),
                "employee_type": row.get("Employee or Third Party", ""),
                "critical_risk": row.get("Critical Risk", ""),
                "description": description,
            }
        )

    if not cleaned:
        raise ValueError("Kaggle incident CSV has no usable rows")

    return cleaned


def _train_label_model(rows: list[dict[str, str]], label_key: str) -> dict[str, Any]:
    class_docs: Counter[str] = Counter()
    class_tokens: dict[str, Counter[str]] = defaultdict(Counter)
    vocabulary: set[str] = set()

    for row in rows:
        label = row[label_key] or "Unknown"
        tokens = _tokenize(row["description"], row["industry_sector"], row["employee_type"])
        class_docs[label] += 1
        class_tokens[label].update(tokens)
        vocabulary.update(tokens)

    return {
        "label_key": label_key,
        "prior_strategy": "balanced" if label_key == "critical_risk" else "observed_frequency",
        "class_docs": dict(class_docs),
        "class_tokens": {label: dict(tokens) for label, tokens in class_tokens.items()},
        "class_token_totals": {
            label: sum(tokens.values()) for label, tokens in class_tokens.items()
        },
        "vocabulary_size": len(vocabulary),
        "total_docs": len(rows),
    }


def _predict_label(model: dict[str, Any], tokens: list[str]) -> list[dict[str, Any]]:
    vocabulary_size = max(1, int(model["vocabulary_size"]))
    total_docs = max(1, int(model["total_docs"]))
    scores = []
    class_count = max(1, len(model["class_docs"]))

    for label, doc_count in model["class_docs"].items():
        token_counts = model["class_tokens"].get(label, {})
        token_total = int(model["class_token_totals"].get(label, 0))
        if model.get("prior_strategy") == "balanced":
            log_score = math.log(1 / class_count)
        else:
            log_score = math.log((doc_count + 1) / (total_docs + class_count))

        for token in tokens:
            log_score += math.log((token_counts.get(token, 0) + 1) / (token_total + vocabulary_size))

        scores.append({"label": label, "log_score": log_score})

    max_score = max(item["log_score"] for item in scores)
    probabilities = [
        {"label": item["label"], "score": math.exp(item["log_score"] - max_score)}
        for item in scores
    ]
    total = sum(item["score"] for item in probabilities) or 1.0

    return sorted(
        [
            {"label": item["label"], "confidence": round(item["score"] / total, 4)}
            for item in probabilities
        ],
        key=lambda item: item["confidence"],
        reverse=True,
    )


def _evaluate(rows: list[dict[str, str]], label_key: str) -> float:
    if len(rows) < 10:
        return 0.0

    train_rows = [row for index, row in enumerate(rows) if index % 5 != 0]
    test_rows = [row for index, row in enumerate(rows) if index % 5 == 0]
    model = _train_label_model(train_rows, label_key)
    correct = 0

    for row in test_rows:
        tokens = _tokenize(row["description"], row["industry_sector"], row["employee_type"])
        prediction = _predict_label(model, tokens)[0]["label"]
        if prediction == row[label_key]:
            correct += 1

    return round(correct / len(test_rows), 4)


def _safe_example(row: dict[str, str]) -> dict[str, str]:
    description = row["description"]
    if len(description) > 220:
        description = description[:217].rstrip() + "..."

    return {
        "date": row["date"],
        "industry_sector": row["industry_sector"],
        "critical_risk": row["critical_risk"],
        "potential_level": row["potential_level"],
        "description": description,
    }


def train_incident_model() -> dict[str, Any]:
    rows = _load_rows()
    artifact = {
        "source_file": str(KAGGLE_INCIDENT_CSV),
        "source_records": len(rows),
        "models": {
            "critical_risk": _train_label_model(rows, "critical_risk"),
            "potential_level": _train_label_model(rows, "potential_level"),
        },
        "accuracy": {
            "critical_risk": _evaluate(rows, "critical_risk"),
            "potential_level": _evaluate(rows, "potential_level"),
        },
        "examples": [_safe_example(row) for row in rows],
        "notes": "Naive Bayes text baseline trained on the Kaggle industrial safety incident descriptions.",
    }
    write_json_file(INCIDENT_MODEL_ARTIFACT, artifact)
    return artifact


def incident_model_status() -> dict[str, Any]:
    if not INCIDENT_MODEL_ARTIFACT.exists():
        return {
            "trained": False,
            "artifact_path": str(INCIDENT_MODEL_ARTIFACT),
            "source_records": 0,
            "accuracy": {},
            "message": "Incident intelligence model has not been trained yet.",
        }

    with INCIDENT_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    return {
        "trained": True,
        "artifact_path": str(INCIDENT_MODEL_ARTIFACT),
        "source_records": int(artifact.get("source_records", 0)),
        "accuracy": artifact.get("accuracy", {}),
        "message": "Incident intelligence model is trained and available.",
    }


def analyze_incident(
    description: str,
    industry_sector: str | None = None,
    employee_type: str | None = None,
) -> dict[str, Any]:
    if not INCIDENT_MODEL_ARTIFACT.exists():
        train_incident_model()

    with INCIDENT_MODEL_ARTIFACT.open("r", encoding="utf-8") as file:
        artifact = json.load(file)

    tokens = _tokenize(description, industry_sector, employee_type)
    critical_predictions = _predict_label(artifact["models"]["critical_risk"], tokens)
    level_predictions = _predict_label(artifact["models"]["potential_level"], tokens)
    critical_risk = critical_predictions[0]["label"]
    potential_level = level_predictions[0]["label"]

    similar = []
    token_set = set(tokens)
    for example in artifact.get("examples", []):
        example_tokens = set(
            _tokenize(
                example.get("description"),
                example.get("industry_sector"),
                example.get("critical_risk"),
            )
        )
        overlap = len(token_set & example_tokens)
        if overlap:
            similar.append((overlap, example))

    similar_incidents = [
        example for _, example in sorted(similar, key=lambda item: item[0], reverse=True)[:3]
    ]

    return {
        "predicted_critical_risk": critical_risk,
        "critical_risk_confidence": critical_predictions[0]["confidence"],
        "predicted_potential_level": potential_level,
        "potential_level_confidence": level_predictions[0]["confidence"],
        "recommended_controls": CONTROL_LIBRARY.get(
            critical_risk,
            [
                "Pause the task and run a supervisor-led job safety analysis.",
                "Verify isolation, PPE, worker position, and emergency readiness before restart.",
            ],
        ),
        "similar_incidents": similar_incidents,
    }
