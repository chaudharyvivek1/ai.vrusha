"""The documentation index is generated, and a test keeps it that way.

It fell behind once — 52 work logs existed while the page described sixteen documents.
A hand-written index is a promise to keep it updated, and this project broke that
promise. So the page is generated and the staleness is a test failure.
"""
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _module():
    path = os.path.join(ROOT, "tools", "docs_index.py")
    spec = importlib.util.spec_from_file_location("docs_index", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_index_is_current():
    """Adding a document without regenerating fails here, not in six months."""
    module = _module()
    current = open(os.path.join(ROOT, "docs", "README.md"), encoding="utf-8").read()
    assert current == module.build(), \
        "docs/README.md is stale: run `python tools/docs_index.py`"


def test_the_index_links_every_work_log():
    module = _module()
    generated = module.build()
    directory = os.path.join(ROOT, "docs", "work")
    for name in sorted(os.listdir(directory)):
        if name.endswith(".md") and name != "README.md":
            assert f"(work/{name})" in generated, f"{name} is not linked"


def test_the_index_links_every_benchmark():
    module = _module()
    generated = module.build()
    directory = os.path.join(ROOT, "docs", "benchmarks")
    for name in sorted(os.listdir(directory)):
        if name.endswith(".md") and name != "README.md":
            assert f"(benchmarks/{name})" in generated, f"{name} is not linked"


def test_the_check_mode_reports_current():
    module = _module()
    assert module.main(["--check"]) == 0


def test_the_index_counts_are_in_the_text():
    module = _module()
    generated = module.build()
    assert "design documents" in generated
    assert "benchmark" in generated and "work logs" in generated


# ---------------------------------------------------------------------------
# the work-log appendix, which wave 118 found completely missing
# ---------------------------------------------------------------------------


def test_every_work_log_is_linked_from_the_register():
    """Wave 118: **79 work logs, zero links** from `docs/work/README.md`."""
    import os as _os

    register = open(_os.path.join(ROOT, "docs", "work", "README.md"),
                    encoding="utf-8").read()
    folder = _os.path.join(ROOT, "docs", "work")
    missing = [name for name in sorted(_os.listdir(folder))
               if name.endswith(".md") and name != "README.md"
               and f"({name})" not in register]
    assert not missing, f"{len(missing)} work logs are not linked: {missing[:5]}"


def test_the_work_appendix_is_current():
    """A new log without regenerating fails here, not in six months."""
    module = _module()
    current = open(os.path.join(ROOT, "docs", "work", "README.md"),
                   encoding="utf-8").read()
    assert module.build_work() in current, \
        "docs/work/README.md is stale: run `python tools/docs_index.py`"


def test_the_status_table_is_still_hand_written():
    """The generated part is the **list**; the `[x]` status is judgement and stays."""
    current = open(os.path.join(ROOT, "docs", "work", "README.md"),
                   encoding="utf-8").read()
    assert "[x]" in current or "[~]" in current, "the status table disappeared"
    assert current.index("[x]") < current.index("generated: work logs"), \
        "the hand-written status must come before the generated appendix"
