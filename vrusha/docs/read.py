"""Reading a document file into text, so the retriever can see it.

The document writers (`.docx`, `.xlsx`, `.pptx`, PDF) were built in Phase 1 and the
ingest path predates them. **Nothing connected the two**, which meant a `.docx` in a
folder was invisible to the pipeline that was supposed to read it.

This module is that connection, and it is deliberately thin: it picks a reader by
extension and returns text plus what it could not read. The retriever never learns what
format a chunk came from, and the readers never learn what a store is.

**One rule:** a file this project cannot read is reported as a reason, not skipped
silently -- the same rule every seam here follows.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

#: extension -> the function that turns bytes into text. Imported lazily so
#: `import vrusha` stays dependency-free.
SUFFIXES = (".docx", ".xlsx", ".pptx", ".pdf", ".md", ".txt", ".csv", ".json")


@dataclass
class Reading:
    """What came out of a file, and what did not."""

    path: str
    text: str = ""
    kind: str = ""
    tables: int = 0
    formulas: int = 0
    dropped: List[str] = field(default_factory=list)
    reason: str = ""

    @property
    def ok(self) -> bool:
        return bool(self.text.strip())

    def to_dict(self) -> dict:
        return {"path": os.path.basename(self.path), "kind": self.kind,
                "chars": len(self.text), "tables": self.tables,
                "formulas": self.formulas, "dropped": len(self.dropped),
                "reason": self.reason}


def _read_docx(path: str) -> Reading:
    from . import docx

    document = docx.read(path)
    lines = [paragraph.text for paragraph in document.paragraphs if paragraph.text]
    for table in document.tables:
        for row in table.rows:
            lines.append(" | ".join(row))
    return Reading(path=path, text="\n".join(lines), kind="docx",
                   tables=len(document.tables), dropped=list(document.dropped))


def _read_xlsx(path: str) -> Reading:
    from . import xlsx

    workbook = xlsx.read(path)
    lines = []
    formulas = 0
    for sheet in workbook.sheets:
        for row in sheet.rows:
            cells = []
            for cell in row:
                if cell.formula:
                    formulas += 1
                    cells.append(cell.formula)
                elif cell.value is not None:
                    cells.append(str(cell.value))
            if cells:
                lines.append(" | ".join(cells))
    return Reading(path=path, text="\n".join(lines), kind="xlsx",
                   tables=len(workbook.sheets), formulas=formulas,
                   dropped=list(workbook.dropped))


def _read_pptx(path: str) -> Reading:
    from . import pptx

    deck = pptx.read(path)
    lines: List[str] = []
    tables = 0
    for slide in deck.slides:
        if slide.title:
            lines.append(slide.title)
        lines.extend(slide.bullets)
        for row in slide.table or []:
            lines.append(" | ".join(row))
            tables += 1
    return Reading(path=path, text="\n".join(lines), kind="pptx", tables=tables)


def _read_pdf(path: str) -> Reading:
    from . import pdf

    document = pdf.read(path) if hasattr(pdf, "read") else None
    if document is None:                     # `pdf` writes; PyMuPDF reads
        try:
            import fitz
        except ImportError:
            return Reading(path=path, kind="pdf",
                           reason="reading a PDF needs PyMuPDF: pip install pymupdf")
        with fitz.open(path) as handle:
            text = "\n".join(page.get_text() for page in handle)
        return Reading(path=path, text=text, kind="pdf")
    return Reading(path=path, text=document.text, kind="pdf")


def _read_text(path: str) -> Reading:
    with open(path, encoding="utf-8", errors="replace") as handle:
        return Reading(path=path, text=handle.read(), kind="text")


_READERS: Dict[str, Callable[[str], Reading]] = {
    ".docx": _read_docx,
    ".xlsx": _read_xlsx,
    ".pptx": _read_pptx,
    ".pdf": _read_pdf,
    ".md": _read_text,
    ".txt": _read_text,
    ".csv": _read_text,
    ".json": _read_text,
}


def read_file(path: str) -> Reading:
    """Read one file into text, or say why not."""
    suffix = os.path.splitext(path)[1].lower()
    reader = _READERS.get(suffix)
    if reader is None:
        return Reading(path=path, reason=f"{suffix or 'no extension'} is not a format "
                                         f"this project reads")
    try:
        return reader(path)
    except Exception as exc:                 # noqa: BLE001 - a bad file is data
        return Reading(path=path, reason=f"{type(exc).__name__}: {exc}")


def read_folder(folder: str, *, suffixes: Optional[Tuple[str, ...]] = None) -> List[Reading]:
    """Every readable file in a folder, sorted by name."""
    wanted = tuple(suffixes) if suffixes else SUFFIXES
    found = []
    for name in sorted(os.listdir(folder)):
        if name.lower().endswith(wanted):
            found.append(read_file(os.path.join(folder, name)))
    return found


def summary(readings: List[Reading]) -> dict:
    """How much was read, and what was refused -- the honest accounting."""
    return {"files": len(readings),
            "read": sum(1 for item in readings if item.ok),
            "refused": sum(1 for item in readings if not item.ok),
            "chars": sum(len(item.text) for item in readings),
            "tables": sum(item.tables for item in readings),
            "formulas": sum(item.formulas for item in readings),
            "reasons": [item.reason for item in readings if item.reason]}
