"""EXPLORATORY evaluation (D20): greedy rerankers vs. all pre-specified methods.

Both greedy methods were conceived AFTER observing the D3 ablation results. They are not part of
the pre-specified ablation; no parameter is tuned; pools, judgments and the primary results
(results/eval_baselines.*) are untouched. Primary evaluation remains batch1 (D18).

Rankings are produced by exploratory_rankings(), which receives candidate IDs and method scores
only (no judgments). Judgments are used afterwards, for scoring.

Reports: mean metrics for 7 methods, per-query metrics, wins/ties/losses, all per-query
improvements AND regressions vs. fusion:given, first-pick agreement, actual facet coverage at
ranks 1-5, and Q6 as an illustrative (not selection) case.

Usage:
    python -m src.evaluate_exploratory    -> results/eval_exploratory.json, results/eval_exploratory.md
"""
from __future__ import annotations

import json
import sys

from src.data_io import ROOT, load_corpus, sha256_file
from src.doc_similarity import DOC_SIMILARITY
from src.evaluate import EVAL_CONFIG, METRICS, RANDOM, RESULTS, evaluate_query, fmt, load_judgments, random_query
from src.greedy_rerank import clipped_fusion_scores, mmr_rerank, xquad_rerank
from src.metrics import mean, s_recall_at_k
from src.pool_candidates import POOL, rank_within_pool
from src.score_pools import POOL_SCORES

EXPLORATORY_CONFIG = ROOT / "config" / "exploratory_config.json"
STATIC = ["bm25:query", "dense:query", "dense:query+facets", "fusion:given"]
GREEDY = ["xquad:given", "mmr:query"]
METHODS = [RANDOM, *STATIC, *GREEDY]
COMPARISONS = [("xquad:given", "fusion:given"), ("xquad:given", "dense:query+facets"), ("mmr:query", "dense:query"),
               ("mmr:query", "dense:query+facets"), ("xquad:given", "mmr:query")]
ILLUSTRATIVE = "Q6"
TIE = 1e-9


def exploratory_rankings(candidates: dict[str, list[str]], pool_scores: dict, doc_sim: dict, xcfg: dict) -> dict:
    """Rankings of each query's candidate set for every non-random method. Label-free by signature."""
    out = {m: {} for m in [*STATIC, *GREEDY]}
    for q, cand in candidates.items():
        cand = sorted(cand)
        for m in STATIC:
            out[m][q] = rank_within_pool(pool_scores["methods"][m][q], cand)
        qcos = pool_scores["methods"]["dense:query"][q]
        fcos = [pool_scores["facet_scores"]["dense"][f"{q}-F{i}"] for i in (1, 2, 3)]
        x = xcfg["xquad:given"]
        out["xquad:given"][q] = xquad_rerank(cand, qcos, fcos, x["lambda"], x["facet_weights"])[0]
        out["mmr:query"][q] = mmr_rerank(cand, qcos, doc_sim["similarity"][q], xcfg["mmr:query"]["lambda"])[0]
    return out


def wtl(a: dict, b: dict, metric: str) -> dict:
    d = [a[q][metric] - b[q][metric] for q in a if a[q][metric] is not None and b[q][metric] is not None]
    return {"wins": sum(x > TIE for x in d), "ties": sum(abs(x) <= TIE for x in d), "losses": sum(x < -TIE for x in d)}


def first_pick_agreement(candidates, pool_scores, rankings, xcfg) -> dict:
    x = xcfg["xquad:given"]
    rows = {}
    for q, cand in candidates.items():
        cand = sorted(cand)
        qcos = pool_scores["methods"]["dense:query"][q]
        fcos = [pool_scores["facet_scores"]["dense"][f"{q}-F{i}"] for i in (1, 2, 3)]
        clipped = rank_within_pool(clipped_fusion_scores(cand, qcos, fcos, x["lambda"], x["facet_weights"]), cand)[0]
        rows[q] = {"xquad_first": rankings["xquad:given"][q][0], "fusion_raw_first": rankings["fusion:given"][q][0],
                   "fusion_clipped_first": clipped, "mmr_first": rankings["mmr:query"][q][0],
                   "dense_query_raw_first": rankings["dense:query"][q][0]}
    n = len(rows)
    return {"per_query": rows,
            "xquad_vs_clipped_fusion": f"{sum(r['xquad_first'] == r['fusion_clipped_first'] for r in rows.values())}/{n}",
            "xquad_vs_raw_fusion": f"{sum(r['xquad_first'] == r['fusion_raw_first'] for r in rows.values())}/{n}",
            "mmr_vs_raw_dense_query": f"{sum(r['mmr_first'] == r['dense_query_raw_first'] for r in rows.values())}/{n}"}


def coverage_diagnostic(candidates: dict[str, list[str]], pool_scores: dict, rankings: dict, xcfg: dict, k: int) -> dict:
    """POST-HOC diagnostic (added after seeing D20 results). Label-free: xquad's own estimated coverage.

    Reports, per query, estimated facet coverage before step 2 and before step k, the share of the
    selected paper's score that comes from the facet term at step 1 and step k, and the top-k overlap
    of each greedy/fusion method with dense:query.
    """
    x = xcfg["xquad:given"]
    rows = {}
    for q, cand in candidates.items():
        cand = sorted(cand)
        qcos = pool_scores["methods"]["dense:query"][q]
        fcos = [pool_scores["facet_scores"]["dense"][f"{q}-F{i}"] for i in (1, 2, 3)]
        _, trace = xquad_rerank(cand, qcos, fcos, x["lambda"], x["facet_weights"])
        steps = [trace[0], trace[min(k, len(trace)) - 1]]
        share = [((t["score"] - x["lambda"] * max(0.0, qcos[t["selected"]])) / t["score"]) if t["score"] > 0 else None
                 for t in steps]
        rows[q] = {"coverage_before_step2": [round(c, 3) for c in trace[1]["coverage_before"]] if len(trace) > 1 else None,
                   f"coverage_before_step{k}": [round(c, 3) for c in steps[1]["coverage_before"]],
                   "facet_share_step1": round(share[0], 3), f"facet_share_step{k}": round(share[1], 3)}
    overlap = {m: mean([len(set(rankings[m][q][:k]) & set(rankings["dense:query"][q][:k])) for q in candidates])
               for m in ("fusion:given", "xquad:given", "mmr:query", "dense:query+facets")}
    return {"status": "POST-HOC: added after observing D20 results; descriptive only, not used to change anything",
            "per_query": rows, "mean_facet_share_step1": mean([r["facet_share_step1"] for r in rows.values()]),
            f"mean_facet_share_step{k}": mean([r[f"facet_share_step{k}"] for r in rows.values()]),
            "topk_overlap_with_dense_query": overlap}


def run(judgments, pool_scores, doc_sim, xcfg, ecfg) -> dict:
    qids = sorted(judgments, key=lambda q: int(q[1:]))
    candidates = {q: sorted(judgments[q]) for q in qids}            # judged set: IDs only
    rankings = exploratory_rankings(candidates, pool_scores, doc_sim, xcfg)
    k, t = ecfg["k"], ecfg["coverage_threshold"]
    per_query = {RANDOM: {q: random_query(judgments[q], ecfg) for q in qids}}
    coverage = {}
    for m, by_q in rankings.items():
        per_query[m] = {q: {**evaluate_query(by_q[q], judgments[q], ecfg), "top_k": by_q[q][:k]} for q in qids}
        coverage[m] = {q: [s_recall_at_k(by_q[q], judgments[q], r, t) for r in range(1, k + 1)] for q in qids}
    means = {m: {x: mean([per_query[m][q][x] for q in qids]) for x in METRICS} for m in METHODS}
    coverage_mean = {m: [mean([c[q][r] for q in qids]) for r in range(k)] for m, c in coverage.items()}
    comparisons = {f"{a} vs {b}": {x: wtl(per_query[a], per_query[b], x) for x in METRICS} for a, b in COMPARISONS}
    deltas = {x: sorted(((q, per_query["xquad:given"][q][x] - per_query["fusion:given"][q][x]) for q in qids),
                        key=lambda p: -p[1]) for x in METRICS}
    return {"rankings": rankings, "per_query": per_query, "mean": means, "coverage_at_rank": coverage,
            "coverage_at_rank_mean": coverage_mean, "comparisons": comparisons,
            "xquad_minus_fusion": {x: [[q, round(d, 6)] for q, d in v] for x, v in deltas.items()},
            "first_pick": first_pick_agreement(candidates, pool_scores, rankings, xcfg),
            "posthoc_coverage_diagnostic": coverage_diagnostic(candidates, pool_scores, rankings, xcfg, k)}


def to_markdown(res, judgments, titles, ecfg) -> str:
    k = ecfg["k"]
    names = {"ndcg": f"nDCG@{k}", "s_recall": f"S-recall@{k}", "alpha_ndcg": f"α-nDCG@{k}"}
    qids = list(res["per_query"][RANDOM])
    L = ["# EXPLORATORY evaluation: greedy coverage-aware reranking and MMR (D20)", "",
         "> **Exploratory.** `xquad:given` (max-coverage semantic reranking inspired by xQuAD; not the standard xQuAD "
         "algorithm) and `mmr:query` were conceived **after** observing the D3 ablation results. They are not part of "
         "the pre-specified ablation. λ = 0.5 and equal facet weights were fixed before the first run and not tuned. "
         "Pools, judgments and the primary results (`results/eval_baselines.md`) are unchanged.", "",
         f"Judged pairs: {sum(len(v) for v in judgments.values())} (batch1, primary set D18). "
         "Each method ranks the query's judged set.", "",
         "## Mean over queries", "", "| Method | " + " | ".join(names.values()) + " |", "| --- |" + " ---: |" * 3]
    L += [f"| {m} | " + " | ".join(fmt(res["mean"][m][x]) for x in METRICS) + " |" for m in METHODS]
    L += ["", "## Wins / ties / losses (per query)", "", "| Comparison | " + " | ".join(names.values()) + " |",
          "| --- |" + " :---: |" * 3]
    for c, v in res["comparisons"].items():
        L.append(f"| {c} | " + " | ".join(f"{v[x]['wins']}/{v[x]['ties']}/{v[x]['losses']}" for x in METRICS) + " |")
    L += ["", "With 10 queries, splits such as 4/3/3 are well within chance; treat them as descriptive.", "",
          "## First-pick agreement", "", f"- xquad:given vs fusion on clipped cosines: {res['first_pick']['xquad_vs_clipped_fusion']} "
          "(identical by construction)", f"- xquad:given vs original fusion:given (raw cosines): {res['first_pick']['xquad_vs_raw_fusion']}",
          f"- mmr:query vs original dense:query (raw cosines): {res['first_pick']['mmr_vs_raw_dense_query']}", "",
          f"## Actual facet coverage at ranks 1-{k} (mean S-recall@r over queries)", "",
          "| Method | " + " | ".join(f"r={r}" for r in range(1, k + 1)) + " |", "| --- |" + " ---: |" * k]
    L += [f"| {m} | " + " | ".join(fmt(v) for v in res["coverage_at_rank_mean"][m]) + " |" for m in [*STATIC, *GREEDY]]
    L += ["", "## xquad:given minus fusion:given, every query (improvements and regressions)", "",
          "| Query | " + " | ".join(f"Δ {names[x]}" for x in METRICS) + " |", "| --- |" + " ---: |" * 3]
    d = {x: dict(res["xquad_minus_fusion"][x]) for x in METRICS}
    L += [f"| {q} | " + " | ".join(f"{d[x][q]:+.3f}" for x in METRICS) + " |" for q in qids]
    for x in METRICS:
        L += ["", f"## Per query: {names[x]}", "", "| Query | " + " | ".join(METHODS) + " |", "| --- |" + " ---: |" * len(METHODS)]
        L += [f"| {q} | " + " | ".join(fmt(res["per_query"][m][q][x]) for m in METHODS) + " |" for q in qids]
    dg = res["posthoc_coverage_diagnostic"]
    L += ["", "## Post-hoc diagnostic: estimated vs. annotated coverage (added after seeing these results)", "",
          "> Descriptive only; added after the D20 results were observed and not used to change any parameter. "
          "Uses xquad:given's own (label-free) coverage estimates.", "",
          f"| Query | est. coverage before step 2 (F1, F2, F3) | before step {k} | facet-term share, step 1 | step {k} |",
          "| --- | --- | --- | ---: | ---: |"]
    for q2, r in dg["per_query"].items():
        L.append(f"| {q2} | {r['coverage_before_step2']} | {r[f'coverage_before_step{k}']} | "
                 f"{r['facet_share_step1']:.2f} | {r[f'facet_share_step{k}']:.2f} |")
    L += ["", f"Mean facet-term share of the selected paper's score: {dg['mean_facet_share_step1']:.2f} at step 1, "
          f"{dg[f'mean_facet_share_step{k}']:.2f} at step {k}. Mean top-{k} overlap with dense:query: "
          + ", ".join(f"{m} {v:.1f}" for m, v in dg["topk_overlap_with_dense_query"].items()) + ".", "",
          "Reading: one selected paper is typically similar (cosine 0.35-0.7) to all three facets of its query, so "
          "estimated coverage rises for every facet at once, including facets the paper does not address per the "
          "annotations (e.g., Q6 rank 1: F3 grade 0, estimated F3 coverage 0.40). All (1 - c_f) factors shrink "
          "together, the facet term fades, and the ranking moves slightly toward query-only relevance."]
    q = ILLUSTRATIVE
    L += ["", f"## Illustrative case {q} (chosen before this run as the query where fusion lost coverage; "
          "not used to select anything)", ""]
    for m in ["fusion:given", "xquad:given", "dense:query+facets", "mmr:query"]:
        L += [f"**{m}** (S-recall@r: " + ", ".join(fmt(v) for v in res["coverage_at_rank"][m][q]) + ")", "",
              "| Rank | arXiv | Title | F1 | F2 | F3 |", "| ---: | --- | --- | :---: | :---: | :---: |"]
        for r, a in enumerate(res["rankings"][m][q][:k], start=1):
            g = judgments[q][a]
            L.append(f"| {r} | {a} | {titles[a][:80]} | {g[0]} | {g[1]} | {g[2]} |")
        L.append("")
    return "\n".join(L)


def main() -> int:
    ecfg = json.loads(EVAL_CONFIG.read_text())
    xcfg = json.loads(EXPLORATORY_CONFIG.read_text())
    judgments, sheets = load_judgments([ROOT / p for p in ecfg["judged_sheets"]])
    pool_scores = json.loads(POOL_SCORES.read_text())
    doc_sim = json.loads(DOC_SIMILARITY.read_text())
    for name, meta in (("pool_scores", pool_scores["meta"]), ("doc_similarity", doc_sim["meta"])):
        if meta["pool_sha256"] != sha256_file(POOL):
            raise ValueError(f"{name} built on a different pool")
    res = run(judgments, pool_scores, doc_sim, xcfg, ecfg)
    res = {"status": "EXPLORATORY (D20): conceived after observing D3 results; not pre-specified",
           "eval_config": ecfg, "exploratory_config": xcfg, "sheets": sheets,
           "inputs_sha256": {"pool": sha256_file(POOL), "pool_scores": sha256_file(POOL_SCORES),
                             "doc_similarity": sha256_file(DOC_SIMILARITY),
                             "exploratory_config": sha256_file(EXPLORATORY_CONFIG)}, **res}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "eval_exploratory.json").write_text(json.dumps(res, indent=1) + "\n")
    titles = {d["arxiv_id"]: d["title"] for d in load_corpus()}
    md = to_markdown(res, judgments, titles, ecfg)
    (RESULTS / "eval_exploratory.md").write_text(md + "\n")
    print(md.split("## xquad:given minus")[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
