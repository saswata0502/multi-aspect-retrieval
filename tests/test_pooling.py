import pytest

from src.pool_candidates import build_pools, rank_within_pool, round_robin


def test_round_robin_order_and_dedup():
    lists = [["a", "b", "c"], ["a", "d"], ["e", "b"]]
    # rank1: a, (a dup), e ; rank2: b, d, (b dup) ; rank3: c
    assert round_robin(lists, 10) == ["a", "e", "b", "d", "c"]


def test_stops_at_size():
    assert round_robin([["a", "b"], ["c", "d"]], 3) == ["a", "c", "b"]


def test_exhausted_lists_skipped_not_padded():
    assert round_robin([["a"], ["b", "c", "d"], []], 10) == ["a", "b", "c", "d"]


def test_short_pool_when_everything_exhausted():
    assert round_robin([["a"], ["a"]], 5) == ["a"]


def fake_runs():
    return {"bm25": {"rankings": {"Q1": [["a", 3.0], ["b", 2.0], ["c", 1.0]]}},
            "dense_query": {"rankings": {"Q1": [["d", 0.9], ["a", 0.8]]}},
            "dense_facets": {"rankings": {"Q1-F1": [["e", 0.7]], "Q1-F2": [["f", 0.7]], "Q1-F3": [["g", 0.7], ["h", 0.6]]}}}


ORDER = ["bm25:query", "dense:query", "dense:F1", "dense:F2", "dense:F3"]


def test_build_pools_tranches_and_neutral_order():
    pools, meta = build_pools([{"qid": "Q1"}], fake_runs(), ORDER, size=6, core_size=4)
    filled = [e["arxiv_id"] for e in meta["Q1"]]
    assert filled == ["a", "d", "e", "f", "g", "b"]
    assert pools["Q1"] == sorted(filled)                        # pool file carries no order
    assert [e["tranche"] for e in meta["Q1"]] == ["core"] * 4 + ["extension"] * 2
    assert meta["Q1"][0]["source_ranks"] == {"bm25:query": 1, "dense:query": 2}


def test_build_pools_deterministic():
    assert build_pools([{"qid": "Q1"}], fake_runs(), ORDER, 6, 4) == build_pools([{"qid": "Q1"}], fake_runs(), ORDER, 6, 4)


def test_rank_within_pool_exact_pool_only():
    pool = ["a", "b", "c"]
    assert rank_within_pool({"a": 0.1, "b": 0.9, "c": 0.5, "zzz": 99.0}, pool) == ["b", "c", "a"]


def test_rank_within_pool_requires_every_pooled_doc():
    with pytest.raises(ValueError):
        rank_within_pool({"a": 0.1, "b": 0.9}, ["a", "b", "c"])


def test_rank_within_pool_ties_by_id():
    assert rank_within_pool({"b": 1.0, "a": 1.0}, ["b", "a"]) == ["a", "b"]