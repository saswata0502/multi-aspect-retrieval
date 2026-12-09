"""Score EVERY pooled paper with each ranking method, so methods are evaluated on exactly the pools (D15).

Why this exists: the stored runs are cut at depth 100, and some pooled papers (which entered
through a facet source) are not in the top 100 of bm25:query or dense:query. rank_within_pool
needs a score for every pooled paper, so scores are recomputed here over the pool only, using
the same index / embeddings / config as the runs. tests/test_evaluation.py checks that these
scores equal the stored run scores wherever both exist.

Methods (label-free; read query text, facet text, title + abstract only):
    bm25:query          BM25 score of the query text (0 if no shared term)          [D3 arm 1, lexical]
    dense:query         cosine similarity to the query embedding                    [D3 arm 1]
    dense:query+facets  cosine to ONE embedding of "{query} {f1} {f2} {f3}"          [D3 arm 2]
    fusion:given        lambda * cos(q, d) + (1 - lambda) * mean_f cos(f, d)        [D3 arm 3, main method D9]
Fusion settings: config/method_config.json (lambda fixed at 0.5, D8).

Usage:
    python -m src.score_pools      -> data/runs/pool_scores.json
"""
from __future__ import annotations

import json
import logging
import sys

from src.bm25_retrieval import BM25, doc_text
from src.data_io import CORPUS, QUERIES, ROOT, RUNS_DIR, load_config, load_corpus, load_queries, sha256_file
from src.pool_candidates import POOL, load_pools
from src.text_processing import preprocess

POOL_SCORES = RUNS_DIR / "pool_scores.json"
METHOD_CONFIG = ROOT / "config" / "method_config.json"


def concat_text(q: dict, template: str) -> str:
    f = [x["text"] for x in q["facets"]]
    return template.format(query=q["text"], f1=f[0], f2=f[1], f3=f[2])


def fuse(query_scores: dict[str, float], facet_scores: list[dict[str, float]], lam: float) -> dict[str, float]:
    """Linear fusion (D9): lam * query score + (1 - lam) * mean facet score, per paper."""
    return {d: round(lam * s + (1 - lam) * sum(f[d] for f in facet_scores) / len(facet_scores), 6)
            for d, s in query_scores.items()}


def bm25_pool_scores(corpus, queries, pools, cfg) -> dict[str, dict[str, float]]:
    ids = [d["arxiv_id"] for d in corpus]
    index = BM25([preprocess(doc_text(d)) for d in corpus], cfg["bm25"]["k1"], cfg["bm25"]["b"])
    pos = {a: i for i, a in enumerate(ids)}
    out = {}
    for q in queries:
        s = index.scores(preprocess(q["text"]))
        out[q["qid"]] = {a: round(float(s[pos[a]]), 6) for a in pools[q["qid"]]}
    return out


def dense_pool_scores(corpus, queries, pools, cfg, mcfg) -> tuple[dict, dict, dict]:
    from src.semantic_retrieval import CACHE_DIR, STEncoder, cache_meta, doc_texts, load_or_compute
    dcfg = cfg["dense"]
    ids = [d["arxiv_id"] for d in corpus]
    enc = STEncoder(dcfg["model"], dcfg["revision"], dcfg["device"], dcfg["batch_size"], dcfg["normalize_embeddings"])
    meta = cache_meta(enc, dcfg, sha256_file(CORPUS), ids)
    emb, _, _ = load_or_compute(CACHE_DIR, meta, doc_texts(corpus, dcfg["doc_template"]), enc)
    pos = {a: i for i, a in enumerate(ids)}

    def cos(vec, qid):
        return {a: round(float(emb[pos[a]] @ vec), 6) for a in pools[qid]}

    q_emb = enc.encode([q["text"] for q in queries])
    f_emb = enc.encode([f["text"] for q in queries for f in q["facets"]])
    c_emb = enc.encode([concat_text(q, mcfg["concatenation_arm"]["input_template"]) for q in queries])
    lam = mcfg["fusion"]["lambda"]
    out = {"dense:query": {}, "dense:query+facets": {}, "fusion:given": {}}
    facet_out = {}
    fi = 0
    for i, q in enumerate(queries):
        qid = q["qid"]
        facets = [cos(f_emb[fi + j], qid) for j in range(len(q["facets"]))]
        facet_out.update({f["fid"]: sc for f, sc in zip(q["facets"], facets)})
        fi += len(q["facets"])
        out["dense:query"][qid] = cos(q_emb[i], qid)
        out["dense:query+facets"][qid] = cos(c_emb[i], qid)
        out["fusion:given"][qid] = fuse(out["dense:query"][qid], facets, lam)
    return out, facet_out, {"model": dcfg["model"], "revision_sha": enc.revision_sha}


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cfg = load_config()
    mcfg = json.loads(METHOD_CONFIG.read_text())
    corpus, queries, pools = load_corpus(), load_queries(), load_pools()
    dense, facet_scores, dense_info = dense_pool_scores(corpus, queries, pools, cfg, mcfg)
    payload = {"meta": {"corpus_sha256": sha256_file(CORPUS), "queries_sha256": sha256_file(QUERIES),
                        "pool_sha256": sha256_file(POOL), "method_config_sha256": sha256_file(METHOD_CONFIG),
                        "dense": dense_info,
                        "bm25": {"k1": cfg["bm25"]["k1"], "b": cfg["bm25"]["b"],
                                 "preprocessing": cfg["preprocessing"]["version"]}},
               "methods": {"bm25:query": bm25_pool_scores(corpus, queries, pools, cfg), **dense},
               "facet_scores": {"comment": "dense cosine to each facet text; inputs to fusion, not a ranking method",
                                "dense": facet_scores}}
    POOL_SCORES.write_text(json.dumps(payload, indent=1) + "\n")
    n = sum(len(v) for v in pools.values())
    print(f"scored {n} pooled pairs with {list(payload['methods'])} -> {POOL_SCORES.relative_to(RUNS_DIR.parents[1])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
