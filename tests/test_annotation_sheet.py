import csv
import re

from src.annotation_sheet import COLUMNS, anon_id, build_rows, split_batches, write_sheet

G = {"2": "two", "1": "one", "note": ""}
QRAW = {"version": "1.2", "notes": "general", "queries": [
    {"qid": "Q1", "text": "q?", "narrative": "scope", "facets": [
        {"fid": f"Q1-F{i}", "text": f"facet {i}", "guideline": G} for i in (1, 2, 3)]}]}
CORPUS = {i: {"arxiv_id": i, "title": f"title {n}", "abstract": f"abstract {n}"}
          for n, i in enumerate(("2301.00001", "2301.00002", "2301.00003"))}
FORBIDDEN = re.compile(r"rank|score|source|seed|tranche|provenance|prelim|arxiv|position|method", re.I)


def test_sheet_columns_exact_and_nothing_forbidden():
    assert not [c for c in COLUMNS if FORBIDDEN.search(c)]
    assert COLUMNS[-5:] == ["f1_grade", "f2_grade", "f3_grade", "uncertain", "justification"]


def test_rows_contain_required_content_and_blank_judgments():
    rows = build_rows({"Q1": list(CORPUS)}, QRAW, CORPUS, seed=1)
    r = rows[0]
    assert r["query"] == "q?" and r["narrative"] == "scope" and r["f2_facet"] == "facet 2"
    assert r["f1_guideline"].startswith("2: two | 1: one | 0:") and r["general_rules"] == "general"
    assert all(r[c] == "" for c in ("f1_grade", "f2_grade", "f3_grade", "uncertain", "justification"))


def test_anon_ids_hide_identity_and_rank():
    rows = build_rows({"Q1": list(CORPUS)}, QRAW, CORPUS, seed=1)
    for r in rows:
        assert re.fullmatch(r"Q1-[0-9a-f]{6}", r["anon_id"]) and r["_arxiv_id"] not in r["anon_id"]


def test_shuffle_reproducible_and_input_order_independent():
    a = build_rows({"Q1": list(CORPUS)}, QRAW, CORPUS, seed=7)
    b = build_rows({"Q1": list(reversed(CORPUS))}, QRAW, CORPUS, seed=7)
    c = build_rows({"Q1": list(CORPUS)}, QRAW, CORPUS, seed=8)
    assert [r["anon_id"] for r in a] == [r["anon_id"] for r in b]
    assert [r["anon_id"] for r in a] != [r["anon_id"] for r in c]


def test_batches_follow_tranche_metadata():
    rows = build_rows({"Q1": list(CORPUS)}, QRAW, CORPUS, seed=1)
    tranche = {("Q1", "2301.00001"): "core", ("Q1", "2301.00002"): "core", ("Q1", "2301.00003"): "extension"}
    b1, b2 = split_batches(rows, tranche)
    assert {r["_arxiv_id"] for r in b1} == {"2301.00001", "2301.00002"} and [r["_arxiv_id"] for r in b2] == ["2301.00003"]


def test_written_csv_hides_arxiv_ids(tmp_path):
    rows = build_rows({"Q1": list(CORPUS)}, QRAW, CORPUS, seed=1)
    p = tmp_path / "s.csv"
    write_sheet(p, rows)
    with open(p, encoding="utf-8-sig") as f:
        out = list(csv.DictReader(f))
    assert list(out[0]) == COLUMNS
    assert not any(i in p.read_text(encoding="utf-8-sig") for i in CORPUS)


def test_anon_id_stable():
    assert anon_id(1, "Q1", "x") == anon_id(1, "Q1", "x") != anon_id(2, "Q1", "x")