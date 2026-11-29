"""A large fact set, built **from the corpus** so every item is verified by construction.

Wave 129 hand-wrote 15 items and **9 of them named a fact that was not in the document**.
Wave 130 found that a fact set can confirm a change at 15 items only when the change is
obvious — and even `b = 0` was not significant.

**The way out is not more care, it is construction.** Every item here is **extracted** from a
document: the `fact` is a string that is in the text *by definition*, because it was cut from
it. There is nothing to get wrong.

**What that costs is bias, and it is stated:** these items measure **identifier recovery** —
can the system surface the named setting, flag or literal — and nothing else. A question about
*why* something behaves a certain way is not in this set.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import List, Sequence, Tuple

#: The same identifier pattern the answer layer prefers (wave 130).
_IDENTIFIER = re.compile(r"`([^`]{3,60})`|(--[a-z][a-z0-9-]{2,30})"
                         r"|\b([a-z][a-z0-9_]{2,30}\.[a-z][a-z0-9_]{2,30})\b")
_HEADING = re.compile(r"^(#{1,4})\s+(.+)$", re.M)
_SENTENCE = re.compile(r"(?<=[.!?])\s+")


@dataclass
class IdentifierItem:
    question: str
    document: str
    fact: str

    def to_dict(self) -> dict:
        return {"question": self.question, "document": self.document, "fact": self.fact}


def _sections(text: str) -> List[Tuple[str, str]]:
    """`(heading, body)` pairs.

    **Markdown headings when there are any; the first line otherwise.** The second case is
    what makes this set buildable from the plain-text corpora -- a Wikipedia article opens
    with its subject, and a news article opens with its lead, so both give a usable topic.
    Without this the set could only ever be built from this project's own documentation, and
    a benchmark that can only be built from one corpus cannot test generalisation.
    """
    out: List[Tuple[str, str]] = []
    marks = list(_HEADING.finditer(text))
    if not marks:
        first = text.strip().split("\n", 1)[0].strip()
        if first:
            out.append((first[:70], text))
        return out
    for index, mark in enumerate(marks):
        end = marks[index + 1].start() if index + 1 < len(marks) else len(text)
        out.append((mark.group(2).strip(), text[mark.end():end]))
    return out


def build(folder: str, *, limit: int = 400) -> List[IdentifierItem]:
    """Every `(heading, identifier)` pair in the corpus, as a question.

    **The question never contains the identifier** -- that is asserted, because a question
    that already holds its answer measures an echo.
    """
    items: List[IdentifierItem] = []
    seen = set()
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        for heading, body in _sections(text):
            clean = re.sub(r"[`*_]", "", heading).strip()
            if len(clean) < 6 or len(clean) > 70:
                continue
            for sentence in _SENTENCE.split(body):
                match = _IDENTIFIER.search(sentence)
                if not match:
                    continue
                fact = next(group for group in match.groups() if group)
                if fact.lower() in clean.lower():
                    continue                 # the heading gives the answer away
                key = (clean.lower(), fact.lower())
                if key in seen:
                    continue
                seen.add(key)
                items.append(IdentifierItem(
                    question=f"what does the documentation say about {clean.lower()}?",
                    document=name, fact=fact))
                if len(items) >= limit:
                    return items
    return items


def evaluate(store, embedder, cfg: dict, folder: str, *, top_k: int = 8) -> dict:
    """Score `ask` against every identifier item."""
    from ..answer import ask

    items = build(folder)
    correct = 0
    outcomes: List[bool] = []
    misses: List[dict] = []
    for item in items:
        result = ask(store, embedder, item.question, cfg, top_k=top_k)
        body = (result.text or "").lower()
        hit = (not result.refused) and item.fact.lower() in body
        outcomes.append(hit)
        if hit:
            correct += 1
        elif len(misses) < 10:
            misses.append({"question": item.question, "fact": item.fact})
    count = max(1, len(items))
    return {"questions": len(items), "correct": correct,
            "accuracy": round(correct / count, 3),
            "outcomes": outcomes, "misses": misses}
