"""V4 Part 54: the paired test, which is what 40 questions can actually resolve.

Wave 127 showed two independent intervals on 40 questions are 0.275 wide. **But the two
configurations were measured on the same 40 questions** — paired data — and the pairing is
what makes a small difference visible.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.evaluate import mcnemar


def test_a_clear_winner_is_significant():
    """Eight fixed, none broken."""
    baseline = [i < 10 for i in range(40)]
    candidate = [i < 18 for i in range(40)]
    report = mcnemar(baseline, candidate)
    assert report["c"] == 8 and report["b"] == 0
    assert report["significant"] is True
    assert report["p_value"] < 0.05


def test_a_coin_flip_is_not_significant():
    """**The finding about the semantic path**: it changes answers and nets nothing."""
    baseline = [i < 10 for i in range(40)]
    candidate = list(baseline)
    # four questions fixed, four broken
    for index in (10, 11, 12, 13):
        candidate[index] = True
    for index in (0, 1, 2, 3):
        candidate[index] = False
    report = mcnemar(baseline, candidate)
    assert report["b"] == 4 and report["c"] == 4
    assert report["discordant"] == 8
    assert report["significant"] is False


def test_identical_configurations_report_identical():
    same = [i < 10 for i in range(40)]
    report = mcnemar(same, list(same))
    assert report["discordant"] == 0
    assert report["significant"] is False
    assert "identical" in report["verdict"]


def test_only_the_discordant_pairs_are_counted():
    """Questions both configurations get right carry no information about which is better."""
    baseline = [True] * 30 + [False] * 10
    candidate = [True] * 30 + [True] * 2 + [False] * 8
    report = mcnemar(baseline, candidate)
    assert report["both_right"] == 30
    assert report["discordant"] == 2


def test_mismatched_lengths_raise():
    with pytest.raises(ValueError):
        mcnemar([True, False], [True])


def test_the_outcomes_travel_with_the_report():
    """A summary number throws the pairing away; the outcomes must be kept."""
    source = open(os.path.join(ROOT, "vrusha", "evaluate.py"), encoding="utf-8").read()
    assert '"outcomes": outcomes' in source
