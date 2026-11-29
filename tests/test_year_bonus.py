"""V4 Part 61: the prediction failed, and that is the result.

Wave 60 measured `has_year` at **49.9%** of Wikipedia sentences -- almost exactly the identifier
signal's **45%** on documentation, which worked at p < 0.0001 -- and wrote down the prediction
before testing it:

> *So the rule predicts: a year bonus should produce a significant effect on the Wikipedia corpus.
> If it does not, the rule is wrong.*

**It does not. p = 0.16.** This file pins the falsification so it cannot be quietly forgotten.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS
from vrusha.generate.compose import has_year


def test_a_four_digit_year_is_detected():
    assert has_year("The company was founded in 1993 and listed in 2007.")


def test_a_small_number_is_not_a_year():
    assert not has_year("It has 40 employees and 3 offices.")


def test_the_bonus_is_on_by_default_since_wave_62():
    """Wave 61 measured **p = 0.16** on 400 items and read it as a falsification. **Wave 62
    measured 1,259 items: 0.110 -> 0.149, b = 40, c = 89, p < 0.0001.** The null was the
    sample size, not the rule."""
    assert DEFAULTS["query"]["year_bonus"] > 0.0


def test_the_density_is_what_wave_60_measured():
    """49.9% -- inside the band, which is why the prediction was made."""
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    if not os.path.isdir(folder):
        pytest.skip("the wiki corpus is not present")
    from vrusha.eval_sets.identifiers import _SENTENCE

    total = fired = 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            for sentence in _SENTENCE.split(handle.read()):
                if len(sentence) >= 30:
                    total += 1
                    fired += 1 if has_year(sentence) else 0
    share = fired / max(1, total)
    assert 0.40 <= share <= 0.60, share


def test_the_module_records_that_the_falsification_was_itself_wrong():
    """**The correction of a correction.** A null read as a falsification is a mistake that
    survives unless it is written down."""
    source = open(os.path.join(ROOT, "vrusha", "generate", "compose.py"),
                  encoding="utf-8").read()
    assert "power calculation" in source.lower()
