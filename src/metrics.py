"""Evaluation metrics (decision D7) and the exact expected scores of a random ranking (decision D2).

Judgments for one query: {arxiv_id: (g1, g2, g3)}, one grade 0/1/2 per facet.

  nDCG@k        gain(d) = max facet grade (linear gain 0/1/2), discount 1/log2(rank + 1),
                ideal = judged documents sorted by gain.
  S-recall@k    fraction of facets covered in the top k; a facet is covered by a document
                graded >= coverage threshold (2). Denominator = facets that at least one judged
                document covers (a facet nothing in the pool covers cannot be reached by any
                ranking; our own evaluation design decision, D17). Undefined (None) if no facet
                is coverable.
  alpha-nDCG@k  binary facet relevance (grade >= threshold); gain at rank r =
                sum_f rel(d_r, f) * (1 - alpha) ** (#earlier documents relevant to f);
                discount 1/log2(r + 1); ideal ranking built greedily (ties by arXiv ID).
                Undefined (None) if no facet is coverable.

Random baseline: the expectation over all permutations of the judged pool, in closed form
(no sampling):
  E[DCG@k]       = mean gain * sum_{r<=k} 1/log2(r+1)       (each rank holds a uniform random doc)
  E[covered f]   = 1 - C(n - m_f, k) / C(n, k)               (m_f documents cover facet f)
  E[alpha gain]  at rank r for facet f = (m_f / n) * E[(1-alpha)^X], X ~ Hypergeometric(n-1, m_f-1, r-1)
tests/test_metrics.py checks every closed form against brute-force enumeration of permutations.
"""
from __future__ import annotations

import math

Judgments = dict[str, tuple[int, ...]]


def discount(rank: int) -> float:
    return 1.0 / math.log2(rank + 1)


def _check(ranking: list[str], judgments: Judgments) -> None:
    unjudged = [d for d in ranking if d not in judgments]
    if unjudged:
        raise ValueError(f"ranking contains unjudged documents, e.g. {unjudged[:3]}")
    if len(set(ranking)) != len(ranking):
        raise ValueError("ranking contains duplicates")


def covered(grades: tuple[int, ...], threshold: int) -> list[bool]:
    return [g >= threshold for g in grades]


def coverable_facets(judgments: Judgments, threshold: int) -> list[int]:
    n_facets = len(next(iter(judgments.values())))
    return [f for f in range(n_facets) if any(g[f] >= threshold for g in judgments.values())]


# ------------------------------------------------------------------ nDCG
def dcg(gains: list[float]) -> float:
    return sum(g * discount(r) for r, g in enumerate(gains, start=1))


def ndcg_at_k(ranking: list[str], judgments: Judgments, k: int) -> float:
    _check(ranking, judgments)
    gain = {d: max(g) for d, g in judgments.items()}
    ideal = dcg(sorted(gain.values(), reverse=True)[:k])
    return dcg([gain[d] for d in ranking[:k]]) / ideal if ideal > 0 else 0.0


# ------------------------------------------------------------------ S-recall
def s_recall_at_k(ranking: list[str], judgments: Judgments, k: int, threshold: int = 2) -> float | None:
    _check(ranking, judgments)
    facets = coverable_facets(judgments, threshold)
    if not facets:
        return None
    hit = {f for d in ranking[:k] for f in facets if judgments[d][f] >= threshold}
    return len(hit) / len(facets)


# ------------------------------------------------------------------ alpha-nDCG
def alpha_dcg(ranking: list[str], judgments: Judgments, k: int, alpha: float, threshold: int) -> float:
    n_facets = len(next(iter(judgments.values())))
    seen = [0] * n_facets
    total = 0.0
    for r, d in enumerate(ranking[:k], start=1):
        rel = covered(judgments[d], threshold)
        total += discount(r) * sum((1 - alpha) ** seen[f] for f in range(n_facets) if rel[f])
        for f in range(n_facets):
            seen[f] += rel[f]
    return total


def greedy_ideal(judgments: Judgments, k: int, alpha: float, threshold: int) -> list[str]:
    """Standard greedy approximation of the ideal alpha-DCG ranking (exact ideal is NP-hard)."""
    n_facets = len(next(iter(judgments.values())))
    seen, chosen = [0] * n_facets, []
    remaining = sorted(judgments)
    for _ in range(min(k, len(remaining))):
        def marginal(d):
            rel = covered(judgments[d], threshold)
            return sum((1 - alpha) ** seen[f] for f in range(n_facets) if rel[f])
        best = min(remaining, key=lambda d: (-marginal(d), d))  # ties: smallest arXiv ID
        chosen.append(best)
        remaining.remove(best)
        for f, c in enumerate(covered(judgments[best], threshold)):
            seen[f] += c
    return chosen


def alpha_ndcg_at_k(ranking: list[str], judgments: Judgments, k: int, alpha: float = 0.5,
                    threshold: int = 2) -> float | None:
    _check(ranking, judgments)
    ideal = alpha_dcg(greedy_ideal(judgments, k, alpha, threshold), judgments, k, alpha, threshold)
    if ideal == 0:
        return None
    return alpha_dcg(ranking, judgments, k, alpha, threshold) / ideal


# ------------------------------------------------------------------ random baseline (exact expectations)
def expected_random_ndcg(judgments: Judgments, k: int) -> float:
    gains = [max(g) for g in judgments.values()]
    n = len(gains)
    ideal = dcg(sorted(gains, reverse=True)[:k])
    if ideal == 0:
        return 0.0
    mean_gain = sum(gains) / n
    return mean_gain * sum(discount(r) for r in range(1, min(k, n) + 1)) / ideal


def expected_random_s_recall(judgments: Judgments, k: int, threshold: int = 2) -> float | None:
    facets = coverable_facets(judgments, threshold)
    if not facets:
        return None
    n, kk = len(judgments), min(k, len(judgments))
    p_hit = [1 - math.comb(n - sum(g[f] >= threshold for g in judgments.values()), kk) / math.comb(n, kk)
             for f in facets]
    return sum(p_hit) / len(facets)


def _hypergeom_pmf(x: int, pop: int, succ: int, draws: int) -> float:
    if x < 0 or x > succ or draws - x > pop - succ or draws - x < 0:
        return 0.0
    return math.comb(succ, x) * math.comb(pop - succ, draws - x) / math.comb(pop, draws)


def expected_random_alpha_ndcg(judgments: Judgments, k: int, alpha: float = 0.5, threshold: int = 2) -> float | None:
    ideal = alpha_dcg(greedy_ideal(judgments, k, alpha, threshold), judgments, k, alpha, threshold)
    if ideal == 0:
        return None
    n = len(judgments)
    n_facets = len(next(iter(judgments.values())))
    total = 0.0
    for f in range(n_facets):
        m = sum(g[f] >= threshold for g in judgments.values())
        if m == 0:
            continue
        for r in range(1, min(k, n) + 1):
            e_decay = sum(_hypergeom_pmf(x, n - 1, m - 1, r - 1) * (1 - alpha) ** x for x in range(r))
            total += discount(r) * (m / n) * e_decay
    return total / ideal


def mean(values: list[float | None]) -> float | None:
    vals = [v for v in values if v is not None]
    return sum(vals) / len(vals) if vals else None

