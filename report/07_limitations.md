# Limitations and future work

Each limitation points to the file that supports it.

## Limitations

1. **Few queries.** There are 10 queries with 3 facets each. Per-query wins/ties/losses and Spearman correlations are descriptive. No result is claimed to be statistically significant, and no significance test was run.
2. **Few judged candidates.** Each query has 10 judged papers (batch1, D18), giving 100 pairs. The 50 extension pairs (batch2) are not annotated. Batch1 is fixed as the primary evaluation set whatever the results (`PROJECT_LOG.md` D18).
3. **Relevance-enriched pools.** The pools come from five retrieval sources, three of them facet-specific (D5). In 68 of the 100 judged papers at least one facet is grade 2. The exact random baseline therefore reaches S-recall 0.895, which compresses the differences between methods. In Q4 every judged paper has max grade 2, so every ranking scores nDCG 1.0 (`03_results_and_ablation.md` §3).
4. **Reranking of shared judged candidates, not full-corpus retrieval.** Every method reranks the same judged set. The results say nothing about recall from the full 1,364-paper corpus, nor about papers no pooling source retrieved. The greedy methods rerank only the judged set (D20).
5. **How the corpus was built, and its biases.** Topical papers entered through keyword rules written from the facet text, which creates a lexical selection bias. Distractors come from 2023 only. The seeds are hand-picked landmark papers. Only five arXiv categories are included (`DATA.md`, *Known biases*).
6. **Facets were defined by hand.** The facets come verbatim from the progress report. They overlap in places, notably Q5, Q7, Q8 and Q10 (D6). Other facet definitions could give different coverage results.
7. **Equal facet weights.** Fusion and coverage-aware reranking weight the facets 1/3 each. The pools' substantive relevance is not evenly spread in every query (normalized entropy 0.512–0.989, `05_entropy_analysis.md`), and the facets may not matter equally to users.
8. **Judgments from title and abstract only.** Contributions or evaluations described only in the full text are invisible to the judgments. The guidelines cap such cases at grade 1, which may understate relevance.
9. **Cosine similarity is a weak facet-relevance signal.**
   - **How well it separates grade-2 papers:** the mean within-query AUC is 0.722, and 7 of 29 facets are below 0.6 (`06_failure_cases.md` §1).
   - **Who is affected:** this weakens static fusion and coverage-aware reranking alike.
   - **Model limits:** the embedding model is general-purpose (all-mpnet-base-v2), not trained for science. 85 of 1,364 abstracts (6.2%) are truncated at 384 tokens (D14).
10. **The annotation process. PENDING OWNER CONFIRMATION.** The repository records:
    - `PROJECT_LOG.md` describes batch1 as "manual annotation completed" on 2026-12-02.
    - The freezing commit (`3cb48cf`) is dated 2026-12-07 and says "verified".
    - `src/compare_annotations.py` exists to compare against a reference annotation, e.g. model judgments, but no reference annotation or agreement result is in the repository.

    Until the owner confirms it, this report makes no claim about LLM assistance, manual verification, or the reason for the date gap. If an LLM was involved, the final report must say how, and discuss possible bias: grades shaped by the model's reading of the abstracts, and possible agreement with the embedding-based methods' notion of relevance.
11. **No independent agreement between annotators.** A single annotator judged all 100 pairs (to be confirmed). No inter-annotator agreement was measured, so the reliability of the grades is unknown. That matters especially for the facet boundaries the guidelines flag as hard.
12. **Uncertain judgments.** 22 of 100 rows are flagged uncertain: Q1 4, Q2 2, Q3 2, Q4 1, Q5 2, Q6 3, Q7 1, Q8 3, Q9 2, Q10 2 (`results/annotation_uncertainty.md`). The guideline settles doubt by choosing the lower grade, so grades can only be understated. The frozen judgments were not changed, and no sensitivity rerun was done.
13. **Exploratory and post-hoc analyses.**
    - Coverage-aware reranking and MMR were designed *after* the ablation results (D20).
    - The entropy analysis and the failure diagnostics were added after all experiments (D21).
    - Their parameters were fixed before they were run and never tuned. Their conclusions are still exploratory.
    - The coverage-aware method is xQuAD-inspired, not standard xQuAD.
14. **The diagnostics use the test judgments.** The AUC, trace and failure analyses read the judgments to explain results. They were never used to change a method, but they are not independent evidence.

## Future work (none of this was done here)

- **Batch2:** annotate the 50 extension pairs, if time allows. Report it as a disclosed post-hoc secondary analysis (D18). It would deepen the pools and reduce ceiling effects.
- **A second annotator:** have someone else judge a subset, then measure agreement with `src/compare_annotations.py`.
- **Better facet relevance:** use a dedicated signal, such as a cross-encoder or a supervised facet classifier, in place of raw cosine. Then retest coverage-aware reranking, including the standard xQuAD and PM2 formulations.
- **Facet weights:** estimate them, or check whether proportional coverage (PM2) suits pools with uneven facet distributions better.
- **Full-corpus evaluation:** evaluate on the whole corpus with deeper pooling, and use more queries so significance tests are possible.
