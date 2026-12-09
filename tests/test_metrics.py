"""Metrics against hand calculations; random-baseline closed forms against brute-force enumeration."""
import math
import random
from itertools import permutations

import pytest

from src.metrics import (alpha_ndcg_at_k, expected_random_alpha_ndcg, expected_random_ndcg, expected_random_s_recall,
                         greedy_ideal, mean, ndcg_at_k, s_recall_at_k)

L3 = 1 / math.log2(3)
J = {"a": (2, 0, 0), "b": (0, 2, 0), "c": (1, 1, 0), "d": (0, 0, 0)}


def test_ndcg_hand_calculation():
    # gains a=2 b=2 c=1 d=0; DCG[d,a] = 2/log2(3); IDCG@2 = 2 + 2/log2(3)
    assert ndcg_at_k(["d", "a", "b", "c"], J, 2) == pytest.approx(2 * L3 / (2 + 2 * L3))
    assert ndcg_at_k(["a", "b", "c", "d"], J, 2) == pytest.approx(1.0)


def test_ndcg_all_zero_is_zero():
    assert ndcg_at_k(["x", "y"], {"x": (0, 0, 0), "y": (0, 0, 0)}, 5) == 0.0


def test_s_recall_threshold_and_coverable_denominator():
    # F3 is covered by nobody -> denominator 2; c (grades 1,1) covers nothing at threshold 2
    assert s_recall_at_k(["a", "c", "b", "d"], J, 2) == pytest.approx(0.5)
    assert s_recall_at_k(["a", "b", "c", "d"], J, 2) == pytest.approx(1.0)
    assert s_recall_at_k(["a", "c"], J, 2, threshold=1) == pytest.approx(1.0)
    assert s_recall_at_k(["d"], {"d": (1, 0, 0)}, 5) is None


def test_alpha_ndcg_hand_calculation():
    j = {"x": (2, 2, 0), "y": (2, 0, 0), "z": (0, 2, 0)}
    # [y, x]: 1 + (0.5 + 1)/log2(3); greedy ideal [x, y]: 2 + 0.5/log2(3)
    assert greedy_ideal(j, 2, 0.5, 2) == ["x", "y"]
    assert alpha_ndcg_at_k(["y", "x", "z"], j, 2) == pytest.approx((1 + 1.5 * L3) / (2 + 0.5 * L3))
    assert alpha_ndcg_at_k(["a", "c", "b", "d"], J, 2) == pytest.approx(1 / (1 + L3))


def test_alpha_ndcg_penalizes_redundancy_ndcg_does_not():
    j = {"p": (2, 0, 0), "q": (2, 0, 0), "r": (0, 2, 0)}
    assert ndcg_at_k(["p", "q", "r"], j, 2) == ndcg_at_k(["p", "r", "q"], j, 2)
    assert alpha_ndcg_at_k(["p", "q", "r"], j, 2) < alpha_ndcg_at_k(["p", "r", "q"], j, 2)


def test_unjudged_or_duplicate_documents_rejected():
    with pytest.raises(ValueError):
        ndcg_at_k(["a", "zzz"], J, 2)
    with pytest.raises(ValueError):
        s_recall_at_k(["a", "a"], J, 2)


def brute(judgments, fn, k):
    vals = [fn(list(p), judgments, k) for p in permutations(sorted(judgments))]
    return sum(vals) / len(vals)


def random_judgments(rng, n):
    return {f"d{i:02d}": tuple(rng.choice((0, 0, 1, 2)) for _ in range(3)) for i in range(n)}


@pytest.mark.parametrize("seed", range(12))
def test_random_baseline_closed_forms_match_enumeration(seed):
    rng = random.Random(seed)
    j = random_judgments(rng, rng.choice((4, 5, 6, 7)))
    j["d99"] = (2, 1, 0)  # at least one coverable facet
    k = rng.choice((2, 3, 5))
    assert expected_random_ndcg(j, k) == pytest.approx(brute(j, ndcg_at_k, k))
    assert expected_random_s_recall(j, k) == pytest.approx(brute(j, s_recall_at_k, k))
    assert expected_random_alpha_ndcg(j, k) == pytest.approx(brute(j, alpha_ndcg_at_k, k))


def test_random_baseline_when_k_exceeds_pool():
    j = {"a": (2, 0, 0), "b": (0, 2, 1)}
    assert expected_random_ndcg(j, 5) == pytest.approx(brute(j, ndcg_at_k, 5))
    assert expected_random_s_recall(j, 5) == pytest.approx(1.0)


def test_mean_skips_undefined():
    assert mean([1.0, None, 0.0]) == 0.5
    assert mean([None]) is None
