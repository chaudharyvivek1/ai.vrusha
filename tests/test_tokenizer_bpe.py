"""m2-tokenizer: an 8192 byte-level BPE whose decode is the exact inverse of encode.

Two claims are pinned here, and they are different claims.

**1. The fast trainer is the same trainer.** `_train_merges` replaced a loop that
recounted every pair in the corpus for every merge, which could not finish 7933
merges on a 2.6 MB corpus inside an hour. A faster trainer that picks different
merges is a different vocabulary, so the merge lists are compared against the
naive reference on real text — equality, not similarity.

**2. The round trip is byte-exact, on bytes the trainer never saw.** The
held-out set is chosen by a hash of the file path, so it is the same set on
every machine and no file is half-trained and half-tested.

The full 8192 vocabulary takes ~50 s to train, so the artifact check skips when
`data/tokens/tokenizer.json` is absent — the property itself is tested at a
vocabulary size small enough to train inside a test.
"""
import glob
import hashlib
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.tokens.bpe import (  # noqa: E402
    BYTE_OFFSET,
    SPECIALS,
    PureBPE,
    Tokenizer,
    _train_merges,
    _train_merges_naive,
    train_tokenizer,
)

ARTIFACT = os.path.join(ROOT, "data", "tokens", "tokenizer.json")
HELDOUT_BYTES = 100_000


def _docs():
    return sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))


def _split(heldout_bytes: int = HELDOUT_BYTES):
    """Train/held-out by path hash. Same answer on every machine."""
    paths = _docs()
    if len(paths) < 4:
        pytest.skip("no docs/ tree to draw a corpus from")
    ranked = sorted(paths, key=lambda p: hashlib.sha256(
        os.path.relpath(p, ROOT).encode("utf-8")).hexdigest())
    held, size = [], 0
    for path in ranked:
        if size >= heldout_bytes:
            break
        held.append(path)
        size += os.path.getsize(path)
    held_set = set(held)
    train = [p for p in paths if p not in held_set]
    return train, held


def _read(paths):
    return "\n".join(open(p, "r", encoding="utf-8", errors="ignore").read() for p in paths)


def _base_vocab():
    return list(SPECIALS) + [bytes([i]).decode("latin-1") for i in range(256)]


# --------------------------------------------------------------------------
# 1. the fast trainer and the reference trainer agree
# --------------------------------------------------------------------------

def _word_counts(text):
    from collections import Counter
    from vrusha.tokens.bpe import _WORD
    words = {}
    for word, count in Counter(_WORD.findall(text)).items():
        key = tuple(BYTE_OFFSET + b for b in word.encode("utf-8"))
        words[key] = words.get(key, 0) + count
    return words


def test_the_fast_trainer_picks_the_same_merges_as_the_reference():
    """Equality on real prose: same count, same order, same pairs."""
    train, _ = _split()
    text = _read(train)[:20_000]
    words = _word_counts(text)
    assert len(words) > 500, "the slice is too thin to be a test"

    reference = _train_merges_naive(dict(words), _base_vocab(), 250, 2)
    fast = _train_merges(dict(words), _base_vocab(), 250, 2)

    assert len(reference) == 250
    assert fast == reference


def test_the_fast_trainer_agrees_with_the_reference_on_a_tie_heavy_corpus():
    """Ties are broken by the higher pair; both trainers must break them alike."""
    text = "aa ab ac ad ba bb bc bd ca cb cc cd da db dc dd " * 40
    words = _word_counts(text)
    reference = _train_merges_naive(dict(words), _base_vocab(), 60, 1)
    fast = _train_merges(dict(words), _base_vocab(), 60, 1)
    assert fast == reference


# --------------------------------------------------------------------------
# 2. the round trip, on bytes that were never trained on
# --------------------------------------------------------------------------

def test_decode_is_the_inverse_of_encode_on_heldout_bytes():
    """100 KB of held-out text, byte for byte. The task's own acceptance line."""
    train, held = _split()
    tokenizer = train_tokenizer([_read(train)], vocab_size=512, backend="pure")
    text = _read(held)
    assert len(text.encode("utf-8")) >= HELDOUT_BYTES, "held-out side is short"

    ids = tokenizer.encode(text)
    assert ids, "encoded nothing"
    assert tokenizer.decode(ids) == text
    assert tokenizer.decode(ids).encode("utf-8") == text.encode("utf-8")


def test_the_round_trip_survives_whitespace_and_unicode():
    """The lossy bug this guards: splitting on \\S+ and dropping the gaps."""
    tokenizer = train_tokenizer([_read(_split()[0])], vocab_size=400, backend="pure")
    for text in [
        "",
        " ",
        "   ",
        "a  b   c",
        "\n\n\t x \r\n",
        "numeric address places a unit",
        "भारतीय रिज़र्व बैंक",
        "Ελληνικά, русский, 日本語, 한국어",
        "emoji 🙂🙃 and combining é",
        "zero\x00byte",
    ]:
        assert tokenizer.decode(tokenizer.encode(text)) == text, repr(text)


def test_every_byte_value_round_trips():
    """A byte-level vocabulary has no unrepresentable input; prove all 256."""
    tokenizer = train_tokenizer([_read(_split()[0])], vocab_size=400, backend="pure")
    raw = bytes(range(256))
    text = raw.decode("latin-1")
    # latin-1 maps every byte to a character, so this is a lossless carrier
    assert tokenizer.decode(tokenizer.encode(text)).encode("latin-1") == raw


def test_a_trained_vocabulary_is_smaller_than_raw_bytes():
    """Fertility below the documented threshold of ~4 tokens per word."""
    tokenizer = train_tokenizer([_read(_split()[0])], vocab_size=512, backend="pure")
    text = "the address tree holds a unit of data in a path"
    assert tokenizer.fertility(text) < 4.0


# --------------------------------------------------------------------------
# 3. the artifact this hour trained, if it is on disk
# --------------------------------------------------------------------------

@pytest.mark.skipif(not os.path.exists(ARTIFACT),
                    reason="no trained vocabulary on disk; run scripts/train_tokenizer.py")
def test_the_trained_vocabulary_is_8192_and_round_trips_heldout_bytes():
    tokenizer = Tokenizer.load(ARTIFACT)
    assert tokenizer.backend == "pure"
    assert tokenizer.vocab_size == 8192
    assert len(tokenizer._inner.merges) == 8192 - len(SPECIALS) - 256

    _, held = _split()
    text = _read(held)[:HELDOUT_BYTES]
    assert tokenizer.decode(tokenizer.encode(text)) == text


@pytest.mark.skipif(not os.path.exists(ARTIFACT),
                    reason="no trained vocabulary on disk; run scripts/train_tokenizer.py")
def test_the_trained_vocabulary_survives_a_save_and_load(tmp_path):
    tokenizer = Tokenizer.load(ARTIFACT)
    path = str(tmp_path / "copy.json")
    tokenizer.save(path)
    again = Tokenizer.load(path)
    assert again.vocab_size == tokenizer.vocab_size
    probe = "a numeric address, भारतीय, 日本語"
    assert again.encode(probe) == tokenizer.encode(probe)


def test_pure_bpe_special_token_ids_never_move():
    """A resize must not shift <pad>/<bos>/<eos>: they are pinned at 0, 1, 2."""
    tokenizer = train_tokenizer([_read(_split()[0])], vocab_size=320, backend="pure")
    assert tokenizer.encode("x", add_specials=True)[0] == 1
    assert tokenizer.encode("x", add_specials=True)[-1] == 2
    assert tokenizer.token_of(0) == "<pad>"
    assert tokenizer.token_of(3 + ord("a")) == "a"
