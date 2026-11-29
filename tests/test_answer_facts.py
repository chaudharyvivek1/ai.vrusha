"""V4 Part 55: a checkable answer set, and the 9 items that were wrong.

Waves 124-128 measured answer accuracy at 0.250 with a **keyword** check and said the check
was the weak part. This set names a **fact** each correct answer must contain, and says why.

**The first version had 9 of 15 facts wrong** — written from memory, not read from the
document. An item whose target does not exist measures nothing, and the score it produces is
worse than no score: it looks like a measurement.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.eval_sets import answers as facts


def _corpus():
    text = {}
    for sub in ("docs", "docs/work", "docs/benchmarks"):
        folder = os.path.join(ROOT, sub)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name.endswith(".md"):
                with open(os.path.join(folder, name), encoding="utf-8") as handle:
                    text[f"{sub}/{name}"] = handle.read()
    return text


def test_every_item_names_a_document_that_exists():
    corpus = _corpus()
    missing = [item.document for item in facts.ITEMS
               if not any(path.endswith("/" + item.document) for path in corpus)]
    assert not missing, missing


def test_every_fact_is_present_in_its_own_document():
    """**The check that would have caught the 9 broken items on the first run.**"""
    corpus = _corpus()
    broken = []
    for item in facts.ITEMS:
        path = next((p for p in corpus if p.endswith("/" + item.document)), None)
        if path is None:
            broken.append((item.question, "document missing"))
            continue
        if item.fact.lower() not in corpus[path].lower():
            broken.append((item.question, item.fact))
    assert not broken, f"facts not in their documents: {broken}"


def test_every_item_says_why_the_fact_is_required():
    for item in facts.ITEMS:
        assert item.why and len(item.why) > 30, item.question


def test_the_set_is_big_enough_to_mean_something():
    assert len(facts.ITEMS) >= 15


def test_a_question_is_not_answered_by_its_own_words():
    """The failure the keyword set had: the fact must not be a word the question already
    contains, or a system that echoes the question scores."""
    for item in facts.ITEMS:
        question_words = set(item.question.lower().split())
        fact_words = set(item.fact.lower().split())
        assert not (fact_words and fact_words <= question_words), (
            f"{item.fact!r} is already in the question")


def test_the_report_carries_outcomes_for_pairing():
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "answers.py"),
                  encoding="utf-8").read()
    assert '"outcomes": outcomes' in source
