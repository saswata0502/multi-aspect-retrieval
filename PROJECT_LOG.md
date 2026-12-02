# Project log

## Locked methodological decisions (agreed Dec 1, 2026)

| # | Decision | Rationale (short form for defense) |
|---|---|---|
| D1 | 100 judged query-paper pairs minimum (10/query); 150 extended target | Contract minimum; larger pools make @5 metrics less ceiling-bound |
| D2 | Random-ranking baseline (expected score over pool permutations) | Gives context to small-pool scores |
| D3 | Three-arm ablation: query only / query+facets concatenated / facets modeled separately | Separates "more query text" from "facet structure" |
| D4 | Blind annotation; annotations frozen (git tag) before facet-aware method is first evaluated | Reduces author bias; commit timestamp is evidence |
| D5 | Shared pool = BM25(query) + dense(query) + dense(each facet), no labels | Facet-relevant docs can enter the pool; all methods rank the same pool |
| D6 | Queries/facets unchanged; narratives + facet guidelines added as annotation guidance | Clarifies boundaries for overlapping facets (Q5, Q7, Q8, Q10) |
| D7 | Primary nDCG gain = max facet grade; coverage threshold = grade 2; binary alpha-nDCG, alpha=0.5, greedy ideal | Keeps relevance and coverage measurements separate |
| D8 | lambda = 0.5 fixed before experiments; sensitivity sweep labeled exploratory | No dev set; avoids tuning on test judgments |
| D9 | Main method: linear fusion. Optional extension: greedy diversification | Interpretable; diversification only if A-level work is done |
| D10 | Corpus fallback: extra background years if dedup < 1,000; biases documented in DATA.md | Guarantees size without adding lexical selection bias |

Information-access rules (leakage prevention):
- Ranking methods may read: query text, facet text, document title + abstract. Nothing else.
- Never readable by ranking code: relevance annotations, narratives/guidelines, the `sources` field.

## Milestone tracker

| Requirement | Grade | Status |
|---|---|---|
| Corpus >= 1,000 papers | B | in progress (Stage 1) |
| 10 queries x 3 facets | B | done; narratives pending approval |
| >= 50 / 75 / 100 annotated pairs | B / B+ / A | not started |
| BM25 | B | not started |
| nDCG@5, S-recall@5 | B | not started |
| Semantic ranking + BM25 comparison, per-query results | B+ | not started |
| Facet-aware reranking, 3-method comparison, 3 detailed query analyses | A- | not started |
| alpha-nDCG@5, ablation, coverage-vs-relevance analysis, failure cases, reproducibility | A | not started |

## Change log
- 2026-12-01: Stage 1 code, draft narratives, collection config.
