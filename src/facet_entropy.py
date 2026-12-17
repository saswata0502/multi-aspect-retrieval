"""POST-HOC facet entropy analysis (D21), prompted by presentation feedback after all experiments were run.

Describes how substantive relevance is distributed over the three facets WITHIN EACH QUERY'S JUDGED
CANDIDATE POOL (batch1, 10 papers per query). It does not describe the corpus, and it is not the
facet coverage of a ranked list (that is S-recall@r). Evaluation-side code: it reads judgments and
must never be imported by ranking code (enforced in tests/test_leakage.py). Nothing here changes
any ranking method.

Per query q and facet f:
    n_f      = number of judged papers with grade(f) == 2          (primary: substantive relevance)
    n_f(>=1) = number of judged papers with grade(f) >= 1          (sensitivity analysis)
    p_f      = n_f / sum_f n_f
    H        = -sum_f p_f log2 p_f      (0 log 0 = 0; facets with n_f = 0 contribute 0)
    H_norm   = H / log2(3)              (1 = perfectly balanced over 3 facets)
    undefined (None) if sum_f n_f = 0 (no substantive relevance in the pool)
Also reported: total substantive judgments (relevance density) and coverable facets (n_f > 0),
because entropy alone ignores how much relevance there is.

Associations with method results: Spearman rank correlation over queries, descriptive only
(n = 10; no p-values, no causal claims). Undefined (None) when either variable is constant.

Usage:
    python -m src.facet_entropy     -> results/facet_entropy.json, results/facet_entropy.md
"""
from __future__ import annotations

import json
import math
import sys

from src.data_io import ROOT
from src.evaluate import EVAL_CONFIG, RANDOM, RESULTS, load_judgments

EXPL_RESULTS = RESULTS / "eval_exploratory.json"
N_FACETS = 3
# Descriptive bands for H_norm (a reporting convention, not a statistical test).
BANDS = ((0.95, "balanced"), (0.85, "moderately balanced"), (0.0, "imbalanced"))
METHODS = [RANDOM, "bm25:query", "dense:query", "dense:query+facets", "fusion:given", "xquad:given", "mmr:query"]
CONTRASTS = {"dense:query+facets - dense:query": ("dense:query+facets", "dense:query"),
             "fusion:given - dense:query": ("fusion:given", "dense:query"),
             "xquad:given - fusion:given": ("xquad:given", "fusion:given"),
             "mmr:query - fusion:given": ("mmr:query", "fusion:given"),
             "dense:query+facets - random": ("dense:query+facets", RANDOM)}


def entropy(counts: list[int]) -> float | None:
    total = sum(counts)
    if any(c < 0 for c in counts):
        raise ValueError("counts must be non-negative")
    if total == 0:
        return None
    return -sum((c / total) * math.log2(c / total) for c in counts if c > 0) + 0.0


def normalized_entropy(counts: list[int], n_facets: int = N_FACETS) -> float | None:
    h = entropy(counts)
    return None if h is None else h / math.log2(n_facets)


def band(h_norm: float | None) -> str:
    if h_norm is None:
        return "undefined (no substantive relevance)"
    return next(label for lo, label in BANDS if h_norm >= lo)


def facet_counts(judgments: dict[str, tuple[int, ...]], min_grade: int) -> list[int]:
    return [sum(g[f] >= min_grade for g in judgments.values()) for f in range(N_FACETS)]


def query_entropy(judgments: dict[str, tuple[int, ...]]) -> dict:
    c2, c1 = facet_counts(judgments, 2), facet_counts(judgments, 1)
    t2 = sum(c2)
    return {"n_judged": len(judgments), "grade2_counts": c2,
            "grade2_distribution": [round(c / t2, 4) for c in c2] if t2 else None,
            "total_grade2": t2, "coverable_facets": sum(c > 0 for c in c2),
            "papers_with_any_grade2": sum(max(g) == 2 for g in judgments.values()),
            "entropy": entropy(c2), "normalized_entropy": normalized_entropy(c2), "band": band(normalized_entropy(c2)),
            "sensitivity_grade_ge1_counts": c1, "sensitivity_entropy": entropy(c1),
            "sensitivity_normalized_entropy": normalized_entropy(c1)}


def _ranks(x: list[float]) -> list[float]:
    order = sorted(range(len(x)), key=lambda i: x[i])
    ranks = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1   # average rank for ties
        i = j + 1
    return ranks


def spearman(x: list[float | None], y: list[float | None]) -> dict:
    """Spearman rho = Pearson correlation of average ranks. None if < 3 pairs or either side constant."""
    pairs = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    n = len(pairs)
    if n < 3:
        return {"rho": None, "n": n, "note": "fewer than 3 defined pairs"}
    rx, ry = _ranks([a for a, _ in pairs]), _ranks([b for _, b in pairs])
    mx, my = sum(rx) / n, sum(ry) / n
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    if sxx == 0 or syy == 0:
        return {"rho": None, "n": n, "note": "constant variable: correlation undefined"}
    rho = sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / math.sqrt(sxx * syy)
    return {"rho": round(rho, 4), "n": n, "note": ""}


def associations(per_query_entropy: dict, per_query_metrics: dict) -> dict:
    qids = list(per_query_entropy)
    predictors = {"normalized_entropy": [per_query_entropy[q]["normalized_entropy"] for q in qids],
                  "total_grade2": [per_query_entropy[q]["total_grade2"] for q in qids],
                  "coverable_facets": [per_query_entropy[q]["coverable_facets"] for q in qids],
                  "sensitivity_normalized_entropy": [per_query_entropy[q]["sensitivity_normalized_entropy"] for q in qids]}
    out = {}
    for pname, pv in predictors.items():
        rows = {}
        for metric in ("s_recall", "alpha_ndcg", "ndcg"):
            for m in METHODS:
                rows[f"{m} | {metric}"] = spearman(pv, [per_query_metrics[m][q][metric] for q in qids])
            for cname, (a, b) in CONTRASTS.items():
                diff = [None if per_query_metrics[a][q][metric] is None or per_query_metrics[b][q][metric] is None
                        else per_query_metrics[a][q][metric] - per_query_metrics[b][q][metric] for q in qids]
                rows[f"{cname} | {metric}"] = spearman(pv, diff)
        out[pname] = rows
    return out


def to_markdown(res: dict) -> str:
    pq = res["per_query"]
    L = ["# Facet entropy of the judged candidate pools (POST-HOC, D21)", "",
         "> **Post-hoc.** Prompted by presentation feedback after all experiments had been run. Descriptive only; "
         "not used to change any ranking method, parameter, pool or judgment.", "",
         "**What this measures.** How the grade-2 (substantive) judgments of each query's **judged candidate pool** "
         "(batch1: 10 papers per query) are spread over its three facets. It does **not** describe the corpus, and it "
         "is **not** the facet coverage of a ranked list (that is S-recall@r). A paper graded 2 on several facets counts "
         "once for each of them.", "",
         "**Equal facet weights ≠ balanced facets.** fusion:given and xquad:given weight the three facets equally "
         "(1/3 each). That is a modelling choice; the pools themselves are often far from balanced, as the table shows.", "",
         "## Per query (primary: grade 2)", "",
         "| Query | Grade-2 counts (F1, F2, F3) | Distribution | Total grade-2 | Coverable facets | H (bits) | H / log2 3 | Band | Sensitivity: grade ≥ 1 counts | Sensitivity H / log2 3 |",
         "| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: |"]
    f3 = lambda v: "n/a" if v is None else f"{v:.3f}"
    for q, r in pq.items():
        dist = "n/a" if r["grade2_distribution"] is None else "(" + ", ".join(f"{p:.2f}" for p in r["grade2_distribution"]) + ")"
        L.append(f"| {q} | {tuple(r['grade2_counts'])} | {dist} | {r['total_grade2']} | {r['coverable_facets']} | "
                 f"{f3(r['entropy'])} | {f3(r['normalized_entropy'])} | {r['band']} | "
                 f"{tuple(r['sensitivity_grade_ge1_counts'])} | {f3(r['sensitivity_normalized_entropy'])} |")
    s = res["summary"]
    L += ["", f"Mean H / log2 3 over queries: **{s['mean_normalized_entropy']:.3f}** (mean H = {s['mean_entropy']:.3f} bits); "
          f"sensitivity (grade ≥ 1): {s['mean_sensitivity_normalized_entropy']:.3f}.",
          f"Bands (descriptive convention: ≥ 0.95 balanced, 0.85–0.95 moderately balanced, < 0.85 imbalanced): "
          + "; ".join(f"{b}: {', '.join(qs) or 'none'}" for b, qs in s["bands"].items()) + ".", "",
          "**Q7.** Only two facets (F1, F3) are substantively coverable in Q7's judged pool: F2 (knowledge distillation) "
          "has no grade-2 paper. S-recall@5 for Q7 therefore has denominator 2 (D17), so 0.5 means one of the two "
          "coverable facets, and no ranking can reach F2 within this pool. Q7 also has the lowest entropy and the "
          "fewest grade-2 judgments.", "",
          "## Descriptive associations across the 10 queries (Spearman ρ)", "",
          "> n = 10 queries. ρ is reported descriptively, without p-values; with n = 10, |ρ| below roughly 0.6 is "
          "compatible with no association, and even larger values are not evidence of causation. Entropy, relevance "
          "density and coverable facets are themselves correlated, so their separate roles cannot be disentangled here.", ""]
    for pname in ("normalized_entropy", "total_grade2", "coverable_facets"):
        rows = res["associations"][pname]
        L += [f"### Predictor: {pname}", "", "| Outcome | S-recall@5 | α-nDCG@5 | nDCG@5 |", "| --- | ---: | ---: | ---: |"]
        for m in [*METHODS, *CONTRASTS]:
            cells = []
            for metric in ("s_recall", "alpha_ndcg", "ndcg"):
                r = rows[f"{m} | {metric}"]
                cells.append("undef." if r["rho"] is None else f"{r['rho']:+.2f}")
            L.append(f"| {m} | " + " | ".join(cells) + " |")
        L.append("")
    return "\n".join(L)


def main() -> int:
    cfg = json.loads(EVAL_CONFIG.read_text())
    judgments, sheets = load_judgments([ROOT / p for p in cfg["judged_sheets"]])
    qids = sorted(judgments, key=lambda q: int(q[1:]))
    per_query = {q: query_entropy(judgments[q]) for q in qids}
    metrics = json.loads(EXPL_RESULTS.read_text())["per_query"]
    defined = [r for r in per_query.values() if r["normalized_entropy"] is not None]
    sens = [r["sensitivity_normalized_entropy"] for r in per_query.values() if r["sensitivity_normalized_entropy"] is not None]
    bands = {label: [q for q, r in per_query.items() if r["band"] == label] for _, label in BANDS}
    summary = {"mean_entropy": sum(r["entropy"] for r in defined) / len(defined),
               "mean_normalized_entropy": sum(r["normalized_entropy"] for r in defined) / len(defined),
               "mean_sensitivity_normalized_entropy": sum(sens) / len(sens),
               "n_queries_defined": len(defined), "bands": bands,
               "most_balanced": max((q for q in qids if per_query[q]["normalized_entropy"] is not None),
                                    key=lambda q: per_query[q]["normalized_entropy"]),
               "least_balanced": min((q for q in qids if per_query[q]["normalized_entropy"] is not None),
                                     key=lambda q: per_query[q]["normalized_entropy"])}
    res = {"status": "POST-HOC (D21): prompted by presentation feedback after all experiments; descriptive only",
           "scope": "judged candidate pool per query (batch1), not the corpus; not ranked-list coverage",
           "sheets": sheets, "per_query": per_query, "summary": summary,
           "associations": associations(per_query, metrics)}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "facet_entropy.json").write_text(json.dumps(res, indent=1) + "\n")
    md = to_markdown(res)
    (RESULTS / "facet_entropy.md").write_text(md + "\n")
    print(md.split("## Descriptive associations")[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
