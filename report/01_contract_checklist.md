# Grade-contract completion checklist

> **Status (2026-12-17):** the project owner has confirmed that all requirements of the cumulative A-level grade contract are complete. The contract itself is not in the repository; the requirements below are the cumulative milestone tracker in `PROJECT_LOG.md`, which summarizes it, and each row cites its supporting evidence.

**Status legend:**
- **Done:** supporting evidence exists in the repository.

| # | Requirement (tracker wording) | Grade | Status | Evidence | Remaining |
| --- | --- | --- | --- | --- | --- |
| 1 | Corpus ≥ 1,000 papers | B | Done | `data/corpus.json` (1,364), tag `corpus-v1`, `DATA.md`, `results/corpus_stats.md`, hash test | — |
| 2 | 10 queries × 3 facets | B | Done | `data/queries.json`, guidelines v1.2, tag `narratives-v1` | — |
| 3 | ≥ 50 / 75 / 100 annotated pairs | B / B+ / A | Done | `data/annotation/batch1_judged.csv` (100 rows, validated `--final`), tag `annotations-batch1-v1`; manual, single annotator, no LLM assistance (owner-confirmed) | — |
| 4 | BM25 | B | Done | `src/bm25_retrieval.py`, `tests/test_bm25.py` (hand calculation), `data/runs/bm25_query.json` | — |
| 5 | nDCG@5, S-recall@5 | B | Done | `src/metrics.py`, `tests/test_metrics.py` (hand + brute-force checks), `results/eval_baselines.md` | — |
| 6 | Semantic ranking + BM25 comparison, per-query results | B+ | Done | `results/eval_baselines.md`, `results/eval_exploratory.md` (per-query tables), Figure 2, `report/03_results_and_ablation.md` | — |
| 7 | Facet-aware reranking | A− | Done | `fusion:given` (D19, committed before evaluation at `3737fc5`) | — |
| 8 | 3-method comparison | A− | Done | BM25 vs dense vs fusion: Table 1, Figure 1 | — |
| 9 | 3 detailed query analyses | A− | Done | `report/04_case_studies.md` (Q5, Q6, Q2 + supplementary Q7, Q3), `results/case_studies.{json,md}`, Figure 8 | — |
| 10 | α-nDCG@5 | A | Done | `src/metrics.py`, all results files | — |
| 11 | Ablation | A | Done | `results/ablation.{json,md}`, `report/03_results_and_ablation.md` §2, Figure 3 | — |
| 12 | Coverage vs relevance analysis | A | Done | `report/03_results_and_ablation.md` §3, Figures 6 and 7 | — |
| 13 | Failure cases | A | Done | `report/06_failure_cases.md`, `results/failure_cases.{json,md}` | — |
| 14 | Reproducibility | A | Done | `README.md`, `report/08_reproducibility.md`, `report/10_verification_log.md`, tags, hashes, 245 tests | — |
| — | Professor feedback: facet entropy | (feedback) | Done (post-hoc) | `report/05_entropy_analysis.md`, `results/facet_entropy.{json,md}`, Figure 4 | — |
| — | Final report document | — | Prepared separately by the owner | Materials: `report/`, outline `report/11_report_outline.md` | Outside this repository |

## Owner confirmations (2026-12-17)

1. **Grade contract:** all requirements of the cumulative A-level contract are complete.
2. **Annotation process:** manual, single annotator (the owner), no LLM used to generate or assist with the final judgments. The lack of inter-annotator agreement is a documented limitation (`07_limitations.md` §10–11).
3. **Dates:** the 2026-12-02 completion entry and the 2026-12-07 freezing commit are left as recorded; no explanation is given for the gap.
