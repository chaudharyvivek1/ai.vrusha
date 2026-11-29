"""V4 Part 60: measure a signal's density before building it.

Wave 59's rule: **a bonus helps when it fires on a minority of candidates, does nothing when it
fires on all of them, and nothing when it fires on none.** The next signal must be chosen by
density, and density costs one pass over the corpus.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.eval_sets import density

WIKI = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
DOCS = os.path.join(ROOT, "docs")


def _by_name(folder):
    return {item.signal: item for item in density.measure(folder)}


def test_a_year_is_usable_on_wikipedia():
    """**49.9% -- inside the band.** This is the signal the rule predicts will work."""
    if not os.path.isdir(WIKI):
        pytest.skip("the wiki corpus is not present")
    item = _by_name(WIKI)["has_year"]
    assert density.LOW <= item.share <= density.HIGH, item.share
    assert item.usable is True


def test_a_rare_proper_noun_is_usable_on_documentation():
    item = _by_name(DOCS)["has_rare_proper_noun"]
    assert item.usable is True, item.share


def test_a_percentage_is_too_rare_everywhere():
    """A signal that fires on almost nothing is a no-op, and the rule predicts it."""
    for folder in (DOCS, WIKI):
        if not os.path.isdir(folder):
            continue
        assert _by_name(folder)["has_percentage"].usable is False


def test_the_first_sentence_fires_once_per_document():
    """**The bug this wave found**: the index counted across the whole flattened sentence list,
    so the signal fired once per corpus and read 0.0% on every corpus. A density of zero is
    what the rule predicts for a dead signal -- and it was a bug, not a finding."""
    if not os.path.isdir(WIKI):
        pytest.skip("the wiki corpus is not present")
    item = _by_name(WIKI)["first_sentence"]
    documents = len([n for n in os.listdir(WIKI) if n.endswith(".txt")])
    assert item.fired == documents, (item.fired, documents)


def test_every_signal_is_reported_for_every_corpus():
    items = density.measure(DOCS)
    assert len(items) == len(density.CANDIDATES)
    for item in items:
        assert item.sentences > 0
        assert 0.0 <= item.share <= 1.0


def test_the_band_is_stated_in_the_module():
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "density.py"),
                  encoding="utf-8").read()
    assert "LOW" in source and "HIGH" in source
    assert "measure a signal's" in source.lower() or "before building" in source.lower()
