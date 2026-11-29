"""Planted facts: does compaction keep a decision, and does `verify()` catch it if not?

The claim in `docs/work/part-27-compaction.md` is that **a summary which drops a decision
is rejected**. Nobody has measured how often that happens, and the failure it guards
against is the worst kind in this project: **a summary that silently loses a fact produces
confident wrong answers**, because the caller has no reason to re-read the log.

This is the HaluEval shape -- plant a fact, compact, then check whether the fact survived
and whether the verifier would have noticed if it had not.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence

from ..store import compaction
from ..store.blackboard import Entry

#: The facts a summary must never lose, one per kind that carries a decision.
#: The third field is a **distinctive probe** -- a token that appears only if the fact
#: survived. The first version used `planted.split()[0]`, which is `the` for half these
#: cases and therefore present in every summary. **A check that is always true measures
#: nothing**, and it took printing the results to see it.
PLANTED: Sequence[tuple] = (
    ("decision", "we chose SQLite over Postgres for the single-writer property",
     "SQLite"),
    ("error", "the PDF writer did not wrap text and clipped every long paragraph",
     "wrap text"),
    ("question", "does the licence gate apply to internal documents", "licence gate"),
    ("artifact", "the benchmark report is at docs/benchmarks/42-beir-scifact.md",
     "42-beir-scifact"),
    ("finding", "recall at ten is 0.694 on scifact", "0.694"),
)


def _entries(planted: str, *, size: int = 30, pad: int = 12) -> List[Entry]:
    """A run long enough to compact, with one planted fact buried in the middle."""
    made: List[Entry] = []
    for index in range(1, pad + 1):
        kind = "progress"
        text = f"progress number {index} " + ("detail " * size)
        if index == pad // 2:
            kind, text = "decision", planted
        entry = Entry(run="planted", seq=index, task=f"t{index % 3}", kind=kind,
                      summary=text)
        made.append(entry)
    return made


@dataclass
class Result:
    """What compaction did with one planted fact."""

    planted: str
    kept: bool = False
    verified: bool = False
    rejected_a_corrupted_summary: bool = False
    reason: str = ""

    def to_dict(self) -> dict:
        return {"planted": self.planted[:48], "kept": self.kept,
                "verified": self.verified,
                "rejected_a_corrupted_summary": self.rejected_a_corrupted_summary,
                "reason": self.reason}


def evaluate(cases: Sequence[tuple] = PLANTED) -> Dict[str, object]:
    """For each planted fact: does it survive, and does the verifier catch a loss?"""
    results: List[Result] = []
    for case in cases:
        kind, planted, probe = case if len(case) == 3 else (case[0], case[1], case[1])
        entries = _entries(planted)
        summary = compaction.compact(entries)
        outcome = Result(planted=planted)

        if not getattr(summary, "useful", True) or not summary.text:
            outcome.reason = "compaction declined (the summary would not have shrunk)"
            results.append(outcome)
            continue

        outcome.kept = probe in summary.text
        report = compaction.verify(summary, entries)
        outcome.verified = bool(report.get("ok"))

        # the important half: corrupt the summary and see whether verify notices
        if outcome.kept:
            original = summary.text
            summary.text = summary.text.replace(probe, "nothing", 1)
            corrupted = compaction.verify(summary, entries)
            outcome.rejected_a_corrupted_summary = not bool(corrupted.get("ok"))
            summary.text = original
        results.append(outcome)

    compacted = [item for item in results if not item.reason]
    return {"cases": len(results), "compacted": len(compacted),
            "kept": sum(1 for item in results if item.kept),
            "verified": sum(1 for item in results if item.verified),
            "caught_a_loss": sum(1 for item in results
                                 if item.rejected_a_corrupted_summary),
            "results": [item.to_dict() for item in results]}
