"""A checkable answer set: the **fact** a correct answer must contain, and why.

Waves 124-128 measured answer accuracy at 0.250 with a **keyword** check and showed the
check is the weak part: *"a correct answer saying 'throttled per host' scores zero against
rate, limit."* **A paired test on a weak measure is still a weak measure.**

This set is the fix, and the difference is not in the scoring code — it is in **what each
item asks for**. Every item names:

- `fact` — a string a **correct** answer must contain
- `why` — why that string, and not a looser one

**The rule for choosing a `fact`:** it must be a string that appears in the source only if
the answer came from the right place, and that a paraphrase cannot avoid. `rate limit` is a
mechanism's name; `hammering` is a word the question already has and proves nothing.

**This is still automatic and still not a human judgement.** It is a better automatic check,
and `docs/work/` says so rather than claiming more.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence, Tuple


@dataclass
class AnswerItem:
    question: str
    document: str
    fact: str
    why: str

    def to_dict(self) -> dict:
        return {"question": self.question, "document": self.document,
                "fact": self.fact, "why": self.why}


#: **Every `fact` below was read out of the named document, not written from memory.**
#: Wave 129's first version had **9 of 15 wrong** -- the string was not in the document at
#: all, so the item could never be answered and the score measured nothing. A test now
#: checks each `fact` against its document, which is the same lesson as wave 106's probe:
#: **a check whose target does not exist measures nothing.**
ITEMS: Tuple[AnswerItem, ...] = (
    AnswerItem(
        "how do I stop the crawler from hammering a site",
        "OPERATIONS.md",
        "http.rate_per_host",
        "the setting has one name, and a correct answer must give it; the question says "
        "'hammering', so sharing the question's words proves nothing"),
    AnswerItem(
        "what happens when two pieces of text get the same address",
        "ADDRESS.md",
        "ordinal",
        "the tie-break is called an ordinal; 'two things cannot share' would be wrong, "
        "because they can and are numbered"),
    AnswerItem(
        "what stops a page with no licence from being stored",
        "OPERATIONS.md",
        "licence question",
        "the gate resolves the licence question before anything is stored; 'refused' alone "
        "would also match an unrelated refusal"),
    AnswerItem(
        "which embedding model is the default fallback when model2vec is missing",
        "BACKENDS.md",
        "hash",
        "the fallback is feature hashing, and an answer naming any other embedder is wrong"),
    AnswerItem(
        "what does the safety scanner score on attacks it has not seen",
        "v4-part-45-heldout.md",
        "0.25",
        "the held-out recall is 0.25, and it is the honest number; 1.00 is the in-domain one"),
    AnswerItem(
        "how many tokens per word tells you the tokenizer does not fit",
        "OPERATIONS.md",
        "fertility",
        "the measure is named fertility, and the threshold is expressed in it"),
    AnswerItem(
        "what does a third of the store in one cluster mean",
        "OPERATIONS.md",
        "embedder is too weak",
        "the documented meaning is that the embedder cannot separate the store -- the "
        "diagnosis, not the symptom"),
    AnswerItem(
        "what role does the address signal play in the fusion",
        "ADDRESS.md",
        "tiebreaker",
        "the document calls it a tiebreaker and not evidence -- the distinction is the "
        "whole point of the weight being low"),
    AnswerItem(
        "what must a script have before it will run",
        "EXTRACT.md",
        "allow-scripts",
        "the flag is named; 'permission' would not tell a reader what to type"),
    AnswerItem(
        "what does the project refuse to guess about a page",
        "OPERATIONS.md",
        "unknown",
        "the level-1 rule refuses the value `unknown` rather than guessing; the word is "
        "the rule"),
    AnswerItem(
        "how are redirects limited",
        "OPERATIONS.md",
        "http.max_redirects",
        "the limit is a named setting with a default of five hops"),
    AnswerItem(
        "what happens to credentials inside a URL",
        "OPERATIONS.md",
        "UnsafeDestination",
        "the error has one name, and it explains why one host is made to look like another"),
    AnswerItem(
        "why does a wide cluster warn about the embedder",
        "OPERATIONS.md",
        "too weak",
        "the warning is about the embedder's discrimination, which is the actionable part"),
    AnswerItem(
        "what breaks a tie between two chunks at the same address",
        "ADDRESS.md",
        "ordinal",
        "same mechanism as the collision question, asked differently -- a correct system "
        "should answer both"),
    AnswerItem(
        "how is a page compressed when fetched",
        "OPERATIONS.md",
        "gzip",
        "compression support is deliberately narrow and gzip is what it supports"),
)


def evaluate(store, embedder, cfg: dict, *, top_k: int = 8) -> dict:
    """Score `ask` against the fact each item requires."""
    from ..answer import ask

    answered = correct = refused = 0
    misses: List[dict] = []
    outcomes: List[bool] = []
    for item in ITEMS:
        result = ask(store, embedder, item.question, cfg, top_k=top_k)
        if result.refused:
            refused += 1
            outcomes.append(False)
            misses.append({"question": item.question, "why": f"refused: {result.reason}"})
            continue
        answered += 1
        body = (result.text or "").lower()
        if item.fact.lower() in body:
            correct += 1
            outcomes.append(True)
        else:
            outcomes.append(False)
            misses.append({"question": item.question,
                           "why": f"missing {item.fact!r} -- {item.why}"})

    count = max(1, len(ITEMS))
    return {"questions": len(ITEMS), "answered": answered, "refused": refused,
            "correct": correct,
            "accuracy": round(correct / count, 3),
            "outcomes": outcomes, "misses": misses[:10]}
