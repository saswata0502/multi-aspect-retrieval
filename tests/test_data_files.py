"""Validation gates for data files. Corpus checks are skipped until corpus.json exists."""
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
QUERIES = ROOT / "data" / "queries.json"
CORPUS = ROOT / "data" / "corpus.json"
MANIFEST = ROOT / "data" / "corpus_manifest.json"
CONFIG = ROOT / "config" / "collection_config.json"


# ------------------------------------------------------------------ queries
@pytest.fixture(scope="module")
def queries():
    return json.loads(QUERIES.read_text())["queries"]


def test_ten_queries_with_unique_ids(queries):
    assert [q["qid"] for q in queries] == [f"Q{i}" for i in range(1, 11)]


def test_three_facets_each_with_consistent_ids(queries):
    for q in queries:
        assert [f["fid"] for f in q["facets"]] == [f"{q['qid']}-F{i}" for i in (1, 2, 3)]
        assert all(f["text"].strip() for f in q["facets"])


def test_every_facet_has_guidelines(queries):
    for q in queries:
        assert q["narrative"].strip() and "TODO" not in q["narrative"], q["qid"]
        for f in q["facets"]:
            assert f["guideline"]["2"].strip() and f["guideline"]["1"].strip(), f["fid"]


def test_narratives_approved():
    """Gate: fails until you have reviewed and approved the narratives. Annotate only after this passes."""
    assert json.loads(QUERIES.read_text())["narratives_approved"] is True, \
        "review narratives/guidelines in data/queries.json, then set narratives_approved to true"


# ------------------------------------------------------------------ corpus
corpus_required = pytest.mark.skipif(not CORPUS.exists(), reason="corpus not collected yet")


@pytest.fixture(scope="module")
def corpus():
    return json.loads(CORPUS.read_text())


@corpus_required
def test_corpus_size(corpus):
    assert len(corpus) >= json.loads(CONFIG.read_text())["min_corpus_size"]


@corpus_required
def test_corpus_ids_unique_and_versionless(corpus):
    ids = [d["arxiv_id"] for d in corpus]
    assert len(ids) == len(set(ids))
    assert not any(i[-2:-1] == "v" and i[-1].isdigit() for i in ids)


@corpus_required
def test_corpus_required_fields(corpus):
    allowed = set(json.loads(CONFIG.read_text())["allowed_categories"])
    for d in corpus:
        assert d["title"] and d["abstract"] and d["url"].endswith(d["arxiv_id"])
        assert allowed.intersection(d["categories"]), d["arxiv_id"]
        assert d["sources"], d["arxiv_id"]


@corpus_required
def test_corpus_unchanged_since_freeze():
    """Detects any edit to corpus.json after collection."""
    manifest = json.loads(MANIFEST.read_text())
    assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == manifest["corpus_sha256"]


@corpus_required
def test_every_facet_search_contributed_docs(corpus):
    topics = {s for d in corpus for s in d["sources"] if s.startswith("topic:")}
    queries = json.loads(QUERIES.read_text())["queries"]
    expected = {f"topic:{f['fid']}" for q in queries for f in q["facets"]}
    assert expected <= topics, f"no docs from: {sorted(expected - topics)}"
