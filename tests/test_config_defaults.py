"""`DEFAULTS` is the config schema, and it had two silently-dead blocks.

Wave 122 found **`"harvest"` and `"extract"` each defined twice** in the same dict literal.
Python keeps the last one, so `DEFAULTS["harvest"]` held **only `render`** — `max_pages`,
`max_depth`, `same_domain`, `min_words`, `search_results` and `extractor` were **silently
gone**, and `DEFAULTS["extract"]` was a duplicate of itself.

Nothing crashed, because every reader used `.get(key, default)`. **A broken config schema
that nobody reads is still a broken schema** — it is the file a user edits, and the file
`--help` describes.
"""
import ast
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS


def test_no_block_is_defined_twice():
    """The check `ruff F601` performs, kept here so it runs in the suite too."""
    source = open(os.path.join(ROOT, "vrusha", "config.py"), encoding="utf-8").read()
    tree = ast.parse(source)
    duplicates = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict):
            continue
        keys = [key.value for key in node.keys
                if isinstance(key, ast.Constant) and isinstance(key.value, str)]
        seen = set()
        for key in keys:
            if key in seen:
                duplicates.append(key)
            seen.add(key)
    assert not duplicates, f"these keys are defined twice: {sorted(set(duplicates))}"


def test_the_harvest_block_has_its_settings():
    """Wave 122: only `render` survived; six settings were gone."""
    for key in ("max_pages", "max_depth", "same_domain", "min_words",
                "search_results", "extractor", "render"):
        assert key in DEFAULTS["harvest"], f"harvest.{key} is missing"


def test_the_extract_block_has_its_settings():
    assert "ocr" in DEFAULTS["extract"]


def test_the_values_are_the_documented_ones():
    """A restored block must restore the **right** values, not just the keys."""
    assert DEFAULTS["harvest"]["max_pages"] == 40
    assert DEFAULTS["harvest"]["max_depth"] == 2
    assert DEFAULTS["harvest"]["min_words"] == 120
    assert DEFAULTS["harvest"]["same_domain"] is True


def test_the_optional_seams_are_off_by_default():
    """A seam that is on by default is a dependency nobody asked for."""
    assert DEFAULTS["harvest"]["render"]["backend"] == "none"
    assert DEFAULTS["extract"]["ocr"]["backend"] == "none"
    assert DEFAULTS["graph"]["boost"] is False
