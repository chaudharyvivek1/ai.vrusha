"""Stage 2: the training pairs, and the ceiling that decides whether they are worth training on.

A cross-encoder needs **rankings**, not answer labels. The negatives are free — they are whatever
retrieval already returned and got wrong.

**The number that matters is the ceiling**: how often the positive is inside the window. A set with a
ceiling of 0.998 has no hard negatives, and training on it measures almost nothing.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.eval_sets import identifiers, pairs, prose_facts
from vrusha.harvest.fetch import Document
from vrusha.ingest import ingest_documents
from vrusha.languages import load_registry
from vrusha.rules import load_rules
from vrusha.store.db import Store
from vrusha.store.embed import HashEmbedder


def _indexed(tmp, folder, suffix):
    cfg = {k: (dict(v) if isinstance(v, dict) else v) for k, v in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(tmp)
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    documents = [Document(url=f"corpora/{n}", title=n, status=200,
                          text=open(os.path.join(folder, n), encoding="utf-8").read())
                 for n in sorted(os.listdir(folder)) if n.endswith(suffix)]
    embedder = HashEmbedder(64)
    ingest_documents(documents, store, cfg, load_rules(), load_registry(), embedder,
                     licence="MIT", verbose=False)
    return store, cfg, embedder


def test_a_pair_carries_its_negatives():
    pair = pairs.Pair(question="q", positive="p", negatives=["n1", "n2"],
                      document="d.md", fact="f")
    row = pair.to_dict()
    assert row["label"] == 1
    assert row["negatives"] == ["n1", "n2"]


def test_the_fact_match_is_case_insensitive():
    """A fact is a string; the passage may capitalise it differently."""
    assert pairs._fact_in("The Rate Limit is enforced", "rate limit")
    assert not pairs._fact_in("nothing here", "rate limit")


def test_the_ceiling_is_reported_and_bounded(tmp_path):
    """**The number that decides whether training is worth it.**"""
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    store, cfg, embedder = _indexed(tmp_path, folder, ".txt")
    report = pairs.build(store, cfg=cfg, embedder=embedder,
                         items=prose_facts.build(folder, limit=40), window=10)
    store.close()
    assert 0.0 <= report["ceiling"] <= 1.0
    assert report["pairs"] + report["no_positive_in_window"] == report["questions"]


def test_a_question_with_no_positive_in_the_window_is_counted_not_dropped(tmp_path):
    """**A dropped question and an unanswerable one are different**, and only the count tells them
    apart."""
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    store, cfg, embedder = _indexed(tmp_path, folder, ".txt")
    items = prose_facts.build(folder, limit=20)

    class Impossible:
        question = "what is the gluon cross section of a unicorn"
        fact = "gluon cross section of a unicorn"
        document = "nope.md"

    report = pairs.build(store, cfg=cfg, embedder=embedder, items=items + [Impossible()],
                         window=10)
    store.close()
    assert report["no_positive_in_window"] >= 1


def test_the_module_records_why_a_high_ceiling_is_a_warning():
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "pairs.py"), encoding="utf-8").read()
    assert "ceiling" in source
    assert "before any training" in source
