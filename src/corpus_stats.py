"""Describe the frozen corpus so selection biases can be reported with numbers.

Writes results/corpus_stats.json and results/corpus_stats.md (paste tables into the report).

Usage:
    python -m src.corpus_stats
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median


def stratum_of(doc: dict) -> str:
    """Collapse source tags into one label: seed > topical > background."""
    kinds = {s.split(":")[0] for s in doc["sources"]}
    if "seed" in kinds:
        return "seed"
    if "topic" in kinds:
        return "topical"
    return "background"


def compute_stats(corpus: list[dict]) -> dict:
    strata = Counter(stratum_of(d) for d in corpus)
    years = defaultdict(Counter)
    for d in corpus:
        years[stratum_of(d)][d["published"][:4]] += 1

    per_facet = Counter()
    per_query = defaultdict(set)
    for d in corpus:
        for s in d["sources"]:
            if s.startswith("topic:"):
                fid = s.split(":", 1)[1]
                per_facet[fid] += 1
                per_query[fid.split("-")[0]].add(d["arxiv_id"])

    multi_query = sum(1 for d in corpus
                      if len({s.split(":", 1)[1].split("-")[0] for s in d["sources"] if s.startswith("topic:")}) > 1)

    return {
        "n_documents": len(corpus),
        "by_stratum": dict(strata),
        "also_in_background": sum(1 for d in corpus if stratum_of(d) != "background"
                                  and any(s.startswith("bg:") for s in d["sources"])),
        "years_by_stratum": {k: dict(sorted(v.items())) for k, v in years.items()},
        "primary_category": dict(Counter(d["primary_category"] for d in corpus).most_common()),
        "topical_docs_per_facet": dict(sorted(per_facet.items(), key=lambda kv: (int(kv[0].split("-")[0][1:]), kv[0]))),
        "topical_docs_per_query": {q: len(ids) for q, ids in sorted(per_query.items(), key=lambda kv: int(kv[0][1:]))},
        "topical_docs_in_multiple_queries": multi_query,
        "abstract_words_median": int(median(len(d["abstract"].split()) for d in corpus)),
        "abstract_words_max": max(len(d["abstract"].split()) for d in corpus),
    }


def to_markdown(s: dict) -> str:
    lines = [f"# Corpus statistics\n\nDocuments: **{s['n_documents']}**\n",
             "| Stratum | Docs |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in s["by_stratum"].items()]
    lines.append(f"\nNon-background docs that also appeared in a background search: {s['also_in_background']}\n")

    all_years = sorted({y for v in s["years_by_stratum"].values() for y in v})
    strata = list(s["years_by_stratum"])
    lines += ["## Publication year by stratum\n", "| Year | " + " | ".join(strata) + " |",
              "|---|" + "---:|" * len(strata)]
    lines += [f"| {y} | " + " | ".join(str(s["years_by_stratum"][k].get(y, 0)) for k in strata) + " |"
              for y in all_years]

    lines += ["\n## Topical documents per query (after dedup)\n", "| Query | Docs |", "|---|---:|"]
    lines += [f"| {q} | {n} |" for q, n in s["topical_docs_per_query"].items()]
    lines.append(f"\nTopical docs retrieved for more than one query: {s['topical_docs_in_multiple_queries']}")
    lines.append(f"\nAbstract length (words): median {s['abstract_words_median']}, max {s['abstract_words_max']}\n")
    return "\n".join(lines)


def main() -> int:
    corpus = json.loads(Path("data/corpus.json").read_text())
    provenance = json.loads(Path("data/corpus_provenance.json").read_text())
    # provenance lives in its own file so ranking code never sees it; join here for statistics only
    stats = compute_stats([{**d, "sources": provenance[d["arxiv_id"]]} for d in corpus])
    Path("results").mkdir(exist_ok=True)
    Path("results/corpus_stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    Path("results/corpus_stats.md").write_text(to_markdown(stats))
    print(to_markdown(stats))
    return 0


if __name__ == "__main__":
    sys.exit(main())