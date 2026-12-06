"""Build the blind annotation sheets from the frozen candidate pools.

Shown to the annotator (and nothing else):
    anon_id, query, narrative, facet definitions + guidelines, general rules, title, abstract,
    three empty grade fields, uncertain flag, optional justification.
Hidden: arXiv ID, retrieval sources, ranks, scores, fill positions, provenance, seed status,
preliminary judgments.

- anon_id = "<qid>-<6 hex>" from sha256(shuffle_seed | qid | arxiv_id): reveals nothing about rank.
- Rows are grouped by query; within a query they are ordered by anon_id, i.e. a seeded shuffle
  that does not depend on input order.
- The pool is split into two files so the contractual minimum can be finished first:
  batch1.csv = core tranche (10/query), batch2.csv = extension (5/query). Files carry no tranche,
  rank or source column; only the batch a row is in is visible.
- key.json maps anon_id -> (qid, arxiv_id). Do not open it while annotating.
- Existing sheets are never overwritten without --force (they may contain judgments).

Usage:
    python -m src.annotation_sheet
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

from src.data_io import QUERIES, ROOT, load_config, load_corpus, sha256_file

ANN_DIR = ROOT / "data" / "annotation"
POOL = ROOT / "data" / "candidate_pool.json"
POOL_META = ROOT / "data" / "pool_metadata.json"

COLUMNS = ["anon_id", "qid", "query", "narrative",
           "f1_facet", "f1_guideline", "f2_facet", "f2_guideline", "f3_facet", "f3_guideline", "general_rules",
           "title", "abstract", "f1_grade", "f2_grade", "f3_grade", "uncertain", "justification"]
JUDGMENT_COLUMNS = ["f1_grade", "f2_grade", "f3_grade", "uncertain", "justification"]


def anon_id(seed: int, qid: str, arxiv_id: str) -> str:
    return f"{qid}-{hashlib.sha256(f'{seed}|{qid}|{arxiv_id}'.encode()).hexdigest()[:6]}"


def format_guideline(g: dict) -> str:
    parts = [f"2: {g['2']}", f"1: {g['1']}", "0: does not meaningfully address the facet."]
    if g.get("note"):
        parts.append(f"Note: {g['note']}")
    return " | ".join(parts)


def build_rows(pool_ids: dict[str, list[str]], queries_raw: dict, corpus: dict[str, dict], seed: int) -> list[dict]:
    rows = []
    for q in queries_raw["queries"]:
        qid = q["qid"]
        ids = {anon_id(seed, qid, a): a for a in pool_ids.get(qid, [])}
        if len(ids) != len(pool_ids.get(qid, [])):
            raise ValueError(f"{qid}: anon_id collision; change annotation.shuffle_seed")
        f1, f2, f3 = q["facets"]
        for aid in sorted(ids):
            doc = corpus[ids[aid]]
            rows.append({"anon_id": aid, "qid": qid, "query": q["text"], "narrative": q["narrative"],
                         "f1_facet": f1["text"], "f1_guideline": format_guideline(f1["guideline"]),
                         "f2_facet": f2["text"], "f2_guideline": format_guideline(f2["guideline"]),
                         "f3_facet": f3["text"], "f3_guideline": format_guideline(f3["guideline"]),
                         "general_rules": queries_raw["notes"], "title": doc["title"], "abstract": doc["abstract"],
                         **{c: "" for c in JUDGMENT_COLUMNS}, "_arxiv_id": ids[aid]})
    return rows


def split_batches(rows: list[dict], tranche: dict[tuple[str, str], str]) -> tuple[list[dict], list[dict]]:
    b1 = [r for r in rows if tranche[(r["qid"], r["_arxiv_id"])] == "core"]
    b2 = [r for r in rows if tranche[(r["qid"], r["_arxiv_id"])] == "extension"]
    return b1, b2


def write_sheet(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_guide(path: Path, queries_raw: dict) -> None:
    lines = ["# Annotation guide (guidelines v%s)\n" % queries_raw["version"], "## General rules\n", queries_raw["notes"], "",
             "Grades: 0 = not relevant, 1 = partially relevant, 2 = substantially relevant. Judge each facet independently, "
             "from title and abstract only. If torn between two grades, choose the lower one and write `yes` in `uncertain`.\n"]
    for q in queries_raw["queries"]:
        lines += [f"## {q['qid']}: {q['text']}\n", f"**Scope.** {q['narrative']}\n"]
        for f in q["facets"]:
            g = f["guideline"]
            lines += [f"**{f['fid']}: {f['text']}**", f"- 2: {g['2']}", f"- 1: {g['1']}",
                      "- 0: does not meaningfully address the facet."]
            if g.get("note"):
                lines.append(f"- Note: {g['note']}")
            lines.append("")
    path.write_text("\n".join(lines) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite sheets (destroys any judgments in them)")
    args = ap.parse_args(argv)

    b1_path, b2_path = ANN_DIR / "batch1.csv", ANN_DIR / "batch2.csv"
    if (b1_path.exists() or b2_path.exists()) and not args.force:
        print("ERROR annotation sheets already exist and may contain judgments; not overwriting (use --force only if blank)")
        return 1

    seed = load_config()["annotation"]["shuffle_seed"]
    queries_raw = json.loads(QUERIES.read_text())
    if queries_raw.get("narratives_approved") is not True:
        print("ERROR guidelines not approved (data/queries.json narratives_approved)")
        return 1
    corpus = {d["arxiv_id"]: d for d in load_corpus()}
    pools = json.loads(POOL.read_text())["pools"]
    pmeta = json.loads(POOL_META.read_text())
    if pmeta["pool_sha256"] != sha256_file(POOL):
        print("ERROR candidate_pool.json changed after pooling")
        return 1
    tranche = {(qid, e["arxiv_id"]): e["tranche"] for qid, es in pmeta["queries"].items() for e in es}

    rows = build_rows(pools, queries_raw, corpus, seed)
    b1, b2 = split_batches(rows, tranche)
    ANN_DIR.mkdir(parents=True, exist_ok=True)
    write_sheet(b1_path, b1)
    write_sheet(b2_path, b2)
    write_guide(ANN_DIR / "guide.md", queries_raw)
    (ANN_DIR / "key.json").write_text(json.dumps(
        {"WARNING": "Do not open while annotating.",
         "map": {r["anon_id"]: {"qid": r["qid"], "arxiv_id": r["_arxiv_id"]} for r in rows}}, indent=1) + "\n")
    (ANN_DIR / "manifest.json").write_text(json.dumps(
        {"shuffle_seed": seed, "guidelines_version": queries_raw["version"], "queries_sha256": sha256_file(QUERIES),
         "pool_sha256": pmeta["pool_sha256"], "n_batch1": len(b1), "n_batch2": len(b2),
         "blank_sheet_sha256": {"batch1.csv": sha256_file(b1_path), "batch2.csv": sha256_file(b2_path)}}, indent=1) + "\n")
    print(f"batch1.csv: {len(b1)} rows | batch2.csv: {len(b2)} rows | guide.md, key.json written")
    return 0


if __name__ == "__main__":
    sys.exit(main())