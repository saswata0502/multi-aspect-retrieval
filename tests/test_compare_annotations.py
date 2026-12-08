import math

import pytest

from src.compare_annotations import cohen_kappa, compare, confusion


def test_kappa_hand_calculation():
    """h=[0,0,1,1], m=[0,1,1,1]: po=0.75; marginals h(.5,.5), m(.25,.75); pe=.5 -> kappa=0.5.
    Quadratic weights on {0,1,2}: w(0,1)=1/4. Observed weighted disagreement = 1/4*1/4 = 1/16;
    expected = 1/4*(.5*.75 + .5*.25) = 1/8 -> weighted kappa = 1 - (1/16)/(1/8) = 0.5."""
    h, m = [0, 0, 1, 1], [0, 1, 1, 1]
    assert cohen_kappa(h, m) == pytest.approx(0.5)
    assert cohen_kappa(h, m, weighted=True) == pytest.approx(0.5)


def test_weighted_penalizes_distant_disagreement_more():
    near = cohen_kappa([0, 1, 2, 2], [0, 1, 2, 1], weighted=True)
    far = cohen_kappa([0, 1, 2, 2], [0, 1, 2, 0], weighted=True)
    assert near > far


def test_perfect_agreement_and_degenerate():
    assert cohen_kappa([0, 1, 2], [0, 1, 2]) == pytest.approx(1.0)
    assert math.isnan(cohen_kappa([1, 1], [1, 1]))  # no variation: kappa undefined


def test_confusion_matrix():
    assert confusion([0, 2, 2], [0, 1, 2]) == [[1, 0, 0], [0, 0, 0], [0, 1, 1]]


def row(a, g, j=""):
    return {"anon_id": a, "f1_grade": str(g[0]), "f2_grade": str(g[1]), "f3_grade": str(g[2]), "justification": j}


def test_compare_lists_disagreements_and_derived_decisions():
    human = [row("Q1-aaaaaa", (2, 0, 1), "h"), row("Q2-bbbbbb", (0, 0, 0))]
    ref = [row("Q1-aaaaaa", (1, 0, 1), "m"), row("Q2-bbbbbb", (0, 0, 0))]
    res = compare(human, ref)
    assert res["f1_grade"]["agreement"] == 0.5
    assert res["disagreements"] == [{"anon_id": "Q1-aaaaaa", "facet": "F1", "human": 2, "reference": 1,
                                     "human_justification": "h", "reference_justification": "m"}]
    assert res["max_grade"]["agreement"] == 0.5          # max grade 2 vs 1
    assert res["f1_grade_covered"]["agreement"] == 0.5   # covered (=2) vs not


def test_compare_rejects_mismatched_rows():
    with pytest.raises(ValueError):
        compare([row("Q1-aaaaaa", (0, 0, 0))], [row("Q1-bbbbbb", (0, 0, 0))])
