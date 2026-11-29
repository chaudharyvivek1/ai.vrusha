"""`.pptx` build: the acceptance test is that a deck **opens** -- and shows its text.

A round-trip through this module's own reader would prove nothing. A writer can emit
XML it can parse and PowerPoint rejects, and that is exactly what happened here: the
first version opened, showed one slide twice, and left the other blank because a
relationship id was off by one. The test converts the deck with LibreOffice and reads
the pages back.
"""
import os
import shutil
import subprocess
import sys
import zipfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import pptx

SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")


def _deck():
    deck = pptx.Deck()
    deck.add("Quarterly review", ["Revenue grew 12%", "Costs flat"])
    deck.add("Detail", ["Steel 1200"],
             table=[["item", "cost"], ["steel", "1200"]])
    return deck


def _pages(path, tmp_path):
    """Convert to PDF and return the text of each page."""
    output = tmp_path / "out"
    output.mkdir()
    subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf",
                    "--outdir", str(output), str(path)],
                   check=True, capture_output=True, timeout=180)
    pdfs = list(output.glob("*.pdf"))
    assert pdfs, "LibreOffice produced no PDF"
    # **two** optional dependencies in one test: LibreOffice *and* PyMuPDF. The
    # `skipif` covers the first; this covers the second.
    fitz = pytest.importorskip("fitz", reason="reading the PDF needs PyMuPDF")

    with fitz.open(pdfs[0]) as document:
        return [page.get_text() for page in document]


# ---------------------------------------------------------------------------
# structure, without a converter
# ---------------------------------------------------------------------------


def test_a_deck_writes_every_part(tmp_path):
    path = pptx.write(_deck(), str(tmp_path / "a.pptx"))
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
    for part in ("[Content_Types].xml", "_rels/.rels", "ppt/presentation.xml",
                 "ppt/slideMasters/slideMaster1.xml",
                 "ppt/slideLayouts/slideLayout1.xml", "ppt/theme/theme1.xml",
                 "ppt/slides/slide1.xml", "ppt/slides/slide2.xml"):
        assert part in names, f"{part} is missing"


def test_every_slide_has_a_relationship(tmp_path):
    """The bug that made the deck open with a blank slide: an off-by-one rId."""
    path = pptx.write(_deck(), str(tmp_path / "b.pptx"))
    with zipfile.ZipFile(path) as archive:
        presentation = archive.read("ppt/presentation.xml").decode()
        rels = archive.read("ppt/_rels/presentation.xml.rels").decode()
    assert 'r:id="rId2"' in presentation and 'r:id="rId3"' in presentation
    assert 'Id="rId2"' in rels and 'Id="rId3"' in rels


def test_the_summary_counts_what_was_added():
    deck = _deck()
    assert deck.summary() == {"slides": 2, "bullets": 3, "tables": 1}


def test_an_empty_deck_still_writes_one_slide(tmp_path):
    path = pptx.write(pptx.Deck(), str(tmp_path / "c.pptx"))
    with zipfile.ZipFile(path) as archive:
        assert "ppt/slides/slide1.xml" in archive.namelist()


def test_text_is_escaped(tmp_path):
    deck = pptx.Deck()
    deck.add("a < b & c", ["d > e"])
    path = pptx.write(deck, str(tmp_path / "d.pptx"))
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("ppt/slides/slide1.xml").decode()
    assert "a &lt; b &amp; c" in xml


def test_a_slide_with_only_a_title_has_no_body_box(tmp_path):
    deck = pptx.Deck()
    deck.add("Only a title")
    path = pptx.write(deck, str(tmp_path / "e.pptx"))
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("ppt/slides/slide1.xml").decode()
    assert "Only a title" in xml
    assert xml.count("<p:sp>") == 1


# ---------------------------------------------------------------------------
# the acceptance test: it opens, and the content is visible
# ---------------------------------------------------------------------------


@pytest.mark.skipif(SOFFICE is None, reason="LibreOffice is not installed")
def test_the_deck_opens_and_shows_its_text(tmp_path):
    path = pptx.write(_deck(), str(tmp_path / "f.pptx"))
    pages = _pages(path, tmp_path)
    assert len(pages) == 2
    assert "Quarterly review" in pages[0]
    assert "Revenue grew 12%" in pages[0]
    assert "Detail" in pages[1]
    assert "steel" in pages[1] and "1200" in pages[1]


@pytest.mark.skipif(SOFFICE is None, reason="LibreOffice is not installed")
def test_the_slides_appear_in_the_order_they_were_added(tmp_path):
    path = pptx.write(_deck(), str(tmp_path / "g.pptx"))
    pages = _pages(path, tmp_path)
    assert "Quarterly review" in pages[0], "the first slide is not first"
    assert "Detail" in pages[1], "the second slide is not second"
