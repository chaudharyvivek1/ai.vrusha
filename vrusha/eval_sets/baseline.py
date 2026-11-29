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
        # **`IF NOT EXISTS` keeps the rows.** Calling `build()` twice inserted every
        # chunk again, so `k=5` returned the same chunk five times and the baseline's
        # recall collapsed from 0.525 to 0.225 -- found by measuring the hybrid, which
        # builds the index a second time.
        conn.execute("DELETE FROM fts_baseline")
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


# ---------------------------------------------------------------------------
# The hybrid: FTS5 first, the embedder reranks
# ---------------------------------------------------------------------------


def hybrid(store, embedder, cfg: dict, question: str, *, k: int = 5,
           pool: int = 50) -> List[int]:
    """FTS5 picks `pool` candidates, the embedder orders them.

    **This is the combination wave 108's numbers pointed at and did not measure.**
    FTS5 is 5.8x faster but 0.20 worse on recall; the embedder is the reverse. A
    hybrid hopes to pay the lexical cost and collect the semantic benefit.

    **It can lose.** A document FTS5 does not reach in its top `pool` can never be
    returned, so the hybrid's recall is capped by the lexical pass. That is the risk
    this function exists to measure, not to hide.
    """
    import numpy as np

    from ..store.query import retrieve

    index = Index.build(store)
    candidates = index.search(question, k=pool)
    if not candidates:
        # the lexical pass found nothing: fall back to the vector index rather than
        # return an empty result. A hybrid that fails where its weaker half fails is
        # not a hybrid.
        return [hit.chunk_id for hit in
                retrieve(store, embedder, question, cfg, top_k=k).hits]

    rows = store.conn.execute(
        "SELECT chunk_id, text FROM chunks WHERE chunk_id IN "
        f"({','.join('?' * len(candidates))}) AND active = 1",
        [int(item) for item in candidates]).fetchall()
    if not rows:
        return []

    texts = [row["text"] for row in rows]
    ids = [int(row["chunk_id"]) for row in rows]
    matrix = embedder.encode(texts)
    query = embedder.encode_one(question)
    scores = matrix @ query
    order = np.argsort(-scores)[:k]
    return [ids[int(index)] for index in order]


def compare_hybrid(store, embedder, cfg: dict, questions: Sequence[dict], *,
                   k: int = 5, pool: int = 50) -> Dict[str, object]:
    """All three retrievers on the same questions, scored the same way."""
    import time

    from ..store.query import retrieve

    index = Index.build(store)
    chunk_doc = {int(row["chunk_id"]): int(row["doc_id"])
                 for row in store.conn.execute(
                     "SELECT chunk_id, doc_id FROM chunks WHERE active = 1")}
    wanted = {}
    for row in store.conn.execute("SELECT doc_id, url, title FROM documents"):
        wanted[str(row["url"])] = int(row["doc_id"])
        wanted[str(row["title"])] = int(row["doc_id"])

    def _doc_id(item) -> int:
        document = (item.get("document", "") if isinstance(item, dict)
                    else getattr(item, "document", ""))
        return wanted.get(str(document), -1)

    def _question(item) -> str:
        return (item["question"] if isinstance(item, dict)
                else getattr(item, "question", ""))

    totals = {"vector": 0, "baseline": 0, "hybrid": 0}
    seconds = {"vector": 0.0, "baseline": 0.0, "hybrid": 0.0}
    for item in questions:
        target, question = _doc_id(item), _question(item)

        started = time.perf_counter()
        hits = retrieve(store, embedder, question, cfg, top_k=k).hits
        seconds["vector"] += time.perf_counter() - started
        if any(chunk_doc.get(hit.chunk_id) == target for hit in hits):
            totals["vector"] += 1

        started = time.perf_counter()
        found = index.search(question, k=k)
        seconds["baseline"] += time.perf_counter() - started
        if any(chunk_doc.get(chunk) == target for chunk in found):
            totals["baseline"] += 1

        started = time.perf_counter()
        mixed = hybrid(store, embedder, cfg, question, k=k, pool=pool)
        seconds["hybrid"] += time.perf_counter() - started
        if any(chunk_doc.get(chunk) == target for chunk in mixed):
            totals["hybrid"] += 1

    count = max(1, len(questions))
    return {"questions": len(questions), "k": k, "pool": pool,
            "vector_recall": round(totals["vector"] / count, 3),
            "baseline_recall": round(totals["baseline"] / count, 3),
            "hybrid_recall": round(totals["hybrid"] / count, 3),
            "vector_ms": round(seconds["vector"] * 1000 / count, 2),
            "baseline_ms": round(seconds["baseline"] * 1000 / count, 2),
            "hybrid_ms": round(seconds["hybrid"] * 1000 / count, 2)}


def union(store, embedder, cfg: dict, question: str, *, k: int = 5,
          pool: int = 50) -> List[int]:
    """**Both retrievers propose, and the fused score decides.** Candidates are the *union*.

    Wave 110 tested the **intersection** hybrid — FTS5 first, the embedder reranks — and it did
    not pay: at every pool size it either matched the vector path at 6x the cost or lost recall
    outright. **The reason was structural: a reranker cannot return what the first pass did not
    fetch.**

    **A union has the opposite property.** `A ∪ B` is never smaller than `A`, so the candidate
    set of the union is **at least** the better half's — the only question is whether the ordering
    can find the right one inside `k`.

    **Wave 143 measured it, and the answer is no: 0.700 → 0.650 (pool 20) and 0.600 (pool 50), at
    8x the latency.**

    **The ranker is fixed and the candidate set grew, so more candidates means more chances to
    displace the right one.** A union cannot lose *candidates*; it can lose *recall at k*.

    **The two hybrids fail for opposite reasons and the same cause:**

        intersection   cannot return what the first pass did not fetch   (wave 110)
        union          cannot rank what the second pass added            (wave 143)

    **With a fixed ranker, the size of the candidate set does not help — only the quality of the
    ranker does.**
    """
    import numpy as np

    from ..store.query import retrieve

    index = Index.build(store)
    lexical = index.search(question, k=pool)
    semantic = [hit.chunk_id for hit in
                retrieve(store, embedder, question, cfg, top_k=pool).hits]

    # **the union, keeping order**: lexical first because it is cheap, then anything new
    candidates: List[int] = []
    seen: set = set()
    for chunk in list(lexical) + list(semantic):
        if chunk not in seen:
            seen.add(chunk)
            candidates.append(int(chunk))
    if not candidates:
        return []

    rows = store.conn.execute(
        "SELECT chunk_id, text FROM chunks WHERE chunk_id IN "
        f"({','.join('?' * len(candidates))}) AND active = 1",
        candidates).fetchall()
    if not rows:
        return []
    texts = [row["text"] for row in rows]
    ids = [int(row["chunk_id"]) for row in rows]
    matrix = embedder.encode(texts)
    query = embedder.encode_one(question)
    scores = matrix @ query
    order = np.argsort(-scores)[:k]
    return [ids[int(position)] for position in order]


def compare_union(store, embedder, cfg: dict, questions: Sequence[dict], *,
                  k: int = 5, pool: int = 50) -> Dict[str, object]:
    """Vector alone against the union, on the same questions."""
    import time

    from ..store.query import retrieve

    chunk_doc = {int(row["chunk_id"]): int(row["doc_id"])
                 for row in store.conn.execute(
                     "SELECT chunk_id, doc_id FROM chunks WHERE active = 1")}
    wanted = {}
    for row in store.conn.execute("SELECT doc_id, url, title FROM documents"):
        wanted[str(row["url"])] = int(row["doc_id"])
        wanted[str(row["title"])] = int(row["doc_id"])

    def _doc_id(item) -> int:
        document = (item.get("document", "") if isinstance(item, dict)
                    else getattr(item, "document", ""))
        return wanted.get(str(document), -1)

    def _question(item) -> str:
        return (item["question"] if isinstance(item, dict)
                else getattr(item, "question", ""))

    totals = {"vector": 0, "union": 0}
    seconds = {"vector": 0.0, "union": 0.0}
    for item in questions:
        target, question = _doc_id(item), _question(item)
        started = time.perf_counter()
        hits = retrieve(store, embedder, question, cfg, top_k=k).hits
        seconds["vector"] += time.perf_counter() - started
        if any(chunk_doc.get(hit.chunk_id) == target for hit in hits):
            totals["vector"] += 1

        started = time.perf_counter()
        found = union(store, embedder, cfg, question, k=k, pool=pool)
        seconds["union"] += time.perf_counter() - started
        if any(chunk_doc.get(chunk) == target for chunk in found):
            totals["union"] += 1

    count = max(1, len(questions))
    return {"questions": len(questions), "k": k, "pool": pool,
            "vector_recall": round(totals["vector"] / count, 3),
            "union_recall": round(totals["union"] / count, 3),
            "vector_ms": round(seconds["vector"] * 1000 / count, 2),
            "union_ms": round(seconds["union"] * 1000 / count, 2)}
