"""V4 Part 69: no rate leaves the registry without its interval.

Wave 53 showed that a bare proportion is not a measurement: **0.250 on 40 questions has a 95%
interval 0.275 wide**, and waves 51 and 52 compared numbers that were inside it.

The registry printed every number as a point estimate. **It no longer can.**
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bench.registry import RATE_KEYS, wilson, with_intervals


def test_the_interval_shrinks_with_the_square_root_of_n():
    """Four times the observations, half the width."""
    small = wilson(10, 40)
    large = wilson(100, 400)
    assert large["width"] < small["width"] / 2.5


def test_a_perfect_score_is_bounded_at_one():
    """**Wilson rather than the normal approximation**, which would return 1.05 at n=20."""
    interval = wilson(20, 20)
    assert interval["high"] == 1.0
    assert interval["low"] < 1.0


def test_a_zero_score_is_bounded_at_zero():
    interval = wilson(0, 20)
    assert interval["low"] == 0.0
    assert interval["high"] > 0.0


def test_a_rate_gets_an_interval_and_a_latency_does_not():
    """`ms` is not a proportion; an interval on it would be meaningless."""
    intervals = with_intervals({"questions": 40.0, "accuracy": 0.25, "ms": 12.0,
                                "recall": 0.7})
    assert "accuracy" in intervals
    assert "recall" in intervals
    assert "ms" not in intervals


def test_a_rate_with_no_count_gets_no_interval():
    """**Reported rather than guessed**: a number whose denominator is unknown cannot be quoted
    with an error bar."""
    assert with_intervals({"accuracy": 0.25}) == {}


def test_the_forty_question_case_matches_wave_53():
    """The registry's interval and the bootstrap in `evaluate.bootstrap_interval` must agree to
    within a few points, or one of them is wrong."""
    from vrusha.evaluate import bootstrap_interval

    registry = wilson(10, 40)
    bootstrap = bootstrap_interval([True] * 10 + [False] * 30)
    assert abs(registry["low"] - bootstrap["low"]) < 0.05
    assert abs(registry["high"] - bootstrap["high"]) < 0.05


def test_the_rate_keys_are_named():
    """The list is the contract; a new rate key that is not here silently gets no interval."""
    for marker in ("accuracy", "recall", "precision", "rate", "loss"):
        assert marker in RATE_KEYS


def test_the_main_report_prints_an_interval():
    source = open(os.path.join(ROOT, "bench", "registry.py"), encoding="utf-8").read()
