"""What shape is a **right** answer, compared with a wrong one?

Waves 49-65 tried six signals. Wave 66 asks a different question: **before building another
signal, is there a shape difference at all?** Two hypotheses, both cheap to test:

1. **Single-chunk assembly** — the answer only uses one retrieved chunk, so a fact split across
   two chunks can never be assembled.
2. **Dilution** — the answer quotes too many sentences, so the right one is buried.

**Both are wrong**, and measuring them is how the next attempt knows not to try them.
"""
from __future__ import annotations

from typing import Dict, List, Sequence


def compare(store, embedder, cfg: dict, items: Sequence, *, top_k: int = 8) -> Dict:
    """Answer length, citation count and sentence count for right and wrong answers."""
    from ..answer import ask

    right: List[Dict] = []
    wrong: List[Dict] = []
    for item in items:
        question = item.question if hasattr(item, "question") else item["question"]
        keywords = (item.keywords if hasattr(item, "keywords") else item.get("keywords", ()))
        result = ask(store, embedder, question, cfg, top_k=top_k)
        text = result.text or ""
        body = text.lower()
        ok = bool(keywords) and all(word.lower() in body for word in keywords)
        shape = {"chars": len(text),
                 "citations": len(result.citations or []),
                 "sentences": len([part for part in text.split(". ") if len(part) > 20])}
        (right if ok else wrong).append(shape)

    def mean(rows: List[Dict], key: str) -> float:
        return round(sum(row[key] for row in rows) / len(rows), 1) if rows else 0.0

    return {"right": len(right), "wrong": len(wrong),
            "right_chars": mean(right, "chars"), "wrong_chars": mean(wrong, "chars"),
            "right_citations": mean(right, "citations"),
            "wrong_citations": mean(wrong, "citations"),
            "right_sentences": mean(right, "sentences"),
            "wrong_sentences": mean(wrong, "sentences")}
