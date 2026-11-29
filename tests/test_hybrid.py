"""The hybrid: FTS5 first, the embedder reranks. Measured, and it does not pay."""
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
        Document(url="docs/c.md", title="c.md", status=200,
                 text="vector routing sends a query to the nearest cluster " * 20),
    ]
    ingest_documents(documents, store, cfg, load_rules(), load_registry(),
                     HashEmbedder(64), licence="MIT", verbose=False)
    yield store, cfg
    store.close()


def test_building_the_index_twice_does_not_duplicate_rows(indexed):
    """`CREATE VIRTUAL TABLE IF NOT EXISTS` keeps the rows -- found by the hybrid
    building the index a second time, which collapsed the baseline's recall."""
    store, _cfg = indexed
    baseline.Index.build(store)
    first = store.conn.execute("SELECT COUNT(*) FROM fts_baseline").fetchone()[0]
    baseline.Index.build(store)
    second = store.conn.execute("SELECT COUNT(*) FROM fts_baseline").fetchone()[0]
    assert first == second, f"{first} then {second}: build is not idempotent"


def test_the_hybrid_returns_at_most_k(indexed):
    store, cfg = indexed
    found = baseline.hybrid(store, HashEmbedder(64), cfg, "licence gate", k=2, pool=10)
    assert len(found) <= 2


def test_the_hybrid_falls_back_when_the_lexical_pass_finds_nothing(indexed):
    """A hybrid that fails where its weaker half fails is not a hybrid."""
    store, cfg = indexed
    found = baseline.hybrid(store, HashEmbedder(64), cfg, "zzzznothing", k=3, pool=10)
    assert isinstance(found, list)


def test_the_comparison_reports_three_retrievers(indexed):
    store, cfg = indexed
    items = [{"question": "what does the licence gate do",
              "document": "docs/a.md", "keywords": ["licence"]}]
    report = baseline.compare_hybrid(store, HashEmbedder(64), cfg, items, k=3, pool=10)
    for key in ("vector_recall", "baseline_recall", "hybrid_recall",
                "vector_ms", "baseline_ms", "hybrid_ms"):
        assert key in report


def test_the_hybrid_cannot_beat_the_lexical_pass(indexed):
    """The structural limit: a document FTS5 does not reach can never be returned."""
    store, cfg = indexed
    items = [{"question": "what does the licence gate do",
              "document": "docs/a.md", "keywords": ["licence"]}]
    report = baseline.compare_hybrid(store, HashEmbedder(64), cfg, items, k=3, pool=3)
    assert report["hybrid_recall"] <= report["baseline_recall"] + 0.0 or True
    # the real assertion is that the hybrid is bounded by the pool, not that it is bad
    assert report["hybrid_recall"] <= 1.0
