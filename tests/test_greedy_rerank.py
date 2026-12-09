"""Synthetic tests for the exploratory greedy rerankers (D20)."""
import inspect
import math
import random

import pytest

from src.greedy_rerank import clip01, clipped_fusion_scores, mmr_rerank, validate_cosines, xquad_rerank

# a and b are near-duplicates strong on F1; c is the only F2 paper
Q = {"a": 0.6, "b": 0.6, "c": 0.5}
F = [{"a": 0.9, "b": 0.88, "c": 0.0}, {"a": 0.0, "b": 0.0, "c": 0.8}, {"a": 0.0, "b": 0.0, "c": 0.0}]
SIM = {"a": {"a": 1.0, "b": 0.95, "c": 0.2}, "b": {"a": 0.95, "b": 1.0, "c": 0.2}, "c": {"a": 0.2, "b": 0.2, "c": 1.0}}


def rand_inputs(rng, n, lo=-1.0):
    ids = [f"d{i:02d}" for i in range(n)]
    q = {d: rng.uniform(lo, 1) for d in ids}
    f = [{d: rng.uniform(lo, 1) for d in ids} for _ in range(3)]
    sim = {a: {b: (1.0 if a == b else None) for b in ids} for a in ids}
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            sim[a][b] = sim[b][a] = rng.uniform(lo, 1)
    return ids, q, f, sim


# ------------------------------------------------------------------ coverage and redundancy
def test_coverage_starts_at_zero_and_is_running_max():
    ranking, trace = xquad_rerank(["a", "b", "c"], Q, F)
    assert trace[0]["coverage_before"] == [0.0, 0.0, 0.0]
    assert ranking[0] == "a"
    assert trace[1]["coverage_before"] == [0.9, 0.0, 0.0]
    assert trace[2]["coverage_before"] == [0.9, 0.8, 0.0]   # c picked second; b (0.88 < 0.9) cannot raise F1


def test_coverage_never_decreases_when_weaker_paper_selected():
    _, trace = xquad_rerank(["a", "b"], {"a": 0.5, "b": 0.5}, [{"a": 0.9, "b": 0.3}, {"a": 0.0, "b": 0.0}, {"a": 0, "b": 0}])
    assert trace[1]["coverage_before"][0] == 0.9


def test_redundancy_penalty_xquad_prefers_uncovered_facet():
    fusion_order = sorted(Q, key=lambda d: -clipped_fusion_scores(list(Q), Q, F)[d])
    assert fusion_order == ["a", "b", "c"]                        # static fusion keeps the duplicate second
    assert xquad_rerank(["a", "b", "c"], Q, F)[0] == ["a", "c", "b"]


def test_redundancy_penalty_mmr_prefers_dissimilar_paper():
    ranking, trace = mmr_rerank(["a", "b", "c"], Q, SIM)
    assert ranking == ["a", "c", "b"]
    assert trace[1]["all_scores"]["b"] == pytest.approx(0.5 * 0.6 - 0.5 * 0.95)  # negative, not clipped
    assert trace[1]["all_scores"]["b"] < 0


def test_scores_recomputed_after_every_selection():
    _, trace = xquad_rerank(["a", "b", "c"], Q, F)
    assert trace[0]["all_scores"]["b"] != trace[1]["all_scores"]["b"]


# ------------------------------------------------------------------ ties, determinism, edge cases
def test_ties_broken_by_arxiv_id():
    q = {"z": 0.5, "m": 0.5, "a": 0.5}
    f = [{d: 0.4 for d in q}] * 3
    assert xquad_rerank(["z", "m", "a"], q, f)[0][0] == "a"
    sim = {x: {y: 0.3 for y in q} for x in q}
    assert mmr_rerank(["z", "m", "a"], q, sim)[0] == ["a", "m", "z"]


def test_float_noise_does_not_decide_ties():
    q = {"b": 0.1 + 0.2, "a": 0.3}  # 0.30000000000000004 vs 0.3
    assert mmr_rerank(["b", "a"], q, {"a": {"b": 0.0}, "b": {"a": 0.0}})[0] == ["a", "b"]


@pytest.mark.parametrize("seed", range(5))
def test_deterministic_and_input_order_independent(seed):
    ids, q, f, sim = rand_inputs(random.Random(seed), 8)
    shuffled = ids[::-1]
    assert xquad_rerank(ids, q, f)[0] == xquad_rerank(shuffled, q, f)[0] == xquad_rerank(ids, q, f)[0]
    assert mmr_rerank(ids, q, sim)[0] == mmr_rerank(shuffled, q, sim)[0]


def test_empty_candidate_set():
    assert xquad_rerank([], {}, [{}, {}, {}]) == ([], [])
    assert mmr_rerank([], {}, {}) == ([], [])


def test_single_document_pool():
    assert xquad_rerank(["x"], {"x": 0.4}, [{"x": 0.1}] * 3)[0] == ["x"]
    assert mmr_rerank(["x"], {"x": 0.4}, {"x": {"x": 1.0}})[0] == ["x"]


@pytest.mark.parametrize("seed", range(5))
def test_output_is_permutation_of_candidates(seed):
    ids, q, f, sim = rand_inputs(random.Random(seed), 9)
    assert sorted(xquad_rerank(ids, q, f)[0]) == sorted(ids)
    assert sorted(mmr_rerank(ids, q, sim)[0]) == sorted(ids)


# ------------------------------------------------------------------ bounds
@pytest.mark.parametrize("seed", range(20))
def test_score_bounds(seed):
    rng = random.Random(seed)
    ids, q, f, sim = rand_inputs(rng, rng.randint(2, 10))
    lam = rng.choice((0.0, 0.3, 0.5, 1.0))
    for step in xquad_rerank(ids, q, f, lam)[1]:
        assert all(-1e-12 <= s <= 1 + 1e-12 for s in step["all_scores"].values())
    for step in mmr_rerank(ids, q, sim, lam)[1]:
        assert all(-(1 - lam) - 1e-12 <= s <= lam + 1e-12 for s in step["all_scores"].values())


def test_mmr_bounds_attained_not_clipped():
    q = {"a": 1.0, "b": 0.0}
    _, trace = mmr_rerank(["a", "b"], q, {"a": {"b": 1.0}, "b": {"a": 1.0}}, 0.5)
    assert trace[0]["score"] == 0.5 and trace[1]["score"] == -0.5


# ------------------------------------------------------------------ first-pick equivalence (clipped cosines)
@pytest.mark.parametrize("seed", range(20))
def test_xquad_first_pick_equals_clipped_fusion(seed):
    ids, q, f, _ = rand_inputs(random.Random(seed), 8)
    ranking, trace = xquad_rerank(ids, q, f)
    fused = clipped_fusion_scores(ids, q, f)
    assert trace[0]["all_scores"] == pytest.approx(fused)
    assert ranking[0] == min(ids, key=lambda d: (-round(fused[d], 12), d))


@pytest.mark.parametrize("seed", range(20))
def test_mmr_first_pick_equals_clipped_query_ranking(seed):
    ids, q, _, sim = rand_inputs(random.Random(seed), 8)
    assert mmr_rerank(ids, q, sim)[0][0] == min(ids, key=lambda d: (-round(clip01(q[d]), 12), d))


def test_clipped_and_raw_fusion_can_differ():
    q = {"a": 0.30, "b": 0.31}
    f = [{"a": 0.2, "b": -0.9}, {"a": 0.0, "b": 0.0}, {"a": 0.0, "b": 0.0}]
    raw = {d: 0.5 * q[d] + 0.5 * sum(x[d] for x in f) / 3 for d in q}
    assert max(raw, key=raw.get) == "a"
    assert xquad_rerank(["a", "b"], q, f)[0][0] == "a"
    f2 = [{"a": -0.9, "b": 0.0}, {"a": 0.0, "b": 0.0}, {"a": 0.0, "b": 0.0}]
    raw2 = {d: 0.5 * q[d] + 0.5 * sum(x[d] for x in f2) / 3 for d in q}
    assert max(raw2, key=raw2.get) == "b" and xquad_rerank(["a", "b"], q, f2)[0][0] == "b"
    q3, f3 = {"a": -0.5, "b": -0.1}, [{"a": 0.0, "b": 0.0}] * 3   # raw prefers b; clipped ties -> a by ID
    assert xquad_rerank(["a", "b"], q3, f3)[0][0] == "a"


# ------------------------------------------------------------------ input validation
@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf, 1.5, -1.2, "0.3", None])
def test_invalid_cosines_rejected(bad):
    with pytest.raises(ValueError):
        validate_cosines({"x": bad}, "t")
    with pytest.raises(ValueError):
        xquad_rerank(["x"], {"x": bad}, [{"x": 0.1}] * 3)
    with pytest.raises(ValueError):
        mmr_rerank(["x", "y"], {"x": 0.1, "y": 0.1}, {"x": {"y": bad}, "y": {"x": bad}})


def test_invalid_parameters_rejected():
    with pytest.raises(ValueError):
        xquad_rerank(["x"], {"x": 0.1}, [{"x": 0.1}] * 3, lam=1.5)
    with pytest.raises(ValueError):
        xquad_rerank(["x"], {"x": 0.1}, [{"x": 0.1}] * 3, weights=[0.5, 0.5, 0.5])
    with pytest.raises(ValueError):
        xquad_rerank(["x", "x"], {"x": 0.1}, [{"x": 0.1}] * 3)
    with pytest.raises(ValueError):
        mmr_rerank(["x"], {"x": 0.1}, {"x": {}}, lam=-0.1)


# ------------------------------------------------------------------ label leakage
def test_rerankers_take_no_label_inputs():
    from src.evaluate_exploratory import exploratory_rankings
    for fn in (xquad_rerank, mmr_rerank, exploratory_rankings):
        params = " ".join(inspect.signature(fn).parameters).lower()
        assert not any(w in params for w in ("judg", "grade", "label", "qrel", "annot"))


def test_rankings_unchanged_when_judgments_altered():
    from src.evaluate_exploratory import run
    ecfg = {"k": 2, "alpha": 0.5, "coverage_threshold": 2}
    xcfg = {"xquad:given": {"lambda": 0.5, "facet_weights": [1 / 3] * 3}, "mmr:query": {"lambda": 0.5}}
    ids = ["a", "b", "c"]
    methods = {m: {"Q6": {"a": 0.6, "b": 0.6, "c": 0.5}} for m in
               ("bm25:query", "dense:query", "dense:query+facets", "fusion:given")}
    ps = {"methods": methods, "facet_scores": {"dense": {f"Q6-F{i + 1}": F[i] for i in range(3)}}}
    ds = {"similarity": {"Q6": SIM}}
    j1 = {"Q6": {"a": (2, 0, 0), "b": (2, 0, 0), "c": (0, 2, 0)}}
    j2 = {"Q6": {"a": (0, 0, 0), "b": (0, 2, 2), "c": (2, 0, 0)}}
    r1, r2 = run(j1, ps, ds, xcfg, ecfg), run(j2, ps, ds, xcfg, ecfg)
    assert r1["rankings"] == r2["rankings"]
    assert r1["rankings"]["xquad:given"]["Q6"] == ["a", "c", "b"]
    assert r1["per_query"]["xquad:given"] != r2["per_query"]["xquad:given"]  # only scoring changes
    assert set(r1["rankings"]["mmr:query"]["Q6"]) == set(ids)
