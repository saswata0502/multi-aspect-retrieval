import hashlib

import numpy as np

from src.semantic_retrieval import cache_meta, doc_texts, load_or_compute, truncation_stats


class FakeEncoder:
    """Deterministic stand-in for the real model: no download, no torch."""
    max_seq_length = 5
    info = {"model": "fake", "revision_requested": "main", "revision_sha": "a" * 40, "max_seq_length": 5}

    def __init__(self):
        self.calls = 0

    def encode(self, texts):
        self.calls += 1
        v = np.array([[b for b in hashlib.sha256(t.encode()).digest()[:8]] for t in texts], dtype=np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True)

    def count_tokens(self, text):
        return len(text.split()) + 2  # + special tokens


CFG = {"doc_template": "{title}. {abstract}", "normalize_embeddings": True}
DOCS = [{"arxiv_id": "1", "title": "A", "abstract": "short"}, {"arxiv_id": "2", "title": "B", "abstract": "one two three four"}]


def test_doc_template():
    assert doc_texts(DOCS, CFG["doc_template"]) == ["A. short", "B. one two three four"]


def test_truncation_counted():
    t = truncation_stats(doc_texts(DOCS, CFG["doc_template"]), FakeEncoder())
    assert t["n_truncated"] == 1 and t["pct_truncated"] == 50.0 and t["max_tokens"] == 7


def test_cache_metadata_records_everything_required():
    m = cache_meta(FakeEncoder(), CFG, "c" * 64, ["1", "2"])
    for k in ("model", "revision_sha", "doc_template", "normalize_embeddings", "max_seq_length", "corpus_sha256", "ids_sha256"):
        assert k in m


def test_cache_reused_only_on_exact_match(tmp_path):
    enc, texts = FakeEncoder(), doc_texts(DOCS, CFG["doc_template"])
    meta = cache_meta(enc, CFG, "c" * 64, ["1", "2"])
    e1, stored, reused = load_or_compute(tmp_path, meta, texts, enc)
    assert not reused and enc.calls == 1 and stored["truncation"]["n_truncated"] == 1
    e2, _, reused = load_or_compute(tmp_path, meta, texts, enc)
    assert reused and enc.calls == 1 and np.array_equal(e1, e2)
    _, _, reused = load_or_compute(tmp_path, {**meta, "corpus_sha256": "d" * 64}, texts, enc)
    assert not reused and enc.calls == 2


def test_embeddings_normalized():
    e = FakeEncoder().encode(["x", "y"])
    assert np.allclose(np.linalg.norm(e, axis=1), 1.0)