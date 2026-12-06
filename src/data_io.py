"""Shared, leakage-safe data access for all retrieval, pooling and evaluation code.

Ranking code must load data ONLY through these functions:
  load_corpus()   -> papers with ranking-visible fields only (asserted)
  load_queries()  -> query text + facet text only (narratives and guidelines are stripped)
Provenance, seed status, narratives, guidelines and relevance judgments are never returned here.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus.json"
QUERIES = ROOT / "data" / "queries.json"
RETRIEVAL_CONFIG = ROOT / "config" / "retrieval_config.json"
RUNS_DIR = ROOT / "data" / "runs"

RANKING_VISIBLE_FIELDS = {"arxiv_id", "title", "abstract", "categories", "primary_category", "published", "url"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_corpus(path: Path = CORPUS) -> list[dict]:
    docs = json.loads(Path(path).read_text())
    for d in docs:
        if set(d) != RANKING_VISIBLE_FIELDS:
            raise ValueError(f"{d.get('arxiv_id')}: corpus record has non-ranking fields {set(d) - RANKING_VISIBLE_FIELDS}")
    return docs


def load_queries(path: Path = QUERIES) -> list[dict]:
    """Query and facet TEXT only. Narratives/guidelines are annotation material, not ranking input."""
    raw = json.loads(Path(path).read_text())["queries"]
    return [{"qid": q["qid"], "text": q["text"],
             "facets": [{"fid": f["fid"], "text": f["text"]} for f in q["facets"]]} for q in raw]


def load_config(path: Path = RETRIEVAL_CONFIG) -> dict:
    return json.loads(Path(path).read_text())


def rank_scores(ids: list[str], scores, depth: int | None = None, positive_only: bool = False) -> list[tuple[str, float]]:
    """Deterministic ranking: score descending, ties broken by arXiv ID ascending."""
    pairs = [(i, float(s)) for i, s in zip(ids, scores) if not positive_only or s > 0]
    pairs.sort(key=lambda p: (-p[1], p[0]))
    return pairs[:depth] if depth else pairs


def write_run(path: Path, name: str, meta: dict, rankings: dict[str, list[tuple[str, float]]]) -> None:
    payload = {"run": name, "meta": meta,
               "rankings": {k: [[i, round(s, 6)] for i, s in v] for k, v in rankings.items()}}
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, indent=1) + "\n")


def read_run(path: Path) -> dict:
    return json.loads(Path(path).read_text())