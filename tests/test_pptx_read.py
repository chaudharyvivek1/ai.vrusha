"""Reading a `.pptx` back — the writer shipped in wave 80 without a reader."""
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import pptx, read


def _deck(tmp_path):
    deck = pptx.Deck()
    deck.add("Quarterly review", ["Revenue grew 12%", "Costs flat"],
             [["item", "cost"], ["steel", "1200"]])
    deck.add("Appendix", ["A backslash \\ and a paren ) test"])
    path = str(tmp_path / "deck.pptx")
    pptx.write(deck, path)
    return path


def test_a_deck_round_trips(tmp_path):
    deck = pptx.read(_deck(tmp_path))
    assert len(deck.slides) == 2
    assert deck.slides[0].title == "Quarterly review"
    assert deck.slides[0].bullets == ["Revenue grew 12%", "Costs flat"]


def test_the_table_comes_back(tmp_path):
    deck = pptx.read(_deck(tmp_path))
    assert deck.slides[0].table == [["item", "cost"], ["steel", "1200"]]


def test_the_second_slide_is_not_lost(tmp_path):
    """The order comes from the slide number, not from the zip's order."""
    deck = pptx.read(_deck(tmp_path))
    assert deck.slides[1].title == "Appendix"


def test_an_escaped_character_survives(tmp_path):
    deck = pptx.read(_deck(tmp_path))
    assert "\\" in deck.slides[1].bullets[0]
    assert ")" in deck.slides[1].bullets[0]


def test_read_folder_now_sees_a_pptx(tmp_path):
    """Before wave 112 the suffix was listed and then reported "not a format"."""
    _deck(tmp_path)
    readings = read.read_folder(str(tmp_path))
    assert [item.kind for item in readings] == ["pptx"]
    assert readings[0].ok is True
    assert "Quarterly review" in readings[0].text


def test_the_text_carries_titles_bullets_and_tables(tmp_path):
    reading = read.read_file(_deck(tmp_path))
    assert "Quarterly review" in reading.text
    assert "Revenue grew 12%" in reading.text
    assert "steel | 1200" in reading.text


def test_a_slide_with_no_table_is_fine(tmp_path):
    """`table or None` reached `add()` as None and raised TypeError."""
    deck = pptx.Deck()
    deck.add("Only a title", ["one bullet"])
    path = str(tmp_path / "one.pptx")
    pptx.write(deck, path)
    back = pptx.read(path)
    assert back.slides[0].title == "Only a title"
    assert back.slides[0].table == []


# ---------------------------------------------------------------------------
# the reader against a deck that a **different writer** produced
# ---------------------------------------------------------------------------

#: LibreOffice re-saves a `.pptx` with its own layouts, placeholders and master. That is
#: the case wave 112 named as untested: *"a deck from PowerPoint has layouts, placeholders
#: and nested groups"*. LibreOffice is not PowerPoint, but it is not this writer either,
#: which is the property that matters.
SOFFICE = shutil.which("soffice")


def _resaved(tmp_path):
    """`mine.pptx` -> LibreOffice -> `mine.pptx` with foreign structure."""
    source = _deck(tmp_path)
    out = tmp_path / "lo"
    out.mkdir()
    for target in ("odp", "pptx"):
        source_path = source if target == "odp" else str(out / "deck.odp")
        result = subprocess.run(
            ["soffice", "--headless", "--convert-to", target, "--outdir", str(out),
             source_path], capture_output=True, text=True, timeout=180)
        assert result.returncode == 0, result.stderr[:200]
    return str(out / "deck.pptx")


@pytest.mark.skipif(SOFFICE is None, reason="LibreOffice is not installed")
def test_a_foreign_writer_still_reads(tmp_path):
    """The text survives a round-trip through LibreOffice's own pptx exporter."""
    reading = read.read_file(_resaved(tmp_path))
    assert reading.ok is True, reading.reason
    assert "Quarterly review" in reading.text
    assert "Revenue grew 12%" in reading.text


@pytest.mark.skipif(SOFFICE is None, reason="LibreOffice is not installed")
def test_a_foreign_writer_keeps_the_table(tmp_path):
    reading = read.read_file(_resaved(tmp_path))
    assert "steel" in reading.text and "1200" in reading.text


@pytest.mark.skipif(SOFFICE is None, reason="LibreOffice is not installed")
def test_a_foreign_writer_keeps_both_slides(tmp_path):
    reading = read.read_file(_resaved(tmp_path))
    assert "Appendix" in reading.text
