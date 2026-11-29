"""PDF generation, on the standard library alone.

A PDF is a small object graph, a content stream and a cross-reference table. Writing
one needs no library -- which is the rule Phase 1 follows: **no dependency added to
the core**, so `import vrusha` stays one package and numpy.

What is here: **text** in the base-14 fonts (Helvetica, Times, Courier -- they live in
every reader, so nothing is embedded), **tables** drawn as lines, and **page numbers**
in the form `Page 3 of 7`, which needs the page count and is therefore written last.

What is not: images, embedded fonts, links, encryption, tagged accessibility. A reader
that meets one of those should be told, so `write()` returns what it produced and the
work log says what it cannot do.

**Escaping is not optional.** `(`, `)` and `\\` end a string in a PDF content stream; a
document with a stray bracket in it would corrupt every byte after it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

PAGE_W, PAGE_H = 595.0, 842.0            # A4, in points
MARGIN = 56.0
LINE = 14.0

FONTS = {"helvetica": "F1", "times": "F2", "courier": "F3"}


@dataclass
class Text:
    text: str
    size: float = 11.0
    bold: bool = False
    space_after: float = 6.0


@dataclass
class Table:
    rows: List[List[str]] = field(default_factory=list)
    widths: Optional[List[float]] = None


@dataclass
class Page:
    blocks: List[object] = field(default_factory=list)
    number: bool = True

    def text(self, text: str, *, size: float = 11.0, bold: bool = False) -> "Page":
        self.blocks.append(Text(text=text, size=size, bold=bold))
        return self

    def table(self, rows: Sequence[Sequence[str]]) -> "Page":
        self.blocks.append(Table(rows=[list(row) for row in rows]))
        return self


@dataclass
class Document:
    pages: List[Page] = field(default_factory=list)
    title: str = ""

    def page(self) -> Page:
        page = Page()
        self.pages.append(page)
        return page

    def summary(self) -> dict:
        return {"pages": len(self.pages),
                "tables": sum(1 for page in self.pages for block in page.blocks
                              if isinstance(block, Table))}


def _escape(text: str) -> str:
    return (str(text).replace("\\", "\\\\").replace("(", "\\(")
            .replace(")", "\\)"))


def _string(text: str) -> str:
    """A PDF string in WinAnsi. Characters outside it become `?`, not corrupt bytes."""
    out = []
    for char in str(text):
        try:
            char.encode("cp1252")
            out.append(char)
        except UnicodeEncodeError:
            out.append("?")
    return _escape("".join(out))


def wrap(text: str, width: float, size: float) -> List[str]:
    """Break a paragraph into lines that fit `width` points.

    **Without this, a paragraph is one enormous line.** It runs off the right of the
    page and a reader clips it -- the text is in the file and invisible, which is the
    same failure as the `.pptx` writer's missing text colour and the PDF form's missing
    appearance stream. Found by writing a 180-word paragraph and extracting 35 words.

    The width estimate is Helvetica at roughly 0.5 em per character; it is a heuristic,
    and it errs narrow so a line does not overrun.
    """
    per_char = size * 0.5
    limit = max(8, int(width / per_char))
    words = (text or "").split()
    lines: List[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > limit and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or [""]


def _text_ops(block: Text, x: float, y: float, width: float = 0.0) -> str:
    """One `Tj` per wrapped line, stepping down by the leading."""
    font = "F4" if block.bold else "F1"
    lines = wrap(block.text, width or (PAGE_W - 2 * MARGIN), block.size)
    ops = [f"BT /{font} {block.size} Tf {x:.2f} {y:.2f} Td {block.size * 1.2:.2f} TL\n"]
    for line in lines:
        ops.append(f"({_string(line)}) Tj T*\n")
    ops.append("ET\n")
    return "".join(ops)


def _text_height(block: Text, width: float) -> float:
    """How much vertical space a wrapped paragraph needs."""
    lines = wrap(block.text, width, block.size)
    return len(lines) * block.size * 1.2


def _table_ops(block: Table, x: float, y: float, width: float) -> Tuple[str, float]:
    rows = [row for row in block.rows if row]
    if not rows:
        return "", 0.0
    columns = max(len(row) for row in rows)
    cell_w = width / columns
    row_h = LINE + 4
    ops = []
    top = y
    for row_index, row in enumerate(rows):
        baseline = top - row_index * row_h - row_h + 4
        for column in range(columns):
            text = row[column] if column < len(row) else ""
            ops.append(f"BT /F1 9 Tf {x + column * cell_w + 4:.2f} "
                       f"{baseline:.2f} Td ({_string(text)}) Tj ET\n")
        ops.append(f"0.7 w {x:.2f} {top - (row_index + 1) * row_h:.2f} m "
                   f"{x + width:.2f} {top - (row_index + 1) * row_h:.2f} l S\n")
    for column in range(columns + 1):
        ops.append(f"0.7 w {x + column * cell_w:.2f} {top:.2f} m "
                   f"{x + column * cell_w:.2f} "
                   f"{top - len(rows) * row_h:.2f} l S\n")
    return "".join(ops), len(rows) * row_h


def _page_ops(page: Page, number: int, total: int) -> str:
    width = PAGE_W - 2 * MARGIN
    y = PAGE_H - MARGIN
    ops = []
    for block in page.blocks:
        if isinstance(block, Text):
            height = _text_height(block, width)
            y -= block.size + 2
            ops.append(_text_ops(block, MARGIN, y, width))
            y -= height - block.size + block.space_after
        elif isinstance(block, Table):
            drawn, height = _table_ops(block, MARGIN, y, width)
            ops.append(drawn)
            y -= height + LINE
    if page.number:
        label = f"Page {number} of {total}"
        ops.append(f"BT /F1 9 Tf "
                   f"{(PAGE_W - MARGIN - len(label) * 4.5):.2f} {MARGIN - 20:.2f} "
                   f"Td ({_string(label)}) Tj ET\n")
    return "".join(ops)


def write(document: Document, path: str) -> str:
    """Write a PDF. Page numbers need the total, so the pages are built last."""
    pages = document.pages or [Page()]
    total = len(pages)
    objects: List[bytes] = []

    def add(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    # 1 catalog, 2 pages, then 3.. the page tree entries, then fonts, then streams
    catalog = add(b"")                     # placeholder, filled at the end
    pages_id = add(b"")
    font_ids = {}
    for name, key in (("Helvetica", "F1"), ("Times-Roman", "F2"),
                      ("Courier", "F3"), ("Helvetica-Bold", "F4")):
        font_ids[key] = add(
            f"<< /Type /Font /Subtype /Type1 /BaseFont /{name} "
            f"/Encoding /WinAnsiEncoding >>".encode("ascii"))

    page_ids, stream_ids = [], []
    for number, page in enumerate(pages, start=1):
        ops = _page_ops(page, number, total).encode("cp1252", "replace")
        stream_ids.append(add(b"<< /Length " + str(len(ops)).encode() + b" >>\n"
                              b"stream\n" + ops + b"\nendstream"))
        page_ids.append(add(b""))

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids).encode()
    objects[pages_id - 1] = (b"<< /Type /Pages /Count " + str(len(page_ids)).encode()
                             + b" /Kids [" + kids + b"] >>")
    fonts = " ".join(f"/{key} {value} 0 R" for key, value in font_ids.items())
    for page_id, stream_id in zip(page_ids, stream_ids):
        objects[page_id - 1] = (
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_W} {PAGE_H}] "
            f"/Resources << /Font << {fonts} >> >> "
            f"/Contents {stream_id} 0 R >>").encode("ascii")
    objects[catalog - 1] = (f"<< /Type /Catalog /Pages {pages_id} 0 R >>"
                            ).encode("ascii")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for index, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{index} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objects) + 1} /Root {catalog} 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n").encode()
    with open(path, "wb") as handle:
        handle.write(bytes(out))
    return path


# ---------------------------------------------------------------------------
# Part 10: form fields
# ---------------------------------------------------------------------------


@dataclass
class Field:
    """One AcroForm text field.

    **A value without an appearance stream renders blank.** Every reader is entitled
    to ignore `/V` and draw `/AP` instead, and most do -- so a field filled by setting
    the value alone looks empty in the very readers that will report the value
    correctly to a program. That is the same failure as the invisible `.pptx` text,
    and it is why `write()` builds an appearance stream for every field.
    """

    name: str
    value: str = ""
    x: float = MARGIN
    y: float = MARGIN
    width: float = 200.0
    height: float = 18.0
    size: float = 10.0

    @property
    def rect(self) -> Tuple[float, float, float, float]:
        return (self.x, self.y, self.x + self.width, self.y + self.height)

    def to_dict(self) -> dict:
        return {"name": self.name, "value": self.value, "rect": self.rect}


def _appearance(field: Field, font_id: int) -> bytes:
    """The stream a reader draws: without it the field looks empty."""
    text = _string(field.value)
    body = (f"q BT /Helv {field.size} Tf 2 {max(2.0, field.height / 2 - field.size / 2):.2f} "
            f"Td ({text}) Tj ET Q").encode("cp1252", "replace")
    return (f"<< /Type /XObject /Subtype /Form /BBox [0 0 {field.width} "
            f"{field.height}] /Resources << /Font << /Helv {font_id} 0 R >> >> "
            f"/Length {len(body)} >>\nstream\n").encode("ascii") + body + b"\nendstream"


def write_form(document: "Document", path: str, *,
               fields: Sequence[Field] = ()) -> str:
    """Write a one-page PDF carrying fillable text fields.

    Kept separate from `write()` so a plain document never pays for the AcroForm
    machinery, and so a caller can see exactly which path produced a form.
    """
    fields = list(fields)
    page = document.pages[0] if document.pages else Page()
    total = 1
    objects: List[bytes] = []

    def add(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    catalog = add(b"")
    pages_id = add(b"")
    font_ids = {}
    for name, key in (("Helvetica", "F1"), ("Times-Roman", "F2"),
                      ("Courier", "F3"), ("Helvetica-Bold", "F4")):
        font_ids[key] = add(f"<< /Type /Font /Subtype /Type1 /BaseFont /{name} "
                            f"/Encoding /WinAnsiEncoding >>".encode("ascii"))

    ops = _page_ops(page, 1, total).encode("cp1252", "replace")
    stream_id = add(b"<< /Length " + str(len(ops)).encode() + b" >>\nstream\n"
                    + ops + b"\nendstream")

    widget_ids, field_ids = [], []
    # `field` is a **dataclasses import at the top of this module**; reusing the name as a
    # loop variable shadows it for every later line in the function. Found by `ruff F402`
    # in wave 122. Renamed rather than left, because the shadow is invisible at a glance.
    for form_field in fields:
        appearance_id = add(_appearance(form_field, font_ids["F1"]))
        widget_ids.append(add(
            (f"<< /Type /Annot /Subtype /Widget /FT /Tx /T ({_string(form_field.name)}) "
             f"/V ({_string(form_field.value)}) /Rect [{' '.join(f'{v:.2f}' for v in form_field.rect)}] "
             f"/F 4 /DA (/Helv {form_field.size} Tf 0 g) "
             f"/AP << /N {appearance_id} 0 R >> >>").encode("cp1252", "replace")))
        field_ids.append(widget_ids[-1])

    page_id = add(b"")
    annots = " ".join(f"{widget} 0 R" for widget in widget_ids)
    fonts = " ".join(f"/{key} {value} 0 R" for key, value in font_ids.items())
    objects[page_id - 1] = (
        f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_W} {PAGE_H}] "
        f"/Resources << /Font << {fonts} >> >> /Contents {stream_id} 0 R "
        f"/Annots [{annots}] >>").encode("ascii")

    acroform = add(
        (f"<< /Fields [{' '.join(f'{fid} 0 R' for fid in field_ids)}] "
         f"/DA (/Helv 0 Tf 0 g) /DR << /Font << /Helv {font_ids['F1']} 0 R >> >> "
         f"/NeedAppearances false >>").encode("ascii"))

    kids = f"{page_id} 0 R"
    objects[pages_id - 1] = (f"<< /Type /Pages /Count 1 /Kids [{kids}] >>"
                             ).encode("ascii")
    objects[catalog - 1] = (f"<< /Type /Catalog /Pages {pages_id} 0 R "
                            f"/AcroForm {acroform} 0 R >>").encode("ascii")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for index, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{index} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objects) + 1} /Root {catalog} 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n").encode()
    with open(path, "wb") as handle:
        handle.write(bytes(out))
    return path


def read_fields(path: str) -> List[dict]:
    """Read the field names and values back with a reader this module did not write."""
    try:
        import fitz
    except ImportError as exc:                # pragma: no cover - optional reader
        raise RuntimeError("reading fields needs PyMuPDF: pip install pymupdf") from exc
    found = []
    with fitz.open(path) as document:
        for page in document:
            for widget in page.widgets() or []:
                found.append({"name": widget.field_name or "",
                              "value": widget.field_value or "",
                              "type": widget.field_type_string})
    return found
