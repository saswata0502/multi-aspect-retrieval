# Grade-contract completion checklist (PROVISIONAL)

> **The original grade contract is not in the repository and has not been supplied yet.** The requirements below are the cumulative milestone tracker in `PROJECT_LOG.md`, which summarizes the contract. They are not the contract's wording. Once the contract is available, this checklist must be checked against it line by line. Nothing here should be treated as final until then.

**Status legend:**
- **Done:** supporting evidence exists in the repository.
- **Partial:** evidence exists, but something remains.
- **Pending:** blocked on owner input.

| # | Requirement (tracker wording) | Grade | Status | Evidence | Remaining |
| --- | --- | --- | --- | --- | --- |
| 1 | Corpus ≥ 1,000 papers | B | Done | `data/corpus.json` (1,364), tag `corpus-v1`, `DATA.md`, `results/corpus_stats.md`, hash test | — |
| 2 | 10 queries × 3 facets | B | Done | `data/queries.json`, guidelines v1.2, tag `narratives-v1` | — |
| 3 | ≥ 50 / 75 / 100 annotated pairs | B / B+ / A | Done (count); process **Pending** | `data/annotation/batch1_judged.csv` (100 rows, validated `--final`), tag `annotations-batch1-v1` | Owner to confirm the annotation process (LLM assistance, manual review) and the gap between 2026-12-02 and 2026-12-07; check against the contract's wording |
| 4 | BM25 | B | Done | `src/bm25_retrieval.py`, `tests/test_bm25.py` (hand calculation), `data/runs/bm25_query.json` | — |
| 5 | nDCG@5, S-recall@5 | B | Done | `src/metrics.py`, `tests/test_metrics.py` (hand + brute-force checks), `results/eval_baselines.md` | — |
| 6 | Semantic ranking + BM25 comparison, per-query results | B+ | Done | `results/eval_baselines.md`, `results/eval_exploratory.md` (per-query tables), Figure 2, `report/03_results_and_ablation.md` | Prose in the final report |
| 7 | Facet-aware reranking | A− | Done | `fusion:given` (D19, committed before evaluation at `3737fc5`) | — |
| 8 | 3-method comparison | A− | Done | BM25 vs dense vs fusion: Table 1, Figure 1 | — |
| 9 | 3 detailed query analyses | A− | Done | `report/04_case_studies.md` (Q5, Q6, Q2 + supplementary Q7, Q3), `results/case_studies.{json,md}`, Figure 8 | — |
| 10 | α-nDCG@5 | A | Done | `src/metrics.py`, all results files | — |
| 11 | Ablation | A | Done | `results/ablation.{json,md}`, `report/03_results_and_ablation.md` §2, Figure 3 | — |
| 12 | Coverage vs relevance analysis | A | Done | `report/03_results_and_ablation.md` §3, Figures 6 and 7 | — |
| 13 | Failure cases | A | Done | `report/06_failure_cases.md`, `results/failure_cases.{json,md}` | — |
| 14 | Reproducibility | A | Done | `README.md`, `report/08_reproducibility.md`, `report/10_verification_log.md`, tags, hashes, 245 tests | — |
| — | Professor feedback: facet entropy | (feedback) | Done (post-hoc) | `report/05_entropy_analysis.md`, `results/facet_entropy.{json,md}`, Figure 4 | — |
| — | Final report document | — | Not started | Outline: `report/11_report_outline.md` | Write the report |

## Items that cannot be completed without the owner

1. **The original grade contract:** needed to confirm requirement wording, deliverables and page limits.
2. **The annotation process statement:** whether an LLM was used and how, whether every grade was reviewed or changed manually, and whether the tracker's annotation requirement specifies a process.
3. **The date gap:** the logged completion date (2026-12-02) vs the freezing commit (2026-12-07).
