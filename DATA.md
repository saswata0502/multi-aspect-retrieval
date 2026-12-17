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

## Candidate pools and relevance judgments

**Pools (D5, D15, tag `pools-v1`).**
- **Sources:** five label-free retrieval sources per query: BM25(query), dense(query), dense(F1), dense(F2), dense(F3).
- **Construction:** deterministic round-robin, 15 candidates per query (10 core + 5 extension), 150 pairs in total.
- **Files:** `data/candidate_pool.json` holds alphabetically sorted ID lists. `data/pool_metadata.json` holds fill order, tranche, source ranks and the hashes of the inputs.
- **Enrichment:** the pools are relevance-enriched by design. They describe what the retrievers surface, not the corpus.

**Judgments (D4, D16, D18, tag `annotations-batch1-v1`).**
- **Blind sheets:** `data/annotation/batch1.csv` and `batch2.csv` have a seeded shuffle and anonymous IDs. No source, rank, score, provenance or seed status is shown. `key.json` maps IDs back to papers.
- **Grades:** 0/1/2 per facet, from title and abstract only, following `data/annotation/guide.md` (guidelines v1.2). When torn between grades, the lower grade is chosen and the row flagged `uncertain`.
- **Evaluated set:** `batch1_judged.csv`, 100 pairs (the core 10 per query), validated with `python -m src.validate_annotations data/annotation/batch1_judged.csv --final`. It is the primary evaluation set (D18). Batch2 (50 extension pairs) is not annotated.
- **Contents:** 22 rows are flagged uncertain (`results/annotation_uncertainty.md`). 68 of the 100 papers have at least one grade-2 facet. Grade-2 counts per facet and the facet entropy per query are in `results/facet_entropy.md`.
- **Annotation process:** manual relevance judgments by a single annotator (the project owner); no LLM was used to generate or assist with the final judgments (owner-confirmed 2026-12-17). No inter-annotator agreement was measured.

