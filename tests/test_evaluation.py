"""Pool scores and the evaluation runner."""
import json
from pathlib import Path

import pytest

from src.data_io import read_run, sha256_file
from src.evaluate import EVAL_CONFIG, judged_tranche, load_judgments, run_evaluation
from src.pool_candidates import POOL, POOL_META, load_pools

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "data" / "runs"
POOL_SCORES = RUNS / "pool_scores.json"
BATCH1 = ROOT / "data" / "annotation" / "batch1_judged.csv"
have_scores = pytest.mark.skipif(not POOL_SCORES.exists(), reason="pool scores not built yet")


@have_scores
def test_pool_scores_cover_every_pooled_paper_on_current_pool():
    s = json.loads(POOL_SCORES.read_text())
    assert s["meta"]["pool_sha256"] == sha256_file(POOL)
    pools = load_pools()
    for m, per_q in s["methods"].items():
        assert {q: sorted(v) for q, v in per_q.items()} == pools, m


@have_scores
@pytest.mark.parametrize("method,run", [("bm25:query", "bm25_query.json"), ("dense:query", "dense_query.json")])
def test_pool_scores_equal_stored_run_scores(method, run):
    s = json.loads(POOL_SCORES.read_text())["methods"][method]
    checked = 0
    for qid, ranking in read_run(RUNS / run)["rankings"].items():
        for doc, score in ranking:
            if doc in s[qid]:
                assert s[qid][doc] == pytest.approx(score, abs=2e-6), (qid, doc)
                checked += 1
    assert checked > 50
    # pooled papers missing from a run must score at or below its cut-off (BM25 runs shorter than depth: 0)
    depth = read_run(RUNS / run)["meta"]["depth"]
    for qid, ranking in read_run(RUNS / run)["rankings"].items():
        in_run = {d for d, _ in ranking}
        floor = ranking[-1][1] if len(ranking) == depth else 0.0
        assert all(v <= floor + 1e-6 for d, v in s[qid].items() if d not in in_run), qid


def test_judged_set_must_be_core_or_full():
    pools = {"Q1": ["a", "b", "c"]}
    meta = {"Q1": [{"arxiv_id": "a", "tranche": "core"}, {"arxiv_id": "b", "tranche": "core"},
                   {"arxiv_id": "c", "tranche": "extension"}]}
    assert judged_tranche("Q1", {"a", "b"}, pools, meta) == "core"
    assert judged_tranche("Q1", {"a", "b", "c"}, pools, meta) == "full"
    with pytest.raises(ValueError):
        judged_tranche("Q1", {"a"}, pools, meta)


def test_run_evaluation_on_toy_data():
    cfg = {"k": 2, "alpha": 0.5, "coverage_threshold": 2}
    j = {"Q1": {"a": (2, 0, 0), "b": (0, 2, 0), "c": (0, 0, 0)}}
    pools = {"Q1": ["a", "b", "c"]}
    meta = {"Q1": [{"arxiv_id": d, "tranche": "core"} for d in "abc"]}
    res = run_evaluation(j, {"m": {"Q1": {"a": 3.0, "b": 2.0, "c": 1.0}}}, pools, meta, cfg)
    assert res["per_query"]["m"]["Q1"]["top_k"] == ["a", "b"]
    assert res["mean"]["m"] == {"ndcg": 1.0, "s_recall": 1.0, "alpha_ndcg": 1.0}
    assert 0 < res["mean"]["random (expected)"]["ndcg"] < 1


@pytest.mark.skipif(not BATCH1.exists(), reason="batch1 not judged")
def test_batch1_judgments_load_as_core_tranche():
    cfg = json.loads(EVAL_CONFIG.read_text())
    j, used = load_judgments([BATCH1])
    meta = json.loads(POOL_META.read_text())["queries"]
    assert used == ["data/annotation/batch1_judged.csv"]
    assert sum(len(v) for v in j.values()) == 100
    assert all(judged_tranche(q, set(v), load_pools(), meta) == "core" for q, v in j.items())
    assert cfg["k"] == 5 and cfg["alpha"] == 0.5 and cfg["coverage_threshold"] == 2


# ------------------------------------------------------------------ facet-aware methods (D9, D19)
def test_fuse_is_lambda_weighted_mean():
    from src.score_pools import fuse
    q = {"a": 0.8, "b": 0.2}
    facets = [{"a": 0.0, "b": 0.6}, {"a": 0.3, "b": 0.6}, {"a": 0.6, "b": 0.6}]
    assert fuse(q, facets, 0.5) == {"a": pytest.approx(0.55), "b": pytest.approx(0.4)}
    assert fuse(q, facets, 1.0) == q


def test_concat_text_uses_query_then_facets():
    from src.score_pools import concat_text
    q = {"text": "Q?", "facets": [{"text": "a"}, {"text": "b"}, {"text": "c"}]}
    assert concat_text(q, "{query} {f1} {f2} {f3}") == "Q? a b c"


def test_method_config_fixed_before_evaluation():
    cfg = json.loads((ROOT / "config" / "method_config.json").read_text())
    assert cfg["fusion"]["lambda"] == 0.5  # D8: fixed, never tuned on judgments


needs_fusion = pytest.mark.skipif(not POOL_SCORES.exists() or "fusion:given" not in json.loads(POOL_SCORES.read_text())["methods"],
                                  reason="fusion scores not built yet")


@needs_fusion
def test_pool_facet_scores_equal_stored_facet_run():
    s = json.loads(POOL_SCORES.read_text())["facet_scores"]["dense"]
    checked = 0
    for fid, ranking in read_run(RUNS / "dense_facets.json")["rankings"].items():
        for doc, score in ranking:
            if doc in s[fid]:
                assert s[fid][doc] == pytest.approx(score, abs=2e-6), (fid, doc)
                checked += 1
    assert checked > 100


@needs_fusion
def test_fusion_scores_recomputable_from_components():
    from src.score_pools import fuse
    s = json.loads(POOL_SCORES.read_text())
    lam = json.loads((ROOT / "config" / "method_config.json").read_text())["fusion"]["lambda"]
    for qid, qs in s["methods"]["dense:query"].items():
        facets = [s["facet_scores"]["dense"][f"{qid}-F{i}"] for i in (1, 2, 3)]
        assert s["methods"]["fusion:given"][qid] == pytest.approx(fuse(qs, facets, lam), abs=2e-6)
