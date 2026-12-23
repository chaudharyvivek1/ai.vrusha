"""The CLI, end to end — the run book in `QUICKSTART.md`, as a test.

**Gap 3 of `docs/REVIEW-SCHEDULE.md`.** Every command in `QUICKSTART.md` was verified by
hand before that file was written, which means the run book could rot the moment a flag
changed. This file runs the same path and would fail first.

The commands are called through `vrusha.cli.main(argv)`, not by shelling out, so the test
is fast and still exercises the real parser, the real config resolution and the real
handlers. `main()` returns an exit code, which is exactly what a shell would see.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha import cli


def run(*argv, capsys=None):
    """Run a CLI command and return `(exit_code, output)`."""
    code = cli.main([str(item) for item in argv])
    captured = capsys.readouterr() if capsys else None
    return code, (captured.out + captured.err) if captured else ""


@pytest.fixture()
def corpus(tmp_path):
    """A folder of documents long enough to pass the 120-word ingest floor."""
    folder = tmp_path / "docs"
    folder.mkdir()
    body = ("The licence gate refuses a page with no licence recorded. " * 20)
    (folder / "policy.md").write_text("# Licence policy\n\n" + body, encoding="utf-8")
    (folder / "gate.md").write_text(
        "# Address collisions\n\n" + ("Two chunks can share an address; an ordinal "
                                      "breaks the tie so neither is lost. " * 20),
        encoding="utf-8")
    return folder


def test_doctor_exits_zero_and_reports_the_store(tmp_path, capsys):
    code, out = run("--root", tmp_path, "doctor", capsys=capsys)
    assert code == 0
    assert "sqlite" in out


def test_ingest_stores_documents(tmp_path, corpus, capsys):
    code, out = run("--root", tmp_path, "ingest", "--dir", corpus,
                    "--licence", "MIT", capsys=capsys)
    assert code == 0, out
    assert "stored" in out


def test_the_database_is_one_file_where_the_run_book_says(tmp_path, corpus, capsys):
    """`QUICKSTART.md` says `<root>/vrusha.db`. If that moves, the run book is wrong."""
    run("--root", tmp_path, "ingest", "--dir", corpus, "--licence", "MIT", capsys=capsys)
    assert (tmp_path / "vrusha.db").exists(), "the database is not where the run book says"


def test_query_returns_a_passage(tmp_path, corpus, capsys):
    run("--root", tmp_path, "ingest", "--dir", corpus, "--licence", "MIT", capsys=capsys)
    code, out = run("--root", tmp_path, "query", "what does the licence gate do",
                    capsys=capsys)
    assert code == 0, out
    assert "licence" in out.lower()


def test_ask_answers_with_a_citation(tmp_path, corpus, capsys):
    run("--root", tmp_path, "ingest", "--dir", corpus, "--licence", "MIT", capsys=capsys)
    code, out = run("--root", tmp_path, "ask", "what does the licence gate do",
                    capsys=capsys)
    assert code == 0, out
    assert "[1]" in out, "an answer without a citation is not an answer"


def test_report_runs_after_ingest(tmp_path, corpus, capsys):
    run("--root", tmp_path, "ingest", "--dir", corpus, "--licence", "MIT", capsys=capsys)
    code, out = run("--root", tmp_path, "report", capsys=capsys)
    assert code == 0, out


def test_ingest_without_dir_fails_with_a_sentence(tmp_path, capsys):
    """The mistake `QUICKSTART.md` warns about: a bare path instead of `--dir`."""
    with pytest.raises(SystemExit) as caught:
        cli.main(["--root", str(tmp_path), "ingest", str(tmp_path)])
    assert caught.value.code != 0


def test_the_empty_store_commands_explain_themselves(tmp_path, capsys):
    """Thirteen commands were checked by hand in wave 114; this keeps them honest."""
    for command in ("tables", "board", "agents", "claims", "entities", "math", "joins"):
        code, out = run("--root", tmp_path, command, capsys=capsys)
        assert code == 0, f"{command} exited {code}"
        assert out.strip(), f"{command} said nothing on an empty store"


# ---------------------------------------------------------------------------
# the exit code, which the first run of this file got wrong
# ---------------------------------------------------------------------------


def test_doctor_exits_zero_when_only_an_optional_check_fails(tmp_path, capsys, monkeypatch):
    """A machine without `torch` is healthy for searching.

    The first version of this file asserted exit 0 and got 1, because `doctor` failed on
    any check. **`vrusha doctor && next-step` would stop on a healthy box.**
    """
    import vrusha.doctor as doctor

    real = doctor.run_doctor

    def only_optional_fails(cfg):
        checks = real(cfg)
        for check in checks:
            if check["name"] == "torch":
                check["ok"], check["optional"] = False, True
        return checks

    monkeypatch.setattr(doctor, "run_doctor", only_optional_fails)
    code, out = run("--root", tmp_path, "doctor", capsys=capsys)
    assert code == 0, out


def test_doctor_exits_one_when_a_required_check_fails(tmp_path, capsys, monkeypatch):
    """The other direction: a real problem must still fail, or the code means nothing."""
    import vrusha.doctor as doctor

    real = doctor.run_doctor

    def sqlite_fails(cfg):
        checks = real(cfg)
        for check in checks:
            if check["name"] == "sqlite":
                check["ok"] = False
        return checks

    monkeypatch.setattr(doctor, "run_doctor", sqlite_fails)
    code, _out = run("--root", tmp_path, "doctor", capsys=capsys)
    assert code == 1


# ---------------------------------------------------------------------------
# the 120-word floor: harvest keeps it, an explicit ingest does not
# ---------------------------------------------------------------------------


def test_a_one_line_document_is_stored_by_an_explicit_ingest(tmp_path, capsys):
    """Gap 4: a receipt, a form with one field, a one-line memo is a document."""
    folder = tmp_path / "tiny"
    folder.mkdir()
    (folder / "memo.md").write_text("Revenue was 1,00,000 rupees.", encoding="utf-8")
    code, out = run("--root", tmp_path, "ingest", "--dir", folder, "--licence", "MIT",
                    capsys=capsys)
    assert code == 0, out
    assert "stored" in out and "1 document" in out, out


def test_the_same_document_is_refused_by_a_harvest(tmp_path):
    """The floor exists for crawled pages, and it still applies there."""
    from vrusha.config import DEFAULTS, ensure_dirs, resolve
    from vrusha.harvest.fetch import Document
    from vrusha.ingest import ingest_documents
    from vrusha.languages import load_registry
    from vrusha.rules import load_rules
    from vrusha.store.db import Store
    from vrusha.store.embed import HashEmbedder

    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(tmp_path / "store")
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    document = Document(url="https://a.test/x", title="x", status=200,
                        text="Revenue was 1,00,000 rupees.")
    report = ingest_documents([document], store, cfg, load_rules(), load_registry(),
                              HashEmbedder(64), licence="MIT", verbose=False)
    assert report.stored == 0
    assert "minimum 120" in str(report.by_reason)
    store.close()


def test_the_fallback_checks_are_optional_so_a_cpu_box_is_healthy(tmp_path):
    """`tokenizers` and `torch` have working fallbacks, so neither may fail `doctor`.

    Both are reported, both say what is lost, and neither may stop
    `vrusha doctor && next-step` — which is exactly what happened on a CPU-only
    sandbox while the `tokenizers` check was required by mistake.
    """
    import vrusha.doctor as doctor
    from vrusha.config import load_config

    cfg = load_config()
    cfg["paths"]["root"] = str(tmp_path)
    checks = {check["name"]: check for check in doctor.run_doctor(cfg)}
    for name in ("torch", "tokenizers"):
        assert name in checks, f"doctor stopped reporting {name}"
        assert checks[name]["optional"] is True, f"{name} is not optional"
