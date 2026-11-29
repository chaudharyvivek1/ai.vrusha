"""The training folder: every file a model run needs, and no claim without a source.

**The folder exists because the measurements are the training signal.** A file that promises a
number without an interval would defeat its purpose.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAINING = os.path.join(ROOT, "docs", "training")


def test_the_folder_has_every_file_the_readme_promises():
    readme = open(os.path.join(TRAINING, "README.md"), encoding="utf-8").read()
    for name in ("benchmark-catalogue.json", "work-log-index.json", "MEASUREMENTS.md",
                 "DATASETS.md", "PLAN-TRAIN.md", "PLAN-SCALE.md", "PLAN-TEST.md"):
        assert name in readme, name
        assert os.path.exists(os.path.join(TRAINING, name)), name


def test_the_benchmark_catalogue_matches_the_registry():
    """A catalogue that drifts from the registry is worse than none."""
    sys.path.insert(0, ROOT)
    from bench.registry import BENCHMARKS

    catalogue = json.load(open(os.path.join(TRAINING, "benchmark-catalogue.json"),
                               encoding="utf-8"))
    assert catalogue["count"] == len(BENCHMARKS)


def test_the_work_log_index_covers_every_log():
    index = json.load(open(os.path.join(TRAINING, "work-log-index.json"), encoding="utf-8"))
    on_disk = [name for name in os.listdir(os.path.join(ROOT, "docs", "work"))
               if name.endswith(".md") and name != "README.md"]
    assert index["count"] == len(on_disk)


def test_every_measurement_has_an_interval_or_a_reason():
    """**The rule the whole repository runs on.** A rate without an interval is not a measurement."""
    body = open(os.path.join(TRAINING, "MEASUREMENTS.md"), encoding="utf-8").read()
    assert "95% interval" in body
    assert "not a proportion" in body or "not a rate" in body


def test_the_target_is_stated_before_training():
    """A model needs a number to beat, and the number must be written down first."""
    body = open(os.path.join(TRAINING, "PLAN-TRAIN.md"), encoding="utf-8").read()
    assert "0.149" in body
    assert "0.16 has beaten nothing" in body


def test_the_five_gates_are_named():
    body = open(os.path.join(TRAINING, "PLAN-TEST.md"), encoding="utf-8").read()
    for gate in ("paired", "interval", "regression", "cost", "scope"):
        assert gate in body.lower(), gate


def test_scaling_names_a_limit_for_every_component():
    body = open(os.path.join(TRAINING, "PLAN-SCALE.md"), encoding="utf-8").read()
    assert "10⁵ chunks" in body
    assert "1 GB" in body


def test_the_folder_admits_what_it_does_not_have():
    """No answer labels, no trained model. A folder that implied otherwise would mislead a run."""
    body = open(os.path.join(TRAINING, "README.md"), encoding="utf-8").read()
    assert "human answer labels" in body
    assert "there isn't one" in body
