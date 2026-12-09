"""Static and functional guards for the information-access rule (PROJECT_LOG)."""
import json
from pathlib import Path

import pytest

from src.data_io import load_corpus, load_queries

SRC = Path(__file__).resolve().parents[1] / "src"
RANKING_MODULES = ["text_processing.py", "bm25_retrieval.py", "semantic_retrieval.py", "pool_candidates.py", "data_io.py",
                   "score_pools.py", "greedy_rerank.py", "doc_similarity.py"]
FORBIDDEN_IN_RANKING = ["corpus_provenance", "seed_check", '"seeds"', "preliminary", "data/annotation", "annotation_sheet",
                        "batch1", "batch2", "key.json", "narrative", "guideline", "judgment", "grade"]


def executable_code(path: Path) -> str:
    """Source with docstrings and comments removed: explanations may NAME excluded data, code may not USE it."""
    import ast
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                node.body = node.body[1:] or [ast.Pass()]
    return ast.unparse(tree).lower()


@pytest.mark.parametrize("module", RANKING_MODULES)
def test_ranking_code_never_touches_labels_or_provenance(module):
    hits = [w for w in FORBIDDEN_IN_RANKING if w in executable_code(SRC / module)]
    assert not hits, f"{module} references {hits}"


def test_scanner_catches_violations(tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text('"""Docstring may mention provenance."""\nimport json\nx = json.load(open("data/corpus_provenance.json"))\n')
    assert "corpus_provenance" in executable_code(bad)
    ok = tmp_path / "ok.py"
    ok.write_text('"""Docstring may mention corpus_provenance."""\n# comment: narrative\nx = 1\n')
    assert not any(w in executable_code(ok) for w in FORBIDDEN_IN_RANKING)


def test_load_queries_strips_annotation_material():
    for q in load_queries():
        assert set(q) == {"qid", "text", "facets"}
        assert all(set(f) == {"fid", "text"} for f in q["facets"])


def test_load_corpus_rejects_extra_fields(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps([{"arxiv_id": "1", "title": "t", "abstract": "a", "categories": [], "primary_category": "x",
                              "published": "2020-01-01", "url": "u", "sources": ["seed"]}]))
    with pytest.raises(ValueError):
        load_corpus(p)