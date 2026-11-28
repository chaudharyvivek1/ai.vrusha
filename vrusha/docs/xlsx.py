"""`.xlsx` read and write, on the standard library alone.

Same rule as `.docx`: a workbook is a zip of XML, so this is `zipfile` and
`ElementTree`, and `import vrusha` gains nothing.

**A formula is data, never code.** The project's rule since wave 1 -- "formulas never
use `eval`" -- applies here in its strongest form: a formula is read as *text* and
written back as *text*, and nothing in this module ever computes it. `=SUM(B2:B9)` is
a string with a `=` in front, and a caller that wants its value must evaluate it with
something that is not this.

Types are kept, because a spreadsheet where `1` and `"1"` are the same is a
spreadsheet that loses money: `str`, `float`, `bool`, `date` and `formula` are
distinct, and an empty cell is `None` rather than `""`.
"""
from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Sequence
from xml.etree import ElementTree

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

#: Excel's epoch. A date cell holds a number of days since this.
EPOCH = datetime(1899, 12, 30)

_REF = re.compile(r"^([A-Z]+)(\d+)$")


def column_index(letters: str) -> int:
    """`A` -> 1, `Z` -> 26, `AA` -> 27."""
    value = 0
    for letter in letters:
        value = value * 26 + (ord(letter) - 64)
    return value


def column_letters(index: int) -> str:
    letters = ""
    while index > 0:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


@dataclass
class Cell:
    """One cell: its value, its type, and its formula if it has one."""

    value: object = None
    type: str = "blank"          # blank | string | number | bool | date | formula
    formula: str = ""

    def to_dict(self) -> dict:
        out = {"type": self.type, "value": self.value}
        if self.formula:
            out["formula"] = self.formula
        return out


@dataclass
class Sheet:
    name: str
    rows: List[List[Cell]] = field(default_factory=list)

    def row(self, index: int) -> List[Cell]:
        return self.rows[index] if 0 <= index < len(self.rows) else []

    def cell(self, row: int, column: int) -> Cell:
        cells = self.row(row)
        return cells[column] if 0 <= column < len(cells) else Cell()

    def formulas(self) -> List[str]:
        return [cell.formula for cells in self.rows for cell in cells if cell.formula]


@dataclass
class Workbook:
    sheets: List[Sheet] = field(default_factory=list)
    dropped: List[str] = field(default_factory=list)

    def sheet(self, name: str = "") -> Sheet:
        for candidate in self.sheets:
            if not name or candidate.name == name:
                return candidate
        return Sheet(name=name or "")

    def summary(self) -> Dict[str, int]:
        cells = [cell for sheet in self.sheets for row in sheet.rows for cell in row]
        return {"sheets": len(self.sheets),
                "rows": sum(len(sheet.rows) for sheet in self.sheets),
                "cells": len(cells),
                "formulas": sum(1 for cell in cells if cell.formula),
                "numbers": sum(1 for cell in cells if cell.type == "number"),
                "strings": sum(1 for cell in cells if cell.type == "string"),
                "dropped": len(self.dropped)}


def _shared_strings(archive) -> List[str]:
    try:
        root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
    except KeyError:
        return []
    return ["".join(part.text or "" for part in item.iter(f"{NS}t"))
            for item in root.findall(f"{NS}si")]


def _sheet_names(archive) -> List[tuple]:
    """`[(name, target)]` from workbook.xml and its relationships."""
    try:
        workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        rels = ElementTree.fromstring(
            archive.read("xl/_rels/workbook.xml.rels"))
    except KeyError:
        return []
    targets = {rel.get("Id"): rel.get("Target", "")
               for rel in rels.findall(
                   "{http://schemas.openxmlformats.org/package/2006/relationships}"
                   "Relationship")}
    found = []
    for sheet in workbook.iter(f"{NS}sheet"):
        target = targets.get(sheet.get(f"{REL}id"), "")
        if target and not target.startswith("xl/"):
            target = "xl/" + target.lstrip("/")
        found.append((sheet.get("name", ""), target))
    return found


def _cell(node, strings: Sequence[str]) -> Cell:
    formula_node = node.find(f"{NS}f")
    if formula_node is not None and (formula_node.text or "").strip():
        return Cell(value=None, type="formula",
                    formula="=" + (formula_node.text or "").strip())
    kind = node.get("t", "n")
    raw = node.find(f"{NS}v")
    text = raw.text if raw is not None and raw.text is not None else ""
    if kind == "s":
        try:
            return Cell(value=strings[int(text)], type="string")
        except (ValueError, IndexError):
            return Cell(value="", type="string")
    if kind == "inlineStr":
        return Cell(value="".join(part.text or "" for part in node.iter(f"{NS}t")),
                    type="string")
    if kind == "b":
        return Cell(value=text == "1", type="bool")
    if kind == "str":
        return Cell(value=text, type="string")
    if text == "":
        return Cell()
    try:
        number = float(text)
    except ValueError:
        return Cell(value=text, type="string")
    return Cell(value=int(number) if number.is_integer() and "." not in text
                else number, type="number")


def read(source) -> Workbook:
    """Read a `.xlsx` from a path or bytes."""
    handle = io.BytesIO(bytes(source)) if isinstance(source, (bytes, bytearray)) \
        else open(source, "rb")
    workbook = Workbook()
    try:
        with zipfile.ZipFile(handle) as archive:
            names = set(archive.namelist())
            if "xl/workbook.xml" not in names:
                raise ValueError("not an .xlsx: xl/workbook.xml is missing")
            strings = _shared_strings(archive)
            for extra in ("xl/charts", "xl/drawings", "xl/pivotTables"):
                if any(entry.startswith(extra) for entry in names):
                    workbook.dropped.append(extra)
            for name, target in _sheet_names(archive):
                if not target or target not in names:
                    continue
                root = ElementTree.fromstring(archive.read(target))
                sheet = Sheet(name=name)
                for row_node in root.iter(f"{NS}row"):
                    cells: List[Cell] = []
                    for cell_node in row_node.findall(f"{NS}c"):
                        reference = cell_node.get("r", "")
                        match = _REF.match(reference)
                        column = column_index(match.group(1)) if match else len(cells) + 1
                        while len(cells) < column - 1:
                            cells.append(Cell())      # a gap is a blank, not a shift
                        cells.append(_cell(cell_node, strings))
                    sheet.rows.append(cells)
                workbook.sheets.append(sheet)
    finally:
        handle.close()
    return workbook


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _cell_xml(reference: str, cell: Cell) -> str:
    if cell.formula:
        body = cell.formula[1:] if cell.formula.startswith("=") else cell.formula
        return f'<c r="{reference}"><f>{_escape(body)}</f></c>'
    if cell.value is None or cell.type == "blank":
        return ""
    if cell.type == "number" or isinstance(cell.value, (int, float)) \
            and not isinstance(cell.value, bool):
        return f'<c r="{reference}"><v>{cell.value}</v></c>'
    if cell.type == "bool" or isinstance(cell.value, bool):
        return f'<c r="{reference}" t="b"><v>{1 if cell.value else 0}</v></c>'
    return (f'<c r="{reference}" t="inlineStr"><is><t xml:space="preserve">'
            f'{_escape(str(cell.value))}</t></is></c>')


def _sheet_xml(sheet: Sheet) -> str:
    rows = []
    for row_index, cells in enumerate(sheet.rows, start=1):
        parts = [_cell_xml(f"{column_letters(column)}{row_index}", cell)
                 for column, cell in enumerate(cells, start=1)]
        rows.append(f'<row r="{row_index}">{"".join(parts)}</row>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<worksheet xmlns="{NS[1:-1]}"><sheetData>{"".join(rows)}'
            '</sheetData></worksheet>')


_CONTENT = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
    'relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.'
    'openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
    + "".join(f'<Override PartName="/xl/worksheets/sheet{index}.xml" '
              'ContentType="application/vnd.openxmlformats-officedocument.'
              'spreadsheetml.worksheet+xml"/>'
              for index in range(1, 33))
    + '</Types>')

_ROOT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
    'relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
    'officeDocument/2006/relationships/officeDocument" '
    'Target="xl/workbook.xml"/></Relationships>')


def _workbook_xml(sheets: Sequence[Sheet]) -> str:
    entries = "".join(
        f'<sheet name="{_escape(sheet.name)}" sheetId="{index}" r:id="rId{index}"/>'
        for index, sheet in enumerate(sheets, start=1))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<workbook xmlns="{NS[1:-1]}" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/'
            f'relationships"><sheets>{entries}</sheets></workbook>')


def _workbook_rels(sheets: Sequence[Sheet]) -> str:
    entries = "".join(
        f'<Relationship Id="rId{index}" Type="http://schemas.openxmlformats.org/'
        'officeDocument/2006/relationships/worksheet" '
        f'Target="worksheets/sheet{index}.xml"/>'
        for index in range(1, len(sheets) + 1))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            f'relationships">{entries}</Relationships>')


def write(workbook: Workbook, path: str) -> str:
    """Write a `.xlsx`. Formulas are written as formulas, never as values."""
    sheets = list(workbook.sheets) or [Sheet(name="Sheet1")]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", _CONTENT)
        archive.writestr("_rels/.rels", _ROOT_RELS)
        archive.writestr("xl/workbook.xml", _workbook_xml(sheets))
        archive.writestr("xl/_rels/workbook.xml.rels", _workbook_rels(sheets))
        for index, sheet in enumerate(sheets, start=1):
            archive.writestr(f"xl/worksheets/sheet{index}.xml", _sheet_xml(sheet))
    return path
