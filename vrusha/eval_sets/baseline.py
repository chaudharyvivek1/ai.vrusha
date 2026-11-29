"""A real baseline: SQLite's own full-text search, ranked by BM25.

Every retrieval project should be forced to answer one question: **is this better than
`grep`?** The honest form of that question is not `grep` but **SQLite FTS5 with BM25** --
it is in the standard library's database, it needs no model, and it is the thing anyone
would reach for first.

If vector retrieval does not beat it, the vector index has to justify itself on something
other than quality.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Sequence

#: FTS5 needs a query of bare terms; punctuation is a syntax error, not a no-op.
_WORD = re.compile(r"[A-Za-z\u0900-\u097F][A-Za-z\u0900-\u097F'-]+")


def _query(text: str) -> str:
    """`what was the revenue?` -> `"what" OR "was" OR "the" OR "revenue"`."""
    terms = [word for word in _WORD.findall(text.lower()) if len(word) > 1]
    return " OR ".join(f'"{word}"' for word in terms)


@dataclass
class Index:
    """An FTS5 table over the same chunks the vector index holds."""

    conn: object

    @classmethod
    def build(cls, store) -> "Index":
        conn = store.conn
        conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS fts_baseline "
                     "USING fts5(chunk_id UNINDEXED, body)")
        rows = conn.execute(
            "SELECT chunk_id, text FROM chunks WHERE active = 1").fetchall()
        conn.executemany("INSERT INTO fts_baseline (chunk_id, body) VALUES (?, ?)",
                         [(int(row["chunk_id"]), row["text"]) for row in rows])
        conn.commit()
        return cls(conn=conn)

    def search(self, text: str, k: int = 5) -> List[int]:
        """Chunk ids, best first. Empty when the query has no usable terms."""
        query = _query(text)
        if not query:
            return []
        try:
            rows = self.conn.execute(
                "SELECT chunk_id FROM fts_baseline WHERE fts_baseline MATCH ? "
                "ORDER BY bm25(fts_baseline) LIMIT ?", (query, int(k))).fetchall()
        except Exception:                     # noqa: BLE001 - a bad query is data
            return []
        return [int(row["chunk_id"]) for row in rows]


def compare(store, embedder, cfg: dict, questions: Sequence[dict], *,
            k: int = 5) -> Dict[str, object]:
    """The two retrievers on the same questions, scored the same way.

    `questions` is the same list `evaluate.py` uses: each has `question`, `document`
    and `keywords`. Both retrievers are scored by **whether the expected document is
    reached**, so the comparison is about retrieval and not about formatting.
    """
    import time

    from ..store.query import retrieve

    index = Index.build(store)
    chunk_doc = {int(row["chunk_id"]): int(row["doc_id"])
                 for row in store.conn.execute(
                     "SELECT chunk_id, doc_id FROM chunks WHERE active = 1")}
    # the expected document, by id
    wanted = {}
    for row in store.conn.execute("SELECT doc_id, url, title FROM documents"):
        wanted[str(row["url"])] = int(row["doc_id"])
        wanted[str(row["title"])] = int(row["doc_id"])

    def _doc_id(item) -> int:
        """`evaluate.Item` or a plain dict -- the set loader returns the former."""
        document = (item.get("document", "") if isinstance(item, dict)
                    else getattr(item, "document", ""))
        return wanted.get(str(document), -1)

    totals = {"vector": 0, "baseline": 0}
    seconds = {"vector": 0.0, "baseline": 0.0}
    answered = {"vector": 0, "baseline": 0}
    for item in questions:
        target = _doc_id(item)
        started = time.perf_counter()
        question = (item["question"] if isinstance(item, dict)
                    else getattr(item, "question", ""))
        hits = retrieve(store, embedder, question, cfg, top_k=k).hits
        seconds["vector"] += time.perf_counter() - started
        if any(chunk_doc.get(hit.chunk_id) == target for hit in hits):
            totals["vector"] += 1
        if hits:
            answered["vector"] += 1

        started = time.perf_counter()
        found = index.search(question, k=k)
        seconds["baseline"] += time.perf_counter() - started
        if any(chunk_doc.get(chunk) == target for chunk in found):
            totals["baseline"] += 1
        if found:
            answered["baseline"] += 1

    count = max(1, len(questions))
    return {"questions": len(questions), "k": k,
            "vector_recall": round(totals["vector"] / count, 3),
            "baseline_recall": round(totals["baseline"] / count, 3),
            "vector_ms": round(seconds["vector"] * 1000 / count, 2),
            "baseline_ms": round(seconds["baseline"] * 1000 / count, 2),
            "vector_answered": answered["vector"],
            "baseline_answered": answered["baseline"]}
