"""Offline tests for corpus construction. No network and no real snapshot needed."""
import hashlib
import json
import random

from src.collect_papers import (SnapshotReader, assemble, base_id, check_seeds, clean_text, matches_rule,
                                merge_records, norm_title, normalize_for_match, select, split_provenance,
                                term_matches, to_record)

ALLOWED = {"cs.CL", "cs.LG"}
LONG = "x" * 250


def rec(aid, title="T", cats=("cs.CL",), pub="2023-01-15", abstract=LONG):
    return {"arxiv_id": aid, "title": title, "abstract": abstract, "categories": list(cats),
            "primary_category": cats[0], "published": pub, "url": f"https://arxiv.org/abs/{aid}"}


def raw(aid, title="A title", abstract=LONG, cats="cs.CL", created="Mon, 16 Jan 2023 19:18:42 GMT"):
    """A line in the Kaggle snapshot format."""
    return {"id": aid, "title": title, "abstract": "  " + abstract + "\n", "categories": cats,
            "versions": [{"version": "v1", "created": created}]}


# ------------------------------------------------------------ text helpers
def test_base_id_and_clean_text():
    assert base_id("1810.04805v2") == "1810.04805" and base_id("cs/0112017") == "cs/0112017"
    assert clean_text("  Large\n  language\tmodels ") == "Large language models" and clean_text(None) == ""


def test_norm_title():
    assert norm_title("BERT: Pre-training of Deep...") == norm_title("bert pretraining of deep")


def test_term_matching_whole_words_and_prefix():
    t = normalize_for_match("Retrieval-Augmented Generation detects Hallucinations in Transformers.")
    assert term_matches(t, "retrieval augmented generation")    # hyphen ignored
    assert term_matches(t, "retrieval-augmented")                # term normalized the same way
    assert term_matches(t, "detect*") and term_matches(t, "transformer*")
    assert not term_matches(t, "detect")                         # no implicit stemming
    assert not term_matches(t, "augment")                        # no partial words
    assert not term_matches(normalize_for_match("attentional"), "attention")


def test_rule_is_and_of_ors():
    t = normalize_for_match("we study noisy retrieval augmented models")
    assert matches_rule(t, [["retrieval augmented"], ["corrective", "noisy"]])
    assert not matches_rule(t, [["retrieval augmented"], ["corrective", "irrelevant"]])


# ------------------------------------------------------------ records + reader
def test_to_record_parses_kaggle_format():
    r = to_record(raw("2303.08896", title="Self\n  Check", cats="cs.CL cs.AI",
                      created="Wed, 15 Mar 2023 17:48:52 GMT"))
    assert r["title"] == "Self Check" and r["abstract"] == LONG
    assert r["categories"] == ["cs.CL", "cs.AI"] and r["primary_category"] == "cs.CL"
    assert r["published"] == "2023-03-15" and r["url"] == "https://arxiv.org/abs/2303.08896"


def test_reader_hashes_whole_file_and_prefilters(tmp_path):
    lines = [raw("1", cats="hep-ph"), raw("2", cats="cs.CL"), raw("3", cats="math.CO")]
    p = tmp_path / "snap.json"
    # compact separators, exactly like the real snapshot: {"id":"0704.0001",...}
    p.write_text("".join(json.dumps(x, separators=(",", ":")) + "\n" for x in lines))
    reader = SnapshotReader(p, ["cs.CL"], seed_ids=["3"])
    ids = [r["id"] for r in reader]
    assert ids == ["2", "3"]                                      # physics skipped; seed kept
    assert reader.sha256 == hashlib.sha256(p.read_bytes()).hexdigest() and reader.lines == 3


# ------------------------------------------------------------ selection
def cfg(target=1, per_month=2, per_search=2, fallback=(2022,)):
    return {"allowed_categories": ["cs.CL", "cs.LG"], "selection_seed": 7, "min_abstract_chars": 200,
            "min_corpus_size": target,
            "background": {"year": 2023, "per_category_per_month": per_month},
            "fallback": {"background_years": list(fallback)},
            "topical": {"per_search": per_search, "rules": {"Q1-F1": [["hallucination*"]]}},
            "seeds": {"papers": [{"label": "BERT", "arxiv_id": "1810.04805", "verified_from_report": True,
                                  "title": "BERT: Pre-training of Deep Bidirectional Transformers"}]}}


def test_background_caps_each_category_month():
    recs = [rec(f"a{i}", title=f"t{i}") for i in range(5)]           # 5 in cs.CL, Jan 2023
    batches, _ = select(recs, cfg(per_month=2))
    assert len(batches["bg:cs.CL:202301"]) == 2


def test_cross_listed_paper_eligible_for_both_categories():
    batches, _ = select([rec("a", cats=("cs.CL", "cs.LG"))], cfg())
    assert "bg:cs.CL:202301" in batches and "bg:cs.LG:202301" in batches


def test_disallowed_categories_and_other_years_ignored():
    batches, _ = select([rec("a", cats=("math.CO",)), rec("b", pub="2019-05-01")], cfg())
    assert not any(t.startswith("bg:") for t in batches)


def test_topical_matching_counts_and_sampling():
    recs = [rec(f"h{i}", title=f"Hallucinations study {i}", pub="2021-01-01") for i in range(6)]
    recs.append(rec("z", title="Unrelated", pub="2021-01-01"))
    batches, counts = select(recs, cfg(per_search=2))
    assert counts["topic:Q1-F1"] == 6 and len(batches["topic:Q1-F1"]) == 2


def test_selection_independent_of_file_order():
    recs = [rec(f"p{i}", title=f"hallucination {i}", pub=f"2023-0{1 + i % 9}-10") for i in range(40)]
    a, _ = select(recs, cfg())
    shuffled = recs[:]
    random.Random(0).shuffle(shuffled)
    b, _ = select(shuffled, cfg())
    assert a == b


def test_seed_captured_even_without_allowed_category():
    batches, _ = select([rec("1810.04805", cats=("hep-ph",))], cfg())
    assert [r["arxiv_id"] for r in batches["seed"]] == ["1810.04805"]


# ------------------------------------------------------------ merge + assembly
def test_merge_accumulates_sources_and_dedups_titles():
    docs, drops = merge_records([("topic:Q1-F1", [rec("1"), rec("2", "t", pub="2024-01-01")]),
                                 ("bg:cs.CL:202301", [rec("1")])], ALLOWED, 200)
    assert [d["arxiv_id"] for d in docs] == ["1"] and drops["duplicate_title"] == 1
    assert docs[0]["sources"] == ["bg:cs.CL:202301", "topic:Q1-F1"]


def test_merge_filters_category_and_short_abstract():
    docs, drops = merge_records([("s", [rec("1", "a", cats=("physics.optics",)),
                                        rec("2", "b", abstract="withdrawn"), rec("3", "c")])], ALLOWED, 200)
    assert [d["arxiv_id"] for d in docs] == ["3"]
    assert drops["no_allowed_category"] == 1 and drops["short_or_withdrawn_abstract"] == 1


def batches_for(n2023, n2022):
    b = {"bg:cs.CL:202301": [rec(f"a{i}", title=f"a{i}") for i in range(n2023)],
         "bg:cs.CL:202201": [rec(f"b{i}", title=f"b{i}", pub="2022-01-10") for i in range(n2022)],
         "topic:Q1-F1": [rec("h1", title="h1")], "seed": []}
    return b


def test_no_fallback_when_target_met():
    res = assemble(cfg(target=5), batches_for(10, 10))
    assert res.fallback_years_used == [] and len(res.docs) == 11


def test_fallback_used_only_when_short():
    res = assemble(cfg(target=15), batches_for(10, 10))
    assert res.fallback_years_used == [2022] and len(res.docs) == 21


def test_fallback_exhausted_leaves_short_corpus():
    res = assemble(cfg(target=100), batches_for(3, 3))
    assert res.fallback_years_used == [2022] and len(res.docs) == 7


def test_seed_missing_from_snapshot_is_a_problem():
    res = assemble(cfg(), batches_for(1, 0))
    assert res.seed_check[0]["snapshot_title"] == "NOT FOUND"
    assert check_seeds(res.seed_check) == ["BERT (1810.04805) not in snapshot"]


def test_seed_title_match_ignores_punctuation_and_case():
    b = batches_for(1, 0)
    b["seed"] = [rec("1810.04805", title="BERT: pre-training of deep bidirectional transformers.")]
    res = assemble(cfg(), b)
    assert res.seed_check[0]["title_match"] and check_seeds(res.seed_check) == []


def test_wrong_seed_id_detected_by_title():
    b = batches_for(1, 0)
    b["seed"] = [rec("1810.04805", title="Deep CORAL: Correlation Alignment")]
    problems = check_seeds(assemble(cfg(), b).seed_check)
    assert len(problems) == 1 and "!= config title" in problems[0]


def test_duplicate_seed_ids_detected():
    row = {"label": "x", "arxiv_id": "1", "expected_title": "t", "snapshot_title": "t", "title_match": True,
           "verified_from_report": True}
    assert check_seeds([row, {**row, "label": "y"}]) == ["duplicate seed ID 1"]


def test_split_provenance_removes_sources_from_corpus():
    docs, _ = merge_records([("seed", [rec("1")]), ("topic:Q1-F1", [rec("1")])], ALLOWED, 200)
    corpus, prov = split_provenance(docs)
    assert "sources" not in corpus[0] and prov == {"1": ["seed", "topic:Q1-F1"]}