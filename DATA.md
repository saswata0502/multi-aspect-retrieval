# Corpus datasheet

**Content.** arXiv papers (title + abstract only) in cs.CL, cs.LG, cs.AI, cs.CV, stat.ML.
Fields: arxiv_id (version stripped), title, abstract, categories, primary_category, published, url, sources.
Exact counts and distributions: `results/corpus_stats.md`. Collection parameters: `config/collection_config.json`.
Integrity: `data/corpus_manifest.json` (SHA-256 of corpus and config, hits per search, fallback years used).

**Construction.**
1. Background: the 10 most recent submissions per category per month of 2023 (about 600). Topic-agnostic distractors.
2. Topical: one arXiv keyword search per facet (30 searches, top 25 by arXiv relevance, no date limit).
3. Seeds: the 18 papers from the progress-report example table (IDs verified in `data/seed_check.csv`).
4. Fallback: background for 2022, then 2024, only if fewer than 1,000 unique documents remain after dedup.
5. Dedup by version-stripped ID, then by normalized title (earliest version kept). Abstracts under 200 characters (e.g., withdrawn papers) removed.

**Known biases (report these).**
- *Lexical selection bias.* Most query-relevant papers enter through keyword searches written from facet text. Relevant papers that use different vocabulary are under-represented. This may favor lexical matching, which is relevant when interpreting BM25 results.
- *Temporal bias.* Distractors come from 2023 (plus fallback years), late-month submissions within each month. Topical papers span many years, ordered by arXiv's relevance ranking. Seeds are mostly 2014-2020 landmark papers. Older topics (e.g., Q5, Q6) may therefore have fewer near-miss distractors than LLM-era topics (Q1, Q2), which changes per-query difficulty.
- *Seed bias.* Seeds are hand-picked, known papers. They are guaranteed to be in the corpus, but they enter a judged pool only if retrieval surfaces them.
- *Category bias.* Five categories only; relevant work in cs.IR, cs.NE, cs.CY, etc. is included only if cross-listed.
- *Non-reproducible re-collection.* arXiv relevance ranking and versions change over time. The committed snapshot plus its hash is the reproducible artifact; re-running collection gives a similar but not identical corpus.

**Freeze rule.** After `git tag corpus-v1`, corpus.json is never edited or re-collected. The hash test enforces this.
