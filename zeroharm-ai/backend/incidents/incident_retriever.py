from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.neighbors import NearestNeighbors

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from incidents.industrial_safety_loader import CLEAN_CSV_PATH, load_and_clean_incidents
from incidents.incident_cleaner import clean_text

MODEL_DIR = PROJECT_ROOT / "models" / "incidents"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "incidents"
VECTORIZER_PATH = MODEL_DIR / "incident_tfidf_vectorizer.pkl"
RETRIEVER_PATH = MODEL_DIR / "incident_retriever.pkl"
INDEX_PATH = PROCESSED_DIR / "incident_index.csv"
_CACHED_INDEX: tuple[TfidfVectorizer, Any, pd.DataFrame] | None = None


def _ensure_clean_data() -> pd.DataFrame:
    if not CLEAN_CSV_PATH.exists():
        load_and_clean_incidents()
    return pd.read_csv(CLEAN_CSV_PATH).fillna("")


def _parse_keywords(value: Any) -> list[str]:
    text = clean_text(value)
    if text.startswith("[") and text.endswith("]"):
        try:
            parsed = json.loads(text.replace("'", '"'))
            return [clean_text(item) for item in parsed if clean_text(item)]
        except json.JSONDecodeError:
            pass
    return [item.strip() for item in text.split(",") if item.strip()]


def _index_text(row: pd.Series) -> str:
    return " ".join(
        clean_text(part)
        for part in [
            row.get("description"),
            row.get("critical_risk"),
            row.get("industry_sector"),
            row.get("accident_level"),
            row.get("potential_accident_level"),
            row.get("risk_keywords"),
        ]
        if clean_text(part)
    )


def build_incident_index() -> dict[str, Any]:
    global _CACHED_INDEX
    df = _ensure_clean_data().reset_index(drop=True)
    if "incident_id" not in df.columns:
        df.insert(0, "incident_id", range(len(df)))
    df["index_text"] = df.apply(_index_text, axis=1)
    vectorizer = TfidfVectorizer(max_features=6000, ngram_range=(1, 2), stop_words="english")
    matrix = vectorizer.fit_transform(df["index_text"].fillna(""))
    retriever = NearestNeighbors(metric="cosine", algorithm="brute")
    retriever.fit(matrix)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump({"retriever": retriever, "matrix": matrix}, RETRIEVER_PATH)
    df.to_csv(INDEX_PATH, index=False)
    _CACHED_INDEX = (vectorizer, {"retriever": retriever, "matrix": matrix}, df)
    return {
        "built": True,
        "records": int(len(df)),
        "records_with_description": int(df["description"].astype(str).str.strip().ne("").sum()),
        "index_path": str(INDEX_PATH),
        "vectorizer_path": str(VECTORIZER_PATH),
        "retriever_path": str(RETRIEVER_PATH),
    }


def _load_index() -> tuple[TfidfVectorizer, Any, pd.DataFrame]:
    global _CACHED_INDEX
    if _CACHED_INDEX is not None:
        return _CACHED_INDEX
    if not VECTORIZER_PATH.exists() or not RETRIEVER_PATH.exists() or not INDEX_PATH.exists():
        build_incident_index()
    vectorizer = joblib.load(VECTORIZER_PATH)
    retriever = joblib.load(RETRIEVER_PATH)
    df = pd.read_csv(INDEX_PATH).fillna("")
    _CACHED_INDEX = (vectorizer, retriever, df)
    return _CACHED_INDEX


def _why_similar(query: str, row: pd.Series) -> list[str]:
    text = f"{query} {row.get('description', '')} {row.get('critical_risk', '')}".lower()
    reasons = []
    checks = [
        ("maintenance activity", ("maintenance", "repair", "fan")),
        ("pressurized system", ("pressure", "pressurized", "pipe", "valve", "pump")),
        ("worker exposure", ("worker", "employee", "mechanic", "third party")),
        ("gas or chemical release", ("gas", "leak", "chemical", "solution", "sulphide")),
        ("hot work or ignition", ("hot work", "welding", "fire", "explosion")),
        ("PPE exposure", ("ppe", "helmet", "glove", "goggle")),
        ("ventilation concern", ("ventilation", "fan", "airflow")),
    ]
    for reason, tokens in checks:
        if any(token in text for token in tokens):
            reasons.append(reason)
    return reasons[:4] or ["text pattern overlap"]


def search_similar_incidents(query: str, top_k: int = 5) -> dict[str, Any]:
    vectorizer, retriever, df = _load_index()
    query_text = clean_text(query)
    matrix = retriever["matrix"]
    query_vector = vectorizer.transform([query_text])
    similarities = cosine_similarity(query_vector, matrix).flatten()
    top_indices = similarities.argsort()[::-1][: max(1, min(top_k, len(df)))]
    matches = []
    for index in top_indices:
        row = df.iloc[int(index)]
        description = clean_text(row.get("description"))
        if len(description) > 360:
            description = description[:357].rstrip() + "..."
        matches.append(
            {
                "incident_id": int(row.get("incident_id", index)),
                "similarity": round(float(similarities[index]), 4),
                "date": clean_text(row.get("date")),
                "industry_sector": clean_text(row.get("industry_sector")),
                "critical_risk": clean_text(row.get("critical_risk")),
                "accident_level": clean_text(row.get("accident_level")),
                "potential_accident_level": clean_text(row.get("potential_accident_level")),
                "description": description,
                "why_similar": _why_similar(query_text, row),
            }
        )
    return {"query": query_text, "matches": matches}


def search_by_risk_factors(risk_factors: list[str], top_k: int = 5) -> dict[str, Any]:
    return search_similar_incidents(" ".join(clean_text(item) for item in risk_factors), top_k=top_k)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-index", action="store_true")
    parser.add_argument("--query", default="")
    args = parser.parse_args()
    if args.build_index:
        print(json.dumps(build_incident_index(), indent=2))
    elif args.query:
        print(json.dumps(search_similar_incidents(args.query), indent=2))


if __name__ == "__main__":
    main()
