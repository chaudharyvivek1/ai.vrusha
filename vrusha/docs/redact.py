"""Redaction: a named entity replaced everywhere, with a count of what was replaced.

Three rules, and the first is the one that makes it redaction rather than masking:

**Longest name first.** `Tata Consultancy Services` must be replaced before `Tata`,
or the result is `[REDACTED] Consultancy Services` -- which still identifies the
company. The names are sorted by length, so the most specific wins.

**Word boundaries.** `Tata` must not match inside `Tatasky`; a substring match would
redact an unrelated word and understate the count.

**The report counts what was actually replaced**, per name, so a caller can see that a
document contained four mentions of one entity and none of another -- which is often
the point of redacting it.

**The honest test is the bytes.** Replacing text in a model and writing a file is not
redaction if the name survives in the file. The test writes a PDF, reads its raw bytes
and asserts the name is not there.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence, Tuple

MARKER = "[REDACTED]"


@dataclass
class Report:
    """What was replaced, and where."""

    counts: Dict[str, int] = field(default_factory=dict)
    marker: str = MARKER

    @property
    def total(self) -> int:
        return sum(self.counts.values())

    def add(self, name: str, count: int) -> None:
        if count:
            self.counts[name] = self.counts.get(name, 0) + count

    def merge(self, other: "Report") -> "Report":
        for name, count in other.counts.items():
            self.add(name, count)
        return self

    def to_dict(self) -> dict:
        return {"total": self.total, "entities": len(self.counts),
                "counts": dict(sorted(self.counts.items())),
                "marker": self.marker}

    def line(self) -> str:
        if not self.total:
            return "nothing redacted"
        parts = ", ".join(f"{name} x{count}"
                          for name, count in sorted(self.counts.items()))
        return f"{self.total} replacement(s): {parts}"


def _pattern(name: str) -> re.Pattern:
    """A name as a word-bounded, case-insensitive pattern.

    `\\b` at both ends: `Tata` must not match inside `Tatasky`, and the boundary has
    to work when the name starts or ends with punctuation (`.` in `Pvt. Ltd`).
    """
    escaped = re.escape(name.strip())
    prefix = r"(?<!\w)" if escaped[:1].isalnum() else ""
    suffix = r"(?!\w)" if escaped[-1:].isalnum() else ""
    return re.compile(prefix + escaped + suffix, re.IGNORECASE)


def redact(text: str, names: Iterable[str], *, marker: str = MARKER) -> Tuple[str, Report]:
    """Replace every name, longest first, and count what was replaced."""
    report = Report(marker=marker)
    if not text:
        return "", report
    # longest first: `Tata Consultancy Services` before `Tata`
    ordered = sorted({name.strip() for name in names if name and name.strip()},
                     key=len, reverse=True)
    result = text
    for name in ordered:
        result, count = _pattern(name).subn(marker, result)
        report.add(name, count)
    return result, report


def redact_many(texts: Sequence[str], names: Iterable[str], *,
                marker: str = MARKER) -> Tuple[List[str], Report]:
    """Redact a sequence, with one report covering all of it."""
    names = list(names)
    total = Report(marker=marker)
    out = []
    for text in texts:
        cleaned, report = redact(text, names, marker=marker)
        out.append(cleaned)
        total.merge(report)
    return out, total


def names_in(text: str, names: Iterable[str]) -> List[str]:
    """Which of the names appear at all -- a preview before anything is changed."""
    return [name for name in names if name and _pattern(name).search(text or "")]


# ---------------------------------------------------------------------------
# applying it to the document models this package writes
# ---------------------------------------------------------------------------


def redact_docx(document, names: Iterable[str], *, marker: str = MARKER) -> Report:
    """Redact a `docs.docx.Document` in place: paragraphs, runs and table cells."""
    names = list(names)
    report = Report(marker=marker)
    for paragraph in document.paragraphs:
        for run in paragraph.runs:
            run.text, found = redact(run.text, names, marker=marker)
            report.merge(found)
    for table in document.tables:
        for row_index, row in enumerate(table.rows):
            for column_index, cell in enumerate(row):
                table.rows[row_index][column_index], found = redact(
                    cell, names, marker=marker)
                report.merge(found)
    return report


def redact_pdf(document, names: Iterable[str], *, marker: str = MARKER) -> Report:
    """Redact a `docs.pdf.Document` in place: every text block."""
    from .pdf import Text

    names = list(names)
    report = Report(marker=marker)
    for page in document.pages:
        for block in page.blocks:
            if isinstance(block, Text):
                block.text, found = redact(block.text, names, marker=marker)
                report.merge(found)
    return report


def redact_xlsx(workbook, names: Iterable[str], *, marker: str = MARKER) -> Report:
    """Redact a `docs.xlsx.Workbook` in place: string cells only.

    A **formula is left alone**. Rewriting `=SUM(B2:B9)` because a name appeared in a
    neighbouring cell would break the sheet, and a formula's text is structure, not
    prose.
    """
    names = list(names)
    report = Report(marker=marker)
    for sheet in workbook.sheets:
        for row in sheet.rows:
            for cell in row:
                if cell.formula or not isinstance(cell.value, str):
                    continue
                cell.value, found = redact(cell.value, names, marker=marker)
                report.merge(found)
    return report
