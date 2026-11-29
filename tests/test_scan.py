"""Scanned pages: finding them is free, reading one needs a binary and says so."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import pdf, scan

fitz = pytest.importorskip("fitz", reason="PyMuPDF builds the fixtures")


def _text_pdf(tmp_path, name="text.pdf"):
    document = pdf.Document()
    document.page().text("a real text page with plenty of extractable words here")
    return pdf.write(document, str(tmp_path / name))


def _scanned_pdf(tmp_path, name="scan.pdf"):
    """A page with an image and no text layer -- what a scanner produces."""
    import io

    # Pillow is an optional extra; this file's module-level skip is for PyMuPDF.
    Image = pytest.importorskip("PIL.Image")
    buffer = io.BytesIO()
    Image.new("RGB", (600, 200), "white").save(buffer, format="PNG")
    path = str(tmp_path / name)
    document = fitz.open()
    page = document.new_page()
    page.insert_image(fitz.Rect(50, 50, 550, 250), stream=buffer.getvalue())
    document.save(path)
    document.close()
    return path


# ---------------------------------------------------------------------------
# finding a scan is free
# ---------------------------------------------------------------------------


def test_a_text_page_is_not_a_scan(tmp_path):
    assert scan.scanned_pages(_text_pdf(tmp_path)) == []


def test_an_image_only_page_is_a_scan(tmp_path):
    assert scan.scanned_pages(_scanned_pdf(tmp_path)) == [1]


def test_a_page_with_images_and_text_is_not_a_scan(tmp_path):
    """A logo on a normal page must not trigger OCR -- that would cost seconds."""
    import io

    # Pillow is an optional extra; this file's module-level skip is for PyMuPDF.
    Image = pytest.importorskip("PIL.Image")
    buffer = io.BytesIO()
    Image.new("RGB", (40, 40), "white").save(buffer, format="PNG")
    path = str(tmp_path / "mixed.pdf")
    document = fitz.open()
    page = document.new_page()
    page.insert_image(fitz.Rect(50, 50, 90, 90), stream=buffer.getvalue())
    page.insert_text((60, 400), "This page has plenty of real extractable text on it.")
    document.save(path)
    document.close()
    assert scan.scanned_pages(path) == []


def test_inspect_reports_both_counts(tmp_path):
    pages = scan.inspect(_scanned_pdf(tmp_path))
    assert len(pages) == 1
    assert pages[0].images >= 1 and pages[0].chars < scan.SCANNED_TEXT_FLOOR
    assert pages[0].to_dict()["scanned"] is True


# ---------------------------------------------------------------------------
# reading one, and the message when it cannot
# ---------------------------------------------------------------------------


def test_a_text_page_is_not_sent_to_ocr(tmp_path):
    text, read, reason = scan.read_page(_text_pdf(tmp_path))
    assert read is False
    assert "text layer" in reason


def test_a_scanned_page_without_the_extra_says_what_to_install(tmp_path):
    """The plan's acceptance clause: the command says what to install."""
    text, read, reason = scan.read_page(_scanned_pdf(tmp_path))
    assert read is False and text == ""
    assert reason == scan.INSTALL_HINT


def test_the_hint_names_the_package_and_the_binary():
    assert "pip install vrusha[ocr]" in scan.INSTALL_HINT
    assert "tesseract" in scan.INSTALL_HINT


def test_read_scanned_reports_the_hint_once(tmp_path):
    answer = scan.read_scanned(_scanned_pdf(tmp_path))
    assert answer["scanned"] == [1]
    assert answer["read"] == 0
    if not scan.available():
        assert answer["hint"] == scan.INSTALL_HINT


class _FakeEngine:
    name = "fake"

    def available(self):
        return True

    def text(self, data):
        return "scanned words"


def test_a_page_is_read_when_an_engine_exists(tmp_path):
    text, read, reason = scan.read_page(_scanned_pdf(tmp_path), engine=_FakeEngine())
    assert read is True and text == "scanned words"


def test_a_page_number_outside_the_document_is_refused(tmp_path):
    with pytest.raises(IndexError) as error:
        scan.read_page(_text_pdf(tmp_path), 9)
    assert "1..1" in str(error.value)
