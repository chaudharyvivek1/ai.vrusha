"""Wave 153: the reranker was measured against no reranker, and `none` stays.

The config said *"`none` until a reranker has been measured against the absence of one"* — a
promise, not a result. **This file pins the result.**
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS


def test_the_default_is_still_none():
    """It was right on faith before; it is right on evidence now."""
    assert DEFAULTS["rerank"]["backend"] == "none"


def test_the_config_records_the_measurement():
    """A default held back 'until measured' must show the measurement, or the promise is
    indistinguishable from a preference."""
    source = open(os.path.join(ROOT, "vrusha", "config.py"), encoding="utf-8").read()
    assert "0.700" in source and "0.725" in source
    assert "p = 1.00" in source


def test_the_config_no_longer_promises_a_future_measurement():
    """The old comment said `none` *until* measured. That is no longer the reason."""
    source = open(os.path.join(ROOT, "vrusha", "config.py"), encoding="utf-8").read()
    assert "until a reranker has been measured" not in source


def test_the_cross_encoder_absence_is_explained():
    """An unmeasured option must say why, or it reads as an oversight."""
    source = open(os.path.join(ROOT, "vrusha", "config.py"), encoding="utf-8").read()
    assert "290-second budget" in source or "did not finish" in source


def test_all_three_backends_still_build():
    """The measurement must not have broken the options it declined."""
    from vrusha.rerank import build_reranker
    for name in ("none", "lexical", "cross-encoder"):
        reranker = build_reranker({"rerank": {"backend": name}})
        assert reranker is not None
