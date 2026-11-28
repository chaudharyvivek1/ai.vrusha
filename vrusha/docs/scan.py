"""Scanned pages: finding them, and saying what to install when they cannot be read.

A scanned PDF is pages of pixels with no text layer. `pdf`-style extraction returns an
empty string, and the pipeline stores nothing -- so the document is silently lost.

Two things are separable, and only one needs a binary:

**Finding a scanned page** is free: a page with images and almost no extractable text
is a scan. That is measured below and needs no OCR.

**Reading one** needs Tesseract. The seam exists (`store/ocr.py`: `NullOcr`,
`TesseractOcr`), and this module connects it to a page and makes the failure mode the
plan asks for: **without the extra installed, the command says what to install.**

That message is a tested string, not a docstring, because a `RuntimeError` saying
"tesseract not found" tells a user nothing about what to do next.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

#: Below this many extractable characters, a page with images is treated as a scan.
SCANNED_TEXT_FLOOR = 40

#: The exact line to print when the extra is missing. Tested, so it stays useful.
INSTALL_HINT = ("this page is a scan and OCR is not installed; install it with "
                "`pip install vrusha[ocr]` and the `tesseract` binary "
                "(Debian: apt-get install tesseract-ocr)")


@dataclass
class Page:
    """What a page looks like before anyone tries to read it."""

    number: int
    text: str
    images: int

    @property
    def chars(self) -> int:
        """Extractable characters, whitespace excluded."""
        return len(self.text.strip())

    @property
    def scanned(self) -> bool:
        """Images and no text: a scan. Images *and* text is a normal page."""
        return self.images > 0 and self.chars < SCANNED_TEXT_FLOOR

    def to_dict(self) -> dict:
        return {"page": self.number, "chars": self.chars,
                "images": self.images, "scanned": self.scanned}


def inspect(path: str) -> List[Page]:
    """Every page's text length and image count. Needs a PDF reader, not an OCR one."""
    try:
        import fitz
    except ImportError as exc:                # pragma: no cover - optional reader
        raise RuntimeError("inspecting a PDF needs PyMuPDF: pip install pymupdf") from exc
    pages: List[Page] = []
    with fitz.open(path) as document:
        for index, page in enumerate(document, start=1):
            pages.append(Page(number=index, text=page.get_text(),
                              images=len(page.get_images(full=True))))
    return pages


def scanned_pages(path: str) -> List[int]:
    """The page numbers that look like scans. Free: no OCR is started."""
    return [page.number for page in inspect(path) if page.scanned]


def available() -> bool:
    """Whether an OCR engine can run here."""
    from ..store import ocr

    return ocr.build({"extract": {"ocr": {"backend": "tesseract"}}}).available()


def read_page(path: str, number: int = 1, *, engine=None,
              dpi: int = 200) -> Tuple[str, bool, str]:
    """`(text, read, reason)` for one page.

    Returns a **reason every time**, so a caller can log why a page produced nothing
    instead of guessing between "not a scan", "no engine" and "the engine failed".
    """
    try:
        import fitz
    except ImportError as exc:                # pragma: no cover
        raise RuntimeError("reading a page needs PyMuPDF: pip install pymupdf") from exc

    from ..store import ocr

    with fitz.open(path) as document:
        if not 1 <= number <= document.page_count:
            raise IndexError(f"page {number} is outside 1..{document.page_count}")
        page = document[number - 1]
        text = page.get_text()
        if len(text.strip()) >= SCANNED_TEXT_FLOOR:
            return text, False, "the page has a text layer; no OCR needed"
        if not page.get_images(full=True):
            return text, False, "the page has no text and no images"
        engine = engine if engine is not None else ocr.build(
            {"extract": {"ocr": {"backend": "tesseract"}}})
        if not engine.available():
            return "", False, INSTALL_HINT
        scale = dpi / 72.0
        pixmap = page.get_pixmap(matrix=fitz.Matrix(scale, scale))
        payload = pixmap.tobytes("png")
    result, read, reason = ocr.maybe_read(engine, payload)
    return result, read, reason


def read_scanned(path: str, *, engine=None, dpi: int = 200) -> dict:
    """Every scanned page in a document, with a reason for each that produced nothing."""
    numbers = scanned_pages(path)
    pages = []
    for number in numbers:
        text, read, reason = read_page(path, number, engine=engine, dpi=dpi)
        pages.append({"page": number, "chars": len(text), "read": read,
                      "reason": reason, "text": text})
    return {"scanned": numbers, "pages": pages,
            "read": sum(1 for page in pages if page["read"]),
            "hint": "" if available() or not numbers else INSTALL_HINT}
