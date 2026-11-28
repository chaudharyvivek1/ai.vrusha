"""Merging what the stages found.

A staged run leaves findings on the board, one per task, and the next stage reads
them with `board.since(...)`. That works while there are three. At thirty it is a
wall of overlapping text with no way to tell which task said what, and the same fact
repeated by two tasks looks like two facts.

- **gather** — every finding for a run, in order, with its provenance
- **merge** — identical findings collapse to one, and the one keeps *every* source,
  because a fact confirmed twice is worth more than a fact stated once
- **render** — a compact brief where each line carries the seqs it came from

The merge rule is deliberately conservative, like `entities.canonical_map`: two
findings merge only when their text is **identical after normalisation**, never on
similarity. A similarity merge would silently combine two different facts about two
different companies, and the point of the board is that a claim can be traced.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence

_NORMAL = re.compile(r"[^a-z0-9\u0900-\u097F]+")


@dataclass
class Evidence:
    """One fact, with every place it was found."""

    text: str
    sources: List[dict] = field(default_factory=list)

    @property
    def confirmed(self) -> int:
        return len(self.sources)

    def to_dict(self) -> dict:
        return {"text": self.text, "confirmed": self.confirmed,
                "sources": [{"seq": source.get("seq"), "task": source.get("task"),
                             "agent": source.get("agent")} for source in self.sources]}


def normalise(text: str) -> str:
    """Lower-case, punctuation and whitespace removed: the duplicate key."""
    return _NORMAL.sub(" ", (text or "").lower()).strip()


def gather(board, run: str, *, kinds: Sequence[str] = ("finding",),
           limit: int = 1000) -> List[dict]:
    """Every entry of the given kinds for a run, oldest first, with provenance."""
    wanted = set(kinds)
    return [{"seq": entry.seq, "task": entry.task, "agent": entry.agent,
             "kind": entry.kind, "text": entry.summary}
            for entry in board.since(run, 0, limit=limit)
            if entry.kind in wanted]


def merge(findings: Iterable[dict]) -> List[Evidence]:
    """Collapse identical findings; keep every source of each, first-seen order."""
    merged: Dict[str, Evidence] = {}
    order: List[str] = []
    for finding in findings:
        text = (finding.get("text") or "").strip()
        if not text:
            continue
        key = normalise(text)
        if not key:
            continue
        if key not in merged:
            merged[key] = Evidence(text=text)
            order.append(key)
        merged[key].sources.append({"seq": finding.get("seq"),
                                    "task": finding.get("task", ""),
                                    "agent": finding.get("agent", "")})
    return [merged[key] for key in order]


def aggregate(board, run: str, *, kinds: Sequence[str] = ("finding",),
              limit: int = 1000) -> List[Evidence]:
    """Gather and merge in one call: what a later stage should actually read."""
    return merge(gather(board, run, kinds=kinds, limit=limit))


def render(evidence: Sequence[Evidence], *, width: int = 200) -> str:
    """A compact brief: one line per fact, with the seqs that support it."""
    lines = []
    for item in evidence:
        seqs = ",".join(str(source.get("seq")) for source in item.sources)
        mark = f" [x{item.confirmed}]" if item.confirmed > 1 else ""
        lines.append(f"- {item.text[:width]}{mark} (seq {seqs})")
    return "\n".join(lines)


def summary(evidence: Sequence[Evidence]) -> dict:
    """How much the merge saved, and how much was confirmed twice."""
    total = sum(item.confirmed for item in evidence)
    return {"facts": len(evidence), "findings": total,
            "merged": total - len(evidence),
            "confirmed_twice_or_more": sum(1 for item in evidence
                                           if item.confirmed > 1)}


# ---------------------------------------------------------------------------
# Conflict detection
# ---------------------------------------------------------------------------

#: Two facts are about the same thing when their first N normalised words match.
SUBJECT_WORDS = 3

_NUMBER = re.compile(r"\b\d+(?:[.,]\d+)*\b")
_NEGATION = re.compile(r"\b(not|no|never|none|cannot|isn't|aren't|doesn't)\b",
                       re.IGNORECASE)


@dataclass
class Conflict:
    """Two facts that cannot both be right, with the reason they cannot."""

    subject: str
    first: str
    second: str
    reason: str
    sources: List[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"subject": self.subject, "first": self.first,
                "second": self.second, "reason": self.reason,
                "sources": self.sources}


def subject_key(text: str) -> str:
    """The first few normalised words, **with numbers removed**.

    Numbers must not be part of the subject: `X reported 1 unit` and `X reported 2
    unit` are about the same thing, and keying on `x reported 1` against
    `x reported 2` would have split them and missed the contradiction entirely.
    """
    # ... and neither must a negation. `Wipro is a subsidiary` and `Wipro is not a
    # subsidiary` keyed as `wipro is a` and `wipro is not`, so the contradiction was
    # split by the very word that made it one.
    without = _NEGATION.sub(" ", _NUMBER.sub(" ", normalise(text)))
    return " ".join(without.split()[:SUBJECT_WORDS])


def conflicts(evidence: Sequence[Evidence]) -> List[Conflict]:
    """Facts that share a subject but cannot both be true.

    Two rules, and both are deliberately narrow:

    - **a different number** for the same subject: `revenue of 100` against
      `revenue of 200`;
    - **a negation** on one side only: `X is a subsidiary of Y` against `X is not a
      subsidiary of Y`.

    Nothing here understands meaning. It groups by the first three words and compares
    numbers and negations, which is enough to surface the contradictions a reader
    would otherwise have to find by reading every line. **It reports; it does not
    resolve** -- choosing which of two sources to believe is a policy nobody has
    written yet, and a wrong automatic choice is worse than a visible one.
    """
    by_subject: Dict[str, List[Evidence]] = {}
    for item in evidence:
        by_subject.setdefault(subject_key(item.text), []).append(item)

    found: List[Conflict] = []
    for subject, items in by_subject.items():
        if len(items) < 2:
            continue
        for index, first in enumerate(items):
            for second in items[index + 1:]:
                reason = ""
                numbers_first = set(_NUMBER.findall(first.text))
                numbers_second = set(_NUMBER.findall(second.text))
                # Disjoint, not merely different: `100` against `100 in 2020`
                # shares the 100, and a date is not a contradiction. Found by a
                # test that expected no conflict and got one.
                if numbers_first and numbers_second \
                        and not (numbers_first & numbers_second):
                    reason = "different numbers"
                elif bool(_NEGATION.search(first.text)) != \
                        bool(_NEGATION.search(second.text)):
                    reason = "one side is negated"
                if reason:
                    found.append(Conflict(
                        subject=subject, first=first.text, second=second.text,
                        reason=reason,
                        sources=[{"seq": source.get("seq"),
                                  "task": source.get("task")}
                                 for source in first.sources + second.sources]))
    return found


def brief(evidence: Sequence[Evidence], *, width: int = 200) -> str:
    """`render`, plus a warning block when the evidence disagrees with itself."""
    text = render(evidence, width=width)
    found = conflicts(evidence)
    if not found:
        return text
    lines = [text, "", f"conflicts ({len(found)}):"]
    for conflict in found:
        lines.append(f"! {conflict.subject}: {conflict.reason}")
        lines.append(f"    {conflict.first[:width]}")
        lines.append(f"    {conflict.second[:width]}")
    return "\n".join(lines)
