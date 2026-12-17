# Facet entropy of the judged candidate pools (POST-HOC, D21)

> **Post-hoc.** Prompted by presentation feedback after all experiments had been run. Descriptive only; not used to change any ranking method, parameter, pool or judgment.

**What this measures.** How the grade-2 (substantive) judgments of each query's **judged candidate pool** (batch1: 10 papers per query) are spread over its three facets. It does **not** describe the corpus, and it is **not** the facet coverage of a ranked list (that is S-recall@r). A paper graded 2 on several facets counts once for each of them.

**Equal facet weights ≠ balanced facets.** fusion:given and xquad:given weight the three facets equally (1/3 each). That is a modelling choice; the pools themselves are often far from balanced, as the table shows.

## Per query (primary: grade 2)

| Query | Grade-2 counts (F1, F2, F3) | Distribution | Total grade-2 | Coverable facets | H (bits) | H / log2 3 | Band | Sensitivity: grade ≥ 1 counts | Sensitivity H / log2 3 |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| Q1 | (6, 1, 5) | (0.50, 0.08, 0.42) | 12 | 3 | 1.325 | 0.836 | imbalanced | (7, 4, 7) | 0.973 |
| Q2 | (2, 1, 3) | (0.33, 0.17, 0.50) | 6 | 3 | 1.459 | 0.921 | moderately balanced | (7, 2, 5) | 0.903 |
| Q3 | (7, 5, 7) | (0.37, 0.26, 0.37) | 19 | 3 | 1.568 | 0.989 | balanced | (9, 8, 8) | 0.999 |
| Q4 | (4, 7, 5) | (0.25, 0.44, 0.31) | 16 | 3 | 1.546 | 0.976 | balanced | (9, 8, 10) | 0.996 |
| Q5 | (3, 2, 4) | (0.33, 0.22, 0.44) | 9 | 3 | 1.530 | 0.966 | balanced | (7, 7, 5) | 0.989 |
| Q6 | (8, 3, 5) | (0.50, 0.19, 0.31) | 16 | 3 | 1.477 | 0.932 | moderately balanced | (9, 7, 8) | 0.995 |
| Q7 | (3, 0, 1) | (0.75, 0.00, 0.25) | 4 | 2 | 0.811 | 0.512 | imbalanced | (5, 2, 5) | 0.936 |
| Q8 | (4, 6, 2) | (0.33, 0.50, 0.17) | 12 | 3 | 1.459 | 0.921 | moderately balanced | (7, 7, 7) | 1.000 |
| Q9 | (6, 5, 3) | (0.43, 0.36, 0.21) | 14 | 3 | 1.531 | 0.966 | balanced | (8, 7, 5) | 0.984 |
| Q10 | (3, 5, 3) | (0.27, 0.45, 0.27) | 11 | 3 | 1.539 | 0.971 | balanced | (5, 7, 6) | 0.992 |

Mean H / log2 3 over queries: **0.899** (mean H = 1.425 bits); sensitivity (grade ≥ 1): 0.977.
Bands (descriptive convention: ≥ 0.95 balanced, 0.85–0.95 moderately balanced, < 0.85 imbalanced): balanced: Q3, Q4, Q5, Q9, Q10; moderately balanced: Q2, Q6, Q8; imbalanced: Q1, Q7.

**Q7.** Only two facets (F1, F3) are substantively coverable in Q7's judged pool: F2 (knowledge distillation) has no grade-2 paper. S-recall@5 for Q7 therefore has denominator 2 (D17), so 0.5 means one of the two coverable facets, and no ranking can reach F2 within this pool. Q7 also has the lowest entropy and the fewest grade-2 judgments.

## Descriptive associations across the 10 queries (Spearman ρ)

> n = 10 queries. ρ is reported descriptively, without p-values; with n = 10, |ρ| below roughly 0.6 is compatible with no association, and even larger values are not evidence of causation. Entropy, relevance density and coverable facets are themselves correlated, so their separate roles cannot be disentangled here.

### Predictor: normalized_entropy

| Outcome | S-recall@5 | α-nDCG@5 | nDCG@5 |
| --- | ---: | ---: | ---: |
| random (expected) | +0.88 | +0.43 | +0.69 |
| bm25:query | +0.30 | +0.44 | +0.67 |
| dense:query | +0.39 | +0.04 | +0.11 |
| dense:query+facets | +0.23 | -0.28 | -0.03 |
| fusion:given | +0.57 | +0.02 | +0.30 |
| xquad:given | +0.55 | +0.06 | +0.30 |
| mmr:query | +0.20 | +0.09 | +0.32 |
| dense:query+facets - dense:query | -0.30 | +0.09 | -0.01 |
| fusion:given - dense:query | -0.05 | -0.10 | +0.15 |
| xquad:given - fusion:given | +0.23 | +0.24 | +0.19 |
| mmr:query - fusion:given | -0.30 | +0.13 | +0.47 |
| dense:query+facets - random | -0.60 | -0.27 | -0.60 |

### Predictor: total_grade2

| Outcome | S-recall@5 | α-nDCG@5 | nDCG@5 |
| --- | ---: | ---: | ---: |
| random (expected) | +0.92 | +0.81 | +0.87 |
| bm25:query | +0.40 | +0.70 | +0.81 |
| dense:query | +0.77 | +0.49 | +0.70 |
| dense:query+facets | +0.41 | -0.05 | +0.44 |
| fusion:given | +0.44 | +0.14 | +0.78 |
| xquad:given | +0.47 | +0.30 | +0.78 |
| mmr:query | +0.68 | +0.59 | +0.83 |
| dense:query+facets - dense:query | -0.59 | -0.46 | -0.35 |
| fusion:given - dense:query | -0.58 | -0.70 | -0.52 |
| xquad:given - fusion:given | +0.41 | +0.71 | +0.62 |
| mmr:query - fusion:given | +0.19 | +0.60 | +0.84 |
| dense:query+facets - random | -0.48 | -0.46 | -0.48 |

### Predictor: coverable_facets

| Outcome | S-recall@5 | α-nDCG@5 | nDCG@5 |
| --- | ---: | ---: | ---: |
| random (expected) | +0.52 | +0.29 | +0.53 |
| bm25:query | +0.46 | +0.52 | +0.54 |
| dense:query | +0.36 | +0.06 | +0.29 |
| dense:query+facets | -0.11 | -0.06 | +0.31 |
| fusion:given | +0.65 | +0.06 | +0.42 |
| xquad:given | +0.50 | +0.06 | +0.41 |
| mmr:query | +0.65 | +0.29 | +0.41 |
| dense:query+facets - dense:query | -0.58 | -0.29 | -0.29 |
| fusion:given - dense:query | +0.07 | -0.06 | -0.18 |
| xquad:given - fusion:given | -0.11 | +0.18 | +0.31 |
| mmr:query - fusion:given | +0.00 | +0.29 | +0.52 |
| dense:query+facets - random | -0.52 | -0.41 | -0.29 |

