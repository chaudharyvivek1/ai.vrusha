"""Reading a `.pptx` back — the writer shipped in wave 80 without a reader."""
import os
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
