"""Post-hoc facet entropy (D21): definitions, edge cases, Spearman handling, leakage separation."""
import json
import math
from pathlib import Path

import pytest

from src.facet_entropy import entropy, normalized_entropy, query_entropy, spearman

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "facet_entropy.json"


def test_uniform_is_maximal():
    assert entropy([4, 4, 4]) == pytest.approx(math.log2(3))
    assert normalized_entropy([4, 4, 4]) == pytest.approx(1.0)


def test_single_facet_is_zero():
    assert entropy([5, 0, 0]) == 0.0
    assert normalized_entropy([0, 0, 7]) == 0.0


def test_zero_count_facet_contributes_nothing():
    # Q7-like counts: p = (0.75, 0, 0.25)
    expected = -(0.75 * math.log2(0.75) + 0.25 * math.log2(0.25))
    assert entropy([3, 0, 1]) == pytest.approx(expected)
    assert normalized_entropy([3, 0, 1]) == pytest.approx(expected / math.log2(3))


def test_no_substantive_relevance_is_undefined():
    assert entropy([0, 0, 0]) is None and normalized_entropy([0, 0, 0]) is None


def test_negative_counts_rejected():
    with pytest.raises(ValueError):
        entropy([1, -1, 2])


def test_no_categorical_bands():
    # Normalized entropy is reported as a continuous value only (no balanced/imbalanced categories).
    r = query_entropy({"a": (2, 0, 1), "b": (2, 2, 0)})
    assert "band" not in r
    res = json.loads(RES.read_text())
    assert all("band" not in q for q in res["per_query"].values()) and "bands" not in res["summary"]


def test_query_entropy_counts_primary_and_sensitivity():
    j = {"a": (2, 0, 1), "b": (2, 2, 0), "c": (1, 0, 0), "d": (0, 0, 0)}
    r = query_entropy(j)
    assert r["grade2_counts"] == [2, 1, 0] and r["total_grade2"] == 3 and r["coverable_facets"] == 2
    assert r["sensitivity_grade_ge1_counts"] == [3, 1, 1]
    assert r["papers_with_any_grade2"] == 2
    assert r["normalized_entropy"] == pytest.approx(normalized_entropy([2, 1, 0]))


def test_spearman_perfect_and_reversed():
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40])["rho"] == 1.0
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1])["rho"] == -1.0


def test_spearman_ties_use_average_ranks():
    # x ranks (1.5, 1.5, 3, 4); y ranks (1, 2, 3, 4): Pearson of ranks
    r = spearman([1, 1, 2, 3], [1, 2, 3, 4])["rho"]
    assert r == pytest.approx(0.9487, abs=1e-4)


def test_spearman_constant_or_too_few_is_undefined():
    assert spearman([1, 1, 1, 1], [1, 2, 3, 4])["rho"] is None
    assert spearman([1, 2, 3], [5, 5, 5])["rho"] is None
    assert spearman([1, 2], [1, 2])["rho"] is None


def test_spearman_skips_undefined_pairs():
    r = spearman([1, 2, None, 4, 5], [2, 4, 9, 8, 10])
    assert r["n"] == 4 and r["rho"] == 1.0


def test_entropy_module_not_used_by_ranking_code():
    from tests.test_leakage import RANKING_MODULES, SRC, executable_code
    for m in RANKING_MODULES:
        code = executable_code(SRC / m)
        assert "facet_entropy" not in code and "report_analysis" not in code, m


@pytest.mark.skipif(not RES.exists(), reason="entropy not computed yet")
def test_entropy_results_labelled_and_consistent():
    r = json.loads(RES.read_text())
    assert r["status"].startswith("POST-HOC") and "not the corpus" in r["scope"]
    assert set(r["per_query"]) == {f"Q{i}" for i in range(1, 11)}
    for q, v in r["per_query"].items():
        assert sum(v["grade2_counts"]) == v["total_grade2"]
        assert v["normalized_entropy"] == pytest.approx(normalized_entropy(v["grade2_counts"]))
    assert r["per_query"]["Q7"]["coverable_facets"] == 2 and r["per_query"]["Q7"]["grade2_counts"][1] == 0
    mean = sum(v["normalized_entropy"] for v in r["per_query"].values()) / 10
    assert r["summary"]["mean_normalized_entropy"] == pytest.approx(mean)
