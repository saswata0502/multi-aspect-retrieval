"""Score EVERY pooled paper with each ranking method, so methods are evaluated on exactly the pools (D15).

Why this exists: the stored runs are cut at depth 100, and some pooled papers (which entered
through a facet source) are not in the top 100 of bm25:query or dense:query. rank_within_pool
needs a score for every pooled paper, so scores are recomputed here over the pool only, using
the same index / embeddings / config as the runs. tests/test_evaluation.py checks that these
scores equal the stored run scores wherever both exist.

Methods (label-free; read query text, facet text, title + abstract only):
    bm25:query   BM25 score of the query text (0 if no shared term)
    dense:query  cosine similarity to the query embedding

Usage:
    python -m src.score_pools      -> data/runs/pool_scores.json
"""
from __future__ import annotations

import json
import logging
import sys

from src.bm25_retrieval import BM25, doc_text
from src.data_io import CORPUS, QUERIES, RUNS_DIR, load_config, load_corpus, load_queries, sha256_file
from src.pool_candidates import POOL, load_pools
from src.text_processing import preprocess

POOL_SCORES = RUNS_DIR / "pool_scores.json"


def bm25_pool_scores(corpus, queries, pools, cfg) -> dict[str, dict[str, float]]:
    ids = [d["arxiv_id"] for d in corpus]
    index = BM25([preprocess(doc_text(d)) for d in corpus], cfg["bm25"]["k1"], cfg["bm25"]["b"])
    pos = {a: i for i, a in enumerate(ids)}
    out = {}
    for q in queries:
        s = index.scores(preprocess(q["text"]))
        out[q["qid"]] = {a: round(float(s[pos[a]]), 6) for a in pools[q["qid"]]}
    return out


def dense_pool_scores(corpus, queries, pools, cfg) -> tuple[dict[str, dict[str, float]], dict]:
    from src.semantic_retrieval import CACHE_DIR, STEncoder, cache_meta, doc_texts, load_or_compute
    dcfg = cfg["dense"]
    ids = [d["arxiv_id"] for d in corpus]
    enc = STEncoder(dcfg["model"], dcfg["revision"], dcfg["device"], dcfg["batch_size"], dcfg["normalize_embeddings"])
    meta = cache_meta(enc, dcfg, sha256_file(CORPUS), ids)
    emb, _, _ = load_or_compute(CACHE_DIR, meta, doc_texts(corpus, dcfg["doc_template"]), enc)
    q_emb = enc.encode([q["text"] for q in queries])
    pos = {a: i for i, a in enumerate(ids)}
    out = {}
    for i, q in enumerate(queries):
        out[q["qid"]] = {a: round(float(emb[pos[a]] @ q_emb[i]), 6) for a in pools[q["qid"]]}
    return out, {"model": dcfg["model"], "revision_sha": enc.revision_sha}


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cfg = load_config()
    corpus, queries, pools = load_corpus(), load_queries(), load_pools()
    dense, dense_info = dense_pool_scores(corpus, queries, pools, cfg)
    payload = {"meta": {"corpus_sha256": sha256_file(CORPUS), "queries_sha256": sha256_file(QUERIES),
                        "pool_sha256": sha256_file(POOL), "dense": dense_info,
                        "bm25": {"k1": cfg["bm25"]["k1"], "b": cfg["bm25"]["b"],
                                 "preprocessing": cfg["preprocessing"]["version"]}},
               "methods": {"bm25:query": bm25_pool_scores(corpus, queries, pools, cfg), "dense:query": dense}}
    POOL_SCORES.write_text(json.dumps(payload, indent=1) + "\n")
    n = sum(len(v) for v in pools.values())
    print(f"scored {n} pooled pairs with {list(payload['methods'])} -> {POOL_SCORES.relative_to(RUNS_DIR.parents[1])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
