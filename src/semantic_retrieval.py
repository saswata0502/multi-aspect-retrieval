"""Method 2: dense semantic retrieval with a pretrained sentence-embedding model.

- Documents are embedded as "{title}. {abstract}" (config dense.doc_template).
- Embeddings are L2-normalized, so cosine similarity = dot product.
- The model is loaded from an exact Hugging Face snapshot; its resolved commit hash is recorded.
- Document embeddings are cached in data/cache/ together with metadata (model, revision, template,
  normalization, max sequence length, corpus hash, ID order, library versions). The cache is reused
  only if ALL metadata matches; otherwise embeddings are recomputed.
- Input truncation (documents longer than the model's max sequence length) is counted and recorded
  as a methodological limitation in the run metadata.
- Runs on CPU by default for numerical reproducibility.

Usage:
    python -m src.semantic_retrieval   -> data/runs/dense_query.json, data/runs/dense_facets.json
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
import sys
from pathlib import Path

import numpy as np

from src.data_io import CORPUS, QUERIES, ROOT, RUNS_DIR, load_config, load_corpus, load_queries, rank_scores, sha256_file, write_run

log = logging.getLogger("dense")
CACHE_DIR = ROOT / "data" / "cache"
HEX40 = re.compile(r"^[0-9a-f]{40}$")


def doc_texts(corpus: list[dict], template: str) -> list[str]:
    return [template.format(title=d["title"], abstract=d["abstract"]) for d in corpus]


def ids_fingerprint(ids: list[str]) -> str:
    return hashlib.sha256("\n".join(ids).encode()).hexdigest()


class STEncoder:
    """Sentence-Transformers model loaded from a pinned snapshot."""

    def __init__(self, model_name: str, revision: str, device: str, batch_size: int, normalize: bool):
        from huggingface_hub import snapshot_download
        from sentence_transformers import SentenceTransformer
        import sentence_transformers
        import torch
        path = snapshot_download(repo_id=model_name, revision=revision)
        self.revision_sha = Path(path).name
        self.model = SentenceTransformer(path, device=device)
        self.batch_size, self.normalize = batch_size, normalize
        self.max_seq_length = int(self.model.max_seq_length)
        self.info = {"model": model_name, "revision_requested": revision, "revision_sha": self.revision_sha,
                     "max_seq_length": self.max_seq_length, "device": device,
                     "sentence_transformers_version": sentence_transformers.__version__,
                     "torch_version": torch.__version__}

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self.model.encode(texts, batch_size=self.batch_size, normalize_embeddings=self.normalize,
                                            show_progress_bar=len(texts) > 100, convert_to_numpy=True), dtype=np.float32)

    def count_tokens(self, text: str) -> int:
        return len(self.model.tokenizer(text, add_special_tokens=True)["input_ids"])


def truncation_stats(texts: list[str], encoder) -> dict:
    lengths = [encoder.count_tokens(t) for t in texts]
    n_trunc = sum(n > encoder.max_seq_length for n in lengths)
    return {"max_seq_length": encoder.max_seq_length, "n_texts": len(texts), "n_truncated": n_trunc,
            "pct_truncated": round(100 * n_trunc / len(texts), 2), "max_tokens": max(lengths),
            "median_tokens": int(np.median(lengths))}


def cache_meta(encoder, cfg_dense: dict, corpus_sha: str, ids: list[str]) -> dict:
    """Cache key. Uses the RESOLVED commit (revision_sha), not the requested name ('main' vs. a pinned hash
    of the same commit load identical weights and must not invalidate the cache)."""
    info = {k: v for k, v in encoder.info.items() if k != "revision_requested"}
    return {**info, "doc_template": cfg_dense["doc_template"], "normalize_embeddings": cfg_dense["normalize_embeddings"],
            "corpus_sha256": corpus_sha, "ids_sha256": ids_fingerprint(ids), "n_docs": len(ids)}


def load_or_compute(cache_dir: Path, meta: dict, texts: list[str], encoder) -> tuple[np.ndarray, dict, bool]:
    """Returns (embeddings, stored_meta, reused). Reuses the cache only on an exact metadata match."""
    arr_path, meta_path = cache_dir / "doc_embeddings.npy", cache_dir / "doc_embeddings.meta.json"
    if arr_path.exists() and meta_path.exists():
        stored = json.loads(meta_path.read_text())
        if stored["key"] == meta:
            emb = np.load(arr_path)
            if emb.shape[0] == meta["n_docs"]:
                return emb, stored, True
        log.warning("embedding cache metadata differs from current configuration; recomputing")
    emb = encoder.encode(texts)
    stored = {"key": meta, "truncation": truncation_stats(texts, encoder), "shape": list(emb.shape)}
    cache_dir.mkdir(parents=True, exist_ok=True)
    np.save(arr_path, emb)
    meta_path.write_text(json.dumps(stored, indent=2) + "\n")
    return emb, stored, False


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cfg = load_config()
    dcfg, depth = cfg["dense"], cfg["runs"]["depth"]
    corpus, queries = load_corpus(), load_queries()
    ids = [d["arxiv_id"] for d in corpus]

    enc = STEncoder(dcfg["model"], dcfg["revision"], dcfg["device"], dcfg["batch_size"], dcfg["normalize_embeddings"])
    if not HEX40.match(dcfg["revision"]):
        log.warning("config dense.revision is '%s'. Pin it to the resolved commit %s for exact reproducibility.",
                    dcfg["revision"], enc.revision_sha)

    meta = cache_meta(enc, dcfg, sha256_file(CORPUS), ids)
    emb, stored, reused = load_or_compute(CACHE_DIR, meta, doc_texts(corpus, dcfg["doc_template"]), enc)
    t = stored["truncation"]
    log.info("document embeddings %s (%s); truncated %d/%d docs (%.1f%%) at %d tokens",
             stored["shape"], "cache" if reused else "computed", t["n_truncated"], t["n_texts"], t["pct_truncated"],
             t["max_seq_length"])

    q_texts = [q["text"] for q in queries]
    f_items = [(f["fid"], f["text"]) for q in queries for f in q["facets"]]
    q_emb, f_emb = enc.encode(q_texts), enc.encode([x for _, x in f_items])

    run_meta = {**stored["key"], "revision_requested": dcfg["revision"], "doc_truncation": t, "queries_sha256": sha256_file(QUERIES), "depth": depth,
                "similarity": "cosine (dot product of L2-normalized embeddings)",
                "query_truncation": truncation_stats(q_texts + [x for _, x in f_items], enc)}
    write_run(RUNS_DIR / "dense_query.json", "dense:query", {**run_meta, "input": "query text"},
              {q["qid"]: rank_scores(ids, emb @ q_emb[i], depth) for i, q in enumerate(queries)})
    write_run(RUNS_DIR / "dense_facets.json", "dense:facets", {**run_meta, "input": "facet text (no query prefix)"},
              {fid: rank_scores(ids, emb @ f_emb[i], depth) for i, (fid, _) in enumerate(f_items)})
    log.info("wrote dense_query.json and dense_facets.json (revision %s)", enc.revision_sha)
    return 0


if __name__ == "__main__":
    sys.exit(main())