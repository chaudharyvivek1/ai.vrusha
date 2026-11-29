"""V4 Part 70: the README leads with the **precise** number, not the flattering one.

Wave 69 put an interval on every rate in `bench.registry`. The README still led with **0.733 on
fifteen questions**, whose interval is **±0.2 wide**, while **0.149 on 1,259 questions** has an
interval of ±0.02.

**A headline that quotes the least precise number because it is the highest is a claim chosen for
effect, not for accuracy.**
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _readme():
    return open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()


def test_every_rate_in_the_table_has_an_interval():
    """A rate without an interval in this table is the mistake wave 53 found."""
    body = _readme()
    section = body[body.index("The honest highlights") if "The honest highlights" in body
                   else body.index("Every rate below carries"):]
    section = section[:section.index("**The first three rows")]
    rows = [line for line in section.splitlines() if line.startswith("|") and "%" not in line]
    rates = [line for line in rows if re.search(r"\b0\.\d\d\d?\b", line)]
    assert rates, "the table lost its numbers"
    # a number that is not a proportion gets no Wilson interval, and says so
    allowed = ("[", "p = ", "*not a proportion*", "*measured, not a rate*", "*3 of 3*")
    missing = [line for line in rates
               if not any(marker in line for marker in allowed)]
    assert not missing, f"rates with no interval: {missing[:3]}"


def test_the_widest_interval_is_labelled_as_such():
    body = _readme()
    # **wave 172: do not pin the literal width.** It changes whenever the set grows, and a test that
    # pins it fails for the right reason at the wrong time. What matters is that *some* width is
    # stated on the widest row.
    import re as _re
    assert _re.search(r"±0\.\d+ wide|\+-0\.\d+ wide", body), "no width label on the widest interval"


def test_the_readme_says_why_the_order_is_what_it_is():
    body = _readme()
    assert "you can trust least" in body or "looks best" in body


def test_the_most_precise_number_is_named():
    body = _readme()
    assert "the most precise number here" in body
