"""Wave 177: a decision page must decide, and must say what would overturn it.

**A page that lists options and stops is a menu, not a decision.**
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "docs", "DECISION.md")


def _body():
    return open(PAGE, encoding="utf-8").read()


def test_the_page_makes_a_decision():
    body = _body()
    assert "The decision" in body
    assert "Do A now, C next" in body


def test_every_option_has_a_cost():
    """**An option without a cost is a wish.**"""
    body = _body()
    for option in ("**A. Accept the loss**", "**B. Train a cross-encoder**",
                   "**C. Fix retrieval for endpoint-heavy documents**"):
        assert option in body, option
    assert "cost" in body.lower()


def test_the_page_says_what_would_overturn_it():
    """**A decision without a falsifier is a preference.**"""
    body = _body()
    assert "What would overturn this decision" in body
    assert "b = 0" in body


def test_the_page_corrects_the_superseded_loss_figure():
    """0.63 was measured on the old 15-item set; wave 176 measures 0.398 pooled."""
    body = _body()
    assert "0.63" in body
    assert "0.398" in body
    assert "supersedes" in body or "corrects" in body


def test_the_page_states_the_current_number_with_its_interval():
    body = _body()
    assert "0.408" in body
    assert "0.339" in body and "0.521" in body


def test_the_page_defers_to_the_gates():
    """**The gates have rejected four signals and two candidates.** The page must not override them."""
    body = _body()
    assert "let the five gates" in body.lower() or "whatever this page says" in body
