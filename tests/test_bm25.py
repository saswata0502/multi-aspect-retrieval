import math

import pytest

from src.bm25_retrieval import BM25
from src.data_io import rank_scores


def test_matches_hand_calculation():
    """N=3, |d|=(2,3,1), avgdl=2, df(rag)=2 -> idf = ln(1 + 1.5/2.5) = ln(1.6).
    d0: tf=1, norm=1.5*(0.25+0.75*2/2)=1.5    -> ln(1.6) * 1*2.5/(1+1.5)      = ln(1.6) * 1.0
    d1: tf=2, norm=1.5*(0.25+0.75*3/2)=2.0625 -> ln(1.6) * 2*2.5/(2+2.0625)   = ln(1.6) * 1.230769
    d2: no 'rag' -> 0"""
    bm = BM25([["rag", "model"], ["rag", "rag", "eval"], ["vision"]], k1=1.5, b=0.75)
    s = bm.scores(["rag"])
    assert s[0] == pytest.approx(math.log(1.6) * 1.0)
    assert s[1] == pytest.approx(math.log(1.6) * 5 / 4.0625)
    assert s[2] == 0


def test_idf_always_positive():
    bm = BM25([["common"], ["common"], ["common", "rare"]])
    assert all(v > 0 for v in bm.idf.values())


def test_repeated_query_term_counts_twice():
    bm = BM25([["rag"], ["other"]])
    assert bm.scores(["rag", "rag"])[0] == pytest.approx(2 * bm.scores(["rag"])[0])


def test_ranking_ties_by_id_and_zero_scores_excluded():
    ranked = rank_scores(["b", "a", "c"], [1.0, 1.0, 0.0], positive_only=True)
    assert ranked == [("a", 1.0), ("b", 1.0)]