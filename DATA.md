# Corpus datasheet

**Source.** Cornell University, _arXiv Dataset_ (Kaggle: `Cornell-University/arxiv`), file
`arxiv-metadata-oai-snapshot.json`, snapshot dated 2026-11-28, downloaded 2026-12-01,
SHA-256 `8fd37cc97390245b1f1c9738a751ab2e4ecfb73a68dca48b7271ee95c3e930ea`.
The live arXiv API was abandoned after it returned HTTP 403 from our network. The snapshot is also
more reproducible: the same file and config rebuild a byte-identical corpus, and the hash is checked on every run.

**Content.** Title + abstract of papers listed in cs.CL, cs.LG, cs.AI, cs.CV or stat.ML.
Fields in `data/corpus.json` (the only file ranking code reads): arxiv_id, title (official arXiv title),
abstract, categories, primary_category (first listed category), published (date of version 1), url.
Provenance (which strata produced each paper) is stored separately in `data/corpus_provenance.json`.
Counts: `results/corpus_stats.md`. Integrity: `data/corpus_manifest.json` (hashes of snapshot, config, corpus, provenance).

**Construction.**

1. Background: seeded random sample of 10 papers per category per month (by v1 date) of 2023 (about 600). Topic-agnostic distractors.
2. Topical: for each of the 30 facets, a keyword rule (AND of OR-clauses, whole words, optional prefix) over normalized title + abstract; seeded random sample of 25 among all matching papers, any year. Match counts before sampling are in the manifest.
3. Seeds: the 18 papers from the progress-report example table, by the exact arXiv IDs linked in the report. The build stops if a seed's snapshot title differs from its official title in the config (`data/seed_check.csv`).
4. Fallback: background for 2022, then 2024, only if fewer than 1,000 unique documents remain after dedup.
5. Dedup by arXiv ID, then by normalized title (earliest version kept). Abstracts under 200 characters (e.g., withdrawn papers) removed.

Seeded sampling keeps the papers with the smallest sha256(seed | stratum | id): deterministic,
independent of file order, and free of any relevance ranking.

**Known biases (report these).**

- _Lexical selection bias._ Query-relevant papers enter through keyword rules written from facet text; relevant papers using other vocabulary are under-represented. Interpret BM25 results with this in mind.
- _Temporal bias._ Distractors come from 2023 (plus fallback years). Topical papers are sampled uniformly among matches, so they follow arXiv's growth curve (mostly recent years). Seeds are mostly 2014–2020 landmark papers. Older topics (e.g., Q5, Q6) may face fewer plausible near-miss distractors than LLM-era topics (Q1, Q2).
- _Sampling breadth._ Broad rules (e.g., "continual learning") match thousands of papers and the 25 sampled ones are random among them, so some topical papers mention a facet only in passing. This is intended: retrieval and annotation, not collection, decide relevance.
- _Seed bias._ Seeds are hand-picked known papers. They are guaranteed to be in the corpus, but they enter judged pools only if retrieval surfaces them, and their preliminary judgments are never used as pipeline input.
- _Category bias._ Only five categories; work in cs.IR, cs.NE, cs.CY etc. appears only if cross-listed.

**Freeze rule.** After `git tag corpus-v1`, corpus.json is never edited or rebuilt. The hash test enforces this.
