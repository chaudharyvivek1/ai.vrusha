"""Wave 168: PLAN-V5 needs a register, or its nine parts are invisible.

V3 had `docs/work/README.md` with 40 rows and a status for each. **V4 did not**, and V5's parts 74–82
existed only as prose — nobody could see progress without reading the whole plan.
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(ROOT, "docs", "PLAN-V5.md")


def _plan():
    return open(PLAN, encoding="utf-8").read()


def test_the_plan_has_a_register():
    assert "Part 6 — The register" in _plan()


def test_every_part_from_74_to_82_is_listed():
    """**A register that skips a part is worse than none** — the gap looks like a decision."""
    body = _plan()
    register = body[body.index("Part 6 — The register"):]
    for part in range(74, 83):
        assert f"| **{part}** |" in register, part


def test_every_row_carries_a_status_marker():
    body = _plan()
    register = body[body.index("Part 6 — The register"):]
    rows = [line for line in register.splitlines() if re.match(r"\|\s*\*\*\d+\*\*", line)]
    assert len(rows) == 9, len(rows)
    for row in rows:
        assert any(marker in row for marker in ("`[x]`", "`[~]`", "`[ ]`", "`[-]`")), row


def test_a_closed_part_gives_its_reason():
    """`[-]` without a reason is an abandonment, not a closure."""
    body = _plan()
    register = body[body.index("Part 6 — The register"):]
    for row in register.splitlines():
        if not re.match(r"\|\s*\*\*\d+\*\*", row):
            continue          # the legend line also mentions [-]; only table rows are checked
        if "`[-]`" in row:
            # the reason must be a phrase, not a bare marker
            cells = [c.strip() for c in row.strip("|").split("|")]
            reason = cells[2] if len(cells) > 2 else ""
            assert len(reason) > 15, row


def test_the_plan_explains_why_closed_is_not_open():
    """The distinction the bar depends on."""
    assert "closed one that says why" in _plan()
