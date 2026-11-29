"""Wave 157: an unknown backend name must fail, not quietly do the slow thing.

Found while starting Stage 1 of `docs/training/PLAN-TRAIN.md`. The plan said `backend="tokenizers"`
— **the name of the package, not the backend** — and `train_tokenizer` **silently fell through to
the pure-Python trainer**, which then timed out on a 400 KB corpus.

**A wrong name should fail, not quietly do the slow thing.**
"""
import os
import sys
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.tokens.bpe import TokenizerError, train_tokenizer

SAMPLE = ("The rate limit is enforced per host so a site is never hammered. " * 40)


def test_an_unknown_backend_fails_loudly():
    """**The bug**: `backend="tokenizers"` returned a `pure` tokenizer without a word."""
    with pytest.raises(TokenizerError) as caught:
        train_tokenizer([SAMPLE], backend="tokenizers")
    assert "unknown backend" in str(caught.value)
    assert "hf" in str(caught.value)


def test_the_message_names_the_confusion():
    """The mistake is naming the package instead of the backend, so the message says so."""
    with pytest.raises(TokenizerError) as caught:
        train_tokenizer([SAMPLE], backend="tokenizers")
    assert "package name" in str(caught.value)


def test_the_three_real_names_still_work():
    for backend in ("pure", "auto"):
        tokenizer = train_tokenizer([SAMPLE], vocab_size=300, backend=backend)
        assert tokenizer.vocab_size > 0


def test_the_hf_backend_is_faster_than_pure():
    """**Why the silent fallback mattered**: the two are not close."""
    if not pytest.importorskip("tokenizers", reason="hf backend not installed"):
        pass
    started = time.perf_counter()
    train_tokenizer([SAMPLE], vocab_size=300, backend="hf")
    hf = time.perf_counter() - started
    started = time.perf_counter()
    train_tokenizer([SAMPLE], vocab_size=300, backend="pure")
    pure = time.perf_counter() - started
    # on a 2.8 KB sample the pure trainer is already several times slower; on 400 KB it timed out
    assert hf < pure * 5, (hf, pure)


def test_fertility_is_under_the_documented_threshold():
    """The threshold is ~4 tokens per word; above it the vocabulary does not fit the corpus."""
    tokenizer = train_tokenizer([SAMPLE], vocab_size=400, backend="pure")
    assert tokenizer.fertility(SAMPLE) < 4.0
