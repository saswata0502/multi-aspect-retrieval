# Baseline evaluation (k=5, α=0.5, coverage = grade ≥ 2)

Judged sheets: data/annotation/batch1_judged.csv. Pairs judged: 100.

## Mean over queries

| Method | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | ---: | ---: | ---: |
| random (expected) | 0.784 | 0.895 | 0.661 |
| bm25:query | 0.836 | 0.817 | 0.643 |
| dense:query | 0.823 | 0.817 | 0.669 |
| dense:query+facets | 0.934 | 0.933 | 0.837 |
| fusion:given | 0.887 | 0.883 | 0.746 |

## Per query: nDCG@5

| Query | Judged | Coverable facets | random (expected) | bm25:query | dense:query | dense:query+facets | fusion:given |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | 10 (core) | F1, F2, F3 | 0.800 | 0.830 | 0.854 | 1.000 | 0.854 |
| Q2 | 10 (core) | F1, F2, F3 | 0.650 | 0.934 | 0.784 | 0.692 | 0.842 |
| Q3 | 10 (core) | F1, F2, F3 | 0.900 | 1.000 | 0.854 | 0.869 | 0.869 |
| Q4 | 10 (core) | F1, F2, F3 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q5 | 10 (core) | F1, F2, F3 | 0.650 | 0.577 | 0.374 | 0.934 | 0.655 |
| Q6 | 10 (core) | F1, F2, F3 | 0.900 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q7 | 10 (core) | F1, F3 | 0.642 | 0.362 | 0.750 | 0.914 | 0.811 |
| Q8 | 10 (core) | F1, F2, F3 | 0.700 | 0.808 | 1.000 | 1.000 | 1.000 |
| Q9 | 10 (core) | F1, F2, F3 | 0.750 | 1.000 | 0.893 | 1.000 | 1.000 |
| Q10 | 10 (core) | F1, F2, F3 | 0.850 | 0.850 | 0.723 | 0.927 | 0.842 |

## Per query: S-recall@5

| Query | Judged | Coverable facets | random (expected) | bm25:query | dense:query | dense:query+facets | fusion:given |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | 10 (core) | F1, F2, F3 | 0.832 | 0.667 | 1.000 | 1.000 | 1.000 |
| Q2 | 10 (core) | F1, F2, F3 | 0.731 | 1.000 | 0.333 | 0.333 | 0.667 |
| Q3 | 10 (core) | F1, F2, F3 | 0.999 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q4 | 10 (core) | F1, F2, F3 | 0.991 | 0.667 | 1.000 | 1.000 | 1.000 |
| Q5 | 10 (core) | F1, F2, F3 | 0.890 | 0.333 | 0.333 | 1.000 | 1.000 |
| Q6 | 10 (core) | F1, F2, F3 | 0.971 | 1.000 | 1.000 | 1.000 | 0.667 |
| Q7 | 10 (core) | F1, F3 | 0.708 | 0.500 | 0.500 | 1.000 | 0.500 |
| Q8 | 10 (core) | F1, F2, F3 | 0.918 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q9 | 10 (core) | F1, F2, F3 | 0.971 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q10 | 10 (core) | F1, F2, F3 | 0.943 | 1.000 | 1.000 | 1.000 | 1.000 |

## Per query: α-nDCG@5

| Query | Judged | Coverable facets | random (expected) | bm25:query | dense:query | dense:query+facets | fusion:given |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | 10 (core) | F1, F2, F3 | 0.735 | 0.575 | 0.830 | 0.954 | 0.858 |
| Q2 | 10 (core) | F1, F2, F3 | 0.495 | 0.759 | 0.446 | 0.412 | 0.533 |
| Q3 | 10 (core) | F1, F2, F3 | 0.799 | 0.934 | 0.686 | 0.898 | 0.644 |
| Q4 | 10 (core) | F1, F2, F3 | 0.753 | 0.441 | 0.884 | 0.847 | 0.874 |
| Q5 | 10 (core) | F1, F2, F3 | 0.520 | 0.282 | 0.164 | 0.945 | 0.525 |
| Q6 | 10 (core) | F1, F2, F3 | 0.709 | 0.856 | 0.644 | 0.595 | 0.523 |
| Q7 | 10 (core) | F1, F3 | 0.522 | 0.217 | 0.660 | 0.919 | 0.710 |
| Q8 | 10 (core) | F1, F2, F3 | 0.709 | 0.791 | 0.997 | 0.958 | 0.997 |
| Q9 | 10 (core) | F1, F2, F3 | 0.673 | 0.800 | 0.885 | 0.953 | 0.976 |
| Q10 | 10 (core) | F1, F2, F3 | 0.691 | 0.775 | 0.494 | 0.888 | 0.820 |

Random = exact expectation over all orderings of the judged pool. S-recall denominator = coverable facets (covered by at least one judged paper).
