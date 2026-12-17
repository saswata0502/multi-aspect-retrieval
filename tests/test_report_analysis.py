"""Report analyses: numbers must match the committed experimental outputs exactly."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
have = pytest.mark.skipif(not (RES / "ablation.json").exists(), reason="report analysis not run yet")


def test_wtl_and_auc_helpers():
    from src.report_analysis import auc, wtl
    assert wtl([0.1, 0.0, -0.2, 1e-12]) == {"wins": 1, "ties": 2, "losses": 1}
    assert auc([0.9, 0.8], [0.1, 0.2]) == 1.0 and auc([0.1], [0.9]) == 0.0
    assert auc([0.5], [0.5]) == 0.5 and auc([], [0.3]) is None


@have
def test_ablation_matches_stored_results():
    ab = json.loads((RES / "ablation.json").read_text())
    ex = json.loads((RES / "eval_exploratory.json").read_text())
    pq = ex["per_query"]
    for name, c in ab["comparisons"].items():
        a, b = (ab["arms"][x] for x in name.split(" vs "))
        for m, r in c["metrics"].items():
            assert r["mean_a"] == ex["mean"][a][m] and r["mean_b"] == ex["mean"][b][m]
            assert r["abs_diff"] == pytest.approx(ex["mean"][a][m] - ex["mean"][b][m])
            assert r["rel_pct"] == pytest.approx(100 * r["abs_diff"] / r["mean_b"])
            for q, d in r["per_query_diff"].items():
                assert d == pytest.approx(pq[a][q][m] - pq[b][q][m], abs=1e-6)
            assert r["wins"] + r["ties"] + r["losses"] == 10
            # mean of per-query differences equals the difference of means
            assert sum(r["per_query_diff"].values()) / 10 == pytest.approx(r["abs_diff"], abs=1e-5)


@have
def test_case_studies_reproduce_stored_rankings_and_grades():
    from src.evaluate import EVAL_CONFIG, load_judgments
    j, _ = load_judgments([ROOT / p for p in json.loads(EVAL_CONFIG.read_text())["judged_sheets"]])
    cs = json.loads((RES / "case_studies.json").read_text())["cases"]
    ex = json.loads((RES / "eval_exploratory.json").read_text())
    assert {"Q5", "Q6", "Q2"} <= set(cs)
    for q, c in cs.items():
        for m, r in c["methods"].items():
            assert [d["arxiv_id"] for d in r["top5"]] == ex["rankings"][m][q][:5]
            assert all(tuple(d["grades"]) == j[q][d["arxiv_id"]] for d in r["top5"])
            assert r["metrics"]["s_recall"] == ex["per_query"][m][q]["s_recall"]
        assert [s["selected"] for s in c["xquad_trace"]] == ex["rankings"]["xquad:given"][q][:5]
        assert [s["selected"] for s in c["mmr_trace"]] == ex["rankings"]["mmr:query"][q][:5]
        cov = [s["estimated_coverage_after"] for s in c["xquad_trace"]]
        assert all(b >= a for x, y in zip(cov, cov[1:]) for a, b in zip(x, y))   # coverage never decreases


@have
def test_uncertainty_distribution_matches_sheet():
    u = json.loads((RES / "annotation_uncertainty.json").read_text())
    assert u["n_rows"] == 100 and u["n_uncertain"] == 22 and sum(u["per_query"].values()) == 22


@have
def test_outputs_labelled():
    assert "PRE-SPECIFIED" in json.loads((RES / "ablation.json").read_text())["status"]
    assert "POST-HOC" in json.loads((RES / "failure_cases.json").read_text())["status"]
    assert "xQuAD" in (RES / "failure_cases.md").read_text() and "not the standard" in (RES / "failure_cases.md").read_text()
