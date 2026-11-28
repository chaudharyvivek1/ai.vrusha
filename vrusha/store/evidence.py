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
