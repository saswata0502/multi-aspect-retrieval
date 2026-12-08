"""Agreement between your judgments (gold) and a reference annotation (e.g. model judgments).

Run ONLY after your own sheet is final and committed. The script refuses to run unless the
human sheet passes `validate_annotations --final`.

Reports per facet and overall:
  - exact agreement
  - Cohen's kappa (unweighted, categories 0/1/2)
  - quadratic-weighted kappa (a 0-vs-2 disagreement costs more than 0-vs-1)
  - kappa on the binary decisions the metrics actually use:
      covered  = grade 2           (Subtopic Recall / alpha-nDCG threshold)
      max grade over facets        (nDCG gain)
  - 3x3 confusion matrices and every disagreement with both justifications.
Never reads key.json, pool metadata or runs.

Usage:
    python -m src.compare_annotations data/annotation/batch1_judged.csv data/annotation/batch1_llm_reference.csv
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.validate_annotations import GRADES, blank_for, read_sheet, validate

CATS = (0, 1, 2)


def cohen_kappa(a: list[int], b: list[int], cats=CATS, weighted: bool = False) -> float:
    n = len(a)
    k = len(cats)
    idx = {c: i for i, c in enumerate(cats)}
    obs = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[idx[x]][idx[y]] += 1 / n
    pa = [sum(obs[i]) for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    w = [[((i - j) ** 2 / (k - 1) ** 2) if weighted else float(i != j) for j in range(k)] for i in range(k)]
    disagree_obs = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k))
    disagree_exp = sum(w[i][j] * pa[i] * pb[j] for i in range(k) for j in range(k))
    return float("nan") if disagree_exp == 0 else 1 - disagree_obs / disagree_exp


def confusion(a: list[int], b: list[int], cats=CATS) -> list[list[int]]:
    return [[sum(1 for x, y in zip(a, b) if x == i and y == j) for j in cats] for i in cats]


def summarize(a: list[int], b: list[int], cats=CATS) -> dict:
    return {"n": len(a), "agreement": round(sum(x == y for x, y in zip(a, b)) / len(a), 3),
            "kappa": round(cohen_kappa(a, b, cats), 3),
            **({"weighted_kappa": round(cohen_kappa(a, b, cats, weighted=True), 3)} if len(cats) == 3 else {}),
            "confusion_rows_human_cols_reference": confusion(a, b, cats)}


def compare(human_rows: list[dict], ref_rows: list[dict]) -> dict:
    ref = {r["anon_id"]: r for r in ref_rows}
    if set(ref) != {r["anon_id"] for r in human_rows}:
        raise ValueError("sheets cover different rows")
    g = lambda r, c: int(r[c].strip()[0])
    out, disagreements = {}, []
    for c in GRADES:
        h = [g(r, c) for r in human_rows]
        m = [g(ref[r["anon_id"]], c) for r in human_rows]
        out[c] = summarize(h, m)
        out[c + "_covered"] = summarize([int(x == 2) for x in h], [int(x == 2) for x in m], cats=(0, 1))
        for r, x, y in zip(human_rows, h, m):
            if x != y:
                disagreements.append({"anon_id": r["anon_id"], "facet": c[:2].upper(), "human": x, "reference": y,
                                      "human_justification": r["justification"],
                                      "reference_justification": ref[r["anon_id"]]["justification"]})
    allh = [g(r, c) for r in human_rows for c in GRADES]
    allm = [g(ref[r["anon_id"]], c) for r in human_rows for c in GRADES]
    out["all_facets"] = summarize(allh, allm)
    out["max_grade"] = summarize([max(g(r, c) for c in GRADES) for r in human_rows],
                                 [max(g(ref[r["anon_id"]], c) for c in GRADES) for r in human_rows])
    out["disagreements"] = sorted(disagreements, key=lambda d: (int(d["anon_id"].split("-")[0][1:]), d["anon_id"], d["facet"]))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("human", type=Path)
    ap.add_argument("reference", type=Path)
    ap.add_argument("--out", type=Path, default=Path("results"))
    args = ap.parse_args(argv)
    errors, _ = validate(args.human, blank_for(args.human), final=True)
    if errors:
        print("ERROR your sheet is not final; finish and validate it before comparing:")
        for e in errors[:10]:
            print("  ", e)
        return 1
    res = compare(read_sheet(args.human)[1], read_sheet(args.reference)[1])
    args.out.mkdir(exist_ok=True)
    stem = args.human.stem.replace("_judged", "")
    (args.out / f"agreement_{stem}.json").write_text(json.dumps(res, indent=1) + "\n")
    for k in (*GRADES, "all_facets", "max_grade", *(c + "_covered" for c in GRADES)):
        s = res[k]
        extra = f" | weighted kappa {s['weighted_kappa']:.3f}" if "weighted_kappa" in s else ""
        print(f"{k:16s} agreement {s['agreement']:.3f} | kappa {s['kappa']:.3f}{extra}")
    print(f"{len(res['disagreements'])} facet-level disagreements -> {args.out / f'agreement_{stem}.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
