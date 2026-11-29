"""Wave 172: the repository must not quote a biased sample as the system's accuracy.

**The 0.733 that led the README for a hundred waves was fifteen easy items.** It converged to 0.507 on
69 (wave 171). Four documents still quoted the old numbers.
"""
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: files that describe the system's accuracy and must not lead with a superseded sample
DOCS = ["README.md", "docs/ANSWER-SELECTION.md", "docs/training/MEASUREMENTS.md",
        "docs/training/PLAN-TRAIN.md"]


def _body(name):
    return open(os.path.join(ROOT, name), encoding="utf-8").read()


def test_the_current_number_is_present_in_every_document():
    """Wave 173: the set reached 86 items and the number moved again — 0.507 -> 0.465.
    **This test pins whatever the current number is**, because a test that pins a superseded one
    fails for the right reason at the wrong time."""
    for name in DOCS:
        assert "0.427" in _body(name), name


def test_no_document_leads_with_the_fifteen_item_sample():
    """**0.733 may be *explained* but never presented as the accuracy.** A page that still led with
    it would be quoting the easiest fifteen questions as if they described the system."""
    for name in DOCS:
        body = _body(name)
        for line in body.splitlines():
            if "0.733" not in line:
                continue
            # allowed only when the line says what it was
            assert any(word in line.lower() for word in
                       ("fifteen", "easy", "converged", "first", "used to", "→", "was")), \
                f"{name}: {line.strip()[:110]}"


def test_the_measurements_file_records_the_whole_series():
    """A single number without its history invites the same mistake again."""
    body = _body("docs/training/MEASUREMENTS.md")
    for value in ("0.733", "0.645", "0.578", "0.509", "0.507", "0.465", "0.427"):
        assert value in body, value


def test_the_measurements_file_says_why_it_fell():
    body = _body("docs/training/MEASUREMENTS.md")
    assert "the easiest" in body or "easiest ones" in body
    assert "not from changing code" in body
