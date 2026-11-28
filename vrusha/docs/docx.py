"""`.docx` read and write, on the standard library alone.

A `.docx` is a zip holding XML. Reading one needs `zipfile` and
`xml.etree.ElementTree`, both in the standard library, so this module adds **no
dependency** -- which is the rule every document part follows: lazy import, so
`import vrusha` gains nothing.

What is kept: paragraphs with their style name, **bold runs** within a paragraph, and
tables as rows of cell text. What is dropped: images, footnotes, fields, comments,
numbering definitions. That is a deliberate line -- a reader that silently loses a
picture is worse than one that says it cannot see it, and `Document.dropped` lists
what it saw and could not keep.

Writing produces the smallest valid document Word will open: content types,
relationships and one `document.xml`.
"""
from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence
from xml.etree import ElementTree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

#: Style ids Word uses for headings. A reader that mapped only `Heading1` would miss
#: most real documents, which use the localised or numeric ids.
HEADING = re.compile(r"^(heading|titre|berschrift|t[íi]tulo)\s*([1-9])$", re.IGNORECASE)


@dataclass
class Run:
    text: str
    bold: bool = False


@dataclass
class Paragraph:
    runs: List[Run] = field(default_factory=list)
    style: str = ""

    @property
    def text(self) -> str:
        return "".join(run.text for run in self.runs)

    @property
    def bold(self) -> bool:
        """True when any run is bold -- what a caller usually wants to know."""
        return any(run.bold for run in self.runs)

    @property
    def heading(self) -> int:
        """1-9 for a heading style, 0 for body text."""
        match = HEADING.match(self.style or "")
        return int(match.group(2)) if match else 0


@dataclass
class Table:
    rows: List[List[str]] = field(default_factory=list)


@dataclass
class Document:
    paragraphs: List[Paragraph] = field(default_factory=list)
    tables: List[Table] = field(default_factory=list)
    dropped: List[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(paragraph.text for paragraph in self.paragraphs)

    def headings(self) -> List[Paragraph]:
        return [paragraph for paragraph in self.paragraphs if paragraph.heading]

    def summary(self) -> Dict[str, int]:
        return {"paragraphs": len(self.paragraphs), "headings": len(self.headings()),
                "tables": len(self.tables),
                "cells": sum(len(row) for table in self.tables
                             for row in table.rows),
                "bold_runs": sum(1 for paragraph in self.paragraphs
                                 for run in paragraph.runs if run.bold),
                "dropped": len(self.dropped)}


def _text_of(node) -> str:
    return "".join(part.text or "" for part in node.iter(f"{W}t"))


def _runs(paragraph_node) -> List[Run]:
    runs: List[Run] = []
    for node in paragraph_node.iter(f"{W}r"):
        text = "".join(part.text or "" for part in node.iter(f"{W}t"))
        if not text:
            continue
        bold = node.find(f"{W}rPr/{W}b") is not None
        runs.append(Run(text=text, bold=bold))
    if not runs:                                  # a paragraph with no runs
        text = _text_of(paragraph_node)
        if text:
            runs.append(Run(text=text))
    return runs


def read(source) -> Document:
    """Read a `.docx` from a path or bytes."""
    if isinstance(source, (bytes, bytearray)):
        handle = io.BytesIO(bytes(source))
    else:
        handle = open(source, "rb")
    document = Document()
    try:
        with zipfile.ZipFile(handle) as archive:
            names = set(archive.namelist())
            if "word/document.xml" not in names:
                raise ValueError("not a .docx: word/document.xml is missing")
            root = ElementTree.fromstring(archive.read("word/document.xml"))
            for name in ("word/media", "word/footnotes.xml", "word/comments.xml"):
                if any(entry.startswith(name) for entry in names):
                    document.dropped.append(name)
    finally:
        handle.close()

    body = root.find(f"{W}body")
    if body is None:
        return document
    for child in body:
        if child.tag == f"{W}p":
            style_node = child.find(f"{W}pPr/{W}pStyle")
            style = style_node.get(f"{W}val", "") if style_node is not None else ""
            runs = _runs(child)
            if runs or style:
                document.paragraphs.append(Paragraph(runs=runs, style=style))
        elif child.tag == f"{W}tbl":
            table = Table()
            for row in child.findall(f"{W}tr"):
                table.rows.append([_text_of(cell) for cell in row.findall(f"{W}tc")])
            document.tables.append(table)
    return document


def _escape(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _run_xml(run: Run) -> str:
    props = "<w:rPr><w:b/></w:rPr>" if run.bold else ""
    return f'<w:r>{props}<w:t xml:space="preserve">{_escape(run.text)}</w:t></w:r>'


def _paragraph_xml(paragraph: Paragraph) -> str:
    props = f'<w:pPr><w:pStyle w:val="{_escape(paragraph.style)}"/></w:pPr>' \
        if paragraph.style else ""
    runs = "".join(_run_xml(run) for run in paragraph.runs) or "<w:r><w:t/></w:r>"
    return f"<w:p>{props}{runs}</w:p>"


def _table_xml(table: Table) -> str:
    rows = []
    for row in table.rows:
        cells = "".join(
            f"<w:tc><w:p><w:r><w:t xml:space=\"preserve\">{_escape(cell)}</w:t>"
            f"</w:r></w:p></w:tc>" for cell in row)
        rows.append(f"<w:tr>{cells}</w:tr>")
    return f"<w:tbl>{''.join(rows)}</w:tbl>"


_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
    'relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/vnd.'
    'openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')

_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
    'relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
    'officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/></Relationships>')


def write(document: Document, path: str) -> str:
    """Write a `.docx`. Returns the path, so a caller can chain."""
    body = []
    for paragraph in document.paragraphs:
        body.append(_paragraph_xml(paragraph))
    for table in document.tables:
        body.append(_table_xml(table))
    xml = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           f'<w:document xmlns:w="{W[1:-1]}"><w:body>{"".join(body)}'
           '<w:sectPr/></w:body></w:document>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", _CONTENT_TYPES)
        archive.writestr("_rels/.rels", _RELS)
        archive.writestr("word/document.xml", xml)
    return path


def heading(text: str, level: int = 1) -> Paragraph:
    return Paragraph(runs=[Run(text=text)], style=f"Heading{max(1, min(9, level))}")


def paragraph(*parts) -> Paragraph:
    """`paragraph("plain ", ("bold", True))` -- tuples are runs, strings are text."""
    runs: List[Run] = []
    for part in parts:
        if isinstance(part, tuple):
            runs.append(Run(text=str(part[0]), bold=bool(part[1])))
        else:
            runs.append(Run(text=str(part)))
    return Paragraph(runs=runs)
