"""Measure a signal's **density before building it**.

Wave 59 produced a rule from three measurements:

> **A bonus helps when it fires on a minority of candidates. It does nothing when it fires on all
> of them, and it does nothing when it fires on none.**

The identifier signal fires on **45%** of documentation sentences and works (p < 0.0001). It
fires on **0.1%** of Wikipedia and is inert. A prose-fact signal fires on **92.7%** of Wikipedia
and is inert.

**So the next signal must be chosen by its density, and the density costs one pass over the
corpus to measure.** This module does that pass for a set of candidate signals, and says which
land in the band the rule allows.

**Nothing here changes behaviour.** It exists so the next change starts from a number instead of
an idea.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Callable, Dict, List

_SENTENCE = re.compile(r"(?<=[.!?])\s+")

#: The band the rule allows. Below `LOW` a signal is a no-op; above `HIGH` it is a constant.
LOW = 0.20
HIGH = 0.70


def _sentences(text: str) -> List[str]:
    return [part for part in _SENTENCE.split(text) if len(part) >= 30]


# --- candidate signals ------------------------------------------------------

def first_sentence(index: int, sentence: str, subject: str) -> bool:
    """Is this the first sentence of its **document**?

    **The first version read 0.0% on every corpus**, because `index` counted across the whole
    flattened sentence list, so only the very first sentence of the first document scored.
    A density of zero is exactly the failure the rule predicts -- **and it was a bug, not a
    finding.** Found by reading the number rather than believing it.
    """
    return index == 0


def has_year(_index: int, sentence: str, _subject: str) -> bool:
    return bool(re.search(r"\b(1[89]|20)\d{2}\b", sentence))


def has_percentage(_index: int, sentence: str, _subject: str) -> bool:
    return bool(re.search(r"\b\d+(\.\d+)?\s?(%|per cent|percent)\b", sentence))


def has_superlative(_index: int, sentence: str, _subject: str) -> bool:
    return bool(re.search(r"\b(largest|smallest|first|biggest|oldest|highest|lowest|"
                          r"most|least|best|worst)\b", sentence, re.I))


def has_quote(_index: int, sentence: str, _subject: str) -> bool:
    return '"' in sentence or "\u201c" in sentence


def has_rare_proper_noun(_index: int, sentence: str, subject: str) -> bool:
    """A capitalised name that is **not** the document's subject.

    The subject appears in most sentences of its own article, so preferring it ranks nothing --
    the same failure as wave 59's fact-like signal. **A name that is not the subject is rare by
    construction.**
    """
    names = re.findall(r"(?<!^)(?<![.!?]\s)\b([A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,})*)\b", sentence)
    wanted = subject.lower()
    return any(name.lower() not in wanted for name in names)


def has_number_and_unit(_index: int, sentence: str, _subject: str) -> bool:
    return bool(re.search(r"\b\d[\d,.]*\s?(crore|lakh|million|billion|per cent|percent|"
                          r"km|kg|tonnes?|years?|people)\b", sentence, re.I))


CANDIDATES: Dict[str, Callable[[int, str, str], bool]] = {
    "first_sentence": first_sentence,
    "has_year": has_year,
    "has_percentage": has_percentage,
    "has_superlative": has_superlative,
    "has_quote": has_quote,
    "has_rare_proper_noun": has_rare_proper_noun,
    "has_number_and_unit": has_number_and_unit,
}


@dataclass
class Density:
    signal: str
    corpus: str
    sentences: int
    fired: int

    @property
    def share(self) -> float:
        return round(self.fired / self.sentences, 3) if self.sentences else 0.0

    @property
    def usable(self) -> bool:
        """Does it land in the band the rule allows?"""
        return LOW <= self.share <= HIGH

    def to_dict(self) -> dict:
        return {"signal": self.signal, "corpus": self.corpus,
                "sentences": self.sentences, "fired": self.fired,
                "share": self.share, "usable": self.usable}


def measure(folder: str) -> List[Density]:
    """Every candidate signal against one corpus."""
    subjects = {}
    sentences: List[tuple] = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith((".txt", ".md")):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        first = text.strip().split("\n", 1)[0]
        subjects[name] = re.split(r"\s+is\s+|\s+was\s+|\s*\(", first)[0].strip(" ,.").lower()
        for document_index, sentence in enumerate(_sentences(text)):
            sentences.append((document_index, sentence))
    subject_text = " ".join(subjects.values())

    out: List[Density] = []
    for signal, predicate in CANDIDATES.items():
        # **`index` must be per document.** Counting across the flattened list made
        # `first_sentence` fire once per corpus instead of once per document.
        fired = sum(1 for document_index, sentence in sentences
                    if predicate(document_index, sentence, subject_text))
        out.append(Density(signal=signal, corpus=os.path.basename(folder.rstrip("/")),
                           sentences=len(sentences), fired=fired))
    return out
