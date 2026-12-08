"""Check a judged annotation sheet against its blank original, without revealing hidden information.

Reads ONLY the judged sheet and the blank sheet it came from (batch1_judged.csv -> batch1.csv).
Never reads key.json, pool metadata or retrieval runs.

Errors (exit code 1):
  - columns differ from the blank sheet
  - rows missing, added or duplicated (by anon_id)
  - any non-judgment column changed (e.g. a spreadsheet altered a title or abstract on save)
  - a grade that is not empty, 0, 1 or 2; an uncertain value other than empty or "yes"
  - a row with some but not all three grades
  - with --final: any row not fully graded
Reports progress per query, uncertain count and the grade distribution.

Usage:
    python -m src.validate_annotations data/annotation/batch1_judged.csv
    python -m src.validate_annotations data/annotation/batch1_judged.csv --final
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

GRADES = ("f1_grade", "f2_grade", "f3_grade")
JUDGMENT_COLUMNS = (*GRADES, "uncertain", "justification")


def read_sheet(path: Path) -> tuple[list[str], list[dict]]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def blank_for(judged: Path) -> Path:
    name = judged.name.replace("_judged", "")
    if name == judged.name:
        raise ValueError("judged sheet must be named like batch1_judged.csv")
    return judged.with_name(name)


def normalize_grade(v: str) -> str:
    v = v.strip()
    return v[:-2] if v in ("0.0", "1.0", "2.0") else v  # spreadsheets sometimes write 1.0


def validate(judged_path: Path, blank_path: Path, final: bool = False) -> tuple[list[str], dict]:
    errors: list[str] = []
    jcols, jrows = read_sheet(judged_path)
    bcols, brows = read_sheet(blank_path)
    if jcols != bcols:
        errors.append(f"columns differ from {blank_path.name}: {jcols}")
        return errors, {}

    blank = {r["anon_id"]: r for r in brows}
    seen = Counter(r["anon_id"] for r in jrows)
    errors += [f"duplicate row {a}" for a, n in seen.items() if n > 1]
    errors += [f"missing row {a}" for a in blank if a not in seen]
    errors += [f"unknown row {a}" for a in seen if a not in blank]

    progress: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    dist, uncertain = Counter(), 0
    for r in jrows:
        a = r["anon_id"]
        if a not in blank:
            continue
        changed = [c for c in bcols if c not in JUDGMENT_COLUMNS and r[c] != blank[a][c]]
        if changed:
            errors.append(f"{a}: non-judgment columns changed {changed} (re-save as CSV UTF-8, do not edit them)")
        grades = [normalize_grade(r[g]) for g in GRADES]
        bad = [g for g in grades if g not in ("", "0", "1", "2")]
        if bad:
            errors.append(f"{a}: invalid grade(s) {bad}; use 0, 1 or 2")
        filled = [g for g in grades if g != ""]
        if 0 < len(filled) < 3:
            errors.append(f"{a}: only {len(filled)} of 3 facets graded")
        u = r["uncertain"].strip().lower()
        if u not in ("", "yes"):
            errors.append(f"{a}: uncertain must be empty or 'yes', got {r['uncertain']!r}")
        progress[r["qid"]][1] += 1
        if len(filled) == 3 and not bad:
            progress[r["qid"]][0] += 1
            dist.update(f"F{i}={g}" for i, g in enumerate(grades, start=1))
            uncertain += u == "yes"
        elif final:
            errors.append(f"{a}: not fully graded (--final)")

    summary = {"progress": dict(sorted(progress.items(), key=lambda kv: int(kv[0][1:]))),
               "complete": sum(p[0] for p in progress.values()), "total": len(blank),
               "uncertain": uncertain, "grade_distribution": dict(sorted(dist.items()))}
    return errors, summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("judged", type=Path)
    ap.add_argument("--final", action="store_true", help="require every row to be fully graded")
    args = ap.parse_args(argv)
    errors, s = validate(args.judged, blank_for(args.judged), args.final)
    if s:
        print(f"complete: {s['complete']}/{s['total']} rows | uncertain: {s['uncertain']}")
        print("per query (complete/total): " + ", ".join(f"{q} {c}/{t}" for q, (c, t) in s["progress"].items()))
        print(f"grades (complete rows): {s['grade_distribution']}")
    for e in errors[:30]:
        print("ERROR", e)
    if len(errors) > 30:
        print(f"... and {len(errors) - 30} more errors")
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
