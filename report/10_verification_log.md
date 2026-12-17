# Verification log (2026-12-17, branch `final-report`)

## 1. Byte-for-byte reproduction before any change

Starting point: `main` at `b93919e`. The full pipeline was rerun with the frozen corpus, cached embeddings (pinned model revision, `HF_HUB_OFFLINE=1`) and batch1 judgments: `score_pools` → `doc_similarity` → `evaluate` → `evaluate_exploratory`.

| File | Result |
| --- | --- |
| `data/runs/pool_scores.json` | IDENTICAL (byte-for-byte) |
| `data/runs/doc_similarity.json` | IDENTICAL |
| `results/eval_baselines.json` | IDENTICAL |
| `results/eval_baselines.md` | IDENTICAL |
| `results/eval_exploratory.json` | IDENTICAL |
| `results/eval_exploratory.md` | IDENTICAL |

## 2. Evaluation-config correction (D22) and substantive check

- **The change:** `config/evaluation_config.json` `judged_sheets` listed `batch1_judged.csv` and `batch2_judged.csv`. The second file does not exist, so the code had always skipped it. The list now names batch1 only, matching D18, with a comment explaining the change.
- **What changed after the rerun:**
  - `eval_baselines.json`: only the embedded config copy (key `config`, the `judged_sheets` list). Rankings, per-query metrics and means are identical.
  - `eval_exploratory.json`: only the embedded config copy (key `eval_config`). Rankings, per-query metrics, means, coverage-at-rank, comparisons, first-pick agreement and the post-hoc diagnostic are identical.
  - `eval_baselines.md` and `eval_exploratory.md`: byte-identical.
- **Unchanged inputs:** the pool scores, paper-similarity file, pools, corpus, embeddings, judgments and ranking parameters were not touched.

## 3. Tests

- `python -m pytest -q`: **245 passed**, 0 failed, 0 skipped. It covers the earlier 227 tests plus the new suites for entropy, the report analyses and the tightened reproduction checks.
- **Checks specific to the new materials:**
  - Every ablation number is recomputed from the stored per-query results (`tests/test_report_analysis.py`).
  - The case-study rankings, grades and greedy traces reproduce the stored rankings.
  - The entropy edge cases are tested: zero-count facets, no substantive relevance, constant inputs to Spearman, tied ranks.
  - The leakage guard is extended: no ranking module may reference `facet_entropy` or `report_analysis`.

## 4. Manual numerical checks made while writing the report

Every number in `report/` was cross-checked against the results files. Three errors in the draft text were found and corrected before commit:
- BM25 is below random on S-recall in 4 queries, not 5. Q8 is above random.
- Q6's facet-cosine range is 0.22–0.60, not 0.40–0.60.
- 4 of the 28 overestimation cases fall on Q7 F2, not 5.

## 5. Environment note

The first rerun was slow. The project folder is in iCloud-synced `~/Documents`, the disk was 97% full, and about 19,000 venv files had been offloaded. Python re-downloaded them on import, and a targeted parallel prefetch of the needed package files resolved it. Results are unaffected; see `08_reproducibility.md`.

## Wording adjustments (2026-12-17, after review)

- **Changed:** entropy bands removed (normalized entropy reported as a continuous value); the fusion vs concatenation claim reworded; Q2 framed as one observed case; MMR analysis split into observed vs inferred; the S-recall denominator documented as our own design decision instead of being attributed to TREC.
- **Check:** after regenerating, `results/eval_baselines.*`, `results/eval_exploratory.*`, `results/failure_cases.json` and `results/annotation_uncertainty.json` are byte-identical to before. `results/facet_entropy.json` and `results/case_studies.json` lost only the band fields; `results/ablation.json` changed one label. No numbers changed. Figures were not regenerated because none of their inputs or text changed.
- **Tests:** 245 passed.

## Final closure check (2026-12-17)

- **Documentation:** annotation process recorded as manual, single annotator, no LLM assistance (owner-confirmed); lack of inter-annotator agreement documented (`07_limitations.md` §10–11); checklist and tracker updated to the owner's confirmation of completion; pending statements removed, with the original PENDING log entry kept as history. The 2026-12-02 / 2026-12-07 date difference is left unexplained.
- **Full pipeline rerun** (`score_pools`, `doc_similarity`, `evaluate`, `evaluate_exploratory`, `facet_entropy`, `report_analysis`): every tracked file under `data/` and `results/` is byte-identical to the committed version.
- **Figures:** regenerated; all PNGs byte-identical; PDFs differ only in the embedded `CreationDate`, so the committed files were kept.
- **Consistency:** the seven methods' means in `README.md` match `results/eval_exploratory.json`; the mean normalized entropy (0.899) matches `results/facet_entropy.json`.
- **Tests:** 245 passed.
