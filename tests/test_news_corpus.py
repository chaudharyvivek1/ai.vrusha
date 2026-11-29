"""A third genre: news. The corpus that found the extractor's hardest limit."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.store import prose

CORPUS = os.path.join(ROOT, "examples", "corpora", "bbc-news")


def _text():
    return "\n\n".join(open(os.path.join(CORPUS, name), encoding="utf-8").read()
                       for name in sorted(os.listdir(CORPUS)) if name.endswith(".txt"))


def test_the_corpus_is_present():
    assert os.path.isdir(CORPUS)
    assert len([n for n in os.listdir(CORPUS) if n.endswith(".txt")]) >= 10


def test_lowercase_text_yields_no_entities():
    """**The finding.** `prose.py` is a capitalisation-based extractor, and the BBC News
    dataset ships lowercased text -- so it finds nothing at all, not because news has no
    names but because it cannot see one without case."""
    assert prose.extract(_text()) == []


def test_the_same_text_sentence_cased_yields_entities():
    """The proof that case is the cause: capitalise and names appear."""
    import re

    cased = re.sub(r"(^|[.!?]\s+)([a-z])",
                   lambda match: match.group(1) + match.group(2).upper(), _text())
    assert len(prose.extract(cased)) > 0


def test_the_limit_is_stated_where_it_belongs():
    """A limitation nobody wrote down is a bug report waiting to happen."""
    source = open(os.path.join(ROOT, "vrusha", "store", "prose.py"), encoding="utf-8").read()
    assert "capital" in source.lower()
