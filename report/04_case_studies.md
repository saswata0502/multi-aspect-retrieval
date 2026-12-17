# Detailed query-level case studies (Q5, Q6, Q2)

**Sources:**
- **Data:** `results/case_studies.{json,md}`: full top-5 tables for six methods, with arXiv IDs, titles, grades and cosines, plus complete greedy traces.
- **Supplementary:** Figure 8 plots the coverage-aware traces.

**Reading the evidence:**
- **[observed]** means read from those files.
- **[hypothesis]** means an interpretation consistent with the data but not proven.

**Labels:**
- **Pre-specified:** BM25, dense:query, concatenation, fusion.
- **Exploratory:** the coverage-aware reranker (inspired by xQuAD, not standard xQuAD) and MMR.
- **Post-hoc:** facet entropy.

Grades are listed F1/F2/F3.

---

## Q5: How can models learn from limited labels?

**Facets:**
- F1: Few-shot and one-shot classification
- F2: Metric-based learning for limited-data classification
- F3: Generalization to previously unseen classes

**Judged pool:**
- Grade-2 counts (F1, F2, F3) = (3, 2, 4); 9 in total.
- 5 of the 10 papers have at least one grade-2 facet.
- H/log2 3 = 0.966 (substantive relevance spread fairly evenly over the facets), but only 9 grade-2 judgments, the third-sparsest pool.

| Method | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | ---: | ---: | ---: |
| Random (expected) | 0.650 | 0.890 | 0.520 |
| BM25 | 0.577 | 0.333 | 0.282 |
| Dense: query only | 0.374 | 0.333 | 0.164 |
| Concatenated facets | **0.934** | **1.000** | **0.945** |
| Static fusion | 0.655 | 1.000 | 0.525 |
| Coverage-aware* | 0.616 | 1.000 | 0.493 |
| MMR* | 0.481 | 0.667 | 0.210 |

### Top 5 of the pre-specified dense arms [observed]

| Rank | Dense: query only | Concatenated facets | Static fusion |
| ---: | --- | --- | --- |
| 1 | 2307.04033 Probabilistic Test-Time Generalization… **0/0/0** (cos q 0.528) | 2003.12060 Negative Margin Matters… (few-shot) **2/2/2** | 2307.12226 Geometry-Aware Adaptation… 1/1/2 |
| 2 | 2301.06013 Rethinking Precision of Pseudo Label: Test-Time Adaptation… **0/0/0** (0.503) | 1808.02474 Multi-Label Zero-Shot Learning… 1/1/2 | 2307.04033 **0/0/0** |
| 3 | 2307.12226 Geometry-Aware Adaptation… 1/1/2 | 1703.05175 Prototypical Networks for Few-shot Learning **2/2/2** | 1808.02474 1/1/2 |
| 4 | 2306.03288 Deep Learning From Crowdsourced Labels… 1/0/0 | 2307.12226 1/1/2 | 2003.12060 **2/2/2** |
| 5 | 1808.02474 Multi-Label Zero-Shot Learning… 1/1/2 | 2206.02029 Guided Deep Metric Learning 1/1/0 | 2301.06013 **0/0/0** |

### What the data show [observed]

- **Query-only puts two irrelevant papers first.** Its top two are test-time adaptation papers graded 0/0/0. They have the **highest query cosines in the pool** (0.528, 0.503): "learn from limited labels" is semantically close to pseudo-labeling and test-time adaptation. Neither of the pool's two 2/2/2 papers (Negative Margin, Prototypical Networks) is in its top 5.
- **Concatenation puts both 2/2/2 papers in its top 3.** Their facet cosines on F1 are high (0.646 and 0.644), while their query cosines are low (0.381 and 0.363).
- **Fusion keeps both 0/0/0 papers in its top 5,** at ranks 2 and 5. Prototypical Networks (2/2/2) falls outside:
  - its fusion score is 0.5·0.363 + 0.5·mean(0.644, 0.397, 0.443) = 0.429;
  - the 0/0/0 paper 2301.06013 scores 0.5·0.503 + 0.5·mean(0.380, 0.418, 0.360) = 0.444.
- **Coverage-aware reranking** (exploratory) selects 2307.12226 (1/1/2) first. The two 0/0/0 papers come second and third. After step 1, every candidate's facet credit is shrunk by a factor (1 − c_f) of about 0.51–0.53, so the query term dominates, and those two papers have the highest query cosines. The 2/2/2 Negative Margin paper arrives only at step 5. The estimated coverage after step 1 is (0.49, 0.47, 0.47), while actual grade-2 coverage is only F3.
- **BM25 is also weak on Q5** (nDCG 0.577, S-recall 0.333). Two of its four query tokens are generic: "model" (df 1,029 of 1,364) and "learn" (df 707).

### Interpretation

- **[hypothesis] The plain query is underspecified.** "Learn from limited labels" sits semantically between few-shot learning and test-time or semi-supervised adaptation. The facet text ("few-shot", "one-shot", "metric-based", "unseen classes") resolves that ambiguity.
- **[hypothesis] Concatenation uses the facet words more directly than fusion.** It embeds the facet words together with the query. Fusion averages three separate facet cosines and then mixes the average 50/50 with the misleading query cosine. A strong single-facet match (0.644 on F1) is diluted by weaker cosines on F2 and F3.
- **Success:** concatenation's choice of Prototypical Networks and Negative Margin.
- **Failure:** fusion and query-only both keep 2301.06013 and 2307.04033 (0/0/0) in their top 5.

---

## Q6: How can gender bias in NLP be reduced?

**Facets:**
- F1: Gender bias identification and measurement
- F2: Embedding debiasing algorithms
- F3: Evaluation of bias mitigation effectiveness

**Judged pool:**
- Grade-2 counts (F1, F2, F3) = (8, 3, 5); 16 in total.
- 8 of 10 papers have a grade-2 facet.
- H/log2 3 = 0.932.

| Method | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | ---: | ---: | ---: |
| Dense: query only | 1.000 | **1.000** | **0.644** |
| Concatenated facets | 1.000 | 1.000 | 0.595 |
| Static fusion | 1.000 | 0.667 | 0.523 |
| Coverage-aware* | 1.000 | 0.667 | 0.528 |
| MMR* | 1.000 | 1.000 | 0.636 |

### What the data show [observed]

- **Every method gets nDCG 1.0,** because every top 5 consists of papers with max grade 2. The differences are entirely about which facets the top 5 covers.
- **Fusion and coverage-aware reranking pick the same five papers;** only ranks 4 and 5 differ. None of the five is graded 2 on F2 (embedding debiasing). Query-only, concatenation and MMR each include a paper graded 2 on F2: 2009.05021 "Investigating Gender Bias in BERT" (2/2/2) for query-only and concatenation, and 1909.06092 (2/2/2) for MMR.
- **The coverage-aware trace (Figure 8, middle):**
  - **Step 1:** it selects 2005.06898 "Mitigating Gender Bias in Machine Learning Data Sets", graded **2/1/0**. Its cosines to the three facets are (0.599, 0.414, 0.400).
  - **After step 1:** estimated coverage is (0.60, 0.41, 0.40), but actual grade-2 coverage is F1 only. F3 is credited 0.40 of coverage by a paper graded **0** on F3.
  - **Steps 2–5:** estimated coverage of F2 and F3 barely moves (0.41–0.43). The method sees no remaining gain in those facets, although F2 was never actually covered.
- **Cosine does not track grades for F2 and F3** across Q6's pool. The within-query AUC of facet cosine for grade-2 vs the rest is 0.476 for F2 and 0.480 for F3, i.e. no better than chance (`06_failure_cases.md` §1).

### Interpretation

- **[hypothesis] Semantic closeness is not substantive coverage.** Nearly every paper in this pool is about gender bias, and the facet cosines span a narrow, overlapping range (0.22–0.60 for every facet). Cosine therefore cannot tell "proposes an embedding debiasing algorithm" (F2 = 2) apart from "is about gender bias" (F2 = 0).
  - Max-based coverage credits all facets after one generic gender-bias paper.
  - Static fusion uses the same uninformative facet cosines and makes the same choice.
- **The adaptive reranker changes nothing here.** Q6 is the query where fusion lost coverage, and the illustrative case named before the exploratory run. Both methods end at S-recall 0.667, which matches the semantic-overestimation diagnosis. Q6 was not used to choose any parameter.

---

## Q2: How can RAG systems be improved?

**Facets:**
- F1: Retrieval and integration of external knowledge into generation
- F2: Detection and correction of unreliable retrieved evidence
- F3: Evaluation and diagnosis of RAG system quality

**Judged pool:**
- Grade-2 counts (F1, F2, F3) = (2, 1, 3); 6 in total.
- 5 of 10 papers have a grade-2 facet.
- H/log2 3 = 0.921: sparse, with F2 covered by a single paper (2504.08256, graded 2/2/0).

| Method | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | ---: | ---: | ---: |
| Random (expected) | 0.650 | 0.731 | 0.495 |
| BM25 | **0.934** | **1.000** | **0.759** |
| Dense: query only | 0.784 | 0.333 | 0.446 |
| Concatenated facets | 0.692 | 0.333 | 0.412 |
| Static fusion | 0.842 | 0.667 | 0.533 |
| Coverage-aware* | 0.784 | 0.333 | 0.446 |
| MMR* | 0.543 | 1.000 | 0.556 |

### Coverage-aware greedy trace vs fusion [observed]

| Step | Selected (grades) | Score | Est. coverage after (F1, F2, F3) | Actual grade-2 facets | Runner-up (grades, score) |
| ---: | --- | ---: | --- | --- | --- |
| 1 | 2504.20119 Can LLMs Be Trusted for Evaluating RAG Systems? (**0**/0/2) | 0.3374 | (**0.504**, 0.387, 0.249) | F3 | 2408.08067 (1/0/2, 0.3215) |
| 2 | 2408.08067 RAGChecker (1/0/2) | 0.2460 | (0.573, 0.387, 0.249) | F3 | 2508.08610 (1/0/1, 0.1793) |
| 3 | 2508.08610 Optimizing RAG for Colloquial… (1/0/1) | 0.1753 | (0.573, 0.387, 0.249) | F3 | 2410.09584 (1/0/2, 0.1625) |
| 4 | 2410.09584 Toward General Instruction-Following… (1/0/2) | 0.1625 | (0.573, 0.387, 0.249) | F3 | 2307.02377 (0/0/0, 0.1563) |
| 5 | 2307.02377 Fraunhofer SIT at CheckThat! 2023 (**0/0/0**) | 0.1563 | (0.573, **0.484**, 0.249) | F3 | **2407.01219 Searching for Best Practices in RAG (2/0/1), 0.1538** |

**What the trace shows:**
- **Step 1 inflates F1 coverage.** The first pick is graded 0 on F1 but has F1 cosine 0.504, so F1's estimated coverage jumps to 0.504. Step 2's RAGChecker (F1 = 1) raises it to 0.573. F1 is never substantively covered.
- **Rank 5 goes to an irrelevant paper by a hair.** 2307.02377, graded 0/0/0 (a fact-checking paper), wins it by **0.0025** over 2407.01219, graded **2** on F1. 2307.02377's F2 cosine (0.484) exceeds the estimated F2 coverage (0.387), so the method credits it for "unreliable evidence". The F1 paper's cosine (0.542) is below the inflated F1 coverage (0.573), so its facet credit is shrunk by the factor (1 − 0.573).
- **Static fusion has no coverage state.** It ranks 2407.01219 fifth, covers F1 and F3, and reaches S-recall 0.667. This is the only premature-suppression case among all 10 queries (`06_failure_cases.md` §2).
- **BM25 does best on Q2.** Its query tokens include the acronym "rag" (df 76, idf 2.88; acronyms are protected from stemming). It retrieves 2504.08256 "RAG-VR" (2/2/0), the only F2 paper, which has a very low query cosine (0.083).
- **MMR reaches S-recall 1.0 through that same paper** (rank 5). But it also selects two 0/0/0 papers, which gives it the lowest nDCG (0.543).
- **Concatenation is also weak here** (S-recall 0.333). This is the one query where fusion beats concatenation on all three metrics.

### Interpretation

- **[observed] A concrete case of premature facet suppression.** The trace shows estimated F1 coverage of 0.573 without any grade-2 F1 paper selected, and the only remaining grade-2 F1 paper losing rank 5 by 0.0025. It is the only such case in the 10 queries. It explains the method's one S-recall loss, not its underperformance on other queries.
- **[hypothesis] Why it happened here.** The estimated coverage is semantic, not substantive. A survey about evaluating RAG systems is semantically close to "retrieval and integration of knowledge", and that similarity reduces the facet credit of the F1 paper.
- **[hypothesis] The pool is sparse.** With only 6 grade-2 judgments, a single misallocated slot costs a whole facet (−0.333 S-recall). In dense pools such as Q3 and Q4, the same error would usually be absorbed.
- **Success:** BM25's exact match on the acronym "RAG".
- **Failure:** coverage-aware reranking chooses 2307.02377 (0/0/0) over 2407.01219 (F1 = 2).

---

## Supplementary examples (no other query gave stronger evidence for a mechanism)

- **Q7 (facet imbalance):** F2 (knowledge distillation) has no grade-2 paper in the judged pool. S-recall therefore has denominator 2, and 4 of the 28 semantic-overestimation cases fall on that facet (`06_failure_cases.md` §1). Q7 is also BM25's worst query (nDCG 0.362).
- **Q3 (cosine inversion):** the within-query AUC for F1 (local explanations) is 0.143. All 3 papers not graded 2 on F1 have higher F1 cosines (0.545–0.584) than 6 of the 7 grade-2 papers (0.414–0.535; the seventh is 0.618). This is the strongest single case of cosine failing as a facet-relevance signal.
