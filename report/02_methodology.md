# Experimental methodology

Every decision below is logged with its date in `PROJECT_LOG.md` (D1–D21). Labels:
- **PRE-SPECIFIED:** fixed and committed before the method was first evaluated.
- **EXPLORATORY:** designed after the D3 ablation results were seen.
- **POST-HOC:** analysis added after all experiments, prompted by presentation feedback.

## 1. Corpus (PRE-SPECIFIED, D10–D12)

- **Source:** Kaggle arXiv metadata snapshot dated 2026-11-28, SHA-256 checked on every build (`DATA.md`). The live arXiv API returned HTTP 403, so it was abandoned (D11).
- **Size:** 1,364 papers (title + abstract), drawn from cs.CL, cs.LG, cs.AI, cs.CV and stat.ML.
- **Construction:**
  - **Background:** a seeded random sample from 2023, used as distractors; 598 papers.
  - **Topical:** keyword rules per facet, with 25 papers sampled per facet; 748 papers.
  - **Seeds:** 18 papers named in the progress report.
  - **Deduplication:** papers removed by arXiv ID and by normalized title.
- **Frozen** at tag `corpus-v1`; a hash test enforces it. Statistics are in `results/corpus_stats.md`; known biases are in `DATA.md`.

## 2. Queries and facets (PRE-SPECIFIED, D6)

- **Queries:** 10 queries with 3 facets each, verbatim from the progress report (`data/queries.json`).
- **Annotation guidance:** narratives and facet guidelines (v1.2, tag `narratives-v1`). They are annotation material only; no ranking code reads them, which a test enforces.

## 3. Candidate pools (PRE-SPECIFIED, D5, D15)

- **Sources:** five label-free retrieval sources per query, in a fixed order: BM25(query), dense(query), dense(F1), dense(F2), dense(F3).
- **Pooling:** deterministic round-robin, deduplicated by arXiv ID, 15 candidates per query (positions 1–10 = core, 11–15 = extension). Tag `pools-v1`.
- **Shared ranking set:** every method ranks exactly the same judged candidates. This is a **reranking evaluation of a shared judged pool**, not open retrieval over the full corpus.

## 4. Relevance judgments (PRE-SPECIFIED process D4, D16; primary set D18)

- **Blind sheets:** seeded shuffle and anonymous IDs. No source, rank, score, provenance or seed status is shown.
- **Grades:** 0/1/2 per facet, from title and abstract only. When torn between two grades, the annotator chooses the lower one and flags the row `uncertain`.
- **Primary evaluation set (D18):** batch1 = the core 10 papers per query = **100 query–paper pairs**, frozen at tag `annotations-batch1-v1`.
  - **Batch2:** the 50 extension pairs are not annotated. They are deferred, not dropped. If annotated later, their results are a disclosed post-hoc secondary analysis.
- **Uncertainty:** 22 of the 100 rows are flagged uncertain (`results/annotation_uncertainty.md`).
- **Annotation process (confirmed by the project owner, 2026-12-17):** all relevance judgments were made **manually by a single annotator** (the project owner). No LLM was used to generate or assist with the final relevance judgments. No second annotator judged the pairs, so no inter-annotator agreement was measured (`07_limitations.md` §11).
- **Dates:** The batch1 completion entry in `PROJECT_LOG.md` is dated 2026-12-02 and the freezing commit (`3cb48cf`) 2026-12-07; the record does not explain the gap, and none is offered here.

## 5. Ranking methods

| Method (id) | Status | Score / procedure |
| --- | --- | --- |
| Random (`random (expected)`) | PRE-SPECIFIED (D2) | Exact expected metric over all orderings of the judged set (closed form, checked against enumeration) |
| BM25 (`bm25:query`) | PRE-SPECIFIED (D13) | Own Okapi BM25, k1 = 1.5, b = 0.75, Lucene IDF; Porter stemming with acronyms protected |
| Dense query only (`dense:query`), ablation arm 1 | PRE-SPECIFIED (D14, D3) | cos(q, d), all-mpnet-base-v2 at a pinned revision, "{title}. {abstract}", L2-normalized |
| Concatenated facets (`dense:query+facets`), arm 2 | PRE-SPECIFIED (D3, D19) | cos(e("{query} {f1} {f2} {f3}"), d) |
| Static facet fusion (`fusion:given`), arm 3, main method | PRE-SPECIFIED (D9, D19) | 0.5·cos(q, d) + 0.5·mean_f cos(f, d), λ fixed by D8, no normalization |
| Coverage-aware reranking (`xquad:given`) | EXPLORATORY (D20) | Greedy: 0.5·r_q(d) + 0.5·Σ_f (1/3)·r_f(d)·(1 − c_f(S)), with r = max(0, cos) and c_f = max r_f over selected papers |
| MMR (`mmr:query`) | EXPLORATORY (D20) | Greedy: 0.5·r_q(d) − 0.5·max_{s∈S} max(0, cos(d, s)), not clipped |

**Coverage-aware reranking is inspired by xQuAD (Santos et al. 2010) but is not the standard xQuAD algorithm.** The differences:
- **Facet relevance:** an embedding cosine, not a retrieval probability.
- **Coverage:** the max facet relevance among selected papers, not a product of non-coverage probabilities.
- **Weights:** facet weights are equal (1/3) rather than estimated.
- **Candidates:** it reranks only the judged set.

The internal identifier `xquad:given` is kept for traceability.

**Shared details:**
- **Ties:** broken by arXiv ID everywhere. The greedy methods compare scores rounded to 12 decimals first.
- **Fixed parameters:** all parameters were fixed before the method's first evaluation. No parameter was tuned on judgments, and there is no development set (D8).

## 6. Metrics (PRE-SPECIFIED, D7, D17)

- **k = 5.**
- **nDCG@5:** gain = max facet grade (linear, 0/1/2); ideal = the judged set sorted by gain.
- **S-recall@5:** the share of *coverable* facets with a grade-2 paper in the top 5. Coverable means at least one judged paper in the query's pool is graded 2 on that facet.
  - **Q7:** only 2 facets (F1, F3) are coverable, so its denominator is 2.
  - **This denominator is our own evaluation design decision (D17).** A facet that no judged paper covers cannot be reached by any ranking of the pool, so counting it would lower every method's score equally. We could not confirm that the TREC 2009 Web Track overview [14] explicitly prescribes this choice, so we do not attribute it to TREC.
- **α-nDCG@5:** binary facet relevance (grade 2), α = 0.5, greedy ideal.
- **Random baseline:** exact closed-form expectations: hypergeometric for α-nDCG and combinatorial for S-recall.

## 7. Information-access rules (leakage prevention)

- **What ranking code may read:** query text, facet text, and title + abstract. Nothing else.
- **Enforcement:**
  - A static scan (`tests/test_leakage.py`) bars every ranking module from referencing judgments, narratives, guidelines, provenance or seed data.
  - The greedy rerankers are pure functions that take IDs and cosines only.
  - A test shows that changing the judgments leaves the rankings unchanged.
- **Evaluation-side modules may read judgments:** `evaluate`, `evaluate_exploratory`, `facet_entropy` and `report_analysis`. No ranking module imports them, which a test also checks.

## 8. Post-hoc analyses (D21)

- **Facet entropy of the judged pools:** grade-2 counts per facet, Shannon entropy in bits, normalized by log2 3. Grade ≥ 1 is a sensitivity variant.
- **Descriptive Spearman associations:** across the 10 queries, without p-values (`src/facet_entropy.py`).
- **Diagnostics in `src/report_analysis.py`:** case-study traces, cosine-vs-grade AUC, and failure-mode tallies over all queries.
- **Not used for anything else:** none of this changes a ranking method, parameter, pool or judgment.

## 9. Reproducibility

See `report/08_reproducibility.md`.
