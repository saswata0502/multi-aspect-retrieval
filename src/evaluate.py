"""Evaluate ranking methods on the judged pools: nDCG@k, S-recall@k, alpha-nDCG@k (D7) + random baseline (D2).

Evaluation code, NOT ranking code: it reads relevance judgments and key.json, which no ranking
module may do. Ranking methods enter only as per-paper scores (data/runs/pool_scores.json).

Judged set per query = every pooled paper judged in a final, validated sheet (config
judged_sheets; missing sheets are skipped). It must be exactly the core tranche or the whole
pool, never a partial set, so every method is scored on the same fully judged candidates.
Each method ranks that judged set with rank_within_pool (score descending, ties by arXiv ID).

Usage:
    python -m src.evaluate      -> results/eval_baselines.json, results/eval_baselines.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from src.data_io import ROOT, sha256_file
from src.metrics import (alpha_ndcg_at_k, coverable_facets, expected_random_alpha_ndcg, expected_random_ndcg,
                         expected_random_s_recall, mean, ndcg_at_k, s_recall_at_k)
from src.pool_candidates import POOL, POOL_META, load_pools, rank_within_pool
from src.score_pools import POOL_SCORES
from src.validate_annotations import GRADES, blank_for, read_sheet, validate

EVAL_CONFIG = ROOT / "config" / "evaluation_config.json"
KEY = ROOT / "data" / "annotation" / "key.json"
RESULTS = ROOT / "results"
METRICS = ("ndcg", "s_recall", "alpha_ndcg")
RANDOM = "random (expected)"


def load_judgments(sheets: list[Path], key_path: Path = KEY) -> tuple[dict[str, dict[str, tuple[int, ...]]], list[str]]:
    key = json.loads(key_path.read_text())["map"]
    judgments: dict[str, dict[str, tuple[int, ...]]] = {}
    used = []
    for sheet in sheets:
        if not sheet.exists():
            continue
        errors, _ = validate(sheet, blank_for(sheet), final=True)
        if errors:
            raise ValueError(f"{sheet.name} fails validate_annotations --final: {errors[:3]}")
        for r in read_sheet(sheet)[1]:
            k = key[r["anon_id"]]
            if k["qid"] != r["qid"]:
                raise ValueError(f"{r['anon_id']}: qid mismatch with key")
            judgments.setdefault(k["qid"], {})[k["arxiv_id"]] = tuple(int(float(r[g])) for g in GRADES)
        used.append(sheet.relative_to(ROOT).as_posix() if sheet.is_relative_to(ROOT) else str(sheet))
    return judgments, used


def judged_tranche(qid: str, judged: set[str], pools: dict, pool_meta: dict) -> str:
    core = {e["arxiv_id"] for e in pool_meta[qid] if e["tranche"] == "core"}
    if judged == set(pools[qid]):
        return "full"
    if judged == core:
        return "core"
    raise ValueError(f"{qid}: judged set is neither the core tranche nor the full pool ({len(judged)} papers)")


def evaluate_query(ranking: list[str], j, cfg) -> dict:
    k, a, t = cfg["k"], cfg["alpha"], cfg["coverage_threshold"]
    return {"ndcg": ndcg_at_k(ranking, j, k), "s_recall": s_recall_at_k(ranking, j, k, t),
            "alpha_ndcg": alpha_ndcg_at_k(ranking, j, k, a, t)}


def random_query(j, cfg) -> dict:
    k, a, t = cfg["k"], cfg["alpha"], cfg["coverage_threshold"]
    return {"ndcg": expected_random_ndcg(j, k), "s_recall": expected_random_s_recall(j, k, t),
            "alpha_ndcg": expected_random_alpha_ndcg(j, k, a, t)}


def run_evaluation(judgments, method_scores: dict[str, dict[str, dict[str, float]]], pools, pool_meta, cfg) -> dict:
    qids = sorted(judgments, key=lambda q: int(q[1:]))
    per_query: dict[str, dict[str, dict]] = {m: {} for m in [RANDOM, *method_scores]}
    info = {}
    for q in qids:
        j = judgments[q]
        info[q] = {"tranche": judged_tranche(q, set(j), pools, pool_meta), "n_judged": len(j),
                   "coverable_facets": [f"F{f + 1}" for f in coverable_facets(j, cfg["coverage_threshold"])]}
        per_query[RANDOM][q] = random_query(j, cfg)
        for m, scores in method_scores.items():
            ranking = rank_within_pool(scores[q], sorted(j))
            per_query[m][q] = {**evaluate_query(ranking, j, cfg), "top_k": ranking[:cfg["k"]]}
    means = {m: {x: mean([r[x] for r in rows.values()]) for x in METRICS} for m, rows in per_query.items()}
    return {"queries": info, "per_query": per_query, "mean": means}


def fmt(v) -> str:
    return "n/a" if v is None else f"{v:.3f}"


def to_markdown(res: dict, cfg: dict) -> str:
    k = cfg["k"]
    names = {"ndcg": f"nDCG@{k}", "s_recall": f"S-recall@{k}", "alpha_ndcg": f"α-nDCG@{k}"}
    methods = list(res["per_query"])
    lines = [f"# Baseline evaluation (k={k}, α={cfg['alpha']}, coverage = grade ≥ {cfg['coverage_threshold']})", "",
             f"Judged sheets: {', '.join(res['sheets'])}. "
             f"Pairs judged: {sum(i['n_judged'] for i in res['queries'].values())}.", "",
             "## Mean over queries", "", "| Method | " + " | ".join(names.values()) + " |",
             "| --- |" + " ---: |" * len(names)]
    lines += [f"| {m} | " + " | ".join(fmt(res["mean"][m][x]) for x in METRICS) + " |" for m in methods]
    for x in METRICS:
        lines += ["", f"## Per query: {names[x]}", "",
                  "| Query | Judged | Coverable facets | " + " | ".join(methods) + " |",
                  "| --- | ---: | --- |" + " ---: |" * len(methods)]
        for q, i in res["queries"].items():
            lines.append(f"| {q} | {i['n_judged']} ({i['tranche']}) | {', '.join(i['coverable_facets']) or 'none'} | "
                         + " | ".join(fmt(res["per_query"][m][q][x]) for m in methods) + " |")
    lines += ["", "Random = exact expectation over all orderings of the judged pool. S-recall denominator = "
              "coverable facets (covered by at least one judged paper).", ""]
    return "\n".join(lines)


def main() -> int:
    cfg = json.loads(EVAL_CONFIG.read_text())
    judgments, sheets = load_judgments([ROOT / p for p in cfg["judged_sheets"]])
    if not judgments:
        print("no final judged sheet found")
        return 1
    scores = json.loads(POOL_SCORES.read_text())
    if scores["meta"]["pool_sha256"] != sha256_file(POOL):
        raise ValueError("pool_scores.json was built on a different pool; rerun python -m src.score_pools")
    res = run_evaluation(judgments, scores["methods"], load_pools(), json.loads(POOL_META.read_text())["queries"], cfg)
    res = {"config": cfg, "sheets": sheets, "pool_sha256": sha256_file(POOL),
           "pool_scores_sha256": sha256_file(POOL_SCORES), **res}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "eval_baselines.json").write_text(json.dumps(res, indent=1) + "\n")
    md = to_markdown(res, cfg)
    (RESULTS / "eval_baselines.md").write_text(md)
    print(md.split("## Per query")[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
