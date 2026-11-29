"""Planted facts: does a decision survive compaction, and does `verify()` catch a loss?"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.eval_sets import planted


def test_every_planted_fact_survives_compaction():
    report = planted.evaluate()
    assert report["kept"] == report["compacted"], report["results"]


def test_every_summary_verifies():
    report = planted.evaluate()
    assert report["verified"] == report["compacted"], report["results"]


def test_every_corrupted_summary_is_caught():
    """The half that matters: a verifier that never fails is not a verifier."""
    report = planted.evaluate()
    assert report["caught_a_loss"] == report["compacted"], report["results"]


def test_the_probes_are_distinctive():
    """The first version used the fact's first word -- `the` -- and measured nothing."""
    probes = [probe for _kind, _text, probe in planted.PLANTED]
    assert len(set(probes)) == len(probes)
    for probe in probes:
        assert probe.lower() not in ("the", "a", "an"), probe


def test_a_probe_is_absent_from_the_other_summaries():
    """A probe that appears everywhere would make `kept` always true."""
    from vrusha.store import compaction

    summaries = []
    for _kind, text, _probe in planted.PLANTED:
        summary = compaction.compact(planted._entries(text))
        summaries.append(summary.text)
    for _kind, _text, probe in planted.PLANTED:
        present = sum(1 for text in summaries if probe in text)
        assert present == 1, f"{probe!r} appears in {present} summaries"


def test_a_case_that_cannot_compact_is_reported():
    """A short run is declined rather than summarised -- and that is not a failure."""
    report = planted.evaluate([("decision", "a decision", "decision")])
    assert report["cases"] == 1
    assert report["results"][0]["kept"] is True


def test_the_report_serialises():
    report = planted.evaluate()
    for key in ("cases", "compacted", "kept", "verified", "caught_a_loss", "results"):
        assert key in report
