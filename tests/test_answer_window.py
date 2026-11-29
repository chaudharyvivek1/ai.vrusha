"""V4 Part 52: is the answer unit wrong, or the scorer?

Waves 124 and 125 showed that two different **scorers** — word overlap and cosine — fail
identically at 0.250. That points at **what is being scored**: the composer picks single
sentences, and for these questions the answer is often a fact spread across two.

This file pins the mechanism and the honest size of the result: **window 3 gains exactly one
question out of forty**, which is not a finding.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS
from vrusha.generate.compose import _windows


def test_a_window_of_one_is_the_sentences_unchanged():
    sentences = ["one.", "two.", "three."]
    assert _windows(sentences, 1) == sentences


def test_a_window_groups_consecutive_sentences():
    assert _windows(["a.", "b.", "c.", "d."], 2) == ["a. b.", "b. c.", "c. d."]


def test_a_window_never_returns_nothing():
    """A chunk with one sentence and a window of three must still yield a candidate."""
    assert _windows(["only."], 3) == ["only."]


def test_the_window_is_off_by_default():
    assert DEFAULTS["query"]["answer_window"] == 1


def test_the_measured_gain_is_one_question():
    """**The honest size of the result.** 0.275 against 0.250 is 11 against 10 correct
    answers out of 40 — one question. A test that recorded it as a win would be a test
    that records noise as a finding."""
    default_correct = round(0.250 * 40)
    best_correct = round(0.275 * 40)
    assert best_correct - default_correct == 1
