# Failure-case evidence (POST-HOC diagnostics, all 10 queries)

> Computed systematically over every query, not hand-picked. xquad:given and mmr:query are EXPLORATORY (D20). xquad:given is **max-coverage semantic reranking inspired by xQuAD**, not the standard xQuAD algorithm (coverage is the max clipped facet cosine of selected papers, not a product of non-coverage probabilities; facet relevance is an embedding cosine, not a retrieval probability).

## 1. Semantic similarity overestimating substantive facet coverage

Mean facet cosine by annotated grade (all 300 paper-facet judgments): grade 0 = 0.322 (n=102), grade 1 = 0.440 (n=79), grade 2 = 0.493 (n=119).

Within-query AUC of facet cosine for separating grade-2 papers from the rest: mean 0.722 over 29 facets with both classes; 7 facets below 0.6 (0.5 = no better than chance).

| Facet | AUC | # grade-2 |
| --- | ---: | ---: |
| Q1-F1 | 0.792 | 6 |
| Q1-F2 | 0.778 | 1 |
| Q1-F3 | 0.640 | 5 |
| Q2-F1 | 0.625 | 2 |
| Q2-F2 | 0.111 | 1 |
| Q2-F3 | 0.810 | 3 |
| Q3-F1 | 0.143 | 7 |
| Q3-F2 | 0.840 | 5 |
| Q3-F3 | 0.667 | 7 |
| Q4-F1 | 1.000 | 4 |
| Q4-F2 | 0.429 | 7 |
| Q4-F3 | 0.840 | 5 |
| Q5-F1 | 0.905 | 3 |
| Q5-F2 | 0.500 | 2 |
| Q5-F3 | 0.667 | 4 |
| Q6-F1 | 1.000 | 8 |
| Q6-F2 | 0.476 | 3 |
| Q6-F3 | 0.480 | 5 |
| Q7-F1 | 0.952 | 3 |
| Q7-F2 | n/a | 0 |
| Q7-F3 | 0.889 | 1 |
| Q8-F1 | 1.000 | 4 |
| Q8-F2 | 0.208 | 6 |
| Q8-F3 | 1.000 | 2 |
| Q9-F1 | 0.958 | 6 |
| Q9-F2 | 0.880 | 5 |
| Q9-F3 | 0.714 | 3 |
| Q10-F1 | 0.714 | 3 |
| Q10-F2 | 0.920 | 5 |
| Q10-F3 | 1.000 | 3 |

xquad:given top-5 picks graded **0** on a facet while having clipped cosine ≥ 0.35 to it (28 paper-facet cases; each raises that facet's estimated coverage to ≥ 0.35 without substantive coverage):

| Query | Facet | Step | arXiv | Title | Grades | cos(facet) |
| --- | --- | ---: | --- | --- | :---: | ---: |
| Q1 | F1 | 1 | 2404.06809 | Not All Contexts Are Equal: Teaching LLMs Credibility-aware  | 0/2/1 | 0.351 |
| Q1 | F2 | 3 | 2404.10774 | MiniCheck: Efficient Fact-Checking of LLMs on Grounding Docu | 2/0/2 | 0.502 |
| Q1 | F1 | 4 | 2307.02377 | Fraunhofer SIT at CheckThat! 2023: Tackling Classification U | 0/0/0 | 0.416 |
| Q1 | F3 | 4 | 2307.02377 | Fraunhofer SIT at CheckThat! 2023: Tackling Classification U | 0/0/0 | 0.583 |
| Q2 | F1 | 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of  | 0/0/2 | 0.504 |
| Q2 | F2 | 1 | 2504.20119 | Can LLMs Be Trusted for Evaluating RAG Systems? A Survey of  | 0/0/2 | 0.387 |
| Q2 | F2 | 5 | 2307.02377 | Fraunhofer SIT at CheckThat! 2023: Tackling Classification U | 0/0/0 | 0.484 |
| Q3 | F2 | 1 | 1911.07749 | On the computation of counterfactual explanations -- A surve | 2/0/0 | 0.382 |
| Q3 | F3 | 1 | 1911.07749 | On the computation of counterfactual explanations -- A surve | 2/0/0 | 0.460 |
| Q3 | F1 | 5 | 2306.10551 | Can predictive models be used for causal inference? | 0/0/0 | 0.584 |
| Q3 | F2 | 5 | 2306.10551 | Can predictive models be used for causal inference? | 0/0/0 | 0.512 |
| Q5 | F1 | 2 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighb | 0/0/0 | 0.364 |
| Q5 | F2 | 2 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighb | 0/0/0 | 0.397 |
| Q5 | F3 | 2 | 2307.04033 | Probabilistic Test-Time Generalization by Variational Neighb | 0/0/0 | 0.405 |
| Q5 | F1 | 3 | 2301.06013 | Rethinking Precision of Pseudo Label: Test-Time Adaptation v | 0/0/0 | 0.380 |
| Q5 | F2 | 3 | 2301.06013 | Rethinking Precision of Pseudo Label: Test-Time Adaptation v | 0/0/0 | 0.418 |
| Q5 | F3 | 3 | 2301.06013 | Rethinking Precision of Pseudo Label: Test-Time Adaptation v | 0/0/0 | 0.360 |
| Q6 | F3 | 1 | 2005.06898 | Mitigating Gender Bias in Machine Learning Data Sets | 2/1/0 | 0.400 |
| Q6 | F2 | 3 | 2005.00614 | Multi-Dimensional Gender Bias Classification | 2/0/1 | 0.426 |
| Q6 | F2 | 5 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pr | 2/0/0 | 0.353 |
| Q6 | F3 | 5 | 1905.11684 | On Measuring Gender Bias in Translation of Gender-neutral Pr | 2/0/0 | 0.410 |
| Q7 | F2 | 1 | 2406.05276 | VTrans: Accelerating Transformer Compression with Variationa | 2/0/1 | 0.414 |
| Q7 | F3 | 2 | 2304.10557 | An Introduction to Transformers | 0/0/0 | 0.433 |
| Q7 | F2 | 3 | 2108.04657 | Differentiable Subset Pruning of Transformer Heads | 2/0/1 | 0.460 |
| Q7 | F2 | 4 | 2412.16822 | Layer- and Timestep-Adaptive Differentiable Token Compressio | 1/0/1 | 0.398 |
| Q7 | F2 | 5 | 2402.11187 | LaCo: Large Language Model Pruning via Layer Collapse | 2/0/0 | 0.529 |
| Q8 | F1 | 5 | 1710.02298 | Rainbow: Combining Improvements in Deep Reinforcement Learni | 0/2/2 | 0.485 |
| Q10 | F2 | 3 | 2306.06251 | Design Principles for Model Generalization and Scalable AI I | 1/0/0 | 0.350 |

## 2. Premature suppression of under-covered facets

Facets that fusion:given covers (a grade-2 paper in its top 5) but xquad:given does not:

- **Q2 F1**: covered in fusion top 5 by 2407.01219; xquad ranks them {'2407.01219': 6} (facet cosines {'2407.01219': 0.541649}). xquad's estimated coverage of F1 before steps 1–5: [0.0, 0.504, 0.573, 0.573, 0.573].

## 3. Static fusion diluting specialised relevance

Papers graded 2 on exactly one facet that dense:query ranks in its top 5 but fusion:given does not:

- Q1 2511.08916 "HalluClean: A Unified Framework to Combat Hallucinations in LLMs" grades 2/0/1: dense rank 5 → fusion rank 7 (cos q 0.430; facet cos 0.524, 0.391, 0.366)
- Q2 2410.09584 "Toward General Instruction-Following Alignment for Retrieval-Augmented" grades 1/0/2: dense rank 4 → fusion rank 6 (cos q 0.199; facet cos 0.418, 0.165, 0.131)
- Q3 2301.11765 "ExplainableFold: Understanding AlphaFold Prediction with Explainable A" grades 2/1/1: dense rank 5 → fusion rank 7 (cos q 0.553; facet cos 0.492, 0.374, 0.360)

## 4. MMR displacing useful papers

[observed] Papers with a grade-2 facet in dense:query's top 5 that mmr:query pushes out of its top 5, with each paper's maximum cosine similarity to the papers MMR placed in its top 5. [inferred, not tested] That the similarity penalty is what displaced them: the MMR score also depends on query relevance, and no counterfactual run isolates the penalty.

- Q1 2511.08916 "HalluClean: A Unified Framework to Combat Hallucinations in " grades 2/0/1: dense rank 5 → MMR rank 6; max similarity 0.776 to 2404.10774 (grades 2/0/2); MMR top 5 instead includes 2607.10626 (2/1/2)
- Q2 2408.08067 "RAGChecker: A Fine-grained Framework for Diagnosing Retrieva" grades 1/0/2: dense rank 2 → MMR rank 7; max similarity 0.780 to 2504.20119 (grades 0/0/2); MMR top 5 instead includes 2307.02377 (0/0/0), 2504.08256 (2/2/0)
- Q2 2410.09584 "Toward General Instruction-Following Alignment for Retrieval" grades 1/0/2: dense rank 4 → MMR rank 6; max similarity 0.612 to 2508.08610 (grades 1/0/1); MMR top 5 instead includes 2307.02377 (0/0/0), 2504.08256 (2/2/0)
- Q3 1602.04938 ""Why Should I Trust You?": Explaining the Predictions of Any" grades 2/2/2: dense rank 3 → MMR rank 7; max similarity 0.791 to 2610.31015 (grades 1/1/2); MMR top 5 instead includes 2611.21159 (2/2/2), 2610.31015 (1/1/2)
- Q3 2301.11765 "ExplainableFold: Understanding AlphaFold Prediction with Exp" grades 2/1/1: dense rank 5 → MMR rank 6; max similarity 0.685 to 1911.07749 (grades 2/0/0); MMR top 5 instead includes 2611.21159 (2/2/2), 2610.31015 (1/1/2)
- Q4 2109.01945 "Utilizing Adversarial Targeted Attacks to Boost Adversarial " grades 1/2/1: dense rank 4 → MMR rank 7; max similarity 0.849 to 1706.06083 (grades 2/2/1); MMR top 5 instead includes 2305.17438 (1/2/1), 2304.09875 (0/0/2)
- Q4 2110.08042 "Adversarial Attacks on ML Defense Models Competition" grades 2/1/2: dense rank 5 → MMR rank 8; max similarity 0.869 to 1706.06083 (grades 2/2/1); MMR top 5 instead includes 2305.17438 (1/2/1), 2304.09875 (0/0/2)
- Q5 2307.12226 "Geometry-Aware Adaptation for Pretrained Models" grades 1/1/2: dense rank 3 → MMR rank 6; max similarity 0.673 to 1808.02474 (grades 1/1/2); MMR top 5 instead includes 2309.04626 (0/1/0), 2308.00199 (2/1/1)
- Q6 2005.00614 "Multi-Dimensional Gender Bias Classification" grades 2/0/1: dense rank 4 → MMR rank 6; max similarity 0.798 to 2005.06898 (grades 2/1/0); MMR top 5 instead includes 1905.11684 (2/0/0), 1909.06092 (2/2/2)
- Q6 2009.05021 "Investigating Gender Bias in BERT" grades 2/2/2: dense rank 5 → MMR rank 7; max similarity 0.797 to 2101.09688 (grades 2/1/2); MMR top 5 instead includes 1905.11684 (2/0/0), 1909.06092 (2/2/2)
- Q7 2108.04657 "Differentiable Subset Pruning of Transformer Heads" grades 2/0/1: dense rank 4 → MMR rank 6; max similarity 0.648 to 2406.05276 (grades 2/0/1); MMR top 5 instead includes 2410.08159 (0/0/0), 2205.01915 (0/1/0), 2512.22195 (0/0/1)
- Q7 2402.11187 "LaCo: Large Language Model Pruning via Layer Collapse" grades 2/0/0: dense rank 5 → MMR rank 8; max similarity 0.707 to 2406.05276 (grades 2/0/1); MMR top 5 instead includes 2410.08159 (0/0/0), 2205.01915 (0/1/0), 2512.22195 (0/0/1)
- Q8 2110.10017 "Neural Network Compatible Off-Policy Natural Actor-Critic Al" grades 2/2/1: dense rank 3 → MMR rank 9; max similarity 0.781 to 2306.05726 (grades 2/2/1); MMR top 5 instead includes 2107.05007 (1/1/0)
- Q9 2311.12489 "Multilingual Word Embeddings for Low-Resource Languages usin" grades 2/1/2: dense rank 3 → MMR rank 6; max similarity 0.670 to 2012.05958 (grades 2/2/1); MMR top 5 instead includes 2012.05958 (2/2/1), 2604.06253 (0/0/0), 2110.04504 (2/0/0)
- Q9 2205.12672 "Discovering Language-neutral Sub-networks in Multilingual La" grades 2/2/0: dense rank 4 → MMR rank 10; max similarity 0.784 to 2404.07982 (grades 2/2/2); MMR top 5 instead includes 2012.05958 (2/2/1), 2604.06253 (0/0/0), 2110.04504 (2/0/0)
- Q9 2207.05666 "Zero-shot Cross-lingual Transfer is Under-specified Optimiza" grades 1/2/0: dense rank 5 → MMR rank 7; max similarity 0.677 to 2012.05958 (grades 2/2/1); MMR top 5 instead includes 2012.05958 (2/2/1), 2604.06253 (0/0/0), 2110.04504 (2/0/0)
- Q10 1910.14481 "Continual Unsupervised Representation Learning" grades 0/2/2: dense rank 3 → MMR rank 8; max similarity 0.512 to 2108.10781 (grades 0/2/1); MMR top 5 instead includes 2308.13633 (1/1/0), 2108.10781 (0/2/1)
- Q10 2307.05747 "Integrating Curricula with Replays: Its Effects on Continual" grades 0/2/2: dense rank 4 → MMR rank 7; max similarity 0.491 to 2509.07945 (grades 0/1/1); MMR top 5 instead includes 2308.13633 (1/1/0), 2108.10781 (0/2/1)

## 5. Facet imbalance in the judged pools

| Query | Grade-2 counts | Coverable facets | H / log2 3 |
| --- | --- | ---: | ---: |
| Q1 | (6, 1, 5) | 3 | 0.836 |
| Q2 | (2, 1, 3) | 3 | 0.921 |
| Q3 | (7, 5, 7) | 3 | 0.989 |
| Q4 | (4, 7, 5) | 3 | 0.976 |
| Q5 | (3, 2, 4) | 3 | 0.966 |
| Q6 | (8, 3, 5) | 3 | 0.932 |
| Q7 | (3, 0, 1) | 2 | 0.512 |
| Q8 | (4, 6, 2) | 3 | 0.921 |
| Q9 | (6, 5, 3) | 3 | 0.966 |
| Q10 | (3, 5, 3) | 3 | 0.971 |

## 6. BM25 and broad or generic query terms

Query tokens after the shared preprocessing (Porter stemming, acronyms protected), their document frequency in the 1,364-paper corpus and Lucene IDF. Low IDF = generic.

| Query | Tokens (df, idf) | BM25 nDCG@5 | BM25 S-recall@5 | Random S-recall@5 |
| --- | --- | ---: | ---: | ---: |
| Q1 | llm (238, 1.75), factual (68, 2.99), reliabl (120, 2.43), improv (513, 0.98) | 0.830 | 0.667 | 0.832 |
| Q2 | rag (76, 2.88), system (289, 1.55), improv (513, 0.98) | 0.934 | 1.000 | 0.731 |
| Q3 | model (1029, 0.28), predict (244, 1.72), explain (94, 2.67) | 1.000 | 1.000 | 0.999 |
| Q4 | adversari (139, 2.28), robust (223, 1.81), improv (513, 0.98) | 1.000 | 0.667 | 0.991 |
| Q5 | model (1029, 0.28), learn (707, 0.66), limit (304, 1.50), label (149, 2.21) | 0.577 | 0.333 | 0.890 |
| Q6 | gender (74, 2.91), bia (116, 2.46), nlp (70, 2.96), reduc (211, 1.86) | 1.000 | 1.000 | 0.971 |
| Q7 | transform (208, 1.88), becom (90, 2.71), more (334, 1.41), effici (306, 1.49) | 0.362 | 0.500 | 0.708 |
| Q8 | reinforc (126, 2.38), learn (707, 0.66), improv (513, 0.98) | 0.808 | 1.000 | 0.918 |
| Q9 | multilingu (81, 2.82), understand (148, 2.22), improv (513, 0.98) | 1.000 | 1.000 | 0.971 |
| Q10 | model (1029, 0.28), adapt (232, 1.77), chang (75, 2.90), task (569, 0.87) | 0.850 | 1.000 | 0.943 |
