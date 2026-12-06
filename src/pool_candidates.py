"""Build the shared, judged candidate pool for every query from five label-free retrieval sources.

Sources per query (fixed order, config pool.source_order):
    bm25:query, dense:query, dense:F1, dense:F2, dense:F3

Deterministic round-robin:
    for rank r = 1, 2, ...:
        for each source in the fixed order:
            if the source list has no rank r -> skip it (exhausted lists are skipped, never padded)
            if its rank-r paper is already pooled -> skip (deduplication by arXiv ID)
            else add it; stop when the pool reaches pool.size
    Ties inside a source list were already broken by arXiv ID when the run was written,
    so the whole procedure is deterministic.

Fill positions 1..core_size form the contractual-minimum tranche ("core"); the rest form the
"extension". Tranche membership and fill positions live ONLY in data/pool_metadata.json.
data/candidate_pool.json holds each query's pool as an alphabetically sorted ID list, so the
pool file itself carries no rank or source information.

No relevance labels, seed status or provenance are read here.

Every method is later evaluated by ranking exactly these pools (rank_within_pool).

Usage:
    python -m src.pool_candidates
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from src.data_io import (CORPUS, QUERIES, RETRIEVAL_CONFIG, ROOT, RUNS_DIR, load_config, load_corpus, load_queries,
                         read_run, sha256_file)

POOL = ROOT / "data" / "candidate_pool.json"
POOL_META = ROOT / "data" / "pool_metadata.json"


def round_robin(source_lists: list[list[str]], size: int) -> list[str]:
    pool, seen = [], set()
    depth = max((len(s) for s in source_lists), default=0)
    for r in range(depth):
        for lst in source_lists:
            if r >= len(lst):
                continue
            doc = lst[r]
            if doc in seen:
                continue
            seen.add(doc)
            pool.append(doc)
            if len(pool) == size:
                return pool
    return pool


def source_lists_for(qid: str, runs: dict[str, dict], source_order: list[str]) -> list[list[str]]:
    lists = []
    for src in source_order:
        if src == "bm25:query":
            ranking = runs["bm25"]["rankings"][qid]
        elif src == "dense:query":
            ranking = runs["dense_query"]["rankings"][qid]
        elif src.startswith("dense:F"):
            ranking = runs["dense_facets"]["rankings"][f"{qid}-{src.split(':')[1]}"]
        else:
            raise ValueError(f"unknown source {src}")
        lists.append([doc for doc, _ in ranking])
    return lists


def build_pools(queries: list[dict], runs: dict[str, dict], source_order: list[str], size: int, core_size: int):
    pools, meta = {}, {}
    for q in queries:
        lists = source_lists_for(q["qid"], runs, source_order)
        filled = round_robin(lists, size)
        pools[q["qid"]] = sorted(filled)
        meta[q["qid"]] = [{"arxiv_id": doc, "fill_position": pos,
                           "tranche": "core" if pos <= core_size else "extension",
                           "source_ranks": {src: lst.index(doc) + 1 for src, lst in zip(source_order, lists) if doc in lst}}
                          for pos, doc in enumerate(filled, start=1)]
    return pools, meta


def rank_within_pool(scores: dict[str, float], pool_ids: list[str]) -> list[str]:
    """Rank EXACTLY the judged pool by a method's scores (descending, ties by arXiv ID).

    Raises if the method did not score every pooled paper, so no method can be evaluated
    on a different or partial candidate set. Scores for papers outside the pool are ignored.
    """
    missing = [d for d in pool_ids if d not in scores]
    if missing:
        raise ValueError(f"method has no score for {len(missing)} pooled papers, e.g. {missing[:3]}")
    return sorted(pool_ids, key=lambda d: (-scores[d], d))


def load_pools(path: Path = POOL) -> dict[str, list[str]]:
    return json.loads(Path(path).read_text())["pools"]


def main() -> int:
    cfg = load_config()
    pcfg = cfg["pool"]
    queries = load_queries()
    corpus_ids = {d["arxiv_id"] for d in load_corpus()}
    run_files = {"bm25": RUNS_DIR / "bm25_query.json", "dense_query": RUNS_DIR / "dense_query.json",
                 "dense_facets": RUNS_DIR / "dense_facets.json"}
    runs = {k: read_run(p) for k, p in run_files.items()}

    pools, meta = build_pools(queries, runs, pcfg["source_order"], pcfg["size"], pcfg["core_size"])
    for qid, ids in pools.items():
        if len(ids) < pcfg["size"]:
            print(f"WARNING {qid}: only {len(ids)} candidates (all source lists exhausted)")
        assert set(ids) <= corpus_ids

    provenance = {"corpus_sha256": sha256_file(CORPUS), "queries_sha256": sha256_file(QUERIES),
                  "retrieval_config_sha256": sha256_file(RETRIEVAL_CONFIG),
                  "run_sha256": {k: sha256_file(p) for k, p in run_files.items()},
                  "source_order": pcfg["source_order"], "size": pcfg["size"], "core_size": pcfg["core_size"]}
    POOL.write_text(json.dumps({"version": 1, "n_queries": len(pools), "pools": pools}, indent=1) + "\n")
    POOL_META.write_text(json.dumps({**provenance, "pool_sha256": sha256_file(POOL), "queries": meta}, indent=1) + "\n")

    total = sum(len(v) for v in pools.values())
    core = sum(1 for m in meta.values() for e in m if e["tranche"] == "core")
    print(f"pooled {total} query-paper pairs ({core} core, {total - core} extension) for {len(pools)} queries")
    return 0


if __name__ == "__main__":
    sys.exit(main())