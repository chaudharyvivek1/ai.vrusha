"""V4 Part 65: a question-dependent signal — two conditions solved by design, one still fails.

Waves 59-63 produced three conditions for a signal to rank:

1. fire on a minority of candidates
2. be what the question asks for
3. not compete with a better signal

**This signal satisfies 2 and 3 by construction.** Condition 1 is a property of the corpus, and
it fails here: numbers are on **63.4%** of Wikipedia sentences.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS
from vrusha.eval_sets import quantity
from vrusha.generate.compose import asks_for_quantity


def test_a_quantity_question_is_recognised():
    assert asks_for_quantity("how many employees does it have?")
    assert asks_for_quantity("how much did revenue grow?")
    assert asks_for_quantity("what percentage of the store is one cluster?")


def test_a_non_quantity_question_is_not():
    assert not asks_for_quantity("what does the documentation say about domains?")
    assert not asks_for_quantity("why is the graph boost off by default?")


def test_the_bonus_is_off_by_default():
    """It measured **0.220 -> 0.225, b=0, c=3, p=0.25** -- not significant."""
    assert DEFAULTS["query"]["quantity_bonus"] == 0.0


def test_the_set_is_built_from_the_corpus_and_verified():
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    if not os.path.isdir(folder):
        pytest.skip("the wiki corpus is not present")
    items = quantity.build(folder, limit=50)
    assert len(items) >= 40
    for item in items:
        body = open(os.path.join(folder, item.document), encoding="utf-8").read()
        assert item.fact in body, item.fact


def test_every_question_in_the_set_asks_for_a_quantity():
    """**Condition 2 by construction**: if a question in the set did not ask, the bonus would be
    switched off for it and the set would be measuring nothing."""
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    if not os.path.isdir(folder):
        pytest.skip("the wiki corpus is not present")
    for item in quantity.build(folder, limit=100):
        assert quantity.asks_for_quantity(item.question), item.question


def test_the_signal_is_too_dense_to_rank_on_prose():
    """**Condition 1 fails empirically**: 63.4% of sentences carry a number, near the top of the
    band. Conditions 2 and 3 can be engineered; condition 1 can only be measured."""
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    if not os.path.isdir(folder):
        pytest.skip("the wiki corpus is not present")
    from vrusha.eval_sets.identifiers import _SENTENCE
    from vrusha.generate.compose import _QUANTITY

    total = fired = 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            for sentence in _SENTENCE.split(handle.read()):
                if len(sentence) >= 30:
                    total += 1
                    fired += 1 if _QUANTITY.search(sentence) else 0
    assert fired / total > 0.55, fired / total


def test_the_module_records_that_condition_one_cannot_be_engineered():
    source = open(os.path.join(ROOT, "vrusha", "generate", "compose.py"),
                  encoding="utf-8").read()
    assert "can only be measured" in source.lower() or "cannot be engineered" in source.lower()
