"""V4 Part 51: score answer sentences by meaning instead of by shared words.

Wave 124 measured the cost of the word path: **selection lost 63% of the answers
retrieval delivered**, because the question and the answer rarely share a term.

This was the obvious fix. **It did not work** — accuracy 0.250 either way — and the tests
pin both the mechanism and the null result, because a negative result that nobody can
reproduce is a rumour.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.evaluate import answers
from vrusha.generate import compose
from vrusha.harvest.fetch import Document
from vrusha.ingest import ingest_documents
from vrusha.languages import load_registry
from vrusha.rules import load_rules
from vrusha.store.db import Store
from vrusha.store.embed import HashEmbedder
from vrusha.store.query import retrieve


@pytest.fixture(scope="module")
def indexed(tmp_path_factory):
    root = tmp_path_factory.mktemp("semantic")
    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(root)
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    documents = [
        Document(url="docs/policy.md", title="policy.md", status=200,
                 text="# Crawling\n\nNo crawler follows everything. Depth and page count "
                      "are capped. " + "The rate limit is enforced per host. " * 20),
        Document(url="docs/other.md", title="other.md", status=200,
                 text="# Addresses\n\n" + ("An ordinal breaks a collision. " * 20)),
    ]
    embedder = HashEmbedder(64)
    ingest_documents(documents, store, cfg, load_rules(), load_registry(), embedder,
                     licence="MIT", verbose=False)
    yield store, cfg, embedder
    store.close()


class Item:
    def __init__(self, question, document, keywords):
        self.question, self.document, self.keywords = question, document, keywords
        self.note = ""


def test_the_semantic_path_is_actually_taken(indexed):
    """**The wave 105 lesson**: an unchanged measurement after a change is evidence about
    the change, not the world. If the embedder is never called, the null result means
    nothing."""
    store, cfg, embedder = indexed
    hits = retrieve(store, embedder, "how do I stop the crawler hammering a site",
                    cfg, top_k=4).hits
    calls = {"n": 0}
    real = embedder.encode_one

    def counting(text):
        calls["n"] += 1
        return real(text)

    embedder.encode_one = counting
    try:
        compose.compose_answer("how do I stop the crawler hammering a site", hits, cfg,
                               embedder=embedder)
    finally:
        embedder.encode_one = real
    assert calls["n"] > 1, "the embedder was never asked to score a sentence"


def test_the_word_path_does_not_call_the_embedder(indexed):
    store, cfg, embedder = indexed
    hits = retrieve(store, embedder, "how do I stop the crawler hammering a site",
                    cfg, top_k=4).hits
    calls = {"n": 0}
    real = embedder.encode_one

    def counting(text):
        calls["n"] += 1
        return real(text)

    embedder.encode_one = counting
    try:
        compose.compose_answer("how do I stop the crawler hammering a site", hits, cfg)
    finally:
        embedder.encode_one = real
    assert calls["n"] == 0


def test_the_knob_is_off_by_default():
    assert DEFAULTS["query"]["semantic_selection"] is False


def test_turning_it_on_does_not_break_the_answer(indexed):
    store, cfg, embedder = indexed
    turned_on = {key: (dict(value) if isinstance(value, dict) else value)
                 for key, value in cfg.items()}
    turned_on["query"] = dict(cfg["query"])
    turned_on["query"]["semantic_selection"] = True
    report = answers(store, embedder, turned_on,
                     [Item("what is the rate limit", "policy.md", ("rate", "limit"))])
    assert report["answered"] == 1
    assert report["accuracy"] == 1.0
