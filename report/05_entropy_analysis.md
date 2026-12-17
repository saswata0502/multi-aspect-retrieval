# Facet entropy analysis (POST-HOC, D21)

> **Post-hoc.** This analysis was prompted by a question about facet entropy at the presentation, after all experiments had been run. It is descriptive only. It did not change any ranking method, parameter, pool or judgment.
>
> **Sources:** `src/facet_entropy.py`, `results/facet_entropy.{json,md}`, `tests/test_facet_entropy.py`, Figure 4.

## Definition

For each query, count the papers in its judged candidate pool (batch1, 10 papers) that are graded 2 on each facet:

- **Primary measure:** n_f = number of the pool's papers graded 2 on facet f.
- **Proportions:** p_f = n_f / Σ n_f.
- **Entropy:** H = −Σ p_f log₂ p_f, with 0·log 0 = 0, so a facet with no grade-2 paper contributes 0.
- **Normalized entropy:** H / log₂ 3. 1 means perfectly balanced over the three facets; 0 means all substantive relevance is on one facet.
- **Undefined case:** H is undefined if a query has no grade-2 judgment. No query is in that situation.
- **Sensitivity analysis:** the same computation with grade ≥ 1.

**Scope:**
- This is the facet entropy **of the judged candidate pool**. It does not describe the 1,364-paper corpus.
- It is **not** the facet coverage of a ranked list; that is S-recall@r, shown in Figure 6.
- A paper graded 2 on several facets counts once for each of them.

**Equal facet weights do not mean balanced facets.** Fusion and coverage-aware reranking weight the three facets equally (1/3 each). That is a modeling assumption about the *query*. The table below shows that the *pools* are often unbalanced, and in Q7 one facet has no substantive relevance at all.

## Results (Figure 4)

| Query | Grade-2 counts (F1, F2, F3) | Total | Papers with a grade 2 | Coverable facets | H (bits) | H / log₂ 3 | Band | Grade ≥ 1: H / log₂ 3 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Q1 | (6, 1, 5) | 12 | 7 | 3 | 1.325 | 0.836 | imbalanced | 0.973 |
| Q2 | (2, 1, 3) | 6 | 5 | 3 | 1.459 | 0.921 | moderately balanced | 0.903 |
| Q3 | (7, 5, 7) | 19 | 9 | 3 | 1.568 | 0.989 | balanced | 0.999 |
| Q4 | (4, 7, 5) | 16 | 10 | 3 | 1.546 | 0.976 | balanced | 0.996 |
| Q5 | (3, 2, 4) | 9 | 5 | 3 | 1.530 | 0.966 | balanced | 0.989 |
| Q6 | (8, 3, 5) | 16 | 8 | 3 | 1.477 | 0.932 | moderately balanced | 0.995 |
| Q7 | (3, 0, 1) | 4 | 4 | **2** | 0.811 | **0.512** | imbalanced | 0.936 |
| Q8 | (4, 6, 2) | 12 | 6 | 3 | 1.459 | 0.921 | moderately balanced | 1.000 |
| Q9 | (6, 5, 3) | 14 | 7 | 3 | 1.531 | 0.966 | balanced | 0.984 |
| Q10 | (3, 5, 3) | 11 | 7 | 3 | 1.539 | 0.971 | balanced | 0.992 |

**Summary:**
- **Means:** mean H = 1.425 bits and mean H / log₂ 3 = **0.899**. With grade ≥ 1 the mean rises to 0.977, so the pools look much more balanced once partial relevance counts.
- **Bands:** balanced: Q3, Q4, Q5, Q9, Q10; moderately balanced: Q2, Q6, Q8; imbalanced: Q1 and Q7.
  - The bands (≥ 0.95, 0.85–0.95, < 0.85) are a **descriptive reporting convention chosen for this analysis**, not a statistical threshold.
- **Most and least balanced:** Q3 is the most balanced (0.989) and Q7 the least (0.512).
- **Q7 has only two coverable facets.** F2 (knowledge distillation) has no grade-2 paper in Q7's judged pool, so Q7's S-recall@5 has denominator 2 (D17). An S-recall of 0.5 on Q7 means one of the two coverable facets, and no ranking of this pool can cover F2. Q7 also has the fewest grade-2 judgments (4).
- **Q1 and Q2 each rely on one paper for a facet:** Q1 F2 has 1 grade-2 paper (retrieval-based grounding), and so does Q2 F2 (unreliable evidence).

**Entropy alone does not capture relevance density.** Q5 (9 grade-2 judgments) and Q9 (14) have the same normalized entropy (0.966), yet Q5's pool holds far less substantive relevance. The total grade-2 count and the number of coverable facets are reported for this reason.

## Descriptive associations with method results

Spearman ρ across the 10 queries, from `results/facet_entropy.md`:
- **No p-values, no causal claims.** With n = 10, |ρ| below roughly 0.6 is compatible with no association.
- **The three pool descriptors are correlated with one another,** so their separate roles cannot be told apart here.
- **The coverable-facet count varies only in Q7** (2 instead of 3). Any ρ for it reflects that single query.

| Outcome (per query) | ρ with H / log₂ 3 | ρ with total grade-2 |
| --- | ---: | ---: |
| Random S-recall@5 | +0.88 | +0.92 |
| Random α-nDCG@5 | +0.43 | +0.81 |
| Concat − query-only, S-recall@5 | −0.30 | −0.59 |
| Fusion − query-only, S-recall@5 | −0.05 | −0.58 |
| Coverage-aware − fusion, α-nDCG@5 | +0.24 | +0.71 |
| MMR − fusion, nDCG@5 | +0.47 | +0.84 |
| Concat − random, S-recall@5 | −0.60 | −0.48 |

## What entropy does and does not explain

- **Why random is strong.** [observed] Random S-recall rises with both entropy and density. Most pools are balanced (8 of 10 have H/log₂ 3 ≥ 0.92) and dense (mean 11.9 grade-2 judgments per 10 papers), so a random top 5 usually hits every facet. [hypothesis] The strong random baseline is a property of these relevance-enriched, facet-balanced pools, not a sign that the rankers are weak.
- **Concatenation's gain.** [observed] Concatenation's S-recall gain over query-only is concentrated in Q7 and Q5, two of the three sparsest pools (4 and 9 grade-2 judgments; Q2 has 6, and there concatenation gains nothing). It is negatively associated with density (ρ = −0.59). [hypothesis] Facet information matters most when substantive relevance is scarce. In dense, balanced pools almost any relevant top 5 covers all facets, so there is little left to gain.
- **Coverage-aware underperformance.** [observed] Its α-nDCG loss against fusion is larger in sparser pools (ρ = +0.71 with density, i.e. the difference is more negative where density is low). Its one S-recall loss is in Q2, the second-sparsest pool. [hypothesis] When there are few grade-2 papers, one slot misallocated through false semantic coverage costs a whole facet. Entropy itself is only weakly associated (+0.24); density matters more than balance.
- **Fusion vs MMR.** [observed] MMR loses less nDCG against fusion in denser pools (ρ = +0.84). [hypothesis] When most papers are relevant, pushing out similar papers costs little relevance. When relevance is scarce, the dissimilar replacements are often irrelevant (Q2, Q5, Q7).
- **What entropy does not explain.** Entropy describes the pool, not the rankings, so it cannot explain *which* papers a method selects. That needs the case studies and failure analysis (`04_case_studies.md`, `06_failure_cases.md`). With 10 queries, these patterns are hypotheses for future work, not findings.
