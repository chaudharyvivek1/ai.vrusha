"""Wave 164: the training record must not overstate what was achieved.

Seven stages produced **no improvement**, one caught fake, and one unexplained anomaly. A page that
softened any of that would be worse than no page.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "docs", "training", "TRAINING-RESULTS.md")


def _body():
    return open(PAGE, encoding="utf-8").read()


def test_the_page_says_nothing_beat_the_target():
    """**The first honest sentence.** A record that buried this would be marketing."""
    assert "Nothing in this record beat it" in _body()


def test_the_fake_result_is_named_as_fake():
    body = _body()
    assert "0.620" in body
    assert "which is the label" in body or "fact in text" in body


def test_the_leakage_tell_is_recorded():
    """The weight pattern is how a future run catches the same mistake."""
    assert "4.177" in _body()


def test_the_three_gating_strategies_are_all_present():
    body = _body()
    for value in ("0.444", "0.366", "0.370"):
        assert value in body, value


def test_the_anomaly_is_not_explained_away():
    """The middle band being worst is unexplained, and the page must not pretend otherwise."""
    body = _body()
    assert "0.274" in body


def test_the_page_says_what_it_does_not_claim():
    body = _body()
    assert "not claimed" in body.lower()
    assert "every cheap version" in body.lower()


def test_the_next_step_names_the_one_blocker():
    """A next step without its blocker is a wish."""
    body = _body()
    assert "300 seconds" in body or "300 s" in body
    assert "does not need a gate" in body
