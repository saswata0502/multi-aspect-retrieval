"""Text preprocessing for BM25. ONE function, used identically for queries and documents.

Pipeline (config: preprocessing.version = v1):
  1. Split on non-alphanumerics: 'few-shot' -> 'few', 'shot'; 'XLM-R' -> 'XLM', 'R'.
  2. Acronyms (tokens with >= 2 capital letters: RAG, LLMs, BERT, LoRA, GRPO) are lowercased,
     a trailing plural 's' is removed ('LLMs' -> 'llm'), and they are NEVER stemmed, so the
     stemmer cannot mangle them.
  3. Single letters are dropped; digits are kept ('GPT-3' -> 'gpt', '3').
  4. Curated stopwords: function words only. Domain-bearing words that generic lists remove
     (few, one, low, cross, multi, many, more, new, not ...) are deliberately KEPT.
  5. Remaining words are Porter-stemmed ('improved' -> 'improv', 'transformers' -> 'transform').
"""
from __future__ import annotations

import re
from functools import lru_cache

TOKEN_RE = re.compile(r"[A-Za-z0-9]+")

STOPWORDS = frozenset("""
a about above after again against all also am an and any are as at be because been before being below between
both but by can could did do does doing down during each either else etc for from further had has have having he
her here hers herself him himself his how however i if in into is it its itself just me might must my myself nor
of off on once only or other our ours ourselves out over own same she should so some such than that the their
theirs them themselves then there these they this those through thus to too under until up upon us very via was
versus vs we were what when where whether which while who whom why will with within without would yet you your yours
""".split())

PROTECTED_EXAMPLES = ("few", "one", "low", "cross", "multi", "many", "more", "new", "not", "first", "single")
assert not STOPWORDS.intersection(PROTECTED_EXAMPLES)


@lru_cache(maxsize=1)
def _porter():
    from nltk.stem import PorterStemmer
    return PorterStemmer()


@lru_cache(maxsize=200_000)
def stem(word: str) -> str:
    return _porter().stem(word)


def is_acronym(token: str) -> bool:
    return sum(c.isupper() for c in token) >= 2


def normalize_acronym(token: str) -> str:
    if len(token) > 2 and token.endswith("s") and token[:-1].isupper():
        token = token[:-1]
    return token.lower()


def preprocess(text: str, stemmer=None) -> list[str]:
    """The single preprocessing function for queries AND documents."""
    stemmer = stemmer or stem
    out = []
    for tok in TOKEN_RE.findall(text):
        if len(tok) == 1 and tok.isalpha():
            continue
        if is_acronym(tok):
            out.append(normalize_acronym(tok))
            continue
        low = tok.lower()
        if low in STOPWORDS:
            continue
        out.append(low if low.isdigit() else stemmer(low))
    return out