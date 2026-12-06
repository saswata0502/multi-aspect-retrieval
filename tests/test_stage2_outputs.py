"""Validation of Stage 2 outputs. Each group is skipped until its files exist."""
import csv
import json
import re
from pathlib import Path

import pytest

from src.data_io import CORPUS, QUERIES, RETRIEVAL_CONFIG, load_config, load_corpus, load_queries, read_run, sha256_file

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "data" / "runs"
POOL = ROOT / "data" / "candidate_pool.json"
POOL_META = ROOT / "data" / "pool_metadata.json"
ANN = ROOT / "data" / "annotation"

have_runs = pytest.mark.skipif(not (RUNS / "dense_facets.json").exists(), reason="runs not built yet")
have_pool = pytest.mark.skipif(not POOL.exists(), reason="pool not built yet")
have_sheets = pytest.mark.skipif(not (ANN / "batch1.csv").exists(), reason="sheets not built yet")


# ------------------------------------------------------------------ runs
@have_runs
def test_runs_cover_every_query_and_facet_on_frozen_data():
    qs = load_queries()
    corpus_ids = {d["arxiv_id"] for d in load_corpus()}
    expected = {"bm25_query.json": {q["qid"] for q in qs}, "dense_query.json": {q["qid"] for q in qs},
                "dense_facets.json": {f["fid"] for q in qs for f in q["facets"]}}
    for name, keys in expected.items():
        run = read_run(RUNS / name)
        assert set(run["rankings"]) == keys, name
        assert run["meta"]["corpus_sha256"] == sha256_file(CORPUS), f"{name} built on a different corpus"
        for ranking in run["rankings"].values():
            ids = [d for d, _ in ranking]
            assert len(ids) == len(set(ids)) and set(ids) <= corpus_ids and len(ids) <= run["meta"]["depth"]
            assert [s for _, s in ranking] == sorted((s for _, s in ranking), reverse=True)


@have_runs
def test_dense_model_revision_pinned_and_recorded():
    rev = load_config()["dense"]["revision"]
    meta = read_run(RUNS / "dense_query.json")["meta"]
    assert re.fullmatch(r"[0-9a-f]{40}", rev), "pin config dense.revision to the resolved commit hash"
    assert meta["revision_sha"] == rev
    assert {"model", "doc_template", "max_seq_length", "doc_truncation"} <= set(meta)


# ------------------------------------------------------------------ pools
@have_pool
def test_pools_complete_and_consistent_with_metadata():
    cfg = load_config()["pool"]
    pools = json.loads(POOL.read_text())["pools"]
    meta = json.loads(POOL_META.read_text())
    corpus_ids = {d["arxiv_id"] for d in load_corpus()}
    assert meta["pool_sha256"] == sha256_file(POOL), "candidate_pool.json edited after pooling"
    assert meta["corpus_sha256"] == sha256_file(CORPUS)
    assert set(pools) == {q["qid"] for q in load_queries()}
    for qid, ids in pools.items():
        entries = meta["queries"][qid]
        assert len(ids) == cfg["size"] and ids == sorted(ids) and set(ids) <= corpus_ids
        assert sorted(e["arxiv_id"] for e in entries) == ids
        assert [e["fill_position"] for e in entries] == list(range(1, len(ids) + 1))
        assert all((e["tranche"] == "core") == (e["fill_position"] <= cfg["core_size"]) for e in entries)
        assert all(e["source_ranks"] for e in entries)  # every pooled paper came from a retrieval source


@have_pool
def test_pools_reproducible_from_runs():
    from src.pool_candidates import build_pools
    cfg = load_config()["pool"]
    runs = {"bm25": read_run(RUNS / "bm25_query.json"), "dense_query": read_run(RUNS / "dense_query.json"),
            "dense_facets": read_run(RUNS / "dense_facets.json")}
    pools, _ = build_pools(load_queries(), runs, cfg["source_order"], cfg["size"], cfg["core_size"])
    assert pools == json.loads(POOL.read_text())["pools"]


@have_pool
def test_pool_built_with_current_config_and_queries():
    meta = json.loads(POOL_META.read_text())
    assert meta["queries_sha256"] == sha256_file(QUERIES), "queries.json changed after pooling (must be logged)"
    assert meta["retrieval_config_sha256"] == sha256_file(RETRIEVAL_CONFIG), "retrieval config changed after pooling"


# ------------------------------------------------------------------ annotation sheets
@have_sheets
def test_sheets_match_pool_exactly_and_hide_identity():
    from src.annotation_sheet import COLUMNS
    key = json.loads((ANN / "key.json").read_text())["map"]
    pools = json.loads(POOL.read_text())["pools"]
    meta = json.loads(POOL_META.read_text())["queries"]
    core = {(q, e["arxiv_id"]) for q, es in meta.items() for e in es if e["tranche"] == "core"}
    seen = {}
    for name in ("batch1.csv", "batch2.csv"):
        text = (ANN / name).read_text(encoding="utf-8-sig")
        rows = list(csv.DictReader(text.splitlines()))
        assert list(rows[0]) == COLUMNS
        for r in rows:
            q, a = key[r["anon_id"]]["qid"], key[r["anon_id"]]["arxiv_id"]
            assert r["qid"] == q and a not in r["anon_id"]
            assert ((q, a) in core) == (name == "batch1.csv")
            seen[r["anon_id"]] = (q, a)
    assert set(seen) == set(key)
    assert {(q, a) for q, a in seen.values()} == {(q, a) for q, ids in pools.items() for a in ids}