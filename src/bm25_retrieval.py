"""Method 1: BM25 (Okapi) over title + abstract.

Implemented directly (about 30 lines) instead of via rank-bm25 so that scoring can be verified
against a hand calculation (tests/test_bm25.py) and so the IDF has no hidden floor:
    idf(t)   = ln(1 + (N - df + 0.5) / (df + 0.5))          (Lucene variant, always > 0)
    score(d) = sum over query tokens t of
               idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * |d| / avgdl))
A query term that occurs twice contributes twice (standard Okapi summation over query tokens).

Usage:
    python -m src.bm25_retrieval        -> data/runs/bm25_query.json
"""
from __future__ import annotations

import math
import sys
from collections import Counter, defaultdict

import numpy as np

from src.data_io import CORPUS, QUERIES, RUNS_DIR, load_config, load_corpus, load_queries, rank_scores, sha256_file, write_run
from src.text_processing import preprocess


def doc_text(doc: dict) -> str:
    return f"{doc['title']} {doc['abstract']}"


class BM25:
    def __init__(self, tokenized_docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.N = len(tokenized_docs)
        self.doc_len = np.array([len(d) for d in tokenized_docs], dtype=float)
        self.avgdl = float(self.doc_len.mean())
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        for i, toks in enumerate(tokenized_docs):
            for term, tf in Counter(toks).items():
                self.postings[term].append((i, tf))
        self.idf = {t: math.log(1 + (self.N - len(p) + 0.5) / (len(p) + 0.5)) for t, p in self.postings.items()}

    def scores(self, query_tokens: list[str]) -> np.ndarray:
        s = np.zeros(self.N)
        norm = self.k1 * (1 - self.b + self.b * self.doc_len / self.avgdl)
        for t in query_tokens:
            for i, tf in self.postings.get(t, ()):
                s[i] += self.idf[t] * tf * (self.k1 + 1) / (tf + norm[i])
        return s


def main() -> int:
    cfg = load_config()
    corpus, queries = load_corpus(), load_queries()
    ids = [d["arxiv_id"] for d in corpus]
    index = BM25([preprocess(doc_text(d)) for d in corpus], cfg["bm25"]["k1"], cfg["bm25"]["b"])
    depth = cfg["runs"]["depth"]

    rankings, query_tokens = {}, {}
    for q in queries:
        toks = preprocess(q["text"])
        query_tokens[q["qid"]] = toks
        # only documents sharing at least one term are ranked; a shorter list is "exhausted" in pooling
        rankings[q["qid"]] = rank_scores(ids, index.scores(toks), depth, positive_only=True)

    import nltk
    meta = {"method": "BM25 Okapi (own implementation)", "k1": index.k1, "b": index.b,
            "idf": cfg["bm25"]["idf"], "fields": cfg["bm25"]["fields"],
            "preprocessing": cfg["preprocessing"]["version"], "nltk_version": nltk.__version__,
            "corpus_sha256": sha256_file(CORPUS), "queries_sha256": sha256_file(QUERIES),
            "n_docs": index.N, "avgdl": round(index.avgdl, 3), "depth": depth, "query_tokens": query_tokens}
    write_run(RUNS_DIR / "bm25_query.json", "bm25:query", meta, rankings)
    for qid, toks in query_tokens.items():
        print(f"{qid}: tokens={toks} ranked={len(rankings[qid])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())