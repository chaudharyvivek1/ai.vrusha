"""Wave 154: "no results" and "blocked" are different failures.

The DDG backend raised `no results parsed (endpoint may be throttling)` for both. **Only one of
those is worth retrying**, and the message did not say which.

Wave 154 fetched the endpoint directly and found what a throttled response looks like: **67
`anomaly` markers, 13 `challenge` markers, and zero result links.** The parser is fine; the IP is
refused.
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.harvest.search import BackendError, DuckDuckGoBackend


class _FakeResponse:
    def __init__(self, body: str):
        self._body = body.encode("utf-8")

    def read(self, _limit=None):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False


def _run(monkeypatch, body: str):
    import urllib.request

    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: _FakeResponse(body))
    return DuckDuckGoBackend(user_agent="test-agent").search("anything", 5)


def test_a_challenge_page_is_named_as_a_block(monkeypatch):
    """**The distinction that matters**: a block is not retryable, a layout change is."""
    page = '<html><body><div class="anomaly-modal">challenge</div></body></html>'
    with pytest.raises(BackendError) as caught:
        _run(monkeypatch, page)
    message = str(caught.value)
    assert "blocked" in message.lower()
    assert "Retrying will not help" in message


def test_a_page_with_no_results_and_no_challenge_is_a_layout_change(monkeypatch):
    """The other failure: the parser found nothing, and nothing says why."""
    with pytest.raises(BackendError) as caught:
        _run(monkeypatch, "<html><body>nothing here</body></html>")
    message = str(caught.value)
    assert "no result links" in message
    assert "blocked" not in message.lower()


def test_a_normal_page_still_parses(monkeypatch):
    """The fix must not break the working path."""
    page = ('<a class="result__a" href="https://example.com/a">Example A</a>')
    hits = _run(monkeypatch, page)
    assert len(hits) == 1
    assert hits[0].url == "https://example.com/a"


def test_the_two_messages_are_different():
    """If they were the same, the distinction would not exist."""
    source = open(os.path.join(ROOT, "vrusha", "harvest", "search.py"),
                  encoding="utf-8").read()
    assert "blocked by a challenge page" in source
    assert "the page had no result links" in source
