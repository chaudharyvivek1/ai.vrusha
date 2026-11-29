"""Stage 3: a trained reranker, and the null result that came with honest weights.

A full cross-encoder does not fit in a 300-second CPU call, so this trains a four-feature logistic
reranker over the pairs Stage 2 built. **It answers whether the pairs carry learnable signal.**
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

numpy = pytest.importorskip("numpy", reason="numpy is a hard dependency, but skip cleanly if absent")


def _fit(X, y, steps=800, lr=0.5):
    w = numpy.zeros(X.shape[1]); b = 0.0
    pos_weight = (len(y) - y.sum()) / max(1.0, y.sum())
    for _ in range(steps):
        p = 1 / (1 + numpy.exp(-(X @ w + b)))
        g = (p - y) * numpy.where(y == 1, pos_weight, 1.0)
        w -= lr * (X.T @ g) / len(y)
        b -= lr * g.mean()
    return w, b


def test_the_weights_are_learnable():
    """A sanity check on the fitting loop, not on the pipeline."""
    rng = numpy.random.RandomState(7)
    X = rng.randn(400, 3)
    y = (X[:, 0] + 0.3 * X[:, 1] > 0).astype(float)
    w, b = _fit(X, y)
    assert w[0] > 0.5          # the informative feature gets the weight
    assert abs(w[2]) < abs(w[0])


def test_the_split_is_by_question_not_by_row():
    """**The rule that makes the measurement honest.** Rows from one question must not straddle
    the split, or the model memorises the question rather than learning to rank."""
    questions = numpy.repeat(numpy.arange(20), 10)
    rng = numpy.random.RandomState(1234)
    order = numpy.unique(questions); rng.shuffle(order)
    train = set(order[:len(order) // 2].tolist())
    mask = numpy.array([q in train for q in questions])
    assert not (set(questions[mask].tolist()) & set(questions[~mask].tolist()))


def test_the_result_is_recorded_as_not_a_result():
    """+2 of 200 is noise, and the work log must say so rather than implying a win."""
    body = open(os.path.join(ROOT, "docs", "work", "stage3-trained-reranker.md"),
                encoding="utf-8").read()
    assert "0.225" in body and "0.235" in body
    assert "That is noise" in body or "noise" in body.lower()


def test_the_weights_are_reported():
    """A null result with no weights is unexplained; the weights are the explanation."""
    body = open(os.path.join(ROOT, "docs", "work", "stage3-trained-reranker.md"),
                encoding="utf-8").read()
    assert "0.051" in body        # the cosine weight
    assert "-1.171" in body       # the negative overlap weight
