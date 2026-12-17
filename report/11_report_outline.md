# Recommended final report outline

The outline maps each section to its source material in `report/` and `results/`. Lengths assume an 8–10 page report; adjust them to the contract's page limit.

1. **Introduction** (0.5 p)
   - **Problem:** complex research queries have several aspects. A good top 5 should be relevant and cover the facets.
   - **Research questions:**
     - RQ1: does facet information help?
     - RQ2: is modeling facets separately better than adding facet text?
     - RQ3 (exploratory): does explicit coverage tracking help?
   - **Contributions:** a frozen test collection, an exact random baseline, a pre-specified ablation, and a negative exploratory result with a diagnosis.
2. **Related work** (0.5 p): diversification (MMR, xQuAD, PM2), subtopic metrics (S-recall, α-nDCG), BM25 and sentence embeddings. Sources: `09_references.md`.
3. **Test collection** (1 p): corpus construction and biases; queries and facets; pooling; blind annotation.
   - Annotation: manual, single annotator, no LLM assistance; no inter-annotator agreement (limitation).
   - Include the 22 uncertain rows.
   - Sources: `02_methodology.md` §1–4, `DATA.md`, `results/annotation_uncertainty.md`.
4. **Methods** (1 p): the seven rankers, each labeled pre-specified or exploratory, plus the xQuAD-inspired caveat. Source: `02_methodology.md` §5.
5. **Evaluation setup** (0.5 p): metrics (D7, D17), the exact random baseline, a reranking evaluation on shared judged pools, and pre-registration through commits and tags. Source: `02_methodology.md` §6–7.
6. **Results** (2 p)
   - 6.1 Overall: Table 1 and **Figure 1**. Source: `03_results_and_ablation.md`.
   - 6.2 Facet ablation: Table 2 and **Figure 3**.
   - 6.3 Relevance vs coverage: **Figure 7**. Source: `03_results_and_ablation.md` §3.
   - 6.4 Exploratory rerankers: Table 3. Figures 5 and 6 are supplementary.
7. **Analysis** (2 p)
   - 7.1 Facet entropy (post-hoc, prompted by feedback): **Figure 4**. Source: `05_entropy_analysis.md`.
   - 7.2 Three case studies (Q5, Q6, Q2). Figure 8 is supplementary. Source: `04_case_studies.md`.
   - 7.3 Failure cases. Source: `06_failure_cases.md`.
8. **Limitations** (0.5 p). Source: `07_limitations.md`.
9. **Conclusion and future work** (0.3 p).
10. **Reproducibility statement and references.** Sources: `08_reproducibility.md`, `09_references.md`.

**Figures for the main text:**
- Fig 1: overall results.
- Fig 3: ablation per query.
- Fig 4: facet entropy.
- Fig 7: relevance vs coverage.

**Supplementary figures:** Figs 2, 5, 6 and 8. Captions are in `report/figures/CAPTIONS.md`.

**Writing rules carried over from the project log:**
- Call fusion the *main pre-specified method*.
- Call xquad and MMR *exploratory extensions conceived after the ablation results*.
- Call entropy a *post-hoc analysis prompted by presentation feedback*.
- Never present a 10-query difference as significant.
