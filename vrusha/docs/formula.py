"""Spreadsheet formulas as **data**: what a formula says, never what it computes.

`=SUM(B2:B9)` is a string with a `=` in front, and the project rule since wave 1 is
that a formula never uses `eval`. `xlsx.py` already keeps one as text; this module goes
one step further and reads its **structure**:

```
parse("=SUM(B2:B9)")
  -> Formula(function="SUM", args=[Range("B2", "B9")], refs=["B2:B9"])
```

That is what a pipeline needs in order to reason about a sheet without running it --
*which cells does this cell depend on*, *which functions does this workbook use*, *is
this a total of the column above it*. A caller that wants the number must compute it
somewhere else, with something that is not this.

**The parser is deliberately shallow.** It understands function calls, cell and range
references, numbers, strings and operators, and it returns anything it does not
recognise as opaque text rather than guessing. A formula it cannot read is reported as
`ok=False` with the reason, not raised -- a spreadsheet with one strange formula is
still a spreadsheet.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

#: `A1`, `$B$2`, `Sheet1!C3`, `'My Sheet'!D4`
_CELL = re.compile(r"(?:(?:'[^']+'|[A-Za-z_][A-Za-z0-9_.]*)!)?"
                   r"\$?[A-Z]{1,3}\$?\d{1,7}")
#: `B2:B9`, `A1:C10`, and `Sheet2!A1:B9` -- the sheet prefix belongs to the range.
#: It used to be missing, so `Sheet2!$A$1:$B$9` read as `$A$1:$B$9` and the qualifier
#: was silently dropped. Found by reading the parser's own output, not by a failing
#: test -- which is why the output is printed in the work log.
#: A sheet prefix: `Sheet2!`, `'My Sheet'!`.
_SHEET_PREFIX = r"(?:('[^']+'|[A-Za-z_][A-Za-z0-9_.]*)!)?"

#: `B2:B9`, `Sheet2!A1:B9`, `Sheet1!A1:Sheet1!B9`.
#: Groups: 1 = sheet of the start, 2 = start cell, 3 = sheet of the end, 4 = end cell.
#: The prefixes used to be unmatched and then dropped, so `Sheet2!$A$1:$B$9` read as
#: `$A$1:$B$9` and the qualifier vanished -- found by printing the parser's own output.
_RANGE = re.compile(_SHEET_PREFIX + r"(\$?[A-Z]{1,3}\$?\d{1,7})\s*:\s*"
                    + _SHEET_PREFIX + r"(\$?[A-Z]{1,3}\$?\d{1,7})")

_FUNCTION = re.compile(r"([A-Z][A-Z0-9_.]*)\s*\(")
#: `Table1[Cost]`, `Table1[@Cost]` (this row), `Table1[[#Headers],[Cost]]`.
#: Structured references name a *table column*, not a cell, so they cannot be resolved
#: to a cell range at parse time -- the table lives in the workbook, not the formula.
_STRUCTURED = re.compile(r"\b([A-Za-z_][A-Za-z0-9_.]*)\s*\[([^\[\]]*(?:\[[^\[\]]*\]"
                         r"[^\[\]]*)*)\]")
_NUMBER = re.compile(r"^-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?$")
_OPERATORS = "+-*/^&=<>%,;"


@dataclass
class Reference:
    """A single cell, possibly on another sheet and possibly absolute."""

    cell: str
    sheet: str = ""

    @property
    def absolute(self) -> bool:
        return "$" in self.cell

    def to_dict(self) -> dict:
        return {"cell": self.cell, "sheet": self.sheet, "absolute": self.absolute}


@dataclass
class Range:
    """`B2:B9` -- what a function like SUM actually consumes."""

    start: str
    end: str
    sheet: str = ""

    @property
    def text(self) -> str:
        return f"{self.start}:{self.end}"

    def to_dict(self) -> dict:
        return {"range": self.text, "sheet": self.sheet}


@dataclass
class Structured:
    """`Table1[Cost]` -- a reference to a table column rather than to cells."""

    table: str
    column: str = ""
    this_row: bool = False
    specifier: str = ""

    def to_dict(self) -> dict:
        return {"table": self.table, "column": self.column,
                "this_row": self.this_row, "specifier": self.specifier}


@dataclass
class Formula:
    """A parsed formula: what it names, not what it equals."""

    source: str
    function: str = ""
    arguments: List[object] = field(default_factory=list)
    references: List[Reference] = field(default_factory=list)
    ranges: List[Range] = field(default_factory=list)
    structured: List[Structured] = field(default_factory=list)
    operators: List[str] = field(default_factory=list)
    ok: bool = True
    reason: str = ""

    def to_dict(self) -> dict:
        return {"source": self.source, "function": self.function,
                "references": [item.to_dict() for item in self.references],
                "ranges": [item.to_dict() for item in self.ranges],
                "structured": [item.to_dict() for item in self.structured],
                "operators": self.operators, "ok": self.ok,
                "reason": self.reason}

    @property
    def cells(self) -> List[str]:
        """Every cell the formula mentions, ranges expanded only as their endpoints.

        A structured reference contributes **no cells**: `Table1[Cost]` is a column,
        and how many rows it holds is a fact about the table, not the formula.
        """
        found = [item.cell for item in self.references]
        found += [item.start for item in self.ranges]
        found += [item.end for item in self.ranges]
        return found

    def summary(self) -> dict:
        return {"function": self.function, "cells": len(self.cells),
                "ranges": len(self.ranges), "ok": self.ok}


def _split_sheet(text: str) -> tuple:
    if "!" not in text:
        return text, ""
    sheet, cell = text.rsplit("!", 1)
    return cell, sheet.strip("'")


def parse(source: str) -> Formula:
    """Parse a formula into its parts. Never evaluates it."""
    text = (source or "").strip()
    formula = Formula(source=text)
    if not text:
        formula.ok, formula.reason = False, "empty formula"
        return formula
    body = text[1:] if text.startswith("=") else text

    function = _FUNCTION.search(body)
    if function:
        formula.function = function.group(1).upper()
        if not body.rstrip().endswith(")"):
            formula.ok = False
            formula.reason = "a function call is not closed"

    for match in _RANGE.finditer(body):
        start_sheet = (match.group(1) or "").strip("'")
        end_sheet = (match.group(3) or "").strip("'")
        formula.ranges.append(Range(start=match.group(2), end=match.group(4),
                                    sheet=start_sheet or end_sheet))
    for match in _STRUCTURED.finditer(body):
        table = match.group(1)
        inner = match.group(2).strip()
        # `[@Cost]` is this row; `[[#Headers],[Cost]]` names a specifier and a column
        this_row = inner.startswith("@")
        specifier = ""
        if inner.startswith("[#") or "[#" in inner:
            parts = [part.strip(" []") for part in inner.split(",")]
            specifier = next((part for part in parts if part.startswith("#")), "")
            column = next((part for part in reversed(parts)
                           if part and not part.startswith("#")), "")
        else:
            column = inner.lstrip("@").strip(" []")
        formula.structured.append(Structured(table=table, column=column,
                                             this_row=this_row,
                                             specifier=specifier))

    # a range's endpoints are not separate references, and neither is a table column
    without_ranges = _STRUCTURED.sub(" ", _RANGE.sub(" ", body))
    for match in _CELL.finditer(without_ranges):
        cell, sheet = _split_sheet(match.group(0))
        formula.references.append(Reference(cell=cell, sheet=sheet))

    formula.operators = [char for char in body if char in _OPERATORS]
    if not (formula.function or formula.references or formula.ranges
            or formula.structured or formula.operators
            or _NUMBER.match(body.strip())):
        formula.ok = False
        formula.reason = "no function, reference, number or operator found"
    return formula


def parse_all(formulas: Sequence[str]) -> List[Formula]:
    return [parse(formula) for formula in formulas]


def functions_in(formulas: Sequence[str]) -> Dict[str, int]:
    """Which functions a workbook uses, and how often -- without running any."""
    counts: Dict[str, int] = {}
    for formula in parse_all(formulas):
        if formula.function:
            counts[formula.function] = counts.get(formula.function, 0) + 1
    return counts


def depends_on(formulas: Sequence[str]) -> Dict[str, int]:
    """How often each cell is mentioned -- the shape of the dependency graph."""
    counts: Dict[str, int] = {}
    for formula in parse_all(formulas):
        for cell in formula.cells:
            counts[cell] = counts.get(cell, 0) + 1
    return counts


def summary(formulas: Sequence[str]) -> dict:
    parsed = parse_all(formulas)
    return {"formulas": len(parsed), "ok": sum(1 for item in parsed if item.ok),
            "failed": sum(1 for item in parsed if not item.ok),
            "functions": len({item.function for item in parsed if item.function}),
            "cells": sum(len(item.cells) for item in parsed)}
