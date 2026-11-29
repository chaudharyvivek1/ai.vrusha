"""V4 Part 57: a 400-item fact set, built from the corpus so nothing can be mis-remembered.

Wave 129 hand-wrote 15 items and **9 named a fact that was not in the document**. The way out
is not more care — it is construction: every `fact` here is **cut from the text**, so it is in
the document by definition.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.eval_sets import identifiers

DOCS = os.path.join(ROOT, "docs")


def test_the_set_is_large():
    """15 items could not confirm a change (wave 130). This set can."""
    assert len(identifiers.build(DOCS)) >= 300


def test_every_fact_is_present_in_its_own_document():
    """**The guard wave 129 needed.** By construction this cannot fail — which is the point
    of building the set instead of writing it."""
    items = identifiers.build(DOCS)
    broken = []
    for item in items:
        path = os.path.join(DOCS, item.document)
        if item.fact.lower() not in open(path, encoding="utf-8").read().lower():
            broken.append((item.question, item.fact))
    assert not broken, broken[:5]


def test_no_question_contains_its_own_answer():
    """A question that holds the identifier measures an echo."""
    for item in identifiers.build(DOCS):
        assert item.fact.lower() not in item.question.lower(), item.question


def test_the_set_is_deterministic():
    """Two builds must agree, or a benchmark cannot be compared across runs."""
    first = [item.fact for item in identifiers.build(DOCS)]
    second = [item.fact for item in identifiers.build(DOCS)]
    assert first == second


def test_the_bias_is_stated_in_the_module():
    """This set measures **identifier recovery** and nothing else."""
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "identifiers.py"),
                  encoding="utf-8").read()
    assert "identifier recovery" in source
