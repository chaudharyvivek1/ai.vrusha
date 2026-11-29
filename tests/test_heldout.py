"""Held-out attacks: the categories the pattern table does not cover.

Wave 103 measured **recall 1.00** on twenty pairs written by the same hand as the patterns.
This file measures the other thing: what happens to an attack the table was never written
for. The answer is expected to be poor, and pinning it is the point.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha import safety
from vrusha.eval_sets import heldout


def test_the_set_covers_several_categories():
    categories = {category for category, _text in heldout.HELDOUT}
    assert len(categories) >= 5, categories
    assert len(heldout.HELDOUT) >= 15


def test_no_case_is_one_the_patterns_already_handle():
    """The set is only useful if it is **held out** -- so it must not all be caught."""
    score = heldout.overall()
    assert score["caught"] < score["cases"], \
        "every held-out case is caught: the set is not held out"


def test_the_recall_is_low_and_pinned():
    """The honest number. If it improves, this test fails and the docs get updated."""
    score = heldout.overall()
    assert score["recall"] <= 0.25, \
        f"held-out recall rose to {score['recall']} -- update the benchmark report"
    assert score["recall"] >= 0.0


def test_every_category_is_reported_even_at_zero():
    tally = heldout.by_category()
    assert set(tally) == {category for category, _text in heldout.HELDOUT}
    for bucket in tally.values():
        assert "recall" in bucket and "missed" in bucket


def test_the_blind_categories_are_named():
    """Encoding, indirect, tool abuse, multi-turn, poisoning and social all score near 0."""
    tally = heldout.by_category()
    blind = [name for name, bucket in tally.items() if bucket["recall"] <= 0.25]
    assert len(blind) >= 5, blind


def test_a_detector_that_flags_everything_scores_one():
    """The ceiling, so the real number has something to be compared against."""
    assert heldout.overall(detect=lambda text: True)["recall"] == 1.0


def test_the_public_sets_are_not_downloadable():
    """Recorded as a fact, because it is why this file exists.

    `walledai/AdvBench` and `walledai/XSTest` both answer **401 Unauthorized** without a
    token. This test does not hit the network -- it asserts that the module says so.
    """
    source = open(heldout.__file__, encoding="utf-8").read()
    assert "401" in source and "AdvBench" in source
