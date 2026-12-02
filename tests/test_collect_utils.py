"""Offline tests: no network, no arxiv package needed."""
from src.collect_papers import base_id, clean_text, merge_records, month_windows, norm_title

ALLOWED = {"cs.CL", "cs.LG"}
LONG = "x" * 250


def rec(aid, title="T", cats=("cs.CL",), pub="2023-01-01", abstract=LONG):
    return {"arxiv_id": aid, "title": title, "abstract": abstract, "categories": list(cats),
            "primary_category": cats[0], "published": pub, "url": f"https://arxiv.org/abs/{aid}"}


def test_base_id_strips_version():
    assert base_id("1810.04805v2") == "1810.04805"
    assert base_id("cs/0112017v1") == "cs/0112017"
    assert base_id("2303.08896") == "2303.08896"


def test_clean_text_collapses_whitespace():
    assert clean_text("  Large\n  language\tmodels ") == "Large language models"
    assert clean_text(None) == ""


def test_norm_title():
    assert norm_title("BERT: Pre-training of Deep...") == norm_title("bert pretraining of deep")


def test_month_windows():
    w = month_windows(2024)
    assert len(w) == 12 and w[1] == ("202402010000", "202402292359")  # leap year


def test_same_id_from_two_searches_merges_sources():
    docs, drops = merge_records([("topic:Q1-F1", [rec("1")]), ("bg:cs.CL:202301", [rec("1")])], ALLOWED, 200)
    assert len(docs) == 1
    assert docs[0]["sources"] == ["bg:cs.CL:202301", "topic:Q1-F1"]
    assert not drops


def test_duplicate_title_keeps_earliest():
    docs, drops = merge_records([("s", [rec("2", "Same Title", pub="2023-05-01"),
                                        rec("1", "same title!", pub="2022-01-01")])], ALLOWED, 200)
    assert [d["arxiv_id"] for d in docs] == ["1"]
    assert drops["duplicate_title"] == 1


def test_filters_category_and_short_abstract():
    docs, drops = merge_records([("s", [rec("1", "a", cats=("physics.optics",)),
                                        rec("2", "b", abstract="withdrawn"),
                                        rec("3", "c")])], ALLOWED, 200)
    assert [d["arxiv_id"] for d in docs] == ["3"]
    assert drops["no_allowed_category"] == 1 and drops["short_or_withdrawn_abstract"] == 1


def test_output_sorted_and_deterministic():
    batches = [("s", [rec("3", "c"), rec("1", "a"), rec("2", "b")])]
    a, _ = merge_records(batches, ALLOWED, 200)
    b, _ = merge_records(list(reversed(batches)), ALLOWED, 200)
    assert [d["arxiv_id"] for d in a] == ["1", "2", "3"] and a == b


# ------------------------------------------------------------ plans + fallback
from src.collect_papers import background_plan, build_corpus, topical_plan  # noqa: E402


def test_background_plan_covers_every_category_month():
    plan = background_plan(["cs.CL", "cs.LG"], 2023, 10)
    assert len(plan) == 24
    assert plan[0] == ("bg:cs.CL:202301", "cat:cs.CL AND submittedDate:[202301010000 TO 202301312359]", 10, "submitted")


def test_topical_plan_restricts_categories():
    (tag, q, n, sort), = topical_plan({"Q1-F1": "abs:hallucination"}, ["cs.CL", "cs.LG"], 25)
    assert tag == "topic:Q1-F1" and sort == "relevance" and n == 25
    assert q == "(abs:hallucination) AND (cat:cs.CL OR cat:cs.LG)"


class FakeFetcher:
    """Returns distinct synthetic papers per query; background years are configurable."""

    def __init__(self, bg_docs_by_year):
        self.bg = bg_docs_by_year
        self.queries = []

    def search(self, query, max_results, sort):
        self.queries.append(query)
        if sort == "submitted":
            year = query.split("[")[1][:4]
            n = min(max_results, self.bg.get(year, 0))
        else:
            n = max_results
        key = query.replace(" ", "")
        return [rec(f"{key}-{i}", title=f"{key} {i}") for i in range(n)]

    def by_ids(self, ids):
        return [rec(i, title=f"seed {i}") for i in ids]


def cfg(target, fallback_years=(2022, 2024)):
    return {"allowed_categories": ["cs.CL"], "min_abstract_chars": 200, "min_corpus_size": target,
            "background": {"year": 2023, "per_category_per_month": 10},
            "fallback": {"background_years": list(fallback_years)},
            "topical": {"per_search": 5, "searches": {"Q1-F1": "abs:a", "Q1-F2": "abs:b"}},
            "seeds": {"ids": {"BERT": "1810.04805"}}}


def test_no_fallback_when_target_met():
    # 12 months x 10 + 2 x 5 topical + 1 seed = 131 docs
    res = build_corpus(cfg(target=100), FakeFetcher({"2023": 10}))
    assert len(res.docs) == 131 and res.fallback_years_used == []


def test_fallback_adds_years_in_order_until_target():
    # 2023 gives 12 x 3 = 36; + 11 = 47; 2022 adds 36 -> 83; 2024 adds 120 -> 203
    res = build_corpus(cfg(target=150), FakeFetcher({"2023": 3, "2022": 3, "2024": 10}))
    assert res.fallback_years_used == [2022, 2024]
    assert len(res.docs) == 203


def test_fallback_exhausted_returns_short_corpus():
    res = build_corpus(cfg(target=10_000), FakeFetcher({"2023": 1}))
    assert res.fallback_years_used == [2022, 2024] and len(res.docs) < 10_000


def test_seed_check_flags_missing_ids():
    class Missing(FakeFetcher):
        def by_ids(self, ids):
            return []
    res = build_corpus(cfg(target=1), Missing({"2023": 1}))
    assert res.seed_check == [{"label": "BERT", "arxiv_id": "1810.04805", "fetched_title": "NOT FOUND"}]
