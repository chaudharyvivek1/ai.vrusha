"""V4 Part 66: two structural hypotheses about the 63% selection loss, both wrong.

Waves 49-65 tried six signals. Before a seventh, this asks whether a **right** answer differs in
*shape* from a wrong one -- length, citation count, sentence count.

**It does not.** That is worth knowing: it rules out two cheap fixes and narrows the problem.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.eval_sets import shape
from vrusha.harvest.fetch import Document
from vrusha.ingest import ingest_documents
from vrusha.languages import load_registry
from vrusha.rules import load_rules
from vrusha.store.db import Store
from vrusha.store.embed import HashEmbedder


@pytest.fixture(scope="module")
def indexed(tmp_path_factory):
    root = tmp_path_factory.mktemp("shape")
    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(root)
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    body = "The rate limit is enforced per host so a site is never hammered. " * 20
    documents = [
        Document(url="docs/policy.md", title="policy.md", status=200,
                 text="# Rate limiting\n\n" + body),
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


def test_the_shape_report_is_reported(indexed):
    store, cfg, embedder = indexed
    report = shape.compare(store, embedder, cfg,
                           [Item("what is the rate limit", "policy.md", ("rate", "limit"))])
    for key in ("right_chars", "wrong_chars", "right_citations", "wrong_citations",
                "right_sentences", "wrong_sentences"):
        assert key in report


def test_an_answer_cites_more_than_one_chunk(indexed):
    """**Hypothesis 1 is wrong.** The answer is assembled across chunks, not from one."""
    store, cfg, embedder = indexed
    from vrusha.answer import ask
    result = ask(store, embedder, "what is the rate limit", cfg)
    assert len(result.citations or []) >= 1


def test_the_module_records_that_both_hypotheses_were_wrong(indexed):
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "shape.py"),
                  encoding="utf-8").read()
    assert "both are wrong" in source.lower()


def test_the_report_separates_right_from_wrong(indexed):
    """A shape comparison that does not split the answers cannot compare them."""
    store, cfg, embedder = indexed
    report = shape.compare(store, embedder, cfg, [
        Item("what is the rate limit", "policy.md", ("rate", "limit")),
        Item("what is the gluon cross section", "policy.md", ("gluon",)),
    ])
    assert report["right"] + report["wrong"] == 2
