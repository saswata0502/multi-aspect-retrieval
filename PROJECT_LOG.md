# Project log

## Locked methodological decisions (agreed Dec 1, 2026)

| #   | Decision                                                                                                                                                                                                                   | Rationale (short form for defense)                                     |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| D1  | 100 judged query-paper pairs minimum (10/query); 150 extended target                                                                                                                                                       | Contract minimum; larger pools make @5 metrics less ceiling-bound      |
| D2  | Random-ranking baseline (expected score over pool permutations)                                                                                                                                                            | Gives context to small-pool scores                                     |
| D3  | Three-arm ablation: query only / query+facets concatenated / facets modeled separately                                                                                                                                     | Separates "more query text" from "facet structure"                     |
| D4  | Blind annotation; annotations frozen (git tag) before facet-aware method is first evaluated                                                                                                                                | Reduces author bias; commit timestamp is evidence                      |
| D5  | Shared pool = BM25(query) + dense(query) + dense(each facet), no labels                                                                                                                                                    | Facet-relevant docs can enter the pool; all methods rank the same pool |
| D6  | Queries/facets unchanged; narratives + facet guidelines added as annotation guidance                                                                                                                                       | Clarifies boundaries for overlapping facets (Q5, Q7, Q8, Q10)          |
| D7  | Primary nDCG gain = max facet grade; coverage threshold = grade 2; binary alpha-nDCG, alpha=0.5, greedy ideal                                                                                                              | Keeps relevance and coverage measurements separate                     |
| D8  | lambda = 0.5 fixed before experiments; sensitivity sweep labeled exploratory                                                                                                                                               | No dev set; avoids tuning on test judgments                            |
| D9  | Main method: linear fusion. Optional extension: greedy diversification                                                                                                                                                     | Interpretable; diversification only if A-level work is done            |
| D10 | Corpus fallback: extra background years if dedup < 1,000; biases documented in DATA.md                                                                                                                                     | Guarantees size without adding lexical selection bias                  |
| D11 | Corpus built from the Kaggle arXiv snapshot (hash-verified) with seeded random sampling, not the live API                                                                                                                  | API returned 403; snapshot gives byte-identical rebuilds               |
| D12 | Seeds use the exact arXiv IDs from the submitted progress report, checked against official titles; seeds are guaranteed corpus membership only, never pool membership; preliminary judgments are kept outside the pipeline | Prevents misidentified papers and label leakage                        |
| D13 | BM25: own Okapi implementation (k1=1.5, b=0.75, Lucene IDF), verified against a hand calculation; one preprocessing function for queries and documents; acronyms protected from stemming; curated function-word stopwords keeping domain words (few, one, low, cross) | Transparent and testable; rank-bm25 floors common-term IDF to an arbitrary small value |
| D14 | Dense: all-mpnet-base-v2 pinned to commit e8c3b32edf5434bc2275fc9bab85f82640a19130, "{title}. {abstract}", L2-normalized, CPU; cache keyed on model, commit, template, corpus hash and ID order; 85/1,364 docs (6.2%) truncated at 384 tokens | Reproducible embeddings; truncation documented as a limitation |
| D15 | Pools: deterministic round-robin over 5 label-free sources (bm25:query, dense:query, dense:F1-F3), dedup by arXiv ID, exhausted lists skipped, ties by arXiv ID; 15 per query (positions 1-10 core, 11-15 extension); tranche and ranks only in pool_metadata.json; all methods ranked on exactly these pools (rank_within_pool) | Fair, reproducible, fully judged comparison |
| D16 | Annotation: blind sheets (seeded shuffle, anonymous IDs, no source/rank/score/provenance/seed info); batch1 = core, batch2 = extension; key.json not opened during annotation | Reduces annotator bias; contract minimum completed first |
| D17 | Metric details (implements D7/D2, fixed 2026-12-08 before any facet-aware run): linear gain 0/1/2; S-recall denominator = facets covered (grade 2) by at least one judged paper of the query; greedy alpha-nDCG ideal with ties by arXiv ID; random baseline as exact closed-form expectation (verified against enumeration); methods scored on every pooled paper (pool_scores.json) since depth-100 runs miss some pooled papers; evaluation set = fully judged tranche only (core now, full pool once batch2 is final) | A facet nobody in the pool covers is unreachable for every method; exact expectations avoid sampling noise |
| D18 | Primary evaluation = batch1 core (100 pairs), fixed regardless of results. Batch2 deferred, not dropped: if annotated after facet-aware results are seen, its results are reported only as a secondary post-hoc analysis, with that disclosed (decided 2026-12-08, before any facet-aware run) | Prevents outcome-dependent expansion of the test set (D4) |
| D19 | Main method fusion:given = 0.5 * cos(q, d) + 0.5 * mean_f cos(f, d): dense encoder and document embeddings as dense:query, facet text embedded alone, mean over facets (not max), no score normalization. D3 arms: dense:query / dense:query+facets (one embedding of "{query} {f1} {f2} {f3}") / fusion:given. Config: config/method_config.json. Fixed 2026-12-08 and committed before first evaluation | Arms 2 and 3 see the same words, so their difference isolates facet structure; mean rewards multi-facet papers |
| D20 | EXPLORATORY, conceived after observing the D3 results, not part of the pre-specified ablation: (1) xquad:given, max-coverage semantic reranking inspired by xQuAD (not standard xQuAD): score = 0.5 r_q + 0.5 sum_f (1/3) r_f (1 - c_f), r = max(0, cos), c_f = max r_f over selected, greedy, recomputed each step; (2) mmr:query, 0.5 r_q - 0.5 max sim(d, s), sim = max(0, cos), final scores not clipped. Both rerank the judged set; ties by score (12 decimals) then arXiv ID. Config: config/exploratory_config.json; similarities: data/runs/doc_similarity.json; results: results/eval_exploratory.*. Fixed and committed 2026-12-08 before the first run; no tuning; pools, judgments, original configs and primary results unchanged; Q6 illustrative only | Tests whether tracking coverage (vs. static fusion) or generic diversity (MMR) changes facet coverage; labeled exploratory because it was designed after seeing results |
| D21 | POST-HOC facet entropy analysis, prompted by presentation feedback after all experiments: grade-2 counts per facet in each query's judged pool, Shannon entropy (base 2), normalized by log2 3; grade >= 1 as sensitivity; total grade-2 and coverable facets reported alongside; descriptive Spearman associations (no p-values). Code src/facet_entropy.py, results results/facet_entropy.*. Plus post-hoc report diagnostics (src/report_analysis.py). Added 2026-12-17; not used to change any method, parameter, pool or judgment | Answers the presentation question; entropy describes the judged pool, not the corpus or ranked-list coverage |
| D22 | config/evaluation_config.json judged_sheets corrected to batch1 only (it also named batch2_judged.csv, which does not exist and was always skipped). Verified 2026-12-17: outputs byte-identical before the change; after it only the embedded config copy in the results JSON changed (report/10_verification_log.md) | Config now states the evaluated set (D18) accurately |

Information-access rules (leakage prevention):

- Ranking methods may read: query text, facet text, document title + abstract. Nothing else.
- Never readable by ranking code: relevance annotations, preliminary judgments, narratives/guidelines, provenance (`data/corpus_provenance.json`, incl. the seed flag).
- Ranking code loads only `data/corpus.json`, which contains no provenance fields (enforced by a test).
- Judged pools are built purely from retrieval output; no paper is added to a pool by hand or because it is a seed.

## Milestone tracker

Summarizes the grade contract; the contract itself is not in the repository. Checklist with evidence: report/01_contract_checklist.md (provisional until the contract is checked).

| Requirement                                                                            | Grade      | Status                            |
| -------------------------------------------------------------------------------------- | ---------- | --------------------------------- |
| Corpus >= 1,000 papers                                                                 | B          | done: corpus-v1, 1,364 docs             |
| 10 queries x 3 facets                                                                  | B          | done; guidelines v1.2 approved (narratives-v1) |
| >= 50 / 75 / 100 annotated pairs                                                       | B / B+ / A | done: batch1, 100 pairs (process statement pending owner confirmation) |
| BM25                                                                                   | B          | done                              |
| nDCG@5, S-recall@5                                                                     | B          | done (+ alpha-nDCG@5, random baseline) |
| Semantic ranking + BM25 comparison, per-query results                                  | B+         | done: results/eval_*.md, report/03 |
| Facet-aware reranking, 3-method comparison, 3 detailed query analyses                  | A-         | done: fusion (D19); report/03; report/04 (Q5, Q6, Q2) |
| alpha-nDCG@5, ablation, coverage-vs-relevance analysis, failure cases, reproducibility | A          | done: results/ablation.*, report/03, report/06, report/08, report/10 |

## Change log

- 2026-12-01: Stage 1 code, draft narratives, collection config.
- 2026-12-01: arXiv API blocked (HTTP 403). Switched collection to Kaggle snapshot (D11); keyword rules replace arXiv search strings.
- 2026-12-01: Q3-F1 rule widened before freezing to match guideline scope (68 -> 1,132 matches).
- 2026-12-01: Seed IDs taken from progress-report links (D12). "Robust Optimization" = 1706.06083 (Madry et al.); "CORAL" = 1612.01939 (Sun, Feng, Saenko), replacing a guessed Deep CORAL ID. Provenance moved out of corpus.json into corpus_provenance.json.
- 2026-12-01: All 18 seed IDs verified against the progress-report links. Corpus v1 frozen (1,364 docs).
- 2026-12-01: Annotation guidelines v1.2 approved and frozen (substantive-evaluation rule, Q1 scope, Q3-F1, Q5-F1, Q6-F2, Q7-F1, Q8-F1 clarifications; queries and facets unchanged).
- 2026-12-01: Stage 2 runs, pools (150 pairs) and blind annotation sheets built; dense revision pinned.
- 2026-12-02: Batch1 (100 pairs) manual annotation completed and frozen (tag annotations-batch1-v1).
- 2026-12-08: Metrics (nDCG@5, S-recall@5, alpha-nDCG@5) and exact random baseline implemented (D17); BM25 and dense query-only evaluated on batch1 (results/eval_baselines.md).
- 2026-12-08: D18: batch1 fixed as primary evaluation; batch2 deferred (post-hoc and disclosed if added later).
- 2026-12-08: D19: facet-aware fusion and D3 ablation arms specified and committed before evaluation.
- 2026-12-08: D20: exploratory greedy rerankers (xquad:given, mmr:query) specified and committed before first run.
- 2026-12-08: D20 results: neither exploratory reranker beats fusion:given or dense:query+facets. Post-hoc, label-free diagnostic added to results/eval_exploratory.md (estimated coverage rises for all facets after one pick; facet-term share 0.49 -> 0.34 by step 5). No parameter changed.
- 2026-12-17: Final-report branch. Byte-identical reproduction of all outputs verified; D22 config correction (results unchanged); D21 post-hoc entropy analysis; report analyses (ablation, case studies Q5/Q6/Q2, failure cases, annotation uncertainty); 8 figures; README; report/ materials. matplotlib added (requirements, lock).
- 2026-12-17: PENDING OWNER CONFIRMATION (not resolved here): (a) the batch1 annotation process, including any LLM assistance and the extent of manual review; (b) why the batch1 completion entry above is dated 2026-12-02 while the freezing commit 3cb48cf is dated 2026-12-07. The 2026-12-02 entry is left unchanged.

## Observations for analysis
- BM25 (Stage 2): Q3 query stem "explain" does not match "explanation" (stem "explan"); generic stem "improv" in 6/10 queries; Q7 keeps low-information tokens "becom", "more". Recorded before any evaluation; preprocessing unchanged.
