import pytest

from src.text_processing import STOPWORDS, preprocess

identity = lambda w: w  # stemming switched off: tests the other rules in isolation


def test_function_words_removed_domain_words_kept():
    toks = preprocess("How can few-shot models be improved for low-resource and cross-lingual tasks?", identity)
    assert toks == ["few", "shot", "models", "improved", "low", "resource", "cross", "lingual", "tasks"]


def test_acronyms_preserved_and_singularized():
    assert preprocess("RAG with LLMs, BERT and LoRA vs GANs", identity) == ["rag", "llm", "bert", "lora", "gan"]


def test_acronyms_never_stemmed():
    calls = []
    preprocess("GRPO DPO RLHF", lambda w: calls.append(w) or w)
    assert calls == []


def test_single_letters_dropped_digits_kept():
    assert preprocess("XLM-R and GPT-3 at 2 scales", identity) == ["xlm", "gpt", "3", "2", "scales"]


def test_identical_for_query_and_document():
    text = "Retrieval-Augmented Generation (RAG) reduces hallucinations"
    assert preprocess(text, identity) == preprocess(text, identity)
    import src.bm25_retrieval as b
    assert b.preprocess is preprocess  # BM25 uses this exact function for both sides


def test_porter_stemming():
    pytest.importorskip("nltk")
    assert preprocess("improved transformers hallucinations") == ["improv", "transform", "hallucin"]
    assert preprocess("LLMs") == preprocess("llms")  # acronym and lowercase forms meet


def test_stopword_list_has_no_domain_words():
    assert not STOPWORDS & {"few", "one", "low", "cross", "multi", "shot", "bias", "attention"}