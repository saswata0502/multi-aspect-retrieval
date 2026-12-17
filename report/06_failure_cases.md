# Failure-case analysis

**Source:** `results/failure_cases.{json,md}`. Each category is computed systematically over **all 10 queries**, not hand-picked. Cases come straight from the data; interpretations are marked [hypothesis].

**Labels:**
- The coverage-aware reranker (`xquad:given`) and MMR are **exploratory** (D20).
- The coverage-aware reranker is **max-coverage semantic reranking inspired by xQuAD** (Santos et al. 2010), **not the standard xQuAD algorithm.** It uses embedding cosines rather than retrieval probabilities, max-based coverage rather than a product of non-coverage probabilities, and equal facet weights. It reranks only the judged set.

## 1. Semantic similarity overestimates substantive facet coverage

- **Cosine rises with grade, but the classes overlap.** Over all 300 paper–facet judgments, the mean facet cosine is 0.322 for grade 0 (n = 102), 0.440 for grade 1 (n = 79) and 0.493 for grade 2 (n = 119).
- **Cosine separates grade-2 papers only moderately well.** The within-query AUC for grade 2 vs the rest averages **0.722** over the 29 facets that have both classes. **7 facets fall below 0.6:**
  - Q3-F1 = 0.14 and Q8-F2 = 0.21: cosine is *inversely* related to substantive relevance.
  - Q2-F2 = 0.11, but only 1 positive paper.
  - Q4-F2 = 0.43, Q6-F2 = 0.48, Q6-F3 = 0.48 and Q5-F2 = 0.50: no better than chance.
- **Coverage-aware top-5 picks inflate coverage 28 times.** There are 28 paper–facet cases where a pick is graded **0** on a facet but has clipped cosine ≥ 0.35 to it. Each raises that facet's estimated coverage to at least 0.35 without covering it. Examples:
  - Q6 step 1: 2005.06898, graded 0 on F3, F3 cosine 0.400.
  - Q2 step 1: 2504.20119, graded 0 on F1, cosine 0.504.
  - Q5 steps 2–3: two 0/0/0 test-time adaptation papers, cosine 0.36–0.42 on all facets.
  - Q7 F2 (four cases): this facet has no grade-2 paper in the pool at all.
  - The 0.35 threshold is a descriptive lower bound taken from the post-hoc diagnostic, not a tuned value.

## 2. Premature suppression of an under-covered facet

- **Exactly one case in 10 queries: Q2 F1.**
  - **What fusion does:** its top 5 covers F1 through 2407.01219 (F1 = 2, F1 cosine 0.542).
  - **What coverage-aware reranking does:** it ranks that paper **6th**. Before steps 1–5, its estimated F1 coverage is 0, 0.504, 0.573, 0.573, 0.573. The rise comes from 2504.20119 (F1 = 0) and RAGChecker (F1 = 1); neither is a grade-2 F1 paper.
  - **Outcome:** a 0/0/0 paper wins rank 5 by 0.1563 vs 0.1538, and S-recall drops from 0.667 to 0.333 (`04_case_studies.md`, Q2).
- **Scope:** this is one concrete observed case. It explains the coverage-aware method's single S-recall loss, not its nDCG and α-nDCG losses on other queries, where no facet was suppressed.
- [hypothesis] Suppression needs both false coverage and a sparse facet. That would explain why it occurs only once.

## 3. Static fusion dilutes specialized relevance (weak evidence)

- **Three cases of a paper graded 2 on exactly one facet that is in dense:query's top 5 but not fusion's.** All three move just past the cut-off:
  - Q1 2511.08916 HalluClean (2/0/1): rank 5 → 7.
  - Q2 2410.09584 (1/0/2): rank 4 → 6.
  - Q3 2301.11765 ExplainableFold (2/1/1): rank 5 → 7.
- **Stronger evidence is in Q5,** where averaging three facet cosines leaves Prototypical Networks (2/2/2, F1 cosine 0.644) out of fusion's top 5. Two 0/0/0 papers stay in, carried by their high query cosines (`04_case_studies.md`). That is dilution of a strong single-facet *signal*, not of a single-facet paper.
- [hypothesis] Mean aggregation rewards papers that are moderately similar to every facet over papers that strongly match one facet. The evidence is limited (3 borderline cases plus Q5).

## 4. MMR displaces useful papers

**[observed] Ranking changes.**
- **18 papers across all 10 queries.** Each has a grade-2 facet, sits in dense:query's top 5, and is not in MMR's top 5. Each has cosine 0.49–0.87 to a paper in MMR's top 5. Examples:
  - Q4 2110.08042 (2/1/2): rank 5 → 8, similarity 0.869 to 1706.06083 (2/2/1).
  - Q6 2009.05021 "Investigating Gender Bias in BERT" (2/2/2): rank 5 → 7, similarity 0.797 to 2101.09688 (2/1/2).
  - Q3 1602.04938 LIME (2/2/2): rank 3 → 7.
  - Q7 2108.04657 (2/0/1) and 2402.11187 (2/0/0) are replaced by three papers graded 0/0/0, 0/1/0 and 0/0/1.
- **Net effect:** MMR's S-recall rises over dense:query in 2 queries and falls in 1. Its nDCG falls in 6 and α-nDCG in 7 (`03_results_and_ablation.md`).

**[inferred, not tested] Explanations.**
- That the similarity penalty caused each displacement. The high similarities are observed, but MMR's score also depends on query relevance, and no run isolates the penalty.
- In topical pools, relevant papers resemble each other, so a facet-agnostic similarity penalty may swap relevant papers for dissimilar and often irrelevant ones.

## 5. Facet imbalance in the candidate pools

- **Q7:** grade-2 counts (3, 0, 1), only 2 coverable facets, H/log₂ 3 = 0.512.
- **Q1:** (6, 1, 5), 0.836.
- **Single-paper facets:** Q1 F2 and Q2 F2 are each covered by one paper. Covering them depends entirely on ranking that one paper in the top 5.
- **Equal facet weights** (1/3) in fusion and coverage-aware reranking do not reflect this imbalance (`05_entropy_analysis.md`).

## 6. BM25 and broad or generic query terms

These tokens come from the shared preprocessing (Porter stemming, acronyms protected); df is out of 1,364 papers.
- **Very generic terms:** "model" (df 1,029, idf 0.28) in Q3, Q5 and Q10; "learn" (707, 0.66) in Q5 and Q8; "improv" (513, 0.98) in 6 of 10 queries; "task" (569, 0.87) in Q10.
- **Q5:** BM25 nDCG 0.577, S-recall 0.333. Two of the four tokens are generic, and the informative token "label" (idf 2.21) matches crowdsourcing and pseudo-labeling papers.
- **Q7 (BM25's worst query):** nDCG 0.362, S-recall 0.500. "becom" gets a *high* idf (2.71, df 90) because "become" is uncommon in abstracts, yet it carries no topical meaning. "more" (1.41) is also weighted. Both were noted before any evaluation (`PROJECT_LOG.md`, Observations).
- **Q3:** the query stem "explain" does not match "explanation" (stem "explan"), also noted before evaluation. BM25 still reaches nDCG 1.0 on Q3's dense pool.
- **Where BM25 is best:** Q2, through the protected acronym "rag" (idf 2.88), which retrieves the only F2 paper.
- [hypothesis] IDF measures rarity, not topicality. Uncommon function-like words get weight, and very common domain words lose it. The fixed preprocessing (D13) was not changed after these observations.
