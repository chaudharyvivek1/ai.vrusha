"""The CI workflows are part of the code, and they are checked.

Two workflows, and they exist for opposite reasons:

- `tests.yml` installs only `requirements.txt` + pytest, so **a test that assumes Pillow or
  PyMuPDF fails there**. That is the minimum a user has.
- `extras.yml` installs every optional extra, so **the four tests that skip in the first
  workflow actually run somewhere**.

Four waves were spent on tests that assumed an extra CI did not have (Pillow twice, PyMuPDF
once). The pair of workflows is the check; this file asserts the pair still exists.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOWS = os.path.join(ROOT, ".github", "workflows")


def _read(name):
    path = os.path.join(WORKFLOWS, name)
    assert os.path.exists(path), f"{name} is missing"
    return open(path, encoding="utf-8").read()


def test_both_workflows_exist():
    assert os.path.isdir(WORKFLOWS)
    names = set(os.listdir(WORKFLOWS))
    assert "tests.yml" in names and "extras.yml" in names, names


def test_the_minimal_workflow_installs_no_extras():
    """If this workflow gained an extra, the failure it exists to catch would vanish."""
    body = _read("tests.yml")
    for extra in ("Pillow", "pillow", "pymupdf", "model2vec", "torch", "sqlite-vec"):
        assert extra not in body, f"tests.yml installs {extra}: it must stay minimal"


def test_the_extras_workflow_installs_the_ones_the_suite_skips_on():
    body = _read("extras.yml")
    for extra in ("Pillow", "pymupdf", "model2vec", "sqlite-vec", "rapidfuzz",
                  "trafilatura"):
        assert extra in body, f"extras.yml does not install {extra}"


def test_the_extras_workflow_installs_libreoffice():
    """The `.pptx` "does it open" tests caught two real bugs in wave 80 and were
    skipping in CI because the binary was missing."""
    body = _read("extras.yml")
    assert "libreoffice" in body.lower()


def test_the_extras_workflow_runs_the_whole_suite():
    assert "pytest tests/" in _read("extras.yml")


def test_torch_is_scheduled_not_per_pr():
    """2 GB on every PR would slow every push for two tests about a checkpoint loader."""
    body = _read("extras.yml")
    assert "schedule" in body and "torch" in body
    # the install is guarded by the event name
    assert "github.event_name" in body


def test_both_workflows_run_on_pull_requests():
    for name in ("tests.yml", "extras.yml"):
        assert "pull_request" in _read(name), name
