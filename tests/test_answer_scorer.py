"""V4 Part 67: the cross-encoder, measured — and it makes the answer significantly worse.

Waves 49-66 concluded, after six signals and two eliminated hypotheses, that the needed mechanism
was a cross-encoder: something that reads the question **and** the sentence, because the bonuses
were only proxies.

**This wave built it and measured it: 0.733 -> 0.333, b = 6, c = 0, p = 0.041 — a significant
regression, at 50x the latency.**

**The proxies were not merely proxies. They encoded domain knowledge the model does not have.**
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS


def test_the_scorer_is_off_by_default():
    """**A significant regression at 50x the cost.** It must stay off."""
    assert DEFAULTS["query"]["answer_scorer"] == "none"


def test_the_two_options_are_named():
    """`none` and `cross-encoder` -- no silent third state."""
    source = open(os.path.join(ROOT, "vrusha", "config.py"), encoding="utf-8").read()
    assert '"answer_scorer": "none"' in source
    assert "cross-encoder" in source


def test_the_cross_encoder_is_optional():
    """It needs `onnxruntime`; the core must not import it."""
    source = open(os.path.join(ROOT, "vrusha", "answer.py"), encoding="utf-8").read()
    assert "from .rerank import _OnnxScorer" in source
    # the import sits inside the branch, not at module level
    assert source.index("from .rerank import _OnnxScorer") > source.index("answer_scorer = None")


def test_the_measurement_is_recorded_in_the_config():
    """The numbers, where a reader choosing the option will see them."""
    source = open(os.path.join(ROOT, "vrusha", "config.py"), encoding="utf-8").read()
    assert "0.733" in source or "wave 142 measured" in source


def test_the_module_records_why_it_failed():
    source = open(os.path.join(ROOT, "vrusha", "generate", "compose.py"),
                  encoding="utf-8").read()
    assert "domain knowledge" in source.lower() or "significantly worse" in source.lower()
