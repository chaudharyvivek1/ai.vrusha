"""V4 Part 49: the answer, not the retrieval.

Every measurement in this project scored **retrieval**. The product's output is the
**answer**, and it had never been scored — a pipeline can find the right passage and still
answer the wrong thing.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.evaluate import answers
from vrusha.harvest.fetch import Document
from vrusha.ingest import ingest_documents
from vrusha.languages import load_registry
from vrusha.rules import load_rules
from vrusha.store.db import Store
from vrusha.store.embed import HashEmbedder


@pytest.fixture(scope="module")
def indexed(tmp_path_factory):
    root = tmp_path_factory.mktemp("answer-eval")
    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(root)
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    body = "The rate limit is enforced per host and never exceeded. " * 20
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


def test_the_ceiling_and_the_selection_loss_are_reported(indexed):
    """**The number that names the problem.** A high ceiling with a low accuracy is a
    selection failure, not a retrieval one."""
    store, cfg, embedder = indexed
    report = answers(store, embedder, cfg,
                     [Item("what is the rate limit", "policy.md", ("rate", "limit"))])
    assert "ceiling" in report and "selection_loss" in report
    assert report["ceiling"] >= report["accuracy"]


def test_the_metrics_are_all_reported(indexed):
    store, cfg, embedder = indexed
    report = answers(store, embedder, cfg,
                     [Item("what is the rate limit", "policy.md", ("rate", "limit"))])
    for key in ("answered", "refused", "correct", "cited_right_document",
                "answer_rate", "accuracy", "citation_rate", "accuracy_given_evidence"):
        assert key in report, key


def test_a_question_it_can_answer_is_correct(indexed):
    store, cfg, embedder = indexed
    report = answers(store, embedder, cfg,
                     [Item("what is the rate limit", "policy.md", ("rate", "limit"))])
    assert report["answered"] == 1
    assert report["accuracy"] == 1.0


def test_the_conditional_is_reported_separately(indexed):
    """**The number that separates the two losses.** A low accuracy with a high citation
    rate means the answer layer is losing what retrieval delivered."""
    store, cfg, embedder = indexed
    report = answers(store, embedder, cfg,
                     [Item("what is the rate limit", "policy.md", ("rate", "limit"))])
    assert report["citation_rate"] == 1.0
    assert report["accuracy_given_evidence"] == 1.0


def test_an_unanswerable_question_is_not_scored_correct(indexed):
    store, cfg, embedder = indexed
    report = answers(store, embedder, cfg,
                     [Item("what is the quantum chromodynamic cross section",
                           "policy.md", ("gluon",))])
    assert report["correct"] == 0


def test_the_check_is_declared_weak_in_the_docstring(indexed):
    """A keyword match proves the answer **mentions** the right thing, not that it is
    right. Saying so is part of the measurement."""
    source = open(os.path.join(ROOT, "vrusha", "evaluate.py"), encoding="utf-8").read()
    assert "weak" in source.lower()
