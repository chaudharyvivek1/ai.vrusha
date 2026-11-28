"""Regenerate `docs/README.md` from the files on disk.

The index fell behind between waves 31 and 88: 52 work logs and 40 benchmark reports
existed, and the page still described sixteen documents. **A hand-written index is a
promise to keep it updated, and this project broke that promise once.**

So the index is generated, and a test asserts the committed file matches what this
script produces. Adding a work log without regenerating fails the suite -- which is the
only way an index stays true.

    python tools/docs_index.py            # rewrite docs/README.md
    python tools/docs_index.py --check    # exit 1 if it is stale
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


def _title(path: pathlib.Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def build() -> str:
    design = sorted(path.name for path in DOCS.glob("*.md") if path.name != "README.md")
    part_logs = sorted(path.name for path in DOCS.glob("work/part-*.md"))
    other_logs = sorted(path.name for path in DOCS.glob("work/*.md")
                        if not path.name.startswith("part-")
                        and path.name != "README.md")
    benchmarks = sorted(path.name for path in DOCS.glob("benchmarks/*.md")
                        if path.name != "README.md")

    design_rows = "\n".join(f"| [{name}]({name}) | {_title(DOCS / name)} |"
                            for name in design)
    bench_rows = "\n".join(
        f"| [{name}](benchmarks/{name}) | "
        f"{_title(DOCS / 'benchmarks' / name)} |" for name in benchmarks)
    part_rows = "\n".join(f"| [{name}](work/{name}) | {_title(DOCS / 'work' / name)} |"
                          for name in part_logs)
    other_rows = "\n".join(f"| [{name}](work/{name}) | {_title(DOCS / 'work' / name)} |"
                           for name in other_logs)
    total_work = len(part_logs) + len(other_logs)

    return f"""# The documentation, indexed

**{len(design)} design documents, {total_work} work logs, {len(benchmarks)} benchmark
reports, and a changelog.** This page is generated from the files themselves — run
`python tools/docs_index.py` after adding a document, and a test fails if it is stale.

## Start here

| document | what it answers |
|---|---|
| [PLAN-V3.md](PLAN-V3.md) | **the plan**: forty parts in nine phases, and what each one had to prove |
| [CHANGELOG.md](../CHANGELOG.md) | every wave in order, with the bug each one found |
| [work/README.md](work/README.md) | the part-by-part checklist: what is done, what is not |
| [benchmarks/README.md](benchmarks/README.md) | every measured number, and the report behind it |

## The three registers

| register | holds | count |
|---|---|---|
| `docs/*.md` | **design** — what a subsystem is and why | {len(design)} |
| `docs/work/` | **evidence** — what a wave built, what broke, what is next | {total_work} |
| `docs/benchmarks/` | **numbers** — one report per subsystem, with method | {len(benchmarks)} |

A design document without a work log is a plan nobody ran. A work log without a
benchmark is a claim nobody measured. The three are meant to be read together.

## Design documents

| document | what it answers |
|---|---|
{design_rows}

## Benchmark reports

Every number in this repository has a report behind it, and every report says what it
does **not** measure.

| report | subject |
|---|---|
{bench_rows}

## Work logs — the numbered parts

One per part of `PLAN-V3.md`: what was built, what was measured, what broke, what is next.

| log | subject |
|---|---|
{part_rows}

## Work logs — everything else

Corpus work, refactors, comparisons and tests that were not a numbered part.

| log | subject |
|---|---|
{other_rows}
"""


def main(argv: list) -> int:
    generated = build()
    target = DOCS / "README.md"
    if "--check" in argv:
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current != generated:
            print("docs/README.md is stale: run python tools/docs_index.py",
                  file=sys.stderr)
            return 1
        print("docs/README.md is current")
        return 0
    target.write_text(generated, encoding="utf-8")
    print(f"wrote {target} ({len(generated)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
