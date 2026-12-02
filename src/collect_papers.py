"""Stage 1: build a fixed, deduplicated arXiv corpus of titles + abstracts.

Strata (all defined in config/collection_config.json):
  background - topic-agnostic recent papers per category per month (distractors)
  topical    - one arXiv keyword search per facet (ensures relevant docs exist)
  seed       - papers from the progress-report example table
  fallback   - extra background years, used only if dedup leaves < min_corpus_size

Each document records which searches produced it ("sources") for bias reporting.
"sources" is metadata for documentation only: no ranking method may read it.

Output is sorted by arxiv_id and hashed in data/corpus_manifest.json. After the
first successful run the corpus is FROZEN: commit it and never re-collect over it.

Usage (from project root):
    python -m src.collect_papers
"""
from __future__ import annotations

import argparse
import calendar
import csv
import hashlib
import importlib.metadata
import json
import logging
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

log = logging.getLogger("collect")

VERSION_RE = re.compile(r"v\d+$")
WS_RE = re.compile(r"\s+")


# =============================================================== pure helpers

def base_id(short_id: str) -> str:
    """Strip the version suffix: '1810.04805v2' -> '1810.04805'."""
    return VERSION_RE.sub("", short_id.strip())


def clean_text(s: str | None) -> str:
    """Collapse arXiv's hard line breaks and repeated whitespace."""
    return WS_RE.sub(" ", s or "").strip()


def norm_title(t: str) -> str:
    """Aggressive normalization used only to detect duplicate titles."""
    return re.sub(r"[^a-z0-9]", "", t.lower())


def category_clause(cats: list[str]) -> str:
    return "(" + " OR ".join(f"cat:{c}" for c in cats) + ")"


def month_windows(year: int) -> list[tuple[str, str]]:
    """arXiv submittedDate windows, one per month: ('202301010000', '202301312359')."""
    out = []
    for m in range(1, 13):
        last = calendar.monthrange(year, m)[1]
        out.append((f"{year}{m:02d}010000", f"{year}{m:02d}{last:02d}2359"))
    return out


def merge_records(batches: list[tuple[str, list[dict]]], allowed: set[str],
                  min_abstract_chars: int) -> tuple[list[dict], Counter]:
    """Merge (source_tag, records) batches into one deduplicated corpus.

    1. Same arxiv_id from several searches -> one doc, sources accumulated.
    2. Different IDs, same normalized title -> keep earliest published (tie: smaller ID).
    3. Drop docs with no allowed category or a too-short abstract (e.g. withdrawn).
    The result does not depend on batch order. Returns (docs sorted by id, drop counts).
    """
    drops: Counter = Counter()
    by_id: dict[str, dict] = {}
    for tag, records in batches:
        for rec in records:
            doc = by_id.setdefault(rec["arxiv_id"], {**rec, "sources": []})
            if tag not in doc["sources"]:
                doc["sources"].append(tag)

    kept: dict[str, dict] = {}
    for doc in sorted(by_id.values(), key=lambda d: (d["published"], d["arxiv_id"])):
        if not allowed.intersection(doc["categories"]):
            drops["no_allowed_category"] += 1
            continue
        if len(doc["abstract"]) < min_abstract_chars:
            drops["short_or_withdrawn_abstract"] += 1
            continue
        key = norm_title(doc["title"])
        if key in kept:
            drops["duplicate_title"] += 1
            kept[key]["sources"] = sorted(set(kept[key]["sources"]) | set(doc["sources"]))
            continue
        kept[key] = doc

    docs = sorted(kept.values(), key=lambda d: d["arxiv_id"])
    for d in docs:
        d["sources"] = sorted(d["sources"])
    return docs, drops


# =============================================================== search plans
# A plan entry is (tag, query, max_results, sort) where sort is "submitted" or "relevance".

def background_plan(cats: list[str], year: int, per_month: int) -> list[tuple[str, str, int, str]]:
    return [(f"bg:{cat}:{start[:6]}", f"cat:{cat} AND submittedDate:[{start} TO {end}]", per_month, "submitted")
            for cat in cats for start, end in month_windows(year)]


def topical_plan(searches: dict[str, str], cats: list[str], per_search: int) -> list[tuple[str, str, int, str]]:
    return [(f"topic:{fid}", f"({q}) AND {category_clause(cats)}", per_search, "relevance")
            for fid, q in searches.items()]


class Fetcher(Protocol):
    def search(self, query: str, max_results: int, sort: str) -> list[dict]: ...
    def by_ids(self, ids: list[str]) -> list[dict]: ...


@dataclass
class BuildResult:
    docs: list[dict]
    drops: Counter
    batches: list[tuple[str, list[dict]]]
    seed_check: list[dict]
    fallback_years_used: list[int] = field(default_factory=list)


def run_plan(fetcher: Fetcher, plan) -> list[tuple[str, list[dict]]]:
    out = []
    for tag, query, n, sort in plan:
        recs = fetcher.search(query, n, sort)
        log.info("[%s] %d results", tag, len(recs))
        if tag.startswith("topic:") and len(recs) < 10:
            log.warning("[%s] only %d hits - revise this search string before freezing", tag, len(recs))
        out.append((tag, recs))
    return out


def build_corpus(cfg: dict, fetcher: Fetcher) -> BuildResult:
    cats = cfg["allowed_categories"]
    allowed, min_chars, target = set(cats), cfg["min_abstract_chars"], cfg["min_corpus_size"]
    bg = cfg["background"]

    batches = run_plan(fetcher, background_plan(cats, bg["year"], bg["per_category_per_month"]))
    batches += run_plan(fetcher, topical_plan(cfg["topical"]["searches"], cats, cfg["topical"]["per_search"]))

    seed_ids = cfg["seeds"]["ids"]
    seed_recs = fetcher.by_ids(list(seed_ids.values()))
    batches.append(("seed", seed_recs))
    fetched = {r["arxiv_id"]: r["title"] for r in seed_recs}
    seed_check = [{"label": k, "arxiv_id": v, "fetched_title": fetched.get(v, "NOT FOUND")}
                  for k, v in seed_ids.items()]

    docs, drops = merge_records(batches, allowed, min_chars)
    used = []
    for year in cfg.get("fallback", {}).get("background_years", []):
        if len(docs) >= target:
            break
        log.warning("corpus has %d < %d docs: adding fallback background year %d", len(docs), target, year)
        batches += run_plan(fetcher, background_plan(cats, year, bg["per_category_per_month"]))
        docs, drops = merge_records(batches, allowed, min_chars)
        used.append(year)
    return BuildResult(docs, drops, batches, seed_check, used)


# =============================================================== arXiv fetcher

def to_record(r) -> dict:
    aid = base_id(r.get_short_id())
    return {
        "arxiv_id": aid,
        "title": clean_text(r.title),
        "abstract": clean_text(r.summary),
        "categories": list(r.categories),
        "primary_category": r.primary_category,
        "published": r.published.date().isoformat(),
        "url": f"https://arxiv.org/abs/{aid}",
    }


class ArxivFetcher:
    """Thin wrapper around the arxiv package. 3 s between requests per arXiv's API terms."""

    def __init__(self):
        import arxiv
        self.arxiv = arxiv
        self.client = arxiv.Client(page_size=100, delay_seconds=3.0, num_retries=5)

    def _collect(self, search) -> list[dict]:
        recs = []
        try:
            for r in self.client.results(search):
                recs.append(to_record(r))
        except (self.arxiv.UnexpectedEmptyPageError, self.arxiv.HTTPError) as e:
            log.warning("arXiv error (%s); keeping %d results", type(e).__name__, len(recs))
        return recs

    def search(self, query, max_results, sort):
        crit = {"submitted": self.arxiv.SortCriterion.SubmittedDate,
                "relevance": self.arxiv.SortCriterion.Relevance}[sort]
        return self._collect(self.arxiv.Search(query=query, max_results=max_results, sort_by=crit,
                                               sort_order=self.arxiv.SortOrder.Descending))

    def by_ids(self, ids):
        return self._collect(self.arxiv.Search(id_list=ids))


# =============================================================== entry point

def _pkg_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(res: BuildResult, cfg_path: Path, out: Path) -> dict:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res.docs, indent=1, ensure_ascii=False) + "\n")
    with open(out.parent / "seed_check.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["label", "arxiv_id", "fetched_title"])
        w.writeheader()
        w.writerows(res.seed_check)
    manifest = {
        "collected_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "arxiv_package_version": _pkg_version("arxiv"),
        "config_sha256": sha256_file(cfg_path),
        "corpus_sha256": sha256_file(out),
        "n_documents": len(res.docs),
        "fallback_years_used": res.fallback_years_used,
        "dropped": dict(res.drops),
        "raw_hits_per_search": {tag: len(r) for tag, r in res.batches},
    }
    (out.parent / "corpus_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/collection_config.json")
    ap.add_argument("--out", default="data/corpus.json")
    ap.add_argument("--force", action="store_true", help="overwrite an existing corpus (only before annotation)")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    out, cfg_path = Path(args.out), Path(args.config)
    if out.exists() and not args.force:
        log.error("%s exists and is frozen. Use --force only if annotation has not started.", out)
        return 1
    cfg = json.loads(cfg_path.read_text())

    res = build_corpus(cfg, ArxivFetcher())
    m = write_outputs(res, cfg_path, out)

    log.info("corpus: %d docs | fallback years: %s | dropped: %s",
             m["n_documents"], m["fallback_years_used"] or "none", m["dropped"])
    missing = [s["label"] for s in res.seed_check if s["fetched_title"] == "NOT FOUND"]
    if missing:
        log.warning("seed IDs not found: %s", missing)
    if m["n_documents"] < cfg["min_corpus_size"]:
        log.error("still %d < %d after fallback. Raise per_category_per_month, then re-run with --force.",
                  m["n_documents"], cfg["min_corpus_size"])
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
