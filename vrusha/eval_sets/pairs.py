"""Turn the evaluation triples into **training pairs**, with negatives that are free.

`docs/training/PLAN-TRAIN.md` Stage 2. The repository has 1,659 (question, document, fact)
triples and **zero answer labels**. A cross-encoder does not need answer labels — it needs
**rankings**, and the negatives are whatever retrieval already returned and got wrong.

So this builds:

    {"question": ..., "positive": <the passage that contains the fact>,
     "negatives": [<passages retrieval returned that do not>], "label": 1}

**The measurement this produces first is worth more than the file**: *how often is the positive
inside retrieval's top `window`?* That is the ceiling a cross-encoder trained on these pairs could
reach, and it is measurable **before any training happens**.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


@dataclass
class Pair:
    question: str
    positive: str
    negatives: List[str]
    document: str
    fact: str

    def to_dict(self) -> dict:
        return {"question": self.question, "positive": self.positive,
                "negatives": self.negatives, "label": 1}


def _fact_in(text: str, fact: str) -> bool:
    return bool(fact) and fact.lower() in (text or "").lower()


def build(store, embedder, cfg: dict, items: Sequence, *, window: int = 20,
          limit: int = 0) -> Dict[str, object]:
    """Build pairs, and report **how many questions could be trained at all**.

    A question is usable when its `fact` appears in **some retrieved passage** — that passage is
    the positive, and every other passage in the window is a negative.
    """
    from ..store.query import retrieve

    chosen = list(items)[:limit] if limit else list(items)
    pairs: List[Pair] = []
    no_positive = 0
    for item in chosen:
        question = getattr(item, "question", "") or item.get("question", "")
        fact = getattr(item, "fact", "") or item.get("fact", "")
        document = getattr(item, "document", "") or item.get("document", "")
        hits = retrieve(store, embedder, question, cfg, top_k=window).hits
        texts = [getattr(hit, "text", "") or "" for hit in hits]
        positives = [text for text in texts if _fact_in(text, fact)]
        if not positives:
            no_positive += 1
            continue
        positive = positives[0]
        negatives = [text for text in texts if text != positive][:window - 1]
        if not negatives:
            continue
        pairs.append(Pair(question=question, positive=positive, negatives=negatives,
                          document=document, fact=fact))

    usable = len(pairs)
    return {"questions": len(chosen), "pairs": usable,
            "no_positive_in_window": no_positive,
            "window": window,
            "ceiling": round(usable / len(chosen), 3) if chosen else 0.0,
            "mean_negatives": round(sum(len(p.negatives) for p in pairs) / usable, 1)
            if usable else 0.0,
            "items": pairs}
