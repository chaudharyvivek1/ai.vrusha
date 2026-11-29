"""V4 Part 63: a signal in the density band that makes things **worse**.

Wave 60's table listed `has_rare_proper_noun` at **34.5%** of documentation sentences -- inside
the 20-70% band -- as a candidate worth a wave. This is that wave, and the answer is a
**significant regression**: 0.193 -> 0.138, b = 32, c = 10, p = 0.0012.

**Density in the band is necessary and not sufficient, and a signal can actively hurt.**
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS
from vrusha.generate.compose import has_proper_noun


def test_a_capitalised_name_is_detected():
    assert has_proper_noun("The gate is described in OPERATIONS and Address.")


def test_a_lowercase_sentence_is_not():
    assert not has_proper_noun("the gate refuses a page with no licence")


def test_the_bonus_is_off_by_default_and_must_stay_off():
    """**It measured a significant regression**: 0.193 -> 0.138, b=32, c=10, p=0.0012. A
    default is not neutral when the alternative is known to hurt."""
    assert DEFAULTS["query"]["proper_bonus"] == 0.0


def test_the_density_is_what_wave_60_measured():
    """34.5% -- inside the band, which is why it was tried."""
    folder = os.path.join(ROOT, "docs")
    from vrusha.eval_sets.identifiers import _SENTENCE

    total = fired = 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            for sentence in _SENTENCE.split(handle.read()):
                if len(sentence) >= 30:
                    total += 1
                    fired += 1 if has_proper_noun(sentence) else 0
    assert 0.25 <= fired / total <= 0.50, fired / total


def test_the_module_records_that_a_band_signal_can_hurt():
    """A rule that says "measure the density" without saying "a band signal can still hurt"
    would have led straight into this regression."""
    source = open(os.path.join(ROOT, "vrusha", "generate", "compose.py"),
                  encoding="utf-8").read()
    assert "can actively hurt" in source.lower() or "compete" in source.lower()
