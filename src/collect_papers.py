"""Stage 1: build a fixed, deduplicated corpus from the Kaggle arXiv metadata snapshot.

Source: Cornell University, "arXiv Dataset" (Kaggle: Cornell-University/arxiv),
file arxiv-metadata-oai-snapshot.json, verified by SHA-256 (config: snapshot.sha256).
The live arXiv API is not used (it returned HTTP 403 from our network), and the
snapshot is more reproducible anyway: same file + same config = same corpus.

Strata (config/collection_config.json):
  background - seeded random sample of N papers per category per month of a fixed year
  topical    - seeded random sample of k papers per facet among papers whose title+abstract
               match a keyword rule written from the facet text
  seed       - papers from the progress-report example table
  fallback   - extra background years, used only if dedup leaves < min_corpus_size

"Seeded random sample" = keep the k papers with the smallest sha256(seed|tag|id). This is
deterministic, independent of file order, and applies no relevance ranking of its own.

Outputs:
  data/corpus.json             id, title, abstract, categories, dates, url. The ONLY file ranking code reads.
  data/corpus_provenance.json  which strata produced each paper (incl. "seed"). Documentation only; kept
                               out of corpus.json so no ranking method can see which papers were hand-picked.
  data/seed_check.csv          seed IDs vs. official titles
  data/corpus_manifest.json    hashes and counts

Seeds are guaranteed to be in the corpus, nothing more. Preliminary relevance judgments are not
stored anywhere in this pipeline.

Usage (from project root):
    python -m src.collect_papers
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import heapq
import json
import logging
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Iterable, Iterator

log = logging.getLogger("collect")

VERSION_RE = re.compile(r"v\d+$")
WS_RE = re.compile(r"\s+")
NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


# =============================================================== text helpers

def base_id(short_id: str) -> str:
    """Strip any version suffix: '1810.04805v2' -> '1810.04805'."""
    return VERSION_RE.sub("", short_id.strip())


def clean_text(s: str | None) -> str:
    """Collapse arXiv's hard line breaks and repeated whitespace."""
    return WS_RE.sub(" ", s or "").strip()


def norm_title(t: str) -> str:
    """Aggressive normalization used only to detect duplicate titles."""
    return re.sub(r"[^a-z0-9]", "", t.lower())


def normalize_for_match(text: str) -> str:
    """Lowercase, punctuation -> spaces, padded: 'Few-Shot' -> ' few shot '."""
    return " " + NON_ALNUM_RE.sub(" ", text.lower()).strip() + " "


def term_matches(padded_text: str, term: str) -> bool:
    """Whole-word phrase match. A trailing * makes the LAST word a prefix ('detect*' ~ 'detection')."""
    words = normalize_for_match(term.rstrip("*")).strip()
    return f" {words}" in padded_text if term.endswith("*") else f" {words} " in padded_text


def matches_rule(padded_text: str, rule: list[list[str]]) -> bool:
    """Rule = AND over clauses, each clause = OR over terms."""
    return all(any(term_matches(padded_text, t) for t in clause) for clause in rule)


# =============================================================== records

def to_record(raw: dict) -> dict:
    """Kaggle snapshot line -> corpus record. 'published' = date of version 1."""
    cats = raw["categories"].split()
    aid = base_id(raw["id"])
    return {
        "arxiv_id": aid,
        "title": clean_text(raw["title"]),
        "abstract": clean_text(raw["abstract"]),
        "categories": cats,
        "primary_category": cats[0],
        "published": parsedate_to_datetime(raw["versions"][0]["created"]).date().isoformat(),
        "url": f"https://arxiv.org/abs/{aid}",
    }


class SnapshotReader:
    """Streams the 5 GB snapshot line by line, hashing every byte as it goes.

    Lines that cannot be in the corpus (no allowed category string and not a seed)
    are skipped before JSON parsing, which makes the pass several times faster.
    The cheap byte check may let some extra lines through; real filtering happens later.
    """

    def __init__(self, path: Path, allowed: Iterable[str], seed_ids: Iterable[str]):
        self.path = Path(path)
        self.needles = [c.encode() for c in allowed] + [f'"id":"{i}"'.encode() for i in seed_ids]
        self.sha256: str | None = None
        self.lines = 0
        self.parsed = 0

    def __iter__(self) -> Iterator[dict]:
        h = hashlib.sha256()
        with open(self.path, "rb") as f:
            for line in f:
                h.update(line)
                self.lines += 1
                if self.lines % 500_000 == 0:
                    log.info("scanned %d lines", self.lines)
                if any(n in line for n in self.needles):
                    self.parsed += 1
                    yield json.loads(line)
        self.sha256 = h.hexdigest()


# =============================================================== selection

def selection_key(seed: int, tag: str, arxiv_id: str) -> int:
    return int(hashlib.sha256(f"{seed}|{tag}|{arxiv_id}".encode()).hexdigest()[:16], 16)


class SeededSample:
    """Keeps the k records with the smallest selection keys (a reproducible random sample)."""

    def __init__(self, k: int, seed: int, tag: str):
        self.k, self.seed, self.tag = k, seed, tag
        self.heap: list[tuple[int, str]] = []  # (-key, arxiv_id): heap[0] holds the largest key
        self.recs: dict[str, dict] = {}

    def offer(self, rec: dict) -> None:
        item = (-selection_key(self.seed, self.tag, rec["arxiv_id"]), rec["arxiv_id"])
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, item)
        elif item > self.heap[0]:
            _, evicted = heapq.heapreplace(self.heap, item)
            del self.recs[evicted]
        else:
            return
        self.recs[rec["arxiv_id"]] = rec

    def records(self) -> list[dict]:
        return [self.recs[i] for i in sorted(self.recs)]


def select(records: Iterable[dict], cfg: dict) -> tuple[dict[str, list[dict]], Counter]:
    """One pass over the snapshot; returns {tag: sampled records} and topical match counts.

    Background candidates are collected for the primary year AND fallback years in the
    same pass; assemble() decides whether fallback years are actually used.
    """
    allowed = set(cfg["allowed_categories"])
    seed = cfg["selection_seed"]
    per_month = cfg["background"]["per_category_per_month"]
    years = {str(cfg["background"]["year"])} | {str(y) for y in cfg["fallback"]["background_years"]}
    per_search = cfg["topical"]["per_search"]
    rules = cfg["topical"]["rules"]
    seed_ids = set(seed_id_list(cfg))

    background: dict[str, SeededSample] = {}
    topical = {f"topic:{fid}": SeededSample(per_search, seed, f"topic:{fid}") for fid in rules}
    seeds: list[dict] = []
    match_counts: Counter = Counter()

    for rec in records:
        if rec["arxiv_id"] in seed_ids:
            seeds.append(rec)
        hit = allowed.intersection(rec["categories"])
        if not hit:
            continue
        year, month = rec["published"][:4], rec["published"][5:7]
        if year in years:
            for cat in sorted(hit):
                tag = f"bg:{cat}:{year}{month}"
                background.setdefault(tag, SeededSample(per_month, seed, tag)).offer(rec)
        padded = normalize_for_match(rec["title"] + " " + rec["abstract"])
        for fid, rule in rules.items():
            if matches_rule(padded, rule):
                tag = f"topic:{fid}"
                match_counts[tag] += 1
                topical[tag].offer(rec)

    batches = {tag: s.records() for tag, s in {**background, **topical}.items()}
    batches["seed"] = sorted(seeds, key=lambda r: r["arxiv_id"])
    return batches, match_counts


# =============================================================== seeds

def seed_id_list(cfg: dict) -> list[str]:
    return [p["arxiv_id"] for p in cfg["seeds"]["papers"]]


def check_seeds(seed_check: list[dict]) -> list[str]:
    """Problems that must stop the build: duplicate IDs, IDs absent from the snapshot,
    or a snapshot title that differs from the official title in the config (wrong ID)."""
    problems = []
    ids = [s["arxiv_id"] for s in seed_check]
    problems += [f"duplicate seed ID {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for s in seed_check:
        if s["snapshot_title"] == "NOT FOUND":
            problems.append(f"{s['label']} ({s['arxiv_id']}) not in snapshot")
        elif not s["title_match"]:
            problems.append(f"{s['label']} ({s['arxiv_id']}): snapshot title '{s['snapshot_title']}' "
                            f"!= config title '{s['expected_title']}'")
    return problems


# =============================================================== assembly

def merge_records(batches: list[tuple[str, list[dict]]], allowed: set[str],
                  min_abstract_chars: int) -> tuple[list[dict], Counter]:
    """Merge (source_tag, records) batches into one deduplicated corpus.

    1. Same arxiv_id from several strata -> one doc, sources accumulated.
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


@dataclass
class BuildResult:
    docs: list[dict]
    drops: Counter
    used_batches: dict[str, int]
    seed_check: list[dict]
    fallback_years_used: list[int] = field(default_factory=list)


def assemble(cfg: dict, batches: dict[str, list[dict]]) -> BuildResult:
    allowed, min_chars, target = set(cfg["allowed_categories"]), cfg["min_abstract_chars"], cfg["min_corpus_size"]

    def background_for(year: int) -> list[tuple[str, list[dict]]]:
        return [(t, r) for t, r in sorted(batches.items()) if t.startswith("bg:") and t[-6:-2] == str(year)]

    chosen = background_for(cfg["background"]["year"])
    chosen += [(t, r) for t, r in sorted(batches.items()) if t.startswith("topic:")]
    chosen.append(("seed", batches.get("seed", [])))

    for tag, recs in chosen:
        if tag.startswith("topic:") and len(recs) < 10:
            log.warning("[%s] only %d matching papers - revise this rule before freezing", tag, len(recs))

    docs, drops = merge_records(chosen, allowed, min_chars)
    used = []
    for year in cfg["fallback"]["background_years"]:
        if len(docs) >= target:
            break
        log.warning("corpus has %d < %d docs: adding fallback background year %d", len(docs), target, year)
        chosen += background_for(year)
        docs, drops = merge_records(chosen, allowed, min_chars)
        used.append(year)

    found = {r["arxiv_id"]: r["title"] for r in batches.get("seed", [])}
    seed_check = []
    for p in cfg["seeds"]["papers"]:
        snap_title = found.get(p["arxiv_id"], "NOT FOUND")
        seed_check.append({"label": p["label"], "arxiv_id": p["arxiv_id"], "expected_title": p["title"],
                           "snapshot_title": snap_title,
                           "title_match": norm_title(snap_title) == norm_title(p["title"]),
                           "verified_from_report": p["verified_from_report"]})
    return BuildResult(docs, drops, {t: len(r) for t, r in chosen}, seed_check, used)


# =============================================================== entry point

def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def split_provenance(docs: list[dict]) -> tuple[list[dict], dict[str, list[str]]]:
    """Separate ranking-visible fields from provenance metadata."""
    corpus = [{k: v for k, v in d.items() if k != "sources"} for d in docs]
    provenance = {d["arxiv_id"]: d["sources"] for d in docs}
    return corpus, provenance


def write_outputs(res: BuildResult, cfg: dict, cfg_path: Path, out: Path, scan: dict) -> dict:
    out.parent.mkdir(parents=True, exist_ok=True)
    corpus, provenance = split_provenance(res.docs)
    out.write_text(json.dumps(corpus, indent=1, ensure_ascii=False) + "\n")
    prov_path = out.parent / "corpus_provenance.json"
    prov_path.write_text(json.dumps(provenance, indent=1) + "\n")
    with open(out.parent / "seed_check.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res.seed_check[0]))
        w.writeheader()
        w.writerows(res.seed_check)
    manifest = {
        "built_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": cfg["snapshot"]["citation"],
        "snapshot_sha256": scan["sha256"],
        "config_sha256": sha256_file(cfg_path),
        "corpus_sha256": sha256_file(out),
        "provenance_sha256": sha256_file(prov_path),
        "n_documents": len(res.docs),
        "fallback_years_used": res.fallback_years_used,
        "dropped": dict(res.drops),
        "snapshot_lines_scanned": scan["lines"],
        "snapshot_lines_parsed": scan["parsed"],
        "topical_matches_before_sampling": scan["match_counts"],
        "sampled_per_batch": res.used_batches,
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
    snap = Path(cfg["snapshot"]["path"])
    if not snap.exists():
        log.error("snapshot not found at %s (download it from Kaggle: Cornell-University/arxiv)", snap)
        return 1

    reader = SnapshotReader(snap, cfg["allowed_categories"], seed_id_list(cfg))
    batches, match_counts = select((to_record(r) for r in reader), cfg)
    if reader.sha256 != cfg["snapshot"]["sha256"]:
        log.error("snapshot hash %s does not match config %s; nothing written", reader.sha256, cfg["snapshot"]["sha256"])
        return 4

    res = assemble(cfg, batches)
    problems = check_seeds(res.seed_check)
    if problems:
        for msg in problems:
            log.error("seed problem: %s", msg)
        log.error("fix the seed entries in the config; nothing written")
        return 5
    scan = {"sha256": reader.sha256, "lines": reader.lines, "parsed": reader.parsed,
            "match_counts": dict(sorted(match_counts.items()))}
    m = write_outputs(res, cfg, cfg_path, out, scan)

    log.info("corpus: %d docs | fallback years: %s | dropped: %s",
             m["n_documents"], m["fallback_years_used"] or "none", m["dropped"])
    unverified = [s["label"] for s in res.seed_check if not s["verified_from_report"]]
    if unverified:
        log.warning("%d seed IDs not yet verified against the progress report: %s", len(unverified), unverified)
    if m["n_documents"] < cfg["min_corpus_size"]:
        log.error("still %d < %d after fallback. Raise per_category_per_month, then re-run with --force.",
                  m["n_documents"], cfg["min_corpus_size"])
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())