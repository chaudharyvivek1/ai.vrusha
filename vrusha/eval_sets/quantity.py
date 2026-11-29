"""Questions that **ask for a quantity**, built from the corpus.

Waves 59-63 produced three conditions for a signal to rank:

1. fire on a minority of candidates
2. be what the question asks for
3. not compete with a better signal

**Every signal so far was sentence-level**, so condition 2 was a hope rather than a fact. This set
makes it a fact: the question is built to ask for a number, and the signal fires only on numbers.

**If a question-dependent signal cannot beat the baseline here, the three-condition rule is not
enough either** -- and that is worth knowing.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import List

_NUMBER = re.compile(r"\b\d[\d,.]{0,12}\b")
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
#: Words that make a question ask for a quantity.
_ASKING = ("how many", "how much", "what percentage", "what share", "when did", "what year")


@dataclass
class QuantityItem:
    question: str
    document: str
    fact: str

    def to_dict(self) -> dict:
        return {"question": self.question, "document": self.document, "fact": self.fact}


def asks_for_quantity(question: str) -> bool:
    """Does this question ask for a number?

    **This is the whole point of the set**: the bonus applies only where the question asks, so
    condition 2 is satisfied by construction rather than by hope.
    """
    lowered = question.lower()
    return any(marker in lowered for marker in _ASKING)


def build(folder: str, *, limit: int = 600) -> List[QuantityItem]:
    items: List[QuantityItem] = []
    seen = set()
    for name in sorted(os.listdir(folder)):
        if not name.endswith((".txt", ".md")):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        first = text.strip().split("\n", 1)[0]
        subject = re.split(r"\s+is\s+|\s+was\s+|\s*\(", first)[0].strip(" ,.").lower()
        if not (4 <= len(subject) <= 70):
            subject = os.path.splitext(name)[0].replace("-", " ").lower()
        for sentence in _SENTENCE.split(text):
            match = _NUMBER.search(sentence)
            if not match or len(sentence) < 40:
                continue
            fact = match.group(0).strip(".,")
            if len(fact) < 2 or fact.lower() in subject:
                continue
            key = (subject, fact)
            if key in seen:
                continue
            seen.add(key)
            items.append(QuantityItem(
                question=f"how many or how much does the article say about {subject}?",
                document=name, fact=fact))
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
