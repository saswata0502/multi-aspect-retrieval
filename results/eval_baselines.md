# Baseline evaluation (k=5, α=0.5, coverage = grade ≥ 2)

Judged sheets: data/annotation/batch1_judged.csv. Pairs judged: 100.

## Mean over queries

| Method | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | ---: | ---: | ---: |
| random (expected) | 0.784 | 0.895 | 0.661 |
| bm25:query | 0.836 | 0.817 | 0.643 |
| dense:query | 0.823 | 0.817 | 0.669 |

## Per query: nDCG@5

| Query | Judged | Coverable facets | random (expected) | bm25:query | dense:query |
| --- | ---: | --- | ---: | ---: | ---: |
| Q1 | 10 (core) | F1, F2, F3 | 0.800 | 0.830 | 0.854 |
| Q2 | 10 (core) | F1, F2, F3 | 0.650 | 0.934 | 0.784 |
| Q3 | 10 (core) | F1, F2, F3 | 0.900 | 1.000 | 0.854 |
| Q4 | 10 (core) | F1, F2, F3 | 1.000 | 1.000 | 1.000 |
| Q5 | 10 (core) | F1, F2, F3 | 0.650 | 0.577 | 0.374 |
| Q6 | 10 (core) | F1, F2, F3 | 0.900 | 1.000 | 1.000 |
| Q7 | 10 (core) | F1, F3 | 0.642 | 0.362 | 0.750 |
| Q8 | 10 (core) | F1, F2, F3 | 0.700 | 0.808 | 1.000 |
| Q9 | 10 (core) | F1, F2, F3 | 0.750 | 1.000 | 0.893 |
| Q10 | 10 (core) | F1, F2, F3 | 0.850 | 0.850 | 0.723 |

## Per query: S-recall@5

| Query | Judged | Coverable facets | random (expected) | bm25:query | dense:query |
| --- | ---: | --- | ---: | ---: | ---: |
| Q1 | 10 (core) | F1, F2, F3 | 0.832 | 0.667 | 1.000 |
| Q2 | 10 (core) | F1, F2, F3 | 0.731 | 1.000 | 0.333 |
| Q3 | 10 (core) | F1, F2, F3 | 0.999 | 1.000 | 1.000 |
| Q4 | 10 (core) | F1, F2, F3 | 0.991 | 0.667 | 1.000 |
| Q5 | 10 (core) | F1, F2, F3 | 0.890 | 0.333 | 0.333 |
| Q6 | 10 (core) | F1, F2, F3 | 0.971 | 1.000 | 1.000 |
| Q7 | 10 (core) | F1, F3 | 0.708 | 0.500 | 0.500 |
| Q8 | 10 (core) | F1, F2, F3 | 0.918 | 1.000 | 1.000 |
| Q9 | 10 (core) | F1, F2, F3 | 0.971 | 1.000 | 1.000 |
| Q10 | 10 (core) | F1, F2, F3 | 0.943 | 1.000 | 1.000 |

## Per query: α-nDCG@5

| Query | Judged | Coverable facets | random (expected) | bm25:query | dense:query |
| --- | ---: | --- | ---: | ---: | ---: |
| Q1 | 10 (core) | F1, F2, F3 | 0.735 | 0.575 | 0.830 |
| Q2 | 10 (core) | F1, F2, F3 | 0.495 | 0.759 | 0.446 |
| Q3 | 10 (core) | F1, F2, F3 | 0.799 | 0.934 | 0.686 |
| Q4 | 10 (core) | F1, F2, F3 | 0.753 | 0.441 | 0.884 |
| Q5 | 10 (core) | F1, F2, F3 | 0.520 | 0.282 | 0.164 |
| Q6 | 10 (core) | F1, F2, F3 | 0.709 | 0.856 | 0.644 |
| Q7 | 10 (core) | F1, F3 | 0.522 | 0.217 | 0.660 |
| Q8 | 10 (core) | F1, F2, F3 | 0.709 | 0.791 | 0.997 |
| Q9 | 10 (core) | F1, F2, F3 | 0.673 | 0.800 | 0.885 |
| Q10 | 10 (core) | F1, F2, F3 | 0.691 | 0.775 | 0.494 |

Random = exact expectation over all orderings of the judged pool. S-recall denominator = coverable facets (covered by at least one judged paper).
