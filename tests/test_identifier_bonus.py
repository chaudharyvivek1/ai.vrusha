"""V4 Part 56: prefer sentences that name a setting, a flag or a literal.

Wave 129 found every miss on the fact set was an **identifier** -- `http.rate_per_host`,
`http.max_redirects`, `allow-scripts`. The answer layer explained the concept and left out
the name a reader would type.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS
from vrusha.generate.compose import has_identifier


def test_a_dotted_setting_is_an_identifier():
    assert has_identifier("`http.rate_per_host` defaults to one request per second.")


def test_a_flag_is_an_identifier():
    assert has_identifier("Scripts run only with --allow-scripts.")


def test_a_backticked_name_is_an_identifier():
    assert has_identifier("Set `answer_window` to 3.")


def test_plain_prose_is_not_an_identifier():
    assert not has_identifier("The crawler paces itself so a site is never hammered.")


def test_the_bonus_is_off_by_default():
    assert DEFAULTS["query"]["identifier_bonus"] == 0.0


def test_the_bonus_never_changes_a_zero_score():
    """A sentence that shares nothing with the question must not win on having a flag --
    otherwise every page of documentation becomes an answer."""
    from vrusha.generate.compose import _score_with_identifier
    assert _score_with_identifier("Unrelated `thing.other` text.", {}, 5.0) == 0.0
