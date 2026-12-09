"""Exploratory artifacts (D20) and reproduction of the original experiment.

Reproduction compares substantive content (scores, rankings, metric values) and never volatile
runtime metadata (library versions, timestamps).
"""
import json
from pathlib import Path

import pytest

from src.data_io import sha256_file
from src.pool_candidates import POOL, POOL_META, load_pools

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "data" / "runs"
RESULTS = ROOT / "results"
DOC_SIM = RUNS / "doc_similarity.json"
EXPL = RESULTS / "eval_exploratory.json"
have_sim = pytest.mark.skipif(not DOC_SIM.exists(), reason="doc similarity not built yet")
have_expl = pytest.mark.skipif(not EXPL.exists(), reason="exploratory evaluation not run yet")


def test_original_method_config_unchanged_since_pool_scoring():
    meta = json.loads((RUNS / "pool_scores.json").read_text())["meta"]
    assert meta["method_config_sha256"] == sha256_file(ROOT / "config" / "method_config.json")


def test_primary_results_reproduce_from_pool_scores():
    from src.evaluate import EVAL_CONFIG, load_judgments, run_evaluation
    cfg = json.loads(EVAL_CONFIG.read_text())
    j, _ = load_judgments([ROOT / p for p in cfg["judged_sheets"]])
    scores = json.loads((RUNS / "pool_scores.json").read_text())["methods"]
    res = run_evaluation(j, scores, load_pools(), json.loads(POOL_META.read_text())["queries"], cfg)
    stored = json.loads((RESULTS / "eval_baselines.json").read_text())
    assert res["per_query"] == stored["per_query"] and res["mean"] == stored["mean"]


def test_exploratory_config_fixed():
    x = json.loads((ROOT / "config" / "exploratory_config.json").read_text())
    assert x["xquad:given"]["lambda"] == 0.5 and x["mmr:query"]["lambda"] == 0.5
    assert x["xquad:given"]["facet_weights"] == [1 / 3] * 3
    assert "EXPLORATORY" in x["comment"] and "AFTER" in x["comment"]


@have_sim
def test_doc_similarity_complete_symmetric_bounded():
    s = json.loads(DOC_SIM.read_text())
    assert s["meta"]["pool_sha256"] == sha256_file(POOL)
    pools = load_pools()
    assert set(s["similarity"]) == set(pools)
    for q, ids in pools.items():
        m = s["similarity"][q]
        assert sorted(m) == ids and all(sorted(m[a]) == ids for a in ids)
        for a in ids:
            assert m[a][a] == pytest.approx(1.0, abs=1e-5)
            for b in ids:
                assert m[a][b] == m[b][a] and -1 <= m[a][b] <= 1 + 1e-6


@have_expl
def test_exploratory_static_methods_match_primary_results():
    e, p = json.loads(EXPL.read_text()), json.loads((RESULTS / "eval_baselines.json").read_text())
    assert e["status"].startswith("EXPLORATORY")
    for m in p["per_query"]:
        assert e["per_query"][m] == p["per_query"][m], m


@have_expl
def test_exploratory_rankings_are_permutations_of_judged_sets():
    from src.evaluate import EVAL_CONFIG, load_judgments
    j, _ = load_judgments([ROOT / p for p in json.loads(EVAL_CONFIG.read_text())["judged_sheets"]])
    e = json.loads(EXPL.read_text())
    assert len(e["per_query"]) == 7
    for m, by_q in e["rankings"].items():
        for q, ranking in by_q.items():
            assert sorted(ranking) == sorted(j[q]), (m, q)
    assert e["first_pick"]["xquad_vs_clipped_fusion"] == "10/10"


@have_expl
def test_posthoc_diagnostic_labeled_and_label_free():
    import inspect
    from src.evaluate_exploratory import coverage_diagnostic
    params = " ".join(inspect.signature(coverage_diagnostic).parameters).lower()
    assert not any(w in params for w in ("judg", "grade", "label"))
    e = json.loads(EXPL.read_text())
    assert e["posthoc_coverage_diagnostic"]["status"].startswith("POST-HOC")
    assert "Post-hoc diagnostic" in (RESULTS / "eval_exploratory.md").read_text()
