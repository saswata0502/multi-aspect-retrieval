"""EXPLORATORY greedy rerankers (D20), conceived after observing the D3 ablation results.

Pure functions: no file access. Inputs are candidate IDs and cosine scores only, so no
relevance information can reach them.

Max-coverage semantic reranking inspired by xQuAD (identifier xquad:given). It is NOT the
standard xQuAD algorithm: coverage is the max facet relevance among selected papers, not a
product of non-coverage probabilities.
    r_q(d) = max(0, cos(q, d)),  r_f(d) = max(0, cos(f, d))
    c_f(S) = max_{s in S} r_f(s),  c_f(empty) = 0
    score(d | S) = lam * r_q(d) + (1 - lam) * sum_f w_f * r_f(d) * (1 - c_f(S))      in [0, 1]

MMR (identifier mmr:query), facet-agnostic document diversity:
    sim(d, s) = max(0, cos(d, s))
    score(d | S) = lam * r_q(d) - (1 - lam) * max_{s in S} sim(d, s)   (0 if S empty)  in [-(1-lam), lam]
    Final MMR scores are not clipped.

Both: greedy, all scores recomputed after every selection; ties -> higher score (rounded to
12 decimals) first, then arXiv ID ascending.
"""
from __future__ import annotations

import math

TIE_DECIMALS = 12
COS_TOL = 1e-6


def validate_cosines(values: dict, name: str) -> None:
    for k, v in values.items():
        if not isinstance(v, (int, float)) or not math.isfinite(v):
            raise ValueError(f"{name}[{k}] is not a finite number: {v!r}")
        if not -1 - COS_TOL <= v <= 1 + COS_TOL:
            raise ValueError(f"{name}[{k}] = {v} outside cosine range [-1, 1]")


def clip01(v: float) -> float:
    return min(1.0, max(0.0, v))


def _check_params(lam: float, weights: list[float] | None = None) -> None:
    if not 0 <= lam <= 1:
        raise ValueError(f"lambda must be in [0, 1], got {lam}")
    if weights is not None:
        if any(w < 0 for w in weights) or not math.isclose(sum(weights), 1.0, abs_tol=1e-9):
            raise ValueError(f"facet weights must be non-negative and sum to 1, got {weights}")


def _pick(scores: dict[str, float]) -> str:
    return min(scores, key=lambda d: (-round(scores[d], TIE_DECIMALS), d))


def xquad_rerank(candidates: list[str], query_cos: dict[str, float], facet_cos: list[dict[str, float]],
                 lam: float = 0.5, weights: list[float] | None = None) -> tuple[list[str], list[dict]]:
    """Returns (ranking, trace). trace[i] = {"selected", "score", "coverage_before"} for step i."""
    weights = weights if weights is not None else [1 / len(facet_cos)] * len(facet_cos)
    _check_params(lam, weights)
    if len(weights) != len(facet_cos):
        raise ValueError("one weight per facet required")
    if len(set(candidates)) != len(candidates):
        raise ValueError("duplicate candidates")
    validate_cosines({d: query_cos[d] for d in candidates}, "query_cos")
    for i, fc in enumerate(facet_cos):
        validate_cosines({d: fc[d] for d in candidates}, f"facet_cos[{i}]")
    rq = {d: clip01(query_cos[d]) for d in candidates}
    rf = [{d: clip01(fc[d]) for d in candidates} for fc in facet_cos]

    coverage = [0.0] * len(facet_cos)
    remaining, ranking, trace = list(candidates), [], []
    while remaining:
        scores = {d: lam * rq[d] + (1 - lam) * sum(w * r[d] * (1 - c) for w, r, c in zip(weights, rf, coverage))
                  for d in remaining}
        best = _pick(scores)
        trace.append({"selected": best, "score": scores[best], "coverage_before": list(coverage),
                      "all_scores": scores})
        ranking.append(best)
        remaining.remove(best)
        coverage = [max(c, r[best]) for c, r in zip(coverage, rf)]
    return ranking, trace


def mmr_rerank(candidates: list[str], query_cos: dict[str, float], doc_cos: dict[str, dict[str, float]],
               lam: float = 0.5) -> tuple[list[str], list[dict]]:
    """Returns (ranking, trace). doc_cos[a][b] = cosine between papers a and b."""
    _check_params(lam)
    if len(set(candidates)) != len(candidates):
        raise ValueError("duplicate candidates")
    validate_cosines({d: query_cos[d] for d in candidates}, "query_cos")
    for a in candidates:
        validate_cosines({b: doc_cos[a][b] for b in candidates if b != a}, f"doc_cos[{a}]")
    rq = {d: clip01(query_cos[d]) for d in candidates}

    remaining, ranking, trace = list(candidates), [], []
    while remaining:
        scores = {d: lam * rq[d] - (1 - lam) * max((clip01(doc_cos[d][s]) for s in ranking), default=0.0)
                  for d in remaining}
        best = _pick(scores)
        trace.append({"selected": best, "score": scores[best], "all_scores": scores})
        ranking.append(best)
        remaining.remove(best)
    return ranking, trace


def clipped_fusion_scores(candidates, query_cos, facet_cos, lam=0.5, weights=None) -> dict[str, float]:
    """Fusion on clipped cosines: equals xquad_rerank's first-step scores by construction."""
    weights = weights if weights is not None else [1 / len(facet_cos)] * len(facet_cos)
    return {d: lam * clip01(query_cos[d]) + (1 - lam) * sum(w * clip01(f[d]) for w, f in zip(weights, facet_cos))
            for d in candidates}
