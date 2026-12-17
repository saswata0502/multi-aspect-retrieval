# Query-level case studies

> Directly observed data only (rankings, grades, cosines, traces). Interpretation is in `report/04_case_studies.md`. xquad:given and mmr:query are EXPLORATORY; entropy is POST-HOC.

## Q5: Learning from limited labels: why concatenated facets outperform dense query-only

**Query.** How can models learn from limited labels?

- F1: Few-shot and one-shot classification
- F2: Metric-based learning for limited-data classification
- F3: Generalization to previously unseen classes

**Judged pool (post-hoc entropy, D21).** Grade-2 counts (F1, F2, F3) = (3, 2, 4); total 9; coverable facets 3; H/log2 3 = 0.966.

| Method | Label | nDCG@5 | S-recall@5 | α-nDCG@5 | Actual coverage S-recall@1..5 |
| --- | --- | ---: | ---: | ---: | --- |
| bm25:query | PRE-SPECIFIED | 0.577 | 0.333 | 0.282 | 0.333, 0.333, 0.333, 0.333, 0.333 |
| dense:query | PRE-SPECIFIED | 0.374 | 0.333 | 0.164 | 0.000, 0.000, 0.333, 0.333, 0.333 |
| dense:query+facets | PRE-SPECIFIED | 0.934 | 1.000 | 0.945 | 1.000, 1.000, 1.000, 1.000, 1.000 |
| fusion:given | PRE-SPECIFIED (main method) | 0.655 | 1.000 | 0.525 | 0.333, 0.333, 0.333, 1.000, 1.000 |
| xquad:given | EXPLORATORY | 0.616 | 1.000 | 0.493 | 0.333, 0.333, 0.333, 0.333, 1.000 |
| mmr:query | EXPLORATORY | 0.481 | 0.667 | 0.210 | 0.000, 0.000, 0.333, 0.333, 0.667 |

**bm25:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 1808.02474 | Multi-Label Zero-Shot Learning with Transfer-Aware Label Embedding Pro | 1/1/2 | 0.451 | 0.562 | 0.423 | 0.390 |
| 2 | 2306.03288 | Deep Learning From Crowdsourced Labels: Coupled Cross-entropy Minimiza | 1/0/0 | 0.463 | 0.343 | 0.332 | 0.302 |
| 3 | 2301.06013 | Rethinking Precision of Pseudo Label: Test-Time Adaptation via Complem | 0/0/0 | 0.503 | 0.380 | 0.418 | 0.360 |
| 4 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighbor-Labelin | 0/0/0 | 0.528 | 0.364 | 0.397 | 0.405 |
| 5 | 2307.12226 | Geometry-Aware Adaptation for Pretrained Models | 1/1/2 | 0.503 | 0.490 | 0.474 | 0.470 |

**dense:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighbor-Labelin | 0/0/0 | 0.528 | 0.364 | 0.397 | 0.405 |
| 2 | 2301.06013 | Rethinking Precision of Pseudo Label: Test-Time Adaptation via Complem | 0/0/0 | 0.503 | 0.380 | 0.418 | 0.360 |
| 3 | 2307.12226 | Geometry-Aware Adaptation for Pretrained Models | 1/1/2 | 0.503 | 0.490 | 0.474 | 0.470 |
| 4 | 2306.03288 | Deep Learning From Crowdsourced Labels: Coupled Cross-entropy Minimiza | 1/0/0 | 0.463 | 0.343 | 0.332 | 0.302 |
| 5 | 1808.02474 | Multi-Label Zero-Shot Learning with Transfer-Aware Label Embedding Pro | 1/1/2 | 0.451 | 0.562 | 0.423 | 0.390 |

**dense:query+facets** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2003.12060 | Negative Margin Matters: Understanding Margin in Few-shot Classificati | 2/2/2 | 0.381 | 0.646 | 0.544 | 0.347 |
| 2 | 1808.02474 | Multi-Label Zero-Shot Learning with Transfer-Aware Label Embedding Pro | 1/1/2 | 0.451 | 0.562 | 0.423 | 0.390 |
| 3 | 1703.05175 | Prototypical Networks for Few-shot Learning | 2/2/2 | 0.363 | 0.644 | 0.397 | 0.443 |
| 4 | 2307.12226 | Geometry-Aware Adaptation for Pretrained Models | 1/1/2 | 0.503 | 0.490 | 0.474 | 0.470 |
| 5 | 2206.02029 | Guided Deep Metric Learning | 1/1/0 | 0.383 | 0.367 | 0.570 | 0.361 |

**fusion:given** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2307.12226 | Geometry-Aware Adaptation for Pretrained Models | 1/1/2 | 0.503 | 0.490 | 0.474 | 0.470 |
| 2 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighbor-Labelin | 0/0/0 | 0.528 | 0.364 | 0.397 | 0.405 |
| 3 | 1808.02474 | Multi-Label Zero-Shot Learning with Transfer-Aware Label Embedding Pro | 1/1/2 | 0.451 | 0.562 | 0.423 | 0.390 |
| 4 | 2003.12060 | Negative Margin Matters: Understanding Margin in Few-shot Classificati | 2/2/2 | 0.381 | 0.646 | 0.544 | 0.347 |
| 5 | 2301.06013 | Rethinking Precision of Pseudo Label: Test-Time Adaptation via Complem | 0/0/0 | 0.503 | 0.380 | 0.418 | 0.360 |

**xquad:given** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2307.12226 | Geometry-Aware Adaptation for Pretrained Models | 1/1/2 | 0.503 | 0.490 | 0.474 | 0.470 |
| 2 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighbor-Labelin | 0/0/0 | 0.528 | 0.364 | 0.397 | 0.405 |
| 3 | 2301.06013 | Rethinking Precision of Pseudo Label: Test-Time Adaptation via Complem | 0/0/0 | 0.503 | 0.380 | 0.418 | 0.360 |
| 4 | 1808.02474 | Multi-Label Zero-Shot Learning with Transfer-Aware Label Embedding Pro | 1/1/2 | 0.451 | 0.562 | 0.423 | 0.390 |
| 5 | 2003.12060 | Negative Margin Matters: Understanding Margin in Few-shot Classificati | 2/2/2 | 0.381 | 0.646 | 0.544 | 0.347 |

**mmr:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighbor-Labelin | 0/0/0 | 0.528 | 0.364 | 0.397 | 0.405 |
| 2 | 2309.04626 | Perceptual adjustment queries and an inverted measurement paradigm for | 0/1/0 | 0.358 | 0.265 | 0.596 | 0.316 |
| 3 | 1808.02474 | Multi-Label Zero-Shot Learning with Transfer-Aware Label Embedding Pro | 1/1/2 | 0.451 | 0.562 | 0.423 | 0.390 |
| 4 | 2306.03288 | Deep Learning From Crowdsourced Labels: Coupled Cross-entropy Minimiza | 1/0/0 | 0.463 | 0.343 | 0.332 | 0.302 |
| 5 | 2308.00199 | CBCL-PR: A Cognitively Inspired Model for Class-Incremental Learning i | 2/1/1 | 0.352 | 0.411 | 0.328 | 0.489 |

**xquad:given greedy trace (EXPLORATORY)**: estimated coverage = max clipped facet cosine among selected; actual = facets with a grade-2 paper among selected.

| Step | Selected | Grades | Score | Est. coverage after (F1, F2, F3) | Actual grade-2 facets after | Runner-up (grades, score) |
| ---: | --- | :---: | ---: | --- | --- | --- |
| 1 | 2307.12226 | 1/1/2 | 0.4907 | (0.49, 0.474, 0.47) | F3 | 2307.04033 (0/0/0, 0.4586) |
| 2 | 2307.04033 | 0/0/0 | 0.3657 | (0.49, 0.474, 0.47) | F3 | 2301.06013 (0/0/0, 0.3525) |
| 3 | 2301.06013 | 0/0/0 | 0.3525 | (0.49, 0.474, 0.47) | F3 | 1808.02474 (1/1/2, 0.3445) |
| 4 | 1808.02474 | 1/1/2 | 0.3445 | (0.562, 0.474, 0.47) | F3 | 2003.12060 (2/2/2, 0.3236) |
| 5 | 2003.12060 | 2/2/2 | 0.3159 | (0.646, 0.544, 0.47) | F1, F2, F3 | 2306.03288 (1/0/0, 0.3125) |

**mmr:query greedy trace (EXPLORATORY)**

| Step | Selected | Grades | Score | Max sim to earlier pick | Most similar earlier pick |
| ---: | --- | :---: | ---: | ---: | --- |
| 1 | 2307.04033 | 0/0/0 | 0.2642 | 0.000 | — |
| 2 | 2309.04626 | 0/1/0 | 0.0135 | 0.331 | 2307.04033 |
| 3 | 1808.02474 | 1/1/2 | -0.0056 | 0.462 | 2307.04033 |
| 4 | 2306.03288 | 1/0/0 | -0.0125 | 0.488 | 2307.04033 |
| 5 | 2308.00199 | 2/1/1 | -0.0267 | 0.405 | 1808.02474 |

## Q6: Gender bias in NLP: semantic similarity vs. genuine facet coverage

**Query.** How can gender bias in NLP be reduced?

- F1: Gender bias identification and measurement
- F2: Embedding debiasing algorithms
- F3: Evaluation of bias mitigation effectiveness

**Judged pool (post-hoc entropy, D21).** Grade-2 counts (F1, F2, F3) = (8, 3, 5); total 16; coverable facets 3; H/log2 3 = 0.932.

| Method | Label | nDCG@5 | S-recall@5 | α-nDCG@5 | Actual coverage S-recall@1..5 |
| --- | --- | ---: | ---: | ---: | --- |
| bm25:query | PRE-SPECIFIED | 1.000 | 1.000 | 0.856 | 1.000, 1.000, 1.000, 1.000, 1.000 |
| dense:query | PRE-SPECIFIED | 1.000 | 1.000 | 0.644 | 0.333, 0.667, 0.667, 0.667, 1.000 |
| dense:query+facets | PRE-SPECIFIED | 1.000 | 1.000 | 0.595 | 0.333, 0.333, 0.667, 1.000, 1.000 |
| fusion:given | PRE-SPECIFIED (main method) | 1.000 | 0.667 | 0.523 | 0.333, 0.667, 0.667, 0.667, 0.667 |
| xquad:given | EXPLORATORY | 1.000 | 0.667 | 0.528 | 0.333, 0.667, 0.667, 0.667, 0.667 |
| mmr:query | EXPLORATORY | 1.000 | 1.000 | 0.636 | 0.333, 0.667, 0.667, 0.667, 1.000 |

**bm25:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2009.05021 | Investigating Gender Bias in BERT | 2/2/2 | 0.680 | 0.525 | 0.383 | 0.304 |
| 2 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-t | 2/1/2 | 0.695 | 0.508 | 0.382 | 0.336 |
| 3 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2/0/1 | 0.691 | 0.569 | 0.426 | 0.356 |
| 4 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2/0/0 | 0.660 | 0.595 | 0.353 | 0.410 |
| 5 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2/1/0 | 0.723 | 0.599 | 0.414 | 0.400 |

**dense:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2/1/0 | 0.723 | 0.599 | 0.414 | 0.400 |
| 2 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2/1/2 | 0.714 | 0.558 | 0.380 | 0.423 |
| 3 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-t | 2/1/2 | 0.695 | 0.508 | 0.382 | 0.336 |
| 4 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2/0/1 | 0.691 | 0.569 | 0.426 | 0.356 |
| 5 | 2009.05021 | Investigating Gender Bias in BERT | 2/2/2 | 0.680 | 0.525 | 0.383 | 0.304 |

**dense:query+facets** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2/1/0 | 0.723 | 0.599 | 0.414 | 0.400 |
| 2 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2/0/1 | 0.691 | 0.569 | 0.426 | 0.356 |
| 3 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2/1/2 | 0.714 | 0.558 | 0.380 | 0.423 |
| 4 | 2009.05021 | Investigating Gender Bias in BERT | 2/2/2 | 0.680 | 0.525 | 0.383 | 0.304 |
| 5 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2/0/0 | 0.660 | 0.595 | 0.353 | 0.410 |

**fusion:given** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2/1/0 | 0.723 | 0.599 | 0.414 | 0.400 |
| 2 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2/1/2 | 0.714 | 0.558 | 0.380 | 0.423 |
| 3 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2/0/1 | 0.691 | 0.569 | 0.426 | 0.356 |
| 4 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2/0/0 | 0.660 | 0.595 | 0.353 | 0.410 |
| 5 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-t | 2/1/2 | 0.695 | 0.508 | 0.382 | 0.336 |

**xquad:given** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2/1/0 | 0.723 | 0.599 | 0.414 | 0.400 |
| 2 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2/1/2 | 0.714 | 0.558 | 0.380 | 0.423 |
| 3 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2/0/1 | 0.691 | 0.569 | 0.426 | 0.356 |
| 4 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-t | 2/1/2 | 0.695 | 0.508 | 0.382 | 0.336 |
| 5 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2/0/0 | 0.660 | 0.595 | 0.353 | 0.410 |

**mmr:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2/1/0 | 0.723 | 0.599 | 0.414 | 0.400 |
| 2 | 2101.09688 | Stereotype and Skew: Quantifying Gender Bias in Pre-trained and Fine-t | 2/1/2 | 0.695 | 0.508 | 0.382 | 0.336 |
| 3 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pronouns | 2/0/0 | 0.660 | 0.595 | 0.353 | 0.410 |
| 4 | 2403.14409 | Locating and Mitigating Gender Bias in Large Language Models | 2/1/2 | 0.714 | 0.558 | 0.380 | 0.423 |
| 5 | 1909.06092 | A General Framework for Implicit and Explicit Debiasing of Distributio | 2/2/2 | 0.607 | 0.462 | 0.588 | 0.415 |

**xquad:given greedy trace (EXPLORATORY)**: estimated coverage = max clipped facet cosine among selected; actual = facets with a grade-2 paper among selected.

| Step | Selected | Grades | Score | Est. coverage after (F1, F2, F3) | Actual grade-2 facets after | Runner-up (grades, score) |
| ---: | --- | :---: | ---: | --- | --- | --- |
| 1 | 2005.06898 | 2/1/0 | 0.5968 | (0.599, 0.414, 0.4) | F1 | 2403.14409 (2/1/2, 0.584) |
| 2 | 2403.14409 | 2/1/2 | 0.4738 | (0.599, 0.414, 0.423) | F1, F3 | 2005.00614 (2/0/1, 0.4605) |
| 3 | 2005.00614 | 2/0/1 | 0.4591 | (0.599, 0.426, 0.423) | F1, F3 | 2101.09688 (2/1/2, 0.4508) |
| 4 | 2101.09688 | 2/1/2 | 0.4500 | (0.599, 0.426, 0.423) | F1, F3 | 1905.11684 (2/0/0, 0.4431) |
| 5 | 1905.11684 | 2/0/0 | 0.4431 | (0.599, 0.426, 0.423) | F1, F3 | 2009.05021 (2/2/2, 0.441) |

**mmr:query greedy trace (EXPLORATORY)**

| Step | Selected | Grades | Score | Max sim to earlier pick | Most similar earlier pick |
| ---: | --- | :---: | ---: | ---: | --- |
| 1 | 2005.06898 | 2/1/0 | 0.3613 | 0.000 | — |
| 2 | 2101.09688 | 2/1/2 | -0.0053 | 0.705 | 2005.06898 |
| 3 | 1905.11684 | 2/0/0 | -0.0279 | 0.716 | 2005.06898 |
| 4 | 2403.14409 | 2/1/2 | -0.0387 | 0.792 | 2101.09688 |
| 5 | 1909.06092 | 2/2/2 | -0.0472 | 0.701 | 2403.14409 |

## Q2: RAG improvement: why coverage-aware reranking loses S-recall against static fusion

**Query.** How can RAG systems be improved?

- F1: Retrieval and integration of external knowledge into generation
- F2: Detection and correction of unreliable retrieved evidence
- F3: Evaluation and diagnosis of RAG system quality

**Judged pool (post-hoc entropy, D21).** Grade-2 counts (F1, F2, F3) = (2, 1, 3); total 6; coverable facets 3; H/log2 3 = 0.921.

| Method | Label | nDCG@5 | S-recall@5 | α-nDCG@5 | Actual coverage S-recall@1..5 |
| --- | --- | ---: | ---: | ---: | --- |
| bm25:query | PRE-SPECIFIED | 0.934 | 1.000 | 0.759 | 0.333, 0.333, 1.000, 1.000, 1.000 |
| dense:query | PRE-SPECIFIED | 0.784 | 0.333 | 0.446 | 0.333, 0.333, 0.333, 0.333, 0.333 |
| dense:query+facets | PRE-SPECIFIED | 0.692 | 0.333 | 0.412 | 0.333, 0.333, 0.333, 0.333, 0.333 |
| fusion:given | PRE-SPECIFIED (main method) | 0.842 | 0.667 | 0.533 | 0.333, 0.333, 0.333, 0.333, 0.667 |
| xquad:given | EXPLORATORY | 0.784 | 0.333 | 0.446 | 0.333, 0.333, 0.333, 0.333, 0.333 |
| mmr:query | EXPLORATORY | 0.543 | 1.000 | 0.556 | 0.333, 0.333, 0.333, 0.333, 1.000 |

**bm25:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of Methods an | 0/0/2 | 0.295 | 0.504 | 0.387 | 0.249 |
| 2 | 2410.09584 | Toward General Instruction-Following Alignment for Retrieval-Augmented | 1/0/2 | 0.199 | 0.418 | 0.165 | 0.131 |
| 3 | 2504.08256 | RAG-VR: Leveraging Retrieval-Augmented Generation for 3D Question Answ | 2/2/0 | 0.083 | 0.417 | 0.130 | -0.001 |
| 4 | 2408.08067 | RAGChecker: A Fine-grained Framework for Diagnosing Retrieval-Augmente | 1/0/2 | 0.283 | 0.573 | 0.277 | 0.230 |
| 5 | 2508.08610 | Optimizing Retrieval-Augmented Generation (RAG) for Colloquial Cantone | 1/0/1 | 0.229 | 0.357 | 0.170 | 0.142 |

**dense:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of Methods an | 0/0/2 | 0.295 | 0.504 | 0.387 | 0.249 |
| 2 | 2408.08067 | RAGChecker: A Fine-grained Framework for Diagnosing Retrieval-Augmente | 1/0/2 | 0.283 | 0.573 | 0.277 | 0.230 |
| 3 | 2508.08610 | Optimizing Retrieval-Augmented Generation (RAG) for Colloquial Cantone | 1/0/1 | 0.229 | 0.357 | 0.170 | 0.142 |
| 4 | 2410.09584 | Toward General Instruction-Following Alignment for Retrieval-Augmented | 1/0/2 | 0.199 | 0.418 | 0.165 | 0.131 |
| 5 | 2308.06138 | Application of Artificial Neural Networks for Investigation of Pressur | 0/0/0 | 0.180 | -0.018 | 0.029 | 0.298 |

**dense:query+facets** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of Methods an | 0/0/2 | 0.295 | 0.504 | 0.387 | 0.249 |
| 2 | 2408.08067 | RAGChecker: A Fine-grained Framework for Diagnosing Retrieval-Augmente | 1/0/2 | 0.283 | 0.573 | 0.277 | 0.230 |
| 3 | 2307.02377 | Fraunhofer SIT at CheckThat! 2023: Tackling Classification Uncertainty | 0/0/0 | 0.154 | 0.197 | 0.484 | 0.127 |
| 4 | 2501.02842 | Foundations of GenIR | 1/0/0 | 0.152 | 0.578 | 0.283 | 0.008 |
| 5 | 2509.11687 | A Dynamic Knowledge Update-Driven Model with Large Language Models for | 1/1/0 | 0.034 | 0.299 | 0.490 | -0.021 |

**fusion:given** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of Methods an | 0/0/2 | 0.295 | 0.504 | 0.387 | 0.249 |
| 2 | 2408.08067 | RAGChecker: A Fine-grained Framework for Diagnosing Retrieval-Augmente | 1/0/2 | 0.283 | 0.573 | 0.277 | 0.230 |
| 3 | 2508.08610 | Optimizing Retrieval-Augmented Generation (RAG) for Colloquial Cantone | 1/0/1 | 0.229 | 0.357 | 0.170 | 0.142 |
| 4 | 2501.02842 | Foundations of GenIR | 1/0/0 | 0.152 | 0.578 | 0.283 | 0.008 |
| 5 | 2407.01219 | Searching for Best Practices in Retrieval-Augmented Generation | 2/0/1 | 0.178 | 0.542 | 0.203 | 0.042 |

**xquad:given** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of Methods an | 0/0/2 | 0.295 | 0.504 | 0.387 | 0.249 |
| 2 | 2408.08067 | RAGChecker: A Fine-grained Framework for Diagnosing Retrieval-Augmente | 1/0/2 | 0.283 | 0.573 | 0.277 | 0.230 |
| 3 | 2508.08610 | Optimizing Retrieval-Augmented Generation (RAG) for Colloquial Cantone | 1/0/1 | 0.229 | 0.357 | 0.170 | 0.142 |
| 4 | 2410.09584 | Toward General Instruction-Following Alignment for Retrieval-Augmented | 1/0/2 | 0.199 | 0.418 | 0.165 | 0.131 |
| 5 | 2307.02377 | Fraunhofer SIT at CheckThat! 2023: Tackling Classification Uncertainty | 0/0/0 | 0.154 | 0.197 | 0.484 | 0.127 |

**mmr:query** top 5

| Rank | arXiv | Title | Grades F1/F2/F3 | cos(q) | cos(F1) | cos(F2) | cos(F3) |
| ---: | --- | --- | :---: | ---: | ---: | ---: | ---: |
| 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of Methods an | 0/0/2 | 0.295 | 0.504 | 0.387 | 0.249 |
| 2 | 2308.06138 | Application of Artificial Neural Networks for Investigation of Pressur | 0/0/0 | 0.180 | -0.018 | 0.029 | 0.298 |
| 3 | 2307.02377 | Fraunhofer SIT at CheckThat! 2023: Tackling Classification Uncertainty | 0/0/0 | 0.154 | 0.197 | 0.484 | 0.127 |
| 4 | 2508.08610 | Optimizing Retrieval-Augmented Generation (RAG) for Colloquial Cantone | 1/0/1 | 0.229 | 0.357 | 0.170 | 0.142 |
| 5 | 2504.08256 | RAG-VR: Leveraging Retrieval-Augmented Generation for 3D Question Answ | 2/2/0 | 0.083 | 0.417 | 0.130 | -0.001 |

**xquad:given greedy trace (EXPLORATORY)**: estimated coverage = max clipped facet cosine among selected; actual = facets with a grade-2 paper among selected.

| Step | Selected | Grades | Score | Est. coverage after (F1, F2, F3) | Actual grade-2 facets after | Runner-up (grades, score) |
| ---: | --- | :---: | ---: | --- | --- | --- |
| 1 | 2504.20119 | 0/0/2 | 0.3374 | (0.504, 0.387, 0.249) | F3 | 2408.08067 (1/0/2, 0.3215) |
| 2 | 2408.08067 | 1/0/2 | 0.2460 | (0.573, 0.387, 0.249) | F3 | 2508.08610 (1/0/1, 0.1793) |
| 3 | 2508.08610 | 1/0/1 | 0.1753 | (0.573, 0.387, 0.249) | F3 | 2410.09584 (1/0/2, 0.1625) |
| 4 | 2410.09584 | 1/0/2 | 0.1625 | (0.573, 0.387, 0.249) | F3 | 2307.02377 (0/0/0, 0.1563) |
| 5 | 2307.02377 | 0/0/0 | 0.1563 | (0.573, 0.484, 0.249) | F3 | 2407.01219 (2/0/1, 0.1538) |

**mmr:query greedy trace (EXPLORATORY)**

| Step | Selected | Grades | Score | Max sim to earlier pick | Most similar earlier pick |
| ---: | --- | :---: | ---: | ---: | --- |
| 1 | 2504.20119 | 0/0/2 | 0.1474 | 0.000 | — |
| 2 | 2308.06138 | 0/0/0 | 0.0204 | 0.139 | 2504.20119 |
| 3 | 2307.02377 | 0/0/0 | -0.1099 | 0.373 | 2504.20119 |
| 4 | 2508.08610 | 1/0/1 | -0.1579 | 0.545 | 2504.20119 |
| 5 | 2504.08256 | 2/2/0 | -0.2029 | 0.489 | 2508.08610 |
