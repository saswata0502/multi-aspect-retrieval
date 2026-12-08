import csv
from pathlib import Path

from src.annotation_sheet import COLUMNS
from src.validate_annotations import validate

SRC = Path(__file__).resolve().parents[1] / "src" / "validate_annotations.py"


def make(tmp_path, rows, name):
    p = tmp_path / name
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return p


def blank_rows():
    base = {c: "" for c in COLUMNS}
    return [{**base, "anon_id": f"Q1-00000{i}", "qid": "Q1", "title": f"T{i}", "abstract": f"A{i}"} for i in range(3)]


def judged(tmp_path, edits):
    rows = blank_rows()
    for i, e in edits.items():
        rows[i].update(e)
    make(tmp_path, blank_rows(), "batch1.csv")
    return make(tmp_path, rows, "batch1_judged.csv"), tmp_path / "batch1.csv"


def test_partial_progress_is_ok(tmp_path):
    j, b = judged(tmp_path, {0: {"f1_grade": "2", "f2_grade": "0", "f3_grade": "1", "uncertain": "yes"}})
    errors, s = validate(j, b)
    assert errors == [] and s["complete"] == 1 and s["uncertain"] == 1 and s["progress"]["Q1"] == [1, 3]


def test_final_requires_everything(tmp_path):
    j, b = judged(tmp_path, {0: {"f1_grade": "2", "f2_grade": "0", "f3_grade": "1"}})
    errors, _ = validate(j, b, final=True)
    assert len(errors) == 2 and all("not fully graded" in e for e in errors)


def test_invalid_grade_and_partial_row(tmp_path):
    j, b = judged(tmp_path, {0: {"f1_grade": "3", "f2_grade": "0", "f3_grade": "1"}, 1: {"f1_grade": "1"}})
    errors, _ = validate(j, b)
    assert any("invalid grade" in e for e in errors) and any("only 1 of 3" in e for e in errors)


def test_spreadsheet_decimal_grades_accepted(tmp_path):
    j, b = judged(tmp_path, {0: {"f1_grade": "2.0", "f2_grade": "0.0", "f3_grade": "1.0"}})
    assert validate(j, b)[0] == []


def test_changed_abstract_detected(tmp_path):
    j, b = judged(tmp_path, {2: {"abstract": "A2 mangled"}})
    assert any("non-judgment columns changed" in e for e in validate(j, b)[0])


def test_missing_and_bad_uncertain(tmp_path):
    rows = blank_rows()[:2]
    rows[0]["uncertain"] = "maybe"
    make(tmp_path, blank_rows(), "batch1.csv")
    j = make(tmp_path, rows, "batch1_judged.csv")
    errors, _ = validate(j, tmp_path / "batch1.csv")
    assert any("missing row Q1-000002" in e for e in errors) and any("uncertain must be" in e for e in errors)


def test_validator_never_reads_hidden_files():
    code = SRC.read_text()
    body = code.split('"""', 2)[2]  # skip module docstring
    assert not any(w in body for w in ("key.json", "pool_metadata", "data/runs", "candidate_pool"))
