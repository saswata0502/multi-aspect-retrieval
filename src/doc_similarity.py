"""Document-document cosine similarities within each pool, for the EXPLORATORY MMR baseline (D20).

Separate artifact so the original experiment's pool_scores.json, configs and hashes stay unchanged.
Uses the same cached, L2-normalized document embeddings as dense:query. Label-free.

Usage:
    python -m src.doc_similarity      -> data/runs/doc_similarity.json
"""
from __future__ import annotations

import json
import sys

from src.data_io import CORPUS, RUNS_DIR, load_config, load_corpus, sha256_file
from src.pool_candidates import POOL, load_pools

DOC_SIMILARITY = RUNS_DIR / "doc_similarity.json"


def main() -> int:
    from src.semantic_retrieval import CACHE_DIR, STEncoder, cache_meta, doc_texts, load_or_compute
    dcfg = load_config()["dense"]
    corpus, pools = load_corpus(), load_pools()
    ids = [d["arxiv_id"] for d in corpus]
    enc = STEncoder(dcfg["model"], dcfg["revision"], dcfg["device"], dcfg["batch_size"], dcfg["normalize_embeddings"])
    emb, _, _ = load_or_compute(CACHE_DIR, cache_meta(enc, dcfg, sha256_file(CORPUS), ids),
                                doc_texts(corpus, dcfg["doc_template"]), enc)
    pos = {a: i for i, a in enumerate(ids)}
    sims = {qid: {a: {b: round(float(emb[pos[a]] @ emb[pos[b]]), 6) for b in pool} for a in pool}
            for qid, pool in pools.items()}
    payload = {"meta": {"corpus_sha256": sha256_file(CORPUS), "pool_sha256": sha256_file(POOL),
                        "model": dcfg["model"], "revision_sha": enc.revision_sha,
                        "similarity": "cosine (dot product of L2-normalized document embeddings)"},
               "similarity": sims}
    DOC_SIMILARITY.write_text(json.dumps(payload, indent=1) + "\n")
    print(f"wrote pairwise similarities for {len(sims)} pools -> data/runs/doc_similarity.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
