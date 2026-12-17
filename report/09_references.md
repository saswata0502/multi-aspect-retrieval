# References and suggested citations

All entries were verified on 2026-12-17 against authoritative records: the publisher's Crossref deposit (ACM, Springer, Wiley, Emerald, ACL), the ACL Anthology, the arXiv API, the NeurIPS proceedings, the NIST TREC browser, the RLGM workshop page, the Lucene Javadoc and Hugging Face. DBLP blocked automated access, so no DBLP page was read directly. Notes flag common citation mistakes.

## Reference list (ACM style)

1. Jaime Carbonell and Jade Goldstein. 1998. The use of MMR, diversity-based reranking for reordering documents and producing summaries. In *Proceedings of the 21st Annual International ACM SIGIR Conference on Research and Development in Information Retrieval (SIGIR '98)*. ACM, 335–336. https://doi.org/10.1145/290941.291025
   - **Cite for:** MMR (our `mmr:query` baseline).
   - **Note:** "Maximal Marginal Relevance" is not the paper's title. The 2017 *SIGIR Forum* reprint is a reprint; cite the 1998 original.
2. Rodrygo L. T. Santos, Craig Macdonald, and Iadh Ounis. 2010. Exploiting query reformulations for web search result diversification. In *Proceedings of the 19th International Conference on World Wide Web (WWW '10)*. ACM, 881–890. https://doi.org/10.1145/1772690.1772780
   - **Cite for:** xQuAD, which inspired our coverage-aware reranker. Our method is **not** this algorithm.
3. Van Dang and W. Bruce Croft. 2012. Diversity by proportionality: an election-based approach to search result diversification. In *Proceedings of the 35th International ACM SIGIR Conference on Research and Development in Information Retrieval (SIGIR '12)*. ACM, 65–74. https://doi.org/10.1145/2348283.2348296
   - **Cite for:** PM2 (related work and future work, proportional aspect coverage).
4. ChengXiang Zhai, William W. Cohen, and John Lafferty. 2003. Beyond independent relevance: methods and evaluation metrics for subtopic retrieval. In *Proceedings of the 26th Annual International ACM SIGIR Conference on Research and Development in Information Retrieval (SIGIR '03)*. ACM, 10–17. https://doi.org/10.1145/860435.860440
   - **Cite for:** S-recall (subtopic recall).
   - **Note:** the 2015 *SIGIR Forum* reprint is not the original.
5. Charles L. A. Clarke, Maheedhar Kolla, Gordon V. Cormack, Olga Vechtomova, Azin Ashkan, Stefan Büttcher, and Ian MacKinnon. 2008. Novelty and diversity in information retrieval evaluation. In *Proceedings of the 31st Annual International ACM SIGIR Conference on Research and Development in Information Retrieval (SIGIR '08)*. ACM, 659–666. https://doi.org/10.1145/1390334.1390446
   - **Cite for:** α-nDCG.
   - **Note:** the paper has seven authors; list all of them.
6. Kalervo Järvelin and Jaana Kekäläinen. 2002. Cumulated gain-based evaluation of IR techniques. *ACM Transactions on Information Systems* 20, 4 (October 2002), 422–446. https://doi.org/10.1145/582415.582418
   - **Cite for:** nDCG.
   - **Note:** don't confuse it with the authors' SIGIR 2000 paper.
7. Stephen Robertson and Hugo Zaragoza. 2009. The Probabilistic Relevance Framework: BM25 and Beyond. *Foundations and Trends in Information Retrieval* 3, 4 (2009), 333–389. https://doi.org/10.1561/1500000019
   - **Cite for:** BM25.
   - **Note:** use vol. 3(4):333–389. The Crossref metadata for this DOI has the wrong volume and pages.
8. Chris Kamphuis, Arjen P. de Vries, Leonid Boytsov, and Jimmy Lin. 2020. Which BM25 Do You Mean? A Large-Scale Reproducibility Study of Scoring Variants. In *Advances in Information Retrieval (ECIR 2020), Part II*. LNCS 12036. Springer, 28–34. https://doi.org/10.1007/978-3-030-45442-5_4
   - **Cite for:** the Lucene IDF variant, together with ref. 15.
9. Martin F. Porter. 1980. An algorithm for suffix stripping. *Program* 14, 3 (1980), 130–137. https://doi.org/10.1108/eb046814
   - **Cite for:** the Porter stemmer used in BM25 preprocessing.
10. Nils Reimers and Iryna Gurevych. 2019. Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. In *Proceedings of EMNLP-IJCNLP 2019*. ACL, Hong Kong, China, 3982–3992. https://doi.org/10.18653/v1/D19-1410
    - **Cite for:** sentence embeddings and cosine retrieval.
    - **Note:** take the pages (3982–3992) from the ACL Anthology, not Crossref.
11. Kaitao Song, Xu Tan, Tao Qin, Jianfeng Lu, and Tie-Yan Liu. 2020. MPNet: Masked and Permuted Pre-training for Language Understanding. In *Advances in Neural Information Processing Systems 33 (NeurIPS 2020)*. Curran Associates, 16857–16867. https://proceedings.neurips.cc/paper/2020/hash/c3a690be93aa602ee2dc0ccab5b7b67e-Abstract.html
    - **Cite for:** the base model of all-mpnet-base-v2.
12. Claude E. Shannon. 1948. A Mathematical Theory of Communication. *Bell System Technical Journal* 27, 3 (July 1948), 379–423 and 27, 4 (October 1948), 623–656. https://doi.org/10.1002/j.1538-7305.1948.tb01338.x
    - **Cite for:** Shannon entropy (facet entropy analysis).
13. Colin B. Clement, Matthew Bierbaum, Kevin P. O'Keeffe, and Alexander A. Alemi. 2019. On the Use of ArXiv as a Dataset. ICLR 2019 Workshop on Representation Learning on Graphs and Manifolds (non-archival). arXiv:1905.00075.
    - **Cite for:** the arXiv metadata dataset behind the Kaggle snapshot.
    - **Note:** a workshop paper, not an ICLR main-conference paper.
14. Charles L. A. Clarke, Nick Craswell, and Ian Soboroff. 2009. Overview of the TREC 2009 Web Track. In *Proceedings of TREC 2009*. NIST Special Publication 500-278. https://trec.nist.gov/pubs/trec18/papers/WEB09.OVERVIEW.pdf
    - **Cite for:** the diversity task with subtopic-structured topics, evaluated with α-nDCG and intent-aware precision.
    - **Do not cite it for the S-recall denominator.** The extracted text of the overview did not show an explicit rule for leaving out subtopics that have no relevant documents, so that choice is documented as our own design decision (D17).
15. Apache Lucene. `BM25Similarity` Javadoc (9.9.0). https://lucene.apache.org/core/9_9_0/core/org/apache/lucene/search/similarities/BM25Similarity.html
    - **Cite for:** idf = log(1 + (N − df + 0.5)/(df + 0.5)), as documented there.
16. Sentence-Transformers. all-mpnet-base-v2 (model card). Hugging Face. https://huggingface.co/sentence-transformers/all-mpnet-base-v2 (accessed 2026-12-17).
    - **Cite for:** the embedding model. The repository pins revision e8c3b32edf5434bc2275fc9bab85f82640a19130.
17. Cornell University. arXiv Dataset (Kaggle: Cornell-University/arxiv), file `arxiv-metadata-oai-snapshot.json`, snapshot dated 2026-11-28, downloaded 2026-12-01.
    - **Cite for:** the corpus source.
    - **Note:** cite it as a dataset. The SHA-256 is recorded in `DATA.md`.

## Where each reference belongs

| Report section | References |
| --- | --- |
| Related work: diversification | 1, 2, 3, 14 |
| Evaluation metrics | 4, 5, 6, 14 (diversity evaluation context only; D17's denominator is our own choice) |
| Retrieval methods | 7, 8, 9, 15 (BM25); 10, 11, 16 (dense) |
| Data | 13, 17 |
| Facet entropy (post-hoc) | 12 |

## Wording to use

- "Our coverage-aware reranker is **inspired by xQuAD** [2]. It is not the standard xQuAD algorithm. It uses embedding cosines as facet relevance, max-based coverage, equal facet weights, and reranks only the judged candidate set."
- "We report S-recall over the facets covered by at least one judged paper in the query's pool. This is our own evaluation design decision: a facet with no substantively relevant judged paper cannot be covered by any ranking of the pool. For Q7 the denominator is therefore 2."
  - Do not attribute this choice to TREC [14]; its overview text did not explicitly support it.
