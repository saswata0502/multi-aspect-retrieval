# EXPLORATORY evaluation: greedy coverage-aware reranking and MMR (D20)

> **Exploratory.** `xquad:given` (max-coverage semantic reranking inspired by xQuAD; not the standard xQuAD algorithm) and `mmr:query` were conceived **after** observing the D3 ablation results. They are not part of the pre-specified ablation. λ = 0.5 and equal facet weights were fixed before the first run and not tuned. Pools, judgments and the primary results (`results/eval_baselines.md`) are unchanged.

Judged pairs: 100 (batch1, primary set D18). Each method ranks the query's judged set.

## Mean over queries

| Method | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | ---: | ---: | ---: |
| random (expected) | 0.784 | 0.895 | 0.661 |
| bm25:query | 0.836 | 0.817 | 0.643 |
| dense:query | 0.823 | 0.817 | 0.669 |
| dense:query+facets | 0.934 | 0.933 | 0.837 |
| fusion:given | 0.887 | 0.883 | 0.746 |
| xquad:given | 0.859 | 0.850 | 0.723 |
| mmr:query | 0.751 | 0.883 | 0.625 |

## Wins / ties / losses (per query)

| Comparison | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | :---: | :---: | :---: |
| xquad:given vs fusion:given | 0/5/5 | 0/9/1 | 2/3/5 |
| xquad:given vs dense:query+facets | 1/4/5 | 0/8/2 | 3/0/7 |
| mmr:query vs dense:query | 1/3/6 | 2/7/1 | 2/1/7 |
| mmr:query vs dense:query+facets | 0/2/8 | 1/6/3 | 3/0/7 |
| xquad:given vs mmr:query | 8/2/0 | 2/6/2 | 7/0/3 |

With 10 queries, splits such as 4/3/3 are well within chance; treat them as descriptive.

## First-pick agreement

- xquad:given vs fusion on clipped cosines: 10/10 (identical by construction)
- xquad:given vs original fusion:given (raw cosines): 10/10
- mmr:query vs original dense:query (raw cosines): 10/10

## Actual facet coverage at ranks 1-5 (mean S-recall@r over queries)

| Method | r=1 | r=2 | r=3 | r=4 | r=5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| bm25:query | 0.500 | 0.567 | 0.667 | 0.783 | 0.817 |
| dense:query | 0.417 | 0.650 | 0.750 | 0.750 | 0.817 |
| dense:query+facets | 0.683 | 0.750 | 0.817 | 0.850 | 0.933 |
| fusion:given | 0.517 | 0.717 | 0.750 | 0.817 | 0.883 |
| xquad:given | 0.517 | 0.750 | 0.750 | 0.750 | 0.850 |
| mmr:query | 0.417 | 0.617 | 0.717 | 0.717 | 0.883 |

## xquad:given minus fusion:given, every query (improvements and regressions)

| Query | Δ nDCG@5 | Δ S-recall@5 | Δ α-nDCG@5 |
| --- | ---: | ---: | ---: |
| Q1 | +0.000 | +0.000 | +0.000 |
| Q2 | -0.058 | -0.333 | -0.087 |
| Q3 | +0.000 | +0.000 | +0.029 |
| Q4 | +0.000 | +0.000 | +0.000 |
| Q5 | -0.038 | +0.000 | -0.032 |
| Q6 | +0.000 | +0.000 | +0.005 |
| Q7 | -0.048 | +0.000 | -0.033 |
| Q8 | +0.000 | +0.000 | +0.000 |
| Q9 | -0.107 | +0.000 | -0.058 |
| Q10 | -0.034 | +0.000 | -0.054 |

## Per query: nDCG@5

| Query | random (expected) | bm25:query | dense:query | dense:query+facets | fusion:given | xquad:given | mmr:query |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q1 | 0.800 | 0.830 | 0.854 | 1.000 | 0.854 | 0.854 | 0.786 |
| Q2 | 0.650 | 0.934 | 0.784 | 0.692 | 0.842 | 0.784 | 0.543 |
| Q3 | 0.900 | 1.000 | 0.854 | 0.869 | 0.869 | 0.869 | 0.854 |
| Q4 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q5 | 0.650 | 0.577 | 0.374 | 0.934 | 0.655 | 0.616 | 0.481 |
| Q6 | 0.900 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q7 | 0.642 | 0.362 | 0.750 | 0.914 | 0.811 | 0.763 | 0.511 |
| Q8 | 0.700 | 0.808 | 1.000 | 1.000 | 1.000 | 1.000 | 0.915 |
| Q9 | 0.750 | 1.000 | 0.893 | 1.000 | 1.000 | 0.893 | 0.747 |
| Q10 | 0.850 | 0.850 | 0.723 | 0.927 | 0.842 | 0.808 | 0.673 |

## Per query: S-recall@5

| Query | random (expected) | bm25:query | dense:query | dense:query+facets | fusion:given | xquad:given | mmr:query |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q1 | 0.832 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q2 | 0.731 | 1.000 | 0.333 | 0.333 | 0.667 | 0.333 | 1.000 |
| Q3 | 0.999 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q4 | 0.991 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q5 | 0.890 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 0.667 |
| Q6 | 0.971 | 1.000 | 1.000 | 1.000 | 0.667 | 0.667 | 1.000 |
| Q7 | 0.708 | 0.500 | 0.500 | 1.000 | 0.500 | 0.500 | 0.500 |
| Q8 | 0.918 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q9 | 0.971 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Q10 | 0.943 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.667 |

## Per query: α-nDCG@5

| Query | random (expected) | bm25:query | dense:query | dense:query+facets | fusion:given | xquad:given | mmr:query |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q1 | 0.735 | 0.575 | 0.830 | 0.954 | 0.858 | 0.858 | 0.762 |
| Q2 | 0.495 | 0.759 | 0.446 | 0.412 | 0.533 | 0.446 | 0.556 |
| Q3 | 0.799 | 0.934 | 0.686 | 0.898 | 0.644 | 0.673 | 0.686 |
| Q4 | 0.753 | 0.441 | 0.884 | 0.847 | 0.874 | 0.874 | 0.862 |
| Q5 | 0.520 | 0.282 | 0.164 | 0.945 | 0.525 | 0.493 | 0.210 |
| Q6 | 0.709 | 0.856 | 0.644 | 0.595 | 0.523 | 0.528 | 0.636 |
| Q7 | 0.522 | 0.217 | 0.660 | 0.919 | 0.710 | 0.677 | 0.503 |
| Q8 | 0.709 | 0.791 | 0.997 | 0.958 | 0.997 | 0.997 | 0.946 |
| Q9 | 0.673 | 0.800 | 0.885 | 0.953 | 0.976 | 0.917 | 0.812 |
| Q10 | 0.691 | 0.775 | 0.494 | 0.888 | 0.820 | 0.765 | 0.276 |

## Post-hoc diagnostic: estimated vs. annotated coverage (added after seeing these results)

> Descriptive only; added after the D20 results were observed and not used to change any parameter. Uses xquad:given's own (label-free) coverage estimates.

| Query | est. coverage before step 2 (F1, F2, F3) | before step 5 | facet-term share, step 1 | step 5 |
| --- | --- | --- | ---: | ---: |
| Q1 | [0.351, 0.516, 0.463] | [0.416, 0.516, 0.599] | 0.46 | 0.34 |
| Q2 | [0.504, 0.387, 0.249] | [0.573, 0.387, 0.249] | 0.56 | 0.51 |
| Q3 | [0.535, 0.382, 0.46] | [0.563, 0.444, 0.567] | 0.43 | 0.29 |
| Q4 | [0.687, 0.606, 0.734] | [0.687, 0.606, 0.734] | 0.50 | 0.22 |
| Q5 | [0.49, 0.474, 0.47] | [0.562, 0.474, 0.47] | 0.49 | 0.40 |
| Q6 | [0.599, 0.414, 0.4] | [0.599, 0.426, 0.423] | 0.40 | 0.26 |
| Q7 | [0.501, 0.414, 0.349] | [0.501, 0.46, 0.576] | 0.51 | 0.48 |
| Q8 | [0.507, 0.425, 0.574] | [0.579, 0.425, 0.574] | 0.48 | 0.28 |
| Q9 | [0.62, 0.569, 0.364] | [0.691, 0.662, 0.364] | 0.51 | 0.34 |
| Q10 | [0.166, 0.705, 0.599] | [0.387, 0.72, 0.599] | 0.54 | 0.30 |

Mean facet-term share of the selected paper's score: 0.49 at step 1, 0.34 at step 5. Mean top-5 overlap with dense:query: fusion:given 4.3, xquad:given 4.4, mmr:query 3.0, dense:query+facets 3.5.

Reading: one selected paper is typically similar (cosine 0.35-0.7) to all three facets of its query, so estimated coverage rises for every facet at once, including facets the paper does not address per the annotations (e.g., Q6 rank 1: F3 grade 0, estimated F3 coverage 0.40). All (1 - c_f) factors shrink together, the facet term fades, and the ranking moves slightly toward query-only relevance.

## Illustrative case Q6 (chosen before this run as the query where fusion lost coverage; not used to select anything)

**fusion:given** (S-recall@r: 0.333, 0.667, 0.667, 0.667, 0.667)

| Rank | arXiv | Title | F1 | F2 | F3 |
| ---: | --- | --- | :---: | :---: | :---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2 | 1 | 0 |
| 2 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2 | 1 | 2 |
| 3 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2 | 0 | 1 |
| 4 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2 | 0 | 0 |
| 5 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-tuned Langu | 2 | 1 | 2 |

**xquad:given** (S-recall@r: 0.333, 0.667, 0.667, 0.667, 0.667)

| Rank | arXiv | Title | F1 | F2 | F3 |
| ---: | --- | --- | :---: | :---: | :---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2 | 1 | 0 |
| 2 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2 | 1 | 2 |
| 3 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2 | 0 | 1 |
| 4 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-tuned Langu | 2 | 1 | 2 |
| 5 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2 | 0 | 0 |

**dense:query+facets** (S-recall@r: 0.333, 0.333, 0.667, 1.000, 1.000)

| Rank | arXiv | Title | F1 | F2 | F3 |
| ---: | --- | --- | :---: | :---: | :---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2 | 1 | 0 |
| 2 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2 | 0 | 1 |
| 3 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2 | 1 | 2 |
| 4 | 2009.05021 | Investigating Gender Bias in BERT | 2 | 2 | 2 |
| 5 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2 | 0 | 0 |

**mmr:query** (S-recall@r: 0.333, 0.667, 0.667, 0.667, 1.000)

| Rank | arXiv | Title | F1 | F2 | F3 |
| ---: | --- | --- | :---: | :---: | :---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2 | 1 | 0 |
| 2 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-tuned Langu | 2 | 1 | 2 |
| 3 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2 | 0 | 0 |
| 4 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2 | 1 | 2 |
| 5 | 1909.06092 | A General Framework for Implicit and Explicit Debiasing of Distributional Word V | 2 | 2 | 2 |

