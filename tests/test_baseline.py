"""The baseline table: vector retrieval against SQLite's own FTS5 + BM25."""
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


@pytest.fixture()
def indexed(tmp_path):
    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(tmp_path / "store")
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    documents = [
        Document(url="docs/a.md", title="a.md", status=200,
                 text="the licence gate refuses a page with no licence recorded " * 20),
        Document(url="docs/b.md", title="b.md", status=200,
                 text="address collisions are broken by an ordinal so neither is lost " * 20),
    ]
    ingest_documents(documents, store, cfg, load_rules(), load_registry(),
                     HashEmbedder(64), licence="MIT", verbose=False)
    yield store, cfg
    store.close()


def test_the_index_is_built_over_the_same_chunks(indexed):
    store, _cfg = indexed
    index = baseline.Index.build(store)
    chunks = store.conn.execute(
        "SELECT COUNT(*) FROM chunks WHERE active = 1").fetchone()[0]
    rows = store.conn.execute("SELECT COUNT(*) FROM fts_baseline").fetchone()[0]
    assert rows == chunks


def test_a_matching_query_returns_a_chunk(indexed):
    store, _cfg = indexed
    index = baseline.Index.build(store)
    assert index.search("licence gate", k=3)


def test_a_query_with_no_terms_returns_nothing(indexed):
    store, _cfg = indexed
    index = baseline.Index.build(store)
    assert index.search("?!", k=3) == []


def test_fts_syntax_is_not_a_crash(indexed):
    """`AND`, `*` and quotes are FTS5 syntax; a question containing them must not raise."""
    store, _cfg = indexed
    index = baseline.Index.build(store)
    for text in ("what AND where", "licence*", '"quoted"', "a OR b", "NOT this"):
        index.search(text, k=3)


def test_the_comparison_reports_both_sides(indexed):
    store, cfg = indexed
    items = [{"question": "what does the licence gate do",
              "document": "docs/a.md", "keywords": ["licence"]}]
    report = baseline.compare(store, HashEmbedder(64), cfg, items, k=3)
    for key in ("vector_recall", "baseline_recall", "vector_ms", "baseline_ms"):
        assert key in report
    assert report["questions"] == 1


def test_both_retrievers_are_scored_the_same_way(indexed):
    """A comparison where one side is scored more kindly is not a comparison."""
    store, cfg = indexed
    items = [{"question": "what does the licence gate do",
              "document": "docs/a.md", "keywords": ["licence"]}]
    report = baseline.compare(store, HashEmbedder(64), cfg, items, k=3)
    assert report["vector_recall"] in (0.0, 1.0)
    assert report["baseline_recall"] in (0.0, 1.0)
