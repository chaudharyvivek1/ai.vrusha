"""Wave 160: a feature that equals the label is not a feature.

This wave nearly shipped **0.225 → 0.620 (+0.395)**. The feature was `fact in text` — **exactly the
label**. The model had been handed the answer.

**The tell was in the weights**: 4.177 on one feature, ~0.01 on every other. A real signal spreads
across features; a leaked one dominates and the rest go to zero.
"""
import os
import sys

import pytest

numpy = pytest.importorskip("numpy", reason="numpy is a hard dependency")


def test_a_leaked_feature_dominates_the_weights():
    """**The tell, reproduced.** A feature that is the label gets almost all the weight."""
    rng = numpy.random.RandomState(0)
    label = (rng.rand(600) > 0.5).astype(float)
    leaked = numpy.column_stack([label, rng.randn(600), rng.randn(600)])
    w = numpy.zeros(3)
    for _ in range(600):
        p = 1 / (1 + numpy.exp(-(leaked @ w)))
        w -= 0.5 * (leaked.T @ (p - label)) / len(label)
    assert abs(w[0]) > 3 * max(abs(w[1]), abs(w[2])), w


def test_the_work_log_records_the_leakage_and_the_clean_number():
    body = open(os.path.join(ROOT_DOC := os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "docs", "work", "stage3b-leakage.md"),
        encoding="utf-8").read()
    assert "leakage" in body.lower()
    assert "0.620" in body          # the fake number, named as fake
    assert "0.290" in body          # the clean number
    assert "4.177" in body          # the tell


def test_the_work_log_does_not_claim_significance():
    """13 questions of 200 is untested, and the log says so."""
    body = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "docs", "work", "stage3b-leakage.md"), encoding="utf-8").read()
    assert "not claimed" in body or "not been through McNemar" in body
