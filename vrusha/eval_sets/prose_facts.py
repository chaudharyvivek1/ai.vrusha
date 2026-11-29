"""A fact set for **natural prose**, and the signal it tests.

Wave 132 measured the identifier bonus's scope: **38.8% of documentation sentences carry an
identifier, 0.1% of Wikipedia's do.** The bonus is inert on prose because prose names no
settings.

**Prose names other things**: companies, places, people, dates, quantities. This set is built
the same way as the identifier set — **extracted from the text, so every fact is present by
construction** — but the fact is a **number** or a **capitalised name**, and the signal tested
is a bonus for sentences that contain one.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import List, Tuple

#: A quantity: a number with optional thousands separators and a unit-ish suffix.
_NUMBER = re.compile(r"\b\d[\d,.]{1,12}\b")
#: Two or more capitalised words in a row, not at the start of a sentence.
_PROPER = re.compile(r"(?<!^)(?<![.!?]\s)\b([A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,}){1,2})\b")
_SENTENCE = re.compile(r"(?<=[.!?])\s+")


@dataclass
class ProseItem:
    question: str
    document: str
    fact: str
    kind: str

    def to_dict(self) -> dict:
        return {"question": self.question, "document": self.document,
                "fact": self.fact, "kind": self.kind}


def build(folder: str, *, limit: int = 2000) -> List[ProseItem]:
    """`limit` defaults to the corpus's full yield.

    **Wave 61 measured this set at 400 items and read p = 0.16 as a falsification; wave 62 ran
    all 1,259 and found p < 0.0001.** The cap was the reason the effect was invisible.
    """
    """A question per document, with a fact drawn from its body.

    The question is the document's opening subject, which is how a reader would ask about it;
    the fact is a number or a proper name from the body. **The fact is never in the question**
    -- asserted, because a question holding its answer measures an echo.
    """
    items: List[ProseItem] = []
    seen = set()
    for name in sorted(os.listdir(folder)):
        if not name.endswith((".txt", ".md")):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        first = text.strip().split("\n", 1)[0].strip()
        subject = re.split(r"\s+is\s+|\s+was\s+|\s*\(", first)[0].strip(" ,.")
        if not (6 <= len(subject) <= 70):
            subject = os.path.splitext(name)[0].replace("-", " ")
        for sentence in _SENTENCE.split(text):
            if len(sentence) < 40:
                continue
            match = _NUMBER.search(sentence)
            kind = "number"
            if not match:
                match = _PROPER.search(sentence)
                kind = "proper"
            if not match:
                continue
            fact = match.group(0).strip()
            if len(fact) < 3 or fact.lower() in subject.lower():
                continue
            key = (subject.lower(), fact.lower())
            if key in seen:
                continue
            seen.add(key)
            items.append(ProseItem(
                question=f"what does the article say about {subject.lower()}?",
                document=name, fact=fact, kind=kind))
            if len(items) >= limit:
                return items
    return items


def evaluate(store, embedder, cfg: dict, folder: str, *, top_k: int = 8) -> dict:
    from ..answer import ask

    items = build(folder)
    correct = 0
    outcomes: List[bool] = []
    for item in items:
        result = ask(store, embedder, item.question, cfg, top_k=top_k)
        body = (result.text or "").lower()
        hit = (not result.refused) and item.fact.lower() in body
        outcomes.append(hit)
        correct += 1 if hit else 0
    count = max(1, len(items))
    return {"questions": len(items), "correct": correct,
            "accuracy": round(correct / count, 3), "outcomes": outcomes}
