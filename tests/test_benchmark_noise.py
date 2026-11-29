"""V4 Part 53: can the benchmark see the difference it is being used to measure?

Waves 51 and 52 compared 0.250 with 0.275 and with 0.200. **This file shows that all three
are the same number**, and computes how many questions it would take to tell them apart.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.evaluate import bootstrap_interval, questions_needed


def test_the_interval_is_reported_for_a_known_accuracy():
    outcomes = [True] * 10 + [False] * 30
    report = bootstrap_interval(outcomes)
    assert report["accuracy"] == 0.25
    assert report["n"] == 40
    assert report["low"] < 0.25 < report["high"]


def test_the_interval_is_wide_on_forty_questions():
    """**The finding.** 0.275 wide on 40 questions — eleven times the 0.025 that waves 51
    and 52 were chasing."""
    report = bootstrap_interval([True] * 10 + [False] * 30)
    assert report["resolvable"] >= 0.25


def test_ten_and_eleven_correct_are_indistinguishable():
    """0.250 and 0.275 have **overlapping intervals that differ by one question**. A
    benchmark that cannot separate them cannot be used to choose between them."""
    ten = bootstrap_interval([True] * 10 + [False] * 30)
    eleven = bootstrap_interval([True] * 11 + [False] * 29)
    assert ten["low"] < eleven["high"] and eleven["low"] < ten["high"]
    assert abs(ten["accuracy"] - eleven["accuracy"]) < ten["resolvable"]


def test_the_questions_needed_shrinks_by_the_square():
    """An interval shrinks as the square root of the sample, so a quarter of the width
    costs sixteen times the questions."""
    assert questions_needed(0.40, 40, 0.20) == 160
    assert questions_needed(0.40, 40, 0.10) == 640


def test_the_answers_report_carries_the_interval():
    """The number must travel with the accuracy, or a reader compares point estimates."""
    source = open(os.path.join(ROOT, "vrusha", "evaluate.py"), encoding="utf-8").read()
    for key in ("interval_low", "interval_high", "resolvable", "questions_for_5_points"):
        assert key in source, key


def test_an_empty_set_does_not_crash():
    assert bootstrap_interval([])["n"] == 0
