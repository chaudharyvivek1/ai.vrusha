"""PDF generation: it opens, the text extracts, and the page numbers are right.

A PDF that writes but does not open is a failed write, so the test opens it with
PyMuPDF and reads the text back -- the same rule as the `.pptx` writer, for the same
reason.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import pdf

fitz = pytest.importorskip("fitz", reason="PyMuPDF is the reader for this test")


def _document():
    document = pdf.Document()
    page = document.page()
    page.text("Quarterly report", size=18, bold=True)
    page.text("Revenue grew 12% (approx)")
    page.table([["item", "cost"], ["steel", "1200"], ["labour", "800"]])
    second = document.page()
    second.text("Appendix")
    return document


def _read(path):
    with fitz.open(path) as document:
        return [page.get_text() for page in document]


# ---------------------------------------------------------------------------
# it opens, and the text is there
# ---------------------------------------------------------------------------


def test_the_pdf_opens_and_has_the_right_pages(tmp_path):
    path = pdf.write(_document(), str(tmp_path / "a.pdf"))
    assert _read(path) and len(_read(path)) == 2


def test_the_text_is_extractable(tmp_path):
    pages = _read(pdf.write(_document(), str(tmp_path / "b.pdf")))
    assert "Quarterly report" in pages[0]
    assert "Revenue grew 12% (approx)" in pages[0]
    assert "Appendix" in pages[1]


def test_a_table_is_drawn_and_readable(tmp_path):
    pages = _read(pdf.write(_document(), str(tmp_path / "c.pdf")))
    for cell in ("item", "cost", "steel", "1200", "labour", "800"):
        assert cell in pages[0]


def test_page_numbers_say_the_total(tmp_path):
    pages = _read(pdf.write(_document(), str(tmp_path / "d.pdf")))
    assert "Page 1 of 2" in pages[0]
    assert "Page 2 of 2" in pages[1]


def test_page_numbers_can_be_turned_off(tmp_path):
    document = pdf.Document()
    document.page().text("no number here").number = False
    pages = _read(pdf.write(document, str(tmp_path / "e.pdf")))
    assert "Page 1 of 1" not in pages[0]


# ---------------------------------------------------------------------------
# escaping: the part that corrupts a file when it is wrong
# ---------------------------------------------------------------------------


def test_parentheses_and_backslashes_do_not_corrupt_the_file(tmp_path):
    document = pdf.Document()
    document.page().text("a (b) c \\ d")
    pages = _read(pdf.write(document, str(tmp_path / "f.pdf")))
    assert "a (b) c \\ d" in pages[0]


def test_text_outside_winansi_becomes_a_question_mark(tmp_path):
    document = pdf.Document()
    document.page().text("₹1,00,000 — नमस्ते")
    pages = _read(pdf.write(document, str(tmp_path / "g.pdf")))
    assert "?" in pages[0], "an unrepresentable character was not replaced"


def test_an_empty_document_still_writes_one_page(tmp_path):
    pages = _read(pdf.write(pdf.Document(), str(tmp_path / "h.pdf")))
    assert len(pages) == 1


def test_the_file_starts_with_a_pdf_header(tmp_path):
    path = pdf.write(_document(), str(tmp_path / "i.pdf"))
    with open(path, "rb") as handle:
        assert handle.read(5) == b"%PDF-"
    with open(path, "rb") as handle:
        assert b"%%EOF" in handle.read()


def test_the_summary_counts_pages_and_tables():
    assert _document().summary() == {"pages": 2, "tables": 1}


def test_no_dependency_is_imported_at_module_level():
    """The rule for Phase 1: **the core gains nothing.**

    Checked with `ast`, not with a string search. The first version searched the
    source text and failed on wave 82's `read_fields()`, which *lazy*-imports
    PyMuPDF inside a function and mentions it in an error message -- the exact
    pattern the project mandates ("lazy import, so `import vrusha` gains nothing").
    **A test that forbids a word instead of an import forbids the documentation of
    the rule it is enforcing.**
    """
    import ast

    tree = ast.parse(open(pdf.__file__, encoding="utf-8").read())
    top_level = set()
    for node in tree.body:                       # module body only, not function bodies
        if isinstance(node, ast.Import):
            top_level.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            top_level.add(node.module.split(".")[0])
    for forbidden in ("reportlab", "fpdf", "weasyprint", "pymupdf", "fitz"):
        assert forbidden not in top_level, \
            f"{forbidden} is imported at module level; lazy imports are allowed"


def test_a_lazy_import_inside_a_function_is_allowed():
    """The other half of the rule: `read_fields()` may import PyMuPDF when called."""
    source = open(pdf.__file__, encoding="utf-8").read()
    assert "import fitz" in source, "the lazy reader import disappeared"
