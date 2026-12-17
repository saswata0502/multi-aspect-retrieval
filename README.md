# Evaluating Multi-Aspect Retrieval for Complex AI/ML Research Queries

CS6200 Information Retrieval final project. The question: does explicit facet information help rank papers that cover several aspects of a complex research query? Each of the 10 queries has 3 facets. The comparison covers lexical, dense, facet-aware and diversity-oriented rankers on a frozen 1,364-paper arXiv corpus with 100 blind-judged query–paper pairs.

## Main results (mean over 10 queries, k = 5)

| Method | Status | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | --- | ---: | ---: | ---: |
| Random (exact expectation) | pre-specified baseline | 0.784 | 0.895 | 0.661 |
| BM25 | pre-specified | 0.836 | 0.817 | 0.643 |
| Dense: query only | pre-specified (ablation arm 1) | 0.823 | 0.817 | 0.669 |
| Dense: query + facets, concatenated | pre-specified (arm 2) | **0.934** | **0.933** | **0.837** |
| Static facet fusion (main method) | pre-specified (arm 3) | 0.887 | 0.883 | 0.746 |
| Coverage-aware reranking (xQuAD-inspired) | exploratory | 0.859 | 0.850 | 0.723 |
| MMR | exploratory | 0.751 | 0.883 | 0.625 |

Sources: `results/eval_baselines.md` (pre-specified methods) and `results/eval_exploratory.md` (all seven).
- **Pre-specified** methods were fixed before their first evaluation.
- **Exploratory** methods were designed after the ablation results were seen.

With 10 queries the differences are descriptive; no significance test is claimed.

## Repository layout

```
config/       collection, retrieval, evaluation, method (main) and exploratory configs
data/         corpus.json (frozen), queries.json, candidate_pool.json, runs/, annotation/
src/          pipeline code (see below)
tests/        pytest suite: metrics, leakage guards, reproducibility, analyses
results/      machine-readable (.json) and human-readable (.md) outputs
report/       report preparation materials and figures
PROJECT_LOG.md   dated decision log (D1-D21), milestone tracker, change log
DATA.md          corpus datasheet, pools and annotation
```

| Stage | Module | Output |
| --- | --- | --- |
| 1 Corpus | `src/collect_papers.py`, `src/corpus_stats.py` | `data/corpus.json`, `results/corpus_stats.md` |
| 2 Retrieval and pools | `src/bm25_retrieval.py`, `src/semantic_retrieval.py`, `src/pool_candidates.py`, `src/annotation_sheet.py` | `data/runs/`, `data/candidate_pool.json`, blind sheets |
| 2 Annotation checks | `src/validate_annotations.py`, `src/compare_annotations.py` | — |
| 3 Evaluation | `src/metrics.py`, `src/score_pools.py`, `src/evaluate.py` | `results/eval_baselines.*` |
| 3 Exploratory | `src/greedy_rerank.py`, `src/doc_similarity.py`, `src/evaluate_exploratory.py` | `results/eval_exploratory.*` |
| 4 Report analyses | `src/facet_entropy.py` (post-hoc), `src/report_analysis.py`, `src/make_figures.py` | `results/facet_entropy.*`, `results/ablation.*`, `results/case_studies.*`, `results/failure_cases.*`, `report/figures/` |

## Reproduce

```bash
pip install -r requirements-lock.txt
export HF_HUB_OFFLINE=1          # model loads from the local Hugging Face cache (pinned revision)
python -m src.score_pools && python -m src.doc_similarity
python -m src.evaluate && python -m src.evaluate_exploratory
python -m src.facet_entropy && python -m src.report_analysis && python -m src.make_figures
python -m pytest -q
```

Details, frozen artifacts and verification: `report/08_reproducibility.md`.

## Integrity rules

- **What ranking code may read:** query text, facet text, and paper title + abstract. Static tests bar it from judgments, narratives, guidelines and provenance.
- **Shared candidates:** every method ranks the same judged candidates (reranking evaluation, not open retrieval).
- **Frozen inputs:** the corpus, pools and judgments are frozen and tagged.
- **Parameters:** fixed before evaluation, never tuned on judgments.
- **Labels:** exploratory and post-hoc analyses are labeled wherever they appear.
