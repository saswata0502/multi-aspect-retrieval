"""Report analyses computed from the frozen experimental outputs (no new ranking methods, no tuning).

Writes:
  results/ablation.{json,md}               D3 facet ablation (pre-specified arms): absolute and relative
                                           differences, per-query differences, wins/ties/losses
  results/case_studies.{json,md}           Q5, Q6, Q2 (+ supplementary queries): top-5 lists with grades
                                           and cosines, metrics, greedy traces (estimated vs. actual coverage)
  results/failure_cases.{json,md}          systematic evidence for six failure mechanisms
  results/annotation_uncertainty.{json,md} distribution of the 22 rows flagged uncertain (judgments unchanged)

Evaluation-side code: reads judgments and is never imported by ranking code. Inputs are the committed
outputs (results/eval_exploratory.json, data/runs/pool_scores.json, data/runs/doc_similarity.json),
the frozen corpus, queries and batch1 judgments. Greedy traces are recomputed with the same pure
functions and parameters used in the experiments; tests check they reproduce the stored rankings.

Labels used in all outputs:
  PRE-SPECIFIED  bm25:query, dense:query, dense:query+facets, fusion:given (D3, D19) and random (D2)
  EXPLORATORY    xquad:given, mmr:query (D20, conceived after the D3 results)
  POST-HOC       facet entropy (D21) and the diagnostics in this module

Usage:
    python -m src.report_analysis
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter

from src.data_io import ROOT, load_corpus
from src.doc_similarity import DOC_SIMILARITY
from src.evaluate import EVAL_CONFIG, RANDOM, RESULTS, load_judgments
from src.facet_entropy import query_entropy
from src.greedy_rerank import clip01, mmr_rerank, xquad_rerank
from src.score_pools import POOL_SCORES

EXPL = RESULTS / "eval_exploratory.json"
XCFG = ROOT / "config" / "exploratory_config.json"
QUERIES_FULL = ROOT / "data" / "queries.json"
METRICS = ("ndcg", "s_recall", "alpha_ndcg")
NAMES = {"ndcg": "nDCG@5", "s_recall": "S-recall@5", "alpha_ndcg": "α-nDCG@5"}
ARMS = {"A1": "dense:query", "A2": "dense:query+facets", "A3": "fusion:given"}
ABLATION = [("A2", "A1", "concatenated facets vs query only: value of adding facet text"),
            ("A3", "A1", "static facet fusion vs query only: value of modelling facets separately"),
            ("A3", "A2", "fusion vs concatenation, same words: separate facet modelling vs one concatenated text")]
CASES = {"Q5": "Learning from limited labels: why concatenated facets outperform dense query-only",
         "Q6": "Gender bias in NLP: semantic similarity vs. genuine facet coverage",
         "Q2": "RAG improvement: why coverage-aware reranking loses S-recall against static fusion"}
CASE_METHODS = ["bm25:query", "dense:query", "dense:query+facets", "fusion:given", "xquad:given", "mmr:query"]
LABEL = {RANDOM: "PRE-SPECIFIED (D2)", "bm25:query": "PRE-SPECIFIED", "dense:query": "PRE-SPECIFIED",
         "dense:query+facets": "PRE-SPECIFIED", "fusion:given": "PRE-SPECIFIED (main method)",
         "xquad:given": "EXPLORATORY", "mmr:query": "EXPLORATORY"}
TIE = 1e-9
K = 5


# ------------------------------------------------------------------ helpers
def f3(v) -> str:
    return "n/a" if v is None else f"{v:.3f}"


def wtl(diffs: list[float]) -> dict:
    return {"wins": sum(d > TIE for d in diffs), "ties": sum(abs(d) <= TIE for d in diffs),
            "losses": sum(d < -TIE for d in diffs)}


def load_inputs():
    ecfg = json.loads(EVAL_CONFIG.read_text())
    judgments, _ = load_judgments([ROOT / p for p in ecfg["judged_sheets"]])
    expl = json.loads(EXPL.read_text())
    ps = json.loads(POOL_SCORES.read_text())
    ds = json.loads(DOC_SIMILARITY.read_text())
    xcfg = json.loads(XCFG.read_text())
    titles = {d["arxiv_id"]: d["title"] for d in load_corpus()}
    queries = {q["qid"]: q for q in json.loads(QUERIES_FULL.read_text())["queries"]}
    return ecfg, judgments, expl, ps, ds, xcfg, titles, queries


def facet_cos(ps: dict, q: str) -> list[dict[str, float]]:
    return [ps["facet_scores"]["dense"][f"{q}-F{i}"] for i in (1, 2, 3)]


def xquad_trace(q, cand, ps, xcfg):
    x = xcfg["xquad:given"]
    return xquad_rerank(sorted(cand), ps["methods"]["dense:query"][q], facet_cos(ps, q), x["lambda"], x["facet_weights"])


def mmr_trace(q, cand, ps, ds, xcfg):
    return mmr_rerank(sorted(cand), ps["methods"]["dense:query"][q], ds["similarity"][q], xcfg["mmr:query"]["lambda"])


def actual_covered(ranking: list[str], j: dict, upto: int) -> list[int]:
    return sorted({f + 1 for d in ranking[:upto] for f in range(3) if j[d][f] == 2})


# ------------------------------------------------------------------ 1. ablation (pre-specified D3)
def ablation(expl: dict) -> dict:
    pq, qids = expl["per_query"], list(expl["per_query"][RANDOM])
    out = {"status": "PRE-SPECIFIED ablation (D3, D19); numbers recomputed from results/eval_exploratory.json",
           "arms": ARMS, "means": {a: {m: expl["mean"][ARMS[a]][m] for m in METRICS} for a in ARMS}, "comparisons": {}}
    for a, b, meaning in ABLATION:
        ma, mb = ARMS[a], ARMS[b]
        comp = {"meaning": meaning, "metrics": {}}
        for m in METRICS:
            diffs = {q: pq[ma][q][m] - pq[mb][q][m] for q in qids}
            mean_a, mean_b = expl["mean"][ma][m], expl["mean"][mb][m]
            comp["metrics"][m] = {
                "mean_a": mean_a, "mean_b": mean_b, "abs_diff": mean_a - mean_b,
                "rel_pct": 100 * (mean_a - mean_b) / mean_b if mean_b else None,
                "per_query_diff": {q: round(d, 6) for q, d in diffs.items()}, **wtl(list(diffs.values())),
                "improved": [q for q, d in diffs.items() if d > TIE], "worsened": [q for q, d in diffs.items() if d < -TIE]}
        out["comparisons"][f"{a} vs {b}"] = comp
    return out


def ablation_md(ab: dict) -> str:
    L = ["# Facet ablation (PRE-SPECIFIED, D3)", "",
         "Arms: A1 = dense:query (query text only); A2 = dense:query+facets (one embedding of query + 3 facet texts); "
         "A3 = fusion:given (0.5·cos(q,d) + 0.5·mean_f cos(f,d), the main method). A2 and A3 see exactly the same words.", "",
         "| Arm | Method | " + " | ".join(NAMES.values()) + " |", "| --- | --- |" + " ---: |" * 3]
    L += [f"| {a} | {ARMS[a]} | " + " | ".join(f3(ab["means"][a][m]) for m in METRICS) + " |" for a in ARMS]
    for name, c in ab["comparisons"].items():
        L += ["", f"## {name}: {c['meaning']}", "",
              "| Metric | Mean A | Mean B | Δ (A − B) | Relative Δ | W / T / L | Improved | Worsened |",
              "| --- | ---: | ---: | ---: | ---: | :---: | --- | --- |"]
        for m in METRICS:
            r = c["metrics"][m]
            L.append(f"| {NAMES[m]} | {f3(r['mean_a'])} | {f3(r['mean_b'])} | {r['abs_diff']:+.3f} | "
                     f"{r['rel_pct']:+.1f}% | {r['wins']}/{r['ties']}/{r['losses']} | "
                     f"{', '.join(r['improved']) or '—'} | {', '.join(r['worsened']) or '—'} |")
        qids = list(c["metrics"]["ndcg"]["per_query_diff"])
        L += ["", "| Query | " + " | ".join(f"Δ {NAMES[m]}" for m in METRICS) + " |", "| --- |" + " ---: |" * 3]
        L += [f"| {q} | " + " | ".join(f"{c['metrics'][m]['per_query_diff'][q]:+.3f}" for m in METRICS) + " |" for q in qids]
    L += ["", "Relative Δ = (mean A − mean B) / mean B. With 10 queries these differences are descriptive; "
          "no significance test is claimed."]
    return "\n".join(L)


# ------------------------------------------------------------------ 2. case studies
def case_study(q, purpose, judgments, expl, ps, ds, xcfg, titles, queries) -> dict:
    j, cand = judgments[q], sorted(judgments[q])
    qc, fc = ps["methods"]["dense:query"][q], facet_cos(ps, q)
    ranking_x, trace_x = xquad_trace(q, cand, ps, xcfg)
    ranking_m, trace_m = mmr_trace(q, cand, ps, ds, xcfg)
    assert ranking_x == expl["rankings"]["xquad:given"][q] and ranking_m == expl["rankings"]["mmr:query"][q]

    def row(d):
        return {"arxiv_id": d, "title": titles[d], "grades": list(j[d]), "cos_query": qc[d],
                "cos_facets": [f[d] for f in fc]}

    methods = {}
    for m in CASE_METHODS:
        r = expl["rankings"][m][q]
        methods[m] = {"label": LABEL[m], "top5": [row(d) for d in r[:K]],
                      "metrics": {x: expl["per_query"][m][q][x] for x in METRICS},
                      "coverage_at_rank": expl["coverage_at_rank"][m][q]}
    xsteps = []
    for i, t in enumerate(trace_x[:K]):
        d = t["selected"]
        cov_after = [max(c, clip01(f[d])) for c, f in zip(t["coverage_before"], fc)]
        runner = sorted(t["all_scores"].items(), key=lambda kv: (-round(kv[1], 12), kv[0]))
        xsteps.append({"step": i + 1, "selected": d, "grades": list(j[d]), "score": round(t["score"], 4),
                       "runner_up": runner[1][0] if len(runner) > 1 else None,
                       "runner_up_score": round(runner[1][1], 4) if len(runner) > 1 else None,
                       "runner_up_grades": list(j[runner[1][0]]) if len(runner) > 1 else None,
                       "estimated_coverage_after": [round(c, 3) for c in cov_after],
                       "actual_grade2_facets_after": actual_covered(ranking_x, j, i + 1)})
    msteps = []
    for i, t in enumerate(trace_m[:K]):
        d = t["selected"]
        sims = {s: clip01(ds["similarity"][q][d][s]) for s in ranking_m[:i]}
        msteps.append({"step": i + 1, "selected": d, "grades": list(j[d]), "score": round(t["score"], 4),
                       "max_sim_to_selected": round(max(sims.values()), 3) if sims else 0.0,
                       "most_similar_selected": max(sims, key=sims.get) if sims else None})
    qd = queries[q]
    return {"query": qd["text"], "purpose": purpose, "facets": [f["text"] for f in qd["facets"]],
            "entropy": query_entropy(j), "methods": methods, "xquad_trace": xsteps, "mmr_trace": msteps}


def case_md(q, c) -> str:
    e = c["entropy"]
    L = [f"## {q}: {c['purpose']}", "", f"**Query.** {c['query']}", ""]
    L += [f"- F{i}: {t}" for i, t in enumerate(c["facets"], start=1)]
    L += ["", f"**Judged pool (post-hoc entropy, D21).** Grade-2 counts (F1, F2, F3) = {tuple(e['grade2_counts'])}; "
          f"total {e['total_grade2']}; coverable facets {e['coverable_facets']}; H/log2 3 = {f3(e['normalized_entropy'])}.", "",
          "| Method | Label | " + " | ".join(NAMES.values()) + " | Actual coverage S-recall@1..5 |", "| --- | --- |" + " ---: |" * 3 + " --- |"]
    for m, r in c["methods"].items():
        L.append(f"| {m} | {r['label']} | " + " | ".join(f3(r["metrics"][x]) for x in METRICS) + " | "
                 + ", ".join(f3(v) for v in r["coverage_at_rank"]) + " |")
    for m, r in c["methods"].items():
        L += ["", f"**{m}** top 5", "", "| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |",
              "| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |"]
        for i, d in enumerate(r["top5"], start=1):
            L.append(f"| {i} | {d['arxiv_id']} | {d['title'][:70]} | {'/'.join(map(str, d['grades']))} | {d['cos_query']:.3f} | "
                     + " | ".join(f"{v:.3f}" for v in d["cos_facets"]) + " |")
    L += ["", "**xquad:given greedy trace (EXPLORATORY)**: estimated coverage = max clipped facet cosine among selected; "
          "actual = facets with a grade-2 paper among selected.", "",
          "| Step | Selected | Grades | Score | Est. coverage after (F1, F2, F3) | Actual grade-2 facets after | Runner-up (grades, score) |",
          "| ---: | --- | :---: | ---: | --- | --- | --- |"]
    for s in c["xquad_trace"]:
        L.append(f"| {s['step']} | {s['selected']} | {'/'.join(map(str, s['grades']))} | {s['score']:.4f} | "
                 f"{tuple(s['estimated_coverage_after'])} | {', '.join(f'F{f}' for f in s['actual_grade2_facets_after']) or 'none'} | "
                 f"{s['runner_up']} ({'/'.join(map(str, s['runner_up_grades'] or []))}, {s['runner_up_score']}) |")
    L += ["", "**mmr:query greedy trace (EXPLORATORY)**", "", "| Step | Selected | Grades | Score | Max sim to earlier pick | Most similar earlier pick |",
          "| ---: | --- | :---: | ---: | ---: | --- |"]
    for s in c["mmr_trace"]:
        L.append(f"| {s['step']} | {s['selected']} | {'/'.join(map(str, s['grades']))} | {s['score']:.4f} | "
                 f"{s['max_sim_to_selected']:.3f} | {s['most_similar_selected'] or '—'} |")
    return "\n".join(L)


# ------------------------------------------------------------------ 3. failure-case evidence (systematic, all queries)
def auc(pos: list[float], neg: list[float]) -> float | None:
    if not pos or not neg:
        return None
    wins = sum(1.0 if p > n else 0.5 if p == n else 0.0 for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def failure_cases(judgments, expl, ps, ds, xcfg, titles) -> dict:
    qids = sorted(judgments, key=lambda q: int(q[1:]))
    R = expl["rankings"]
    out = {"status": "POST-HOC diagnostics over all 10 queries (not selected cases); judgments used only for analysis"}

    # (1) cosine as a facet-relevance signal: within-query AUC of facet cosine for grade 2 vs grade < 2
    sig, per_facet, by_grade = [], {}, {0: [], 1: [], 2: []}
    for q in qids:
        fc = facet_cos(ps, q)
        for f in range(3):
            pos = [fc[f][d] for d, g in judgments[q].items() if g[f] == 2]
            neg = [fc[f][d] for d, g in judgments[q].items() if g[f] < 2]
            per_facet[f"{q}-F{f + 1}"] = {"auc": auc(pos, neg), "n_grade2": len(pos)}
            for d, g in judgments[q].items():
                by_grade[g[f]].append(fc[f][d])
            # selected-by-xquad papers whose facet cosine is >= the facet's median grade-2 cosine yet graded 0
    defined = [v["auc"] for v in per_facet.values() if v["auc"] is not None]
    over = []
    for q in qids:
        j, fc = judgments[q], facet_cos(ps, q)
        _, tr = xquad_trace(q, sorted(j), ps, xcfg)
        for t in tr[:K]:
            d = t["selected"]
            for f in range(3):
                if j[d][f] == 0 and clip01(fc[f][d]) >= 0.35:
                    over.append({"query": q, "facet": f"F{f + 1}", "arxiv_id": d, "title": titles[d],
                                 "grades": list(j[d]), "facet_cos": fc[f][d], "step": tr.index(t) + 1})
    out["semantic_overestimation"] = {
        "cosine_by_grade_mean": {g: (sum(v) / len(v) if v else None) for g, v in by_grade.items()},
        "cosine_by_grade_n": {g: len(v) for g, v in by_grade.items()},
        "facet_auc_grade2_vs_rest": per_facet,
        "mean_auc": sum(defined) / len(defined), "n_facets_auc_defined": len(defined),
        "n_facets_auc_below_0.6": sum(a < 0.6 for a in defined),
        "xquad_top5_grade0_with_cos_ge_0.35": over,
        "note": "0.35 is the lower end of the cosine range a selected paper typically has to every facet of its query "
                "(see results/eval_exploratory.md post-hoc diagnostic); a descriptive threshold, not a tuned one"}

    # (2) premature suppression: facets covered (grade 2) in fusion top-5 but not in xquad top-5
    supp = []
    for q in qids:
        j = judgments[q]
        lost = set(actual_covered(R["fusion:given"][q], j, K)) - set(actual_covered(R["xquad:given"][q], j, K))
        if not lost:
            continue
        _, tr = xquad_trace(q, sorted(j), ps, xcfg)
        fc = facet_cos(ps, q)
        for f in sorted(lost):
            fusion_papers = [d for d in R["fusion:given"][q][:K] if j[d][f - 1] == 2]
            xrank = {d: R["xquad:given"][q].index(d) + 1 for d in fusion_papers}
            est_before = [round(t["coverage_before"][f - 1], 3) for t in tr[:K]]
            supp.append({"query": q, "facet": f"F{f}", "fusion_top5_papers_covering_it": fusion_papers,
                         "their_xquad_rank": xrank, "their_facet_cos": {d: fc[f - 1][d] for d in fusion_papers},
                         "xquad_estimated_coverage_of_facet_before_steps_1_to_5": est_before,
                         "actual_coverage_of_facet_in_xquad_top5": False})
    out["premature_suppression"] = supp

    # (3) fusion diluting specialised relevance: single-facet grade-2 papers in dense:query top-5 dropped by fusion
    dil = []
    for q in qids:
        j = judgments[q]
        for d in R["dense:query"][q][:K]:
            if d not in R["fusion:given"][q][:K] and sum(g == 2 for g in j[d]) == 1:
                dil.append({"query": q, "arxiv_id": d, "title": titles[d], "grades": list(j[d]),
                            "dense_query_rank": R["dense:query"][q].index(d) + 1,
                            "fusion_rank": R["fusion:given"][q].index(d) + 1,
                            "cos_query": ps["methods"]["dense:query"][q][d],
                            "cos_facets": [f[d] for f in facet_cos(ps, q)]})
    out["fusion_dilution"] = dil

    # (4) MMR penalising useful papers: grade-2 papers in dense:query top-5 that MMR pushes out of its top-5
    pen = []
    for q in qids:
        j = judgments[q]
        rm, tm = mmr_trace(q, sorted(j), ps, ds, xcfg)
        sel5 = rm[:K]
        for d in R["dense:query"][q][:K]:
            if d not in sel5 and max(j[d]) == 2:
                sims = {s: clip01(ds["similarity"][q][d][s]) for s in sel5}
                top = max(sims, key=sims.get)
                pen.append({"query": q, "arxiv_id": d, "title": titles[d], "grades": list(j[d]),
                            "dense_query_rank": R["dense:query"][q].index(d) + 1, "mmr_rank": rm.index(d) + 1,
                            "max_sim_to_mmr_top5": round(sims[top], 3), "most_similar": top,
                            "most_similar_grades": list(j[top]),
                            "replaced_by_in_mmr_top5": [{"arxiv_id": s, "grades": list(j[s])} for s in sel5
                                                        if s not in R["dense:query"][q][:K]]})
    out["mmr_penalty"] = pen

    # (5) facet imbalance in the judged pools
    out["facet_imbalance"] = {q: {"grade2_counts": query_entropy(judgments[q])["grade2_counts"],
                                  "coverable_facets": query_entropy(judgments[q])["coverable_facets"],
                                  "normalized_entropy": query_entropy(judgments[q])["normalized_entropy"]} for q in qids}

    # (6) BM25 and generic query terms
    from src.bm25_retrieval import doc_text
    from src.text_processing import preprocess
    corpus = load_corpus()
    df = Counter(t for d in corpus for t in set(preprocess(doc_text(d))))
    n = len(corpus)
    toks = json.loads((ROOT / "data" / "runs" / "bm25_query.json").read_text())["meta"]["query_tokens"]
    out["bm25_terms"] = {q: {"tokens": [{"token": t, "df": df.get(t, 0),
                                         "idf": round(math.log(1 + (n - df.get(t, 0) + 0.5) / (df.get(t, 0) + 0.5)), 3)}
                                        for t in toks[q]],
                             "bm25": {m: expl["per_query"]["bm25:query"][q][m] for m in METRICS},
                             "random": {m: expl["per_query"][RANDOM][q][m] for m in METRICS}} for q in qids}
    return out


def failure_md(fc: dict) -> str:
    s = fc["semantic_overestimation"]
    L = ["# Failure-case evidence (POST-HOC diagnostics, all 10 queries)", "",
         "> Computed systematically over every query, not hand-picked. xquad:given and mmr:query are EXPLORATORY (D20). "
         "xquad:given is **max-coverage semantic reranking inspired by xQuAD**, not the standard xQuAD algorithm "
         "(coverage is the max clipped facet cosine of selected papers, not a product of non-coverage probabilities; "
         "facet relevance is an embedding cosine, not a retrieval probability).", "",
         "## 1. Semantic similarity overestimating substantive facet coverage", "",
         f"Mean facet cosine by annotated grade (all 300 paper-facet judgments): grade 0 = {f3(s['cosine_by_grade_mean'][0])} "
         f"(n={s['cosine_by_grade_n'][0]}), grade 1 = {f3(s['cosine_by_grade_mean'][1])} (n={s['cosine_by_grade_n'][1]}), "
         f"grade 2 = {f3(s['cosine_by_grade_mean'][2])} (n={s['cosine_by_grade_n'][2]}).", "",
         f"Within-query AUC of facet cosine for separating grade-2 papers from the rest: mean {s['mean_auc']:.3f} over "
         f"{s['n_facets_auc_defined']} facets with both classes; {s['n_facets_auc_below_0.6']} facets below 0.6 "
         "(0.5 = no better than chance).", "",
         "| Facet | AUC | # grade-2 |", "| --- | ---: | ---: |"]
    L += [f"| {k} | {f3(v['auc'])} | {v['n_grade2']} |" for k, v in s["facet_auc_grade2_vs_rest"].items()]
    L += ["", f"xquad:given top-5 picks graded **0** on a facet while having clipped cosine ≥ 0.35 to it "
          f"({len(s['xquad_top5_grade0_with_cos_ge_0.35'])} paper-facet cases; each raises that facet's estimated coverage "
          "to ≥ 0.35 without substantive coverage):", "",
          "| Query | Facet | Step | arXiv | Title | Grades | cos(facet) |", "| --- | --- | ---: | --- | --- | :---: | ---: |"]
    L += [f"| {o['query']} | {o['facet']} | {o['step']} | {o['arxiv_id']} | {o['title'][:60]} | "
          f"{'/'.join(map(str, o['grades']))} | {o['facet_cos']:.3f} |" for o in s["xquad_top5_grade0_with_cos_ge_0.35"]]
    L += ["", "## 2. Premature suppression of under-covered facets", "",
          "Facets that fusion:given covers (a grade-2 paper in its top 5) but xquad:given does not:", ""]
    if not fc["premature_suppression"]:
        L.append("Not observed.")
    for p in fc["premature_suppression"]:
        L.append(f"- **{p['query']} {p['facet']}**: covered in fusion top 5 by {', '.join(p['fusion_top5_papers_covering_it'])}; "
                 f"xquad ranks them {p['their_xquad_rank']} (facet cosines {p['their_facet_cos']}). xquad's estimated "
                 f"coverage of {p['facet']} before steps 1–5: {p['xquad_estimated_coverage_of_facet_before_steps_1_to_5']}.")
    L += ["", "## 3. Static fusion diluting specialised relevance", "",
          "Papers graded 2 on exactly one facet that dense:query ranks in its top 5 but fusion:given does not:", ""]
    if not fc["fusion_dilution"]:
        L.append("Not observed.")
    L += [f"- {d['query']} {d['arxiv_id']} \"{d['title'][:70]}\" grades {'/'.join(map(str, d['grades']))}: dense rank "
          f"{d['dense_query_rank']} → fusion rank {d['fusion_rank']} (cos q {d['cos_query']:.3f}; facet cos "
          f"{', '.join(f'{v:.3f}' for v in d['cos_facets'])})" for d in fc["fusion_dilution"]]
    L += ["", "## 4. MMR displacing useful papers", "",
          "[observed] Papers with a grade-2 facet in dense:query's top 5 that mmr:query pushes out of its top 5, with each "
          "paper's maximum cosine similarity to the papers MMR placed in its top 5. [inferred, not tested] That the "
          "similarity penalty is what displaced them: the MMR score also depends on query relevance, and no "
          "counterfactual run isolates the penalty.", ""]
    if not fc["mmr_penalty"]:
        L.append("Not observed.")
    L += [f"- {d['query']} {d['arxiv_id']} \"{d['title'][:60]}\" grades {'/'.join(map(str, d['grades']))}: dense rank "
          f"{d['dense_query_rank']} → MMR rank {d['mmr_rank']}; max similarity {d['max_sim_to_mmr_top5']:.3f} to "
          f"{d['most_similar']} (grades {'/'.join(map(str, d['most_similar_grades']))}); MMR top 5 instead includes "
          + ", ".join(f"{r['arxiv_id']} ({'/'.join(map(str, r['grades']))})" for r in d["replaced_by_in_mmr_top5"])
          for d in fc["mmr_penalty"]]
    L += ["", "## 5. Facet imbalance in the judged pools", "", "| Query | Grade-2 counts | Coverable facets | H / log2 3 |",
          "| --- | --- | ---: | ---: |"]
    L += [f"| {q} | {tuple(v['grade2_counts'])} | {v['coverable_facets']} | {f3(v['normalized_entropy'])} |"
          for q, v in fc["facet_imbalance"].items()]
    L += ["", "## 6. BM25 and broad or generic query terms", "",
          "Query tokens after the shared preprocessing (Porter stemming, acronyms protected), their document frequency in "
          "the 1,364-paper corpus and Lucene IDF. Low IDF = generic.", "",
          "| Query | Tokens (df, idf) | BM25 nDCG@5 | BM25 S-recall@5 | Random S-recall@5 |", "| --- | --- | ---: | ---: | ---: |"]
    for q, v in fc["bm25_terms"].items():
        L.append(f"| {q} | " + ", ".join(f"{t['token']} ({t['df']}, {t['idf']:.2f})" for t in v["tokens"]) + " | "
                 f"{f3(v['bm25']['ndcg'])} | {f3(v['bm25']['s_recall'])} | {f3(v['random']['s_recall'])} |")
    return "\n".join(L)


# ------------------------------------------------------------------ 4. annotation uncertainty
def annotation_uncertainty(ecfg) -> dict:
    key = json.loads((ROOT / "data" / "annotation" / "key.json").read_text())["map"]
    rows = []
    for p in ecfg["judged_sheets"]:
        path = ROOT / p
        if path.exists():
            with open(path, newline="", encoding="utf-8-sig") as f:
                rows += list(csv.DictReader(f))
    unc = [r for r in rows if r["uncertain"].strip().lower() == "yes"]
    by_q = Counter(r["qid"] for r in unc)
    maxg = Counter(max(int(float(r[g])) for g in ("f1_grade", "f2_grade", "f3_grade")) for r in unc)
    any2 = Counter(int(float(r[g])) for r in unc for g in ("f1_grade", "f2_grade", "f3_grade"))
    return {"status": "Descriptive; frozen judgments unchanged. 'uncertain' is one flag per paper (not per facet).",
            "n_rows": len(rows), "n_uncertain": len(unc),
            "per_query": {q: by_q.get(q, 0) for q in sorted({r["qid"] for r in rows}, key=lambda x: int(x[1:]))},
            "max_grade_of_uncertain_rows": dict(sorted(maxg.items())),
            "facet_grades_in_uncertain_rows": dict(sorted(any2.items())),
            "uncertain_rows": [{"qid": r["qid"], "arxiv_id": key[r["anon_id"]]["arxiv_id"],
                                "grades": [int(float(r[g])) for g in ("f1_grade", "f2_grade", "f3_grade")]} for r in unc]}


def uncertainty_md(u: dict) -> str:
    L = ["# Annotation uncertainty (descriptive; judgments unchanged)", "",
         f"{u['n_uncertain']} of {u['n_rows']} judged rows are flagged `uncertain` (guide: when torn between two grades, "
         "the lower grade was chosen and the row flagged). The flag is per paper, not per facet.", "",
         "| Query | Uncertain rows |", "| --- | ---: |"]
    L += [f"| {q} | {n} |" for q, n in u["per_query"].items()]
    L += ["", f"Max grade of uncertain rows: {u['max_grade_of_uncertain_rows']}. Facet grades within uncertain rows: "
          f"{u['facet_grades_in_uncertain_rows']}.", "",
          "Because the rule resolves doubt downward, uncertain rows can only have understated grades, never overstated "
          "ones. Reclassifying them would change the evaluation set, so no sensitivity rerun is performed (no new experiments)."]
    return "\n".join(L)


# ------------------------------------------------------------------ main
def main() -> int:
    ecfg, judgments, expl, ps, ds, xcfg, titles, queries = load_inputs()
    RESULTS.mkdir(exist_ok=True)
    ab = ablation(expl)
    (RESULTS / "ablation.json").write_text(json.dumps(ab, indent=1) + "\n")
    (RESULTS / "ablation.md").write_text(ablation_md(ab) + "\n")

    cases = {q: case_study(q, p, judgments, expl, ps, ds, xcfg, titles, queries) for q, p in CASES.items()}
    (RESULTS / "case_studies.json").write_text(json.dumps({"status": "Case studies; xquad/mmr EXPLORATORY, entropy POST-HOC",
                                                           "cases": cases}, indent=1) + "\n")
    md = ["# Query-level case studies", "",
          "> Directly observed data only (rankings, grades, cosines, traces). Interpretation is in "
          "`report/04_case_studies.md`. xquad:given and mmr:query are EXPLORATORY; entropy is POST-HOC.", ""]
    md += [case_md(q, c) + "\n" for q, c in cases.items()]
    (RESULTS / "case_studies.md").write_text("\n".join(md))

    fc = failure_cases(judgments, expl, ps, ds, xcfg, titles)
    (RESULTS / "failure_cases.json").write_text(json.dumps(fc, indent=1) + "\n")
    (RESULTS / "failure_cases.md").write_text(failure_md(fc) + "\n")

    u = annotation_uncertainty(ecfg)
    (RESULTS / "annotation_uncertainty.json").write_text(json.dumps(u, indent=1) + "\n")
    (RESULTS / "annotation_uncertainty.md").write_text(uncertainty_md(u) + "\n")
    print("wrote ablation, case_studies, failure_cases, annotation_uncertainty (results/)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
