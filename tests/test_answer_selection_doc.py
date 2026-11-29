"""The synthesis page, checked against the code.

`docs/ANSWER-SELECTION.md` claims two defaults are on and four are off. **A page that says which
knobs are on will drift from the config the moment either changes** -- the same failure as the
README's "249 tests" (wave 117). So the claims are tested.
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS

PAGE = os.path.join(ROOT, "docs", "ANSWER-SELECTION.md")


def _page():
    return open(PAGE, encoding="utf-8").read()


def test_the_page_exists_and_links_its_sources():
    body = _page()
    for name in ("v4-part-50-selection.md", "v4-part-53-noise.md",
                 "v4-part-55-facts.md", "v4-part-57-bigger-set.md",
                 "v4-part-62-settled.md", "v4-part-63-band-signal-can-hurt.md"):
        assert name in body, f"the page does not cite {name}"


def test_the_two_working_defaults_are_on():
    """The page says these are on; the config must agree."""
    assert DEFAULTS["query"]["identifier_bonus"] > 0
    assert DEFAULTS["query"]["year_bonus"] > 0


def test_the_rejected_knobs_are_off():
    """The page says these are off, with reasons."""
    assert DEFAULTS["query"]["semantic_selection"] is False
    assert DEFAULTS["query"]["answer_window"] == 1
    assert DEFAULTS["query"]["prose_bonus"] == 0.0
    assert DEFAULTS["query"]["proper_bonus"] == 0.0


def test_the_page_states_the_measurement_limits():
    """A page of numbers without the interval invites the mistake waves 51 and 52 made."""
    body = _page()
    assert "0.275" in body, "the 40-question interval is not stated"
    assert "302" in body and "1,210" in body, "the questions-needed arithmetic is missing"
    assert "power calculation" in body.lower()


def test_the_page_names_what_is_weak():
    """Wave 172: the number moved from 0.667 (15 items) to 0.507 (69 items, converged).
    **The test pins the current number, not the one the page was written with.**"""
    body = _page()
    assert "0.507" in body
    assert "loses 63%" in body or "0.63" in body


def test_the_page_says_the_sets_are_corpus_bound():
    body = _page()
    assert "scope" in body.lower()
    assert "generalisation" in body.lower() or "generalization" in body.lower()


def test_the_page_has_no_placeholder_text():
    body = _page()
    for marker in ("TODO", "FIXME", "XXX", "TBD"):
        assert marker not in body, marker


# ---------------------------------------------------------------------------
# wave 165: the page must reflect the training arc, not just the wave it was written in
# ---------------------------------------------------------------------------


def test_the_page_links_the_training_record():
    """Wave 138 wrote this page; waves 157-164 tested it. **A synthesis that ignores the tests of
    its own claims is a snapshot, not a synthesis.**"""
    body = open(os.path.join(ROOT, "docs", "ANSWER-SELECTION.md"), encoding="utf-8").read()
    assert "training/TRAINING-RESULTS.md" in body


def test_the_page_states_the_fourth_condition():
    """The rule had three conditions; the arc added a fourth."""
    body = open(os.path.join(ROOT, "docs", "ANSWER-SELECTION.md"), encoding="utf-8").read()
    assert "nowhere to fire" in body
    assert "does not need a gate" in body


def test_the_page_records_the_rejection():
    """IDF overlap looked like an improvement and was rejected — that belongs on this page."""
    body = open(os.path.join(ROOT, "docs", "ANSWER-SELECTION.md"), encoding="utf-8").read()
    assert "b = 42" in body
    assert "rejected by the gates" in body


def test_the_page_records_the_leaked_feature():
    """**The most useful single number in the training arc**: a weight of 4.177 that meant the
    feature was the label."""
    body = open(os.path.join(ROOT, "docs", "ANSWER-SELECTION.md"), encoding="utf-8").read()
    assert "4.177" in body
    assert "the label" in body
