# Figure captions

`python -m src.make_figures` generates every figure from the committed results files. Each is saved as PNG (200 dpi) and PDF.

**Color code:**
- Blue: pre-specified methods.
- Orange (marked \*): exploratory methods.
- Gray dashed: the exact random expectation.

## Recommended for the main report

**Figure 1 — Overall results** (`fig1_overall_results`).
Mean nDCG@5, S-recall@5 and α-nDCG@5 over 10 queries for six rankers, with the exact random expectation as a dashed line. Every method ranks the same 10 judged papers per query. Concatenating the facet text with the query scores best on all three metrics. Random beats every method except concatenation on S-recall. \* = exploratory, designed after the ablation results. The x-axis starts at 0.5.

**Figure 3 — Facet ablation per query** (`fig3_ablation_per_query`).
Per-query differences between the pre-specified ablation arms: concatenation − query only, fusion − query only, and fusion − concatenation. Blue = the first method is better; red = worse; 0 = tie. Facet text helps over query-only, with the largest gains on Q5 and Q7. Static fusion did not outperform concatenation in this setup; Q2 is the exception.

**Figure 4 — Facet entropy of the judged pools (post-hoc)** (`fig4_facet_entropy`).
Left: grade-2 judgments per facet in each query's 10-paper judged pool. Right: normalized Shannon entropy H/log₂3 as a continuous value, with the grade ≥ 1 sensitivity value as a tick. The mean is 0.899. Q7 has no grade-2 paper for F2, so only two facets can be covered. The figure describes the judged pools, not the corpus or ranked-list coverage. The analysis was prompted by presentation feedback.

**Figure 7 — Relevance vs coverage** (`fig7_relevance_vs_coverage`).
Mean nDCG@5 (relevance) against mean S-recall@5 (facet coverage) for each method. Marker area ∝ α-nDCG@5. Dashed lines mark the exact random expectation. Only concatenation is above random on both axes. MMR ties fusion on coverage but has the lowest relevance.

## Supplementary

**Figure 2 — Per-query heatmap** (`fig2_per_query_heatmap`). Scores for each query and method on the three metrics. Q7's S-recall has denominator 2.

**Figure 5 — Coverage-aware reranking vs static fusion** (`fig5_xquad_vs_fusion`). Per-query difference, exploratory method minus fusion. There are no wins on nDCG or S-recall. The S-recall loss is in Q2.

**Figure 6 — Coverage at ranks 1–5** (`fig6_coverage_at_rank`). Mean actual facet coverage (S-recall@r) as r grows. Concatenation leads at every rank. Coverage-aware reranking gains fastest at r = 2, then stalls at r = 3–4.

**Figure 8 — Greedy traces for Q5, Q6, Q2** (`fig8_case_study_traces`). The coverage-aware method's estimated coverage per facet after each selection. A filled marker means the facet is actually covered (a grade-2 paper has been selected); hollow means it isn't. Estimated coverage of 0.40–0.57 builds up on facets that are never actually covered: Q6 F2 and F3 (F3 is covered only at step 2), Q2 F1 and F2, and Q5 F1 and F2 until step 5.
