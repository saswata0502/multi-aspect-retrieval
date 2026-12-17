# Results, facet ablation, and relevance vs coverage

**Sources:**
- `results/eval_baselines.{json,md}`: pre-specified methods.
- `results/eval_exploratory.{json,md}`: all seven methods.
- `results/ablation.{json,md}`.

**Setup:** every number is a mean over 10 queries at k = 5. Each method ranks the same 10 judged papers per query (batch1).

**Reading the evidence:**
- Findings marked **[observed]** are read directly from the outputs.
- Findings marked **[hypothesis]** are interpretations that the data are consistent with but do not prove.
- With n = 10 queries, no difference is claimed to be statistically significant.

## 1. Overall results (Table 1, Figure 1)

| Method | Status | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | --- | ---: | ---: | ---: |
| Random (exact expectation) | pre-specified baseline (D2) | 0.784 | 0.895 | 0.661 |
| BM25 | pre-specified | 0.836 | 0.817 | 0.643 |
| Dense: query only (A1) | pre-specified | 0.823 | 0.817 | 0.669 |
| Dense: query + facets, concatenated (A2) | pre-specified | **0.934** | **0.933** | **0.837** |
| Static facet fusion (A3, main method) | pre-specified | 0.887 | 0.883 | 0.746 |
| Coverage-aware reranking (xQuAD-inspired) | exploratory (D20) | 0.859 | 0.850 | 0.723 |
| MMR | exploratory (D20) | 0.751 | 0.883 | 0.625 |

Per-query scores for each metric are in `results/eval_exploratory.md` and Figure 2 (supplementary).

## 2. Facet ablation (pre-specified, D3) (Table 2, Figure 3)

Arms:
- **A1 = dense:query:** query text only.
- **A2 = dense:query+facets:** one embedding of the query plus the 3 facet texts.
- **A3 = fusion:given:** 0.5·cos(q, d) + 0.5·mean_f cos(f, d).

A2 and A3 receive exactly the same words.

| Comparison | Metric | Mean A | Mean B | Δ | Relative Δ | W/T/L | Improved | Worsened |
| --- | --- | ---: | ---: | ---: | ---: | :---: | --- | --- |
| **A2 − A1** (add facet text) | nDCG@5 | 0.934 | 0.823 | +0.110 | +13.4% | 6/3/1 | Q1, Q3, Q5, Q7, Q9, Q10 | Q2 |
| | S-recall@5 | 0.933 | 0.817 | +0.117 | +14.3% | 2/8/0 | Q5, Q7 | — |
| | α-nDCG@5 | 0.837 | 0.669 | +0.168 | +25.1% | 6/0/4 | Q1, Q3, Q5, Q7, Q9, Q10 | Q2, Q4, Q6, Q8 |
| **A3 − A1** (facets modeled separately) | nDCG@5 | 0.887 | 0.823 | +0.064 | +7.8% | 6/4/0 | Q2, Q3, Q5, Q7, Q9, Q10 | — |
| | S-recall@5 | 0.883 | 0.817 | +0.067 | +8.2% | 2/7/1 | Q2, Q5 | Q6 |
| | α-nDCG@5 | 0.746 | 0.669 | +0.077 | +11.5% | 6/1/3 | Q1, Q2, Q5, Q7, Q9, Q10 | Q3, Q4, Q6 |
| **A3 − A2** (structure beyond text) | nDCG@5 | 0.887 | 0.934 | −0.046 | −5.0% | 1/5/4 | Q2 | Q1, Q5, Q7, Q10 |
| | S-recall@5 | 0.883 | 0.933 | −0.050 | −5.4% | 1/7/2 | Q2 | Q6, Q7 |
| | α-nDCG@5 | 0.746 | 0.837 | −0.091 | −10.9% | 4/0/6 | Q2, Q4, Q8, Q9 | Q1, Q3, Q5, Q6, Q7, Q10 |

Relative Δ = (mean A − mean B) / mean B. Per-query differences are in `results/ablation.md`. A test (`tests/test_report_analysis.py`) checks every entry against the stored per-query results.

**What each comparison shows:**
- **A2 vs A1: facet text helps.** [observed] Concatenation gains on every metric. It wins 6 of 10 queries on nDCG and α-nDCG.
  - The S-recall gains come entirely from Q5 (+0.667) and Q7 (+0.500); the other 8 queries tie, most of them already at 1.0.
  - The single nDCG loss is Q2. Its α-nDCG losses (Q2, Q4, Q6, Q8) are small, from −0.02 to −0.04.
- **A3 vs A1: separate facet modeling also helps, but less.** [observed] Fusion never loses on nDCG (6/4/0).
  - It loses S-recall on Q6 (1.000 → 0.667) and α-nDCG on Q3, Q4 and Q6.
- **A3 vs A2: static fusion did not outperform concatenation under our experimental setup.** [observed] With the same words, static fusion scores below concatenation on all three means. Only one form of separate facet modeling was tested (mean of facet cosines, λ = 0.5, facets embedded without the query), so this does not show that separate facet modeling cannot help in general.
  - Q2 is the only query where fusion beats concatenation on all three metrics.
  - [hypothesis] Averaging three facet cosines can dilute a strong match on one facet (see Q5 in `04_case_studies.md`). Each facet is also embedded without the query's context, while concatenation keeps the facets in context.
  - Both explanations are consistent with the case studies. Neither was tested directly.

## 3. Relevance vs coverage (Figure 7, Figure 6)

### Why random does relatively well

[observed] On these pools random reaches S-recall 0.895, higher than BM25, dense, fusion and both exploratory methods. Only concatenation beats it (0.933).

[observed] The reason is the composition of the pools:
- Batch1 has 68 of 100 papers with at least one grade-2 facet, and 119 grade-2 facet judgments, an average of 11.9 per 10-paper pool.
- Substantive relevance is spread fairly evenly over the facets in most pools: the mean normalized facet entropy is 0.899 (range 0.512 for Q7 to 0.989 for Q3; 8 of 10 queries ≥ 0.92).

The exact random formula covers a facet with probability 1 − C(10 − m_f, 5) / C(10, 5), where m_f is the number of the query's papers graded 2 on that facet. A facet with m_f ≥ 4 is covered by a random top 5 with probability ≥ 0.976. [observed, `results/facet_entropy.md`] Random S-recall tracks both relevance density (Spearman ρ = +0.92) and facet entropy (ρ = +0.88) across queries.

So the pools are relevance-enriched by construction (D5: they were built from five retrieval sources, three of them facet-specific). Random therefore measures the pool, not a weak baseline.

### Why BM25 beats random on nDCG but not on the diversity metrics

[observed] BM25 has nDCG 0.836 vs 0.784 for random, but S-recall 0.817 vs 0.895 and α-nDCG 0.643 vs 0.661. Its S-recall is below random on 4 queries: Q1 (0.667 vs 0.832), Q4 (0.667 vs 0.991), Q5 (0.333 vs 0.890) and Q7 (0.500 vs 0.708). Its α-nDCG is below random on the same 4 queries.

[hypothesis] BM25 scores lexical overlap with the query text alone. It favors papers that repeat the query's dominant terms, and they tend to share one aspect. A random top 5 from a pool whose substantive relevance is spread over all facets samples the facets more evenly. Section 6 of `06_failure_cases.md` shows generic or misleading query terms (for example "becom" in Q7, idf 2.71, and "model" in Q3, Q5 and Q10, df 1,029 of 1,364).

### Why concatenation does best

[observed] It is the best method on all three means, and the only one above random on S-recall. It ranks papers that match several facets highly: in Q5 its top 3 includes two papers graded 2/2/2, which query-only misses (`04_case_studies.md`).

[hypothesis] One embedding of the query and the facet texts acts as an expanded query that keeps the facet phrases in context. It finds papers whose abstract mentions several aspects together, and those are exactly what S-recall@5 and α-nDCG@5 reward. The test set favors it in one specific way: facet-specific dense retrieval was one of the pooling sources (D5), and concatenation uses the same encoder. Fusion and the exploratory methods share that advantage, so it does not explain why concatenation beats them.

### Why coverage-aware reranking (exploratory) does worse than static fusion

[observed] Against fusion it scores −0.028 nDCG, −0.033 S-recall and −0.023 α-nDCG. Per query (W/T/L vs fusion):
- nDCG: 0/5/5
- S-recall: 0/9/1, the one loss being Q2 (−0.333)
- α-nDCG: 2/3/5

[observed, post-hoc diagnostic] After its first pick, the method's estimated coverage rises for all three facets at once. One paper typically has cosine 0.35–0.7 to every facet of its query. The facet term's share of the selected paper's score falls from 0.49 at step 1 to 0.34 at step 5. In Q2 the first pick (graded 0 on F1) sets F1's estimated coverage to 0.504. The paper that actually covers F1 (2407.01219, F1 = 2) then loses rank 5 to a 0/0/0 paper by 0.1538 vs 0.1563 (`04_case_studies.md`).

[observed] Q2 is a concrete case of premature facet suppression, and the only one in the 10 queries (`06_failure_cases.md` §2). It accounts for the method's single S-recall loss. It does not account for the nDCG and α-nDCG losses on the other queries, where no facet was suppressed.

[hypothesis, not established] Embedding cosine is a weak signal of substantive facet relevance: the mean within-query AUC of facet cosine for picking out grade-2 papers is 0.722, and 7 facets are below 0.6 (`06_failure_cases.md` §1). Max-based coverage may turn this noise into early, false "coverage" that reduces the facet credit of later candidates. The diagnostics are consistent with this but do not isolate it as the cause of the remaining losses.

### Why MMR raises S-recall over dense query-only but gives up relevance and α-nDCG

[observed] Compared with dense:query, MMR (exploratory) changes:
- S-recall: 0.817 → 0.883 (wins/ties/losses 2/7/1)
- nDCG: 0.823 → 0.751 (1/3/6)
- α-nDCG: 0.669 → 0.625 (2/1/7)

It only ties fusion on S-recall (0.883) and stays below random (0.895) and concatenation (0.933).

[observed] Across all 10 queries, 18 papers with a grade-2 facet in dense:query's top 5 are not in MMR's top 5. Each has cosine 0.49–0.87 to a paper MMR placed in its top 5, which was often itself relevant (`06_failure_cases.md` §4).

[inferred, not tested] That the similarity penalty is what displaced these papers. MMR's score combines query relevance and the penalty, and no run isolates the penalty's contribution. The broader explanation is also a hypothesis: in topical pools relevant papers resemble each other, so a facet-agnostic penalty may swap relevant papers for dissimilar and often irrelevant ones, lowering nDCG and α-nDCG while only sometimes adding a new facet.

## 4. Summary of claims

**Defensible:**
1. Facet information helps over query-only dense ranking. Both facet-aware pre-specified methods improve all three means.
2. Static fusion did not outperform concatenation under our experimental setup; it scores lower on all three means. Only one fusion form was tested, so this is not evidence that separate facet modeling cannot help.
3. The pools are relevance-enriched, so the exact random baseline is strong. It is essential context for the absolute scores.
4. Neither exploratory reranker beats fusion or concatenation.

**Not claimed:** significance, generalization beyond these 10 queries, or causal mechanisms beyond the diagnostics shown.
