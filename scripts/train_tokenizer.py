"""Train the 8192 vocabulary, and prove it round-trips bytes it never saw.

    python scripts/train_tokenizer.py                    # train, then measure
    python scripts/train_tokenizer.py --vocab 8192 --heldout-bytes 100000

The default output is `data/tokens/tokenizer.json`, the path `vrusha tokenize`
writes and `.gitignore` covers: a vocabulary is a build artifact, not source.

Why this exists as a script and not only as a test: 8192 merges is minutes of
work and produces a file, so it does not belong in `pytest`. What the test does
is the same property on a vocabulary small enough to train inside a second, plus
a check of this script's saved artifact when one is on disk.

The held-out set is chosen by a hash of the file path, not by taking a slice, so
it is the same 100 KB on every machine and no file is half-in and half-out.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.tokens.bpe import PureBPE, Tokenizer  # noqa: E402

CORPUS_GLOBS = ["docs/**/*.md", "vrusha/**/*.py", "tests/*.py", "README.md", "*.md"]


def corpus_files() -> list[str]:
    seen: dict[str, None] = {}
    for pattern in CORPUS_GLOBS:
        for path in sorted(glob.glob(os.path.join(ROOT, pattern), recursive=True)):
            if os.path.isfile(path) and not path.endswith(".meta.json"):
                seen[path] = None
    return list(seen)


def split(files: list[str], heldout_bytes: int) -> tuple[list[str], list[str], int]:
    """Train/held-out by path hash, until the held-out side holds enough bytes."""
    ranked = sorted(files, key=lambda p: hashlib.sha256(
        os.path.relpath(p, ROOT).encode("utf-8")).hexdigest())
    held, held_bytes = [], 0
    for path in ranked:
        if held_bytes >= heldout_bytes:
            break
        held.append(path)
        held_bytes += os.path.getsize(path)
    held_set = set(held)
    train = [p for p in files if p not in held_set]
    return train, held, held_bytes


def read(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vocab", type=int, default=8192)
    ap.add_argument("--heldout-bytes", type=int, default=100_000)
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "tokens", "tokenizer.json"))
    ap.add_argument("--max-chars", type=int, default=2_000_000)
    ap.add_argument("--min-freq", type=int, default=2)
    args = ap.parse_args()

    files = corpus_files()
    train_paths, held_paths, held_bytes = split(files, args.heldout_bytes)
    train_text = "\n".join(read(p) for p in train_paths)
    held_text = "\n".join(read(p) for p in held_paths)[: args.heldout_bytes]
    train_bytes = len(train_text.encode("utf-8"))
    print(f"corpus      {len(files)} files, {train_bytes:,} train bytes in "
          f"{len(train_paths)} files")
    print(f"held out    {len(held_paths)} files, {len(held_text.encode('utf-8')):,} bytes "
          f"(by path hash, disjoint from train)")

    started = time.perf_counter()
    inner = PureBPE.train([train_text], vocab_size=args.vocab,
                          min_frequency=args.min_freq, max_chars=args.max_chars)
    elapsed = time.perf_counter() - started
    tokenizer = Tokenizer(inner, "pure", inner.vocab_size, args.out)
    tokenizer.save(args.out)

    ids = tokenizer.encode(held_text)
    back = tokenizer.decode(ids)
    round_trips = back == held_text
    fertility = tokenizer.fertility(held_text)
    payload = {
        "path": args.out,
        "vocab_size": inner.vocab_size,
        "merges": len(inner.merges),
        "backend": "pure",
        "train_bytes": train_bytes,
        "heldout_bytes": len(held_text.encode("utf-8")),
        "heldout_files": len(held_paths),
        "heldout_tokens": len(ids),
        "round_trips": round_trips,
        "fertility": round(fertility, 3),
        "seconds": round(elapsed, 1),
    }
    print(json.dumps(payload, indent=2))
    if not round_trips:
        first = next(i for i, (a, b) in enumerate(zip(back, held_text)) if a != b)
        print(f"ROUND TRIP FAILED at character {first}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
