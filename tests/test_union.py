"""V4 Part 68: the union hybrid — worse than vector alone, and the reason completes the picture.

Wave 110 tested the **intersection** hybrid (FTS5 first, embedder reranks) and it did not pay: a
reranker cannot return what the first pass did not fetch.

A **union** has the opposite property — `A ∪ B` is never smaller than `A` — so its recall should be
at least the better half's. **It is not**, and the reason is the one wave 110 could not see.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.eval_sets import baseline
from vrusha.harvest.fetch import Document
from vrusha.ingest import ingest_documents
from vrusha.languages import load_registry
from vrusha.rules import load_rules
from vrusha.store.db import Store
from vrusha.store.embed import HashEmbedder


@pytest.fixture(scope="module")
def indexed(tmp_path_factory):
    root = tmp_path_factory.mktemp("union")
    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(root)
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    documents = [
        Document(url="docs/a.md", title="a.md", status=200,
                 text="the licence gate refuses a page with no licence recorded " * 20),
        Document(url="docs/b.md", title="b.md", status=200,
                 text="address collisions are broken by an ordinal so neither is lost " * 20),
    ]
    embedder = HashEmbedder(64)
    ingest_documents(documents, store, cfg, load_rules(), load_registry(), embedder,
                     licence="MIT", verbose=False)
    yield store, cfg, embedder
    store.close()


def test_the_union_returns_at_most_k(indexed):
    store, cfg, embedder = indexed
    assert len(baseline.union(store, embedder, cfg, "licence gate", k=3, pool=10)) <= 3


def test_the_union_survives_a_query_with_no_lexical_terms(indexed):
    """The lexical half may find nothing; the semantic half still has to answer."""
    store, cfg, embedder = indexed
    found = baseline.union(store, embedder, cfg, "zzzznothing", k=3, pool=10)
    assert isinstance(found, list)


def test_the_comparison_reports_both_sides(indexed):
    store, cfg, embedder = indexed
    report = baseline.compare_union(store, embedder, cfg,
                                    [{"question": "what does the licence gate do",
                                      "document": "docs/a.md", "keywords": ["licence"]}],
                                    k=3, pool=10)
    for key in ("vector_recall", "union_recall", "vector_ms", "union_ms"):
        assert key in report


def test_the_module_records_that_a_union_can_lose(indexed):
    """**The measurement that is easy to get wrong**: `A ∪ B` cannot lose *candidates*, but it
    can lose *recall at k*, because the ranker is fixed and more candidates means more chances to
    displace the right one."""
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "baseline.py"),
                  encoding="utf-8").read()
    assert "cannot rank what the second pass added" in source.lower() or \
           "displace" in source.lower()
