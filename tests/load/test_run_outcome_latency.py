"""Load test: ``sq runs list --json`` and ``sq runs wait --json`` with 100 runs (slice 481).

Both work out how each run continues, which loads its pipeline and, for a batch, its
report. The time of the whole ``sq`` process, start-up included, is not measured here.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.pipeline.loader import project_pipelines_dir
from squadron.pipeline.state import StateManager
from tests.pipeline.run_listing_support import (
    hundred_runs,
    write_batch_pipeline,
    write_step_pipeline,
)

pytestmark = pytest.mark.timing

LATENCY_BUDGET_S = 2.0


def test_a_listing_and_a_wait_stay_within_two_seconds_with_a_hundred_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    write_step_pipeline(project_pipelines_dir(tmp_path), "steps")
    write_batch_pipeline(project_pipelines_dir(tmp_path), "batch")
    run_ids = hundred_runs(StateManager())

    started = time.monotonic()
    listed = CliRunner().invoke(app, ["runs", "list", "--all", "--json"])
    listing_s = time.monotonic() - started
    started = time.monotonic()
    waited = CliRunner().invoke(app, ["runs", "wait", run_ids[-1], "--json", "--timeout", "0"])
    wait_s = time.monotonic() - started

    entries = json.loads(listed.stdout)
    assert {entry["run_id"] for entry in entries} == set(run_ids)
    assert all(entry["resume_options"] for entry in entries)
    assert json.loads(waited.stdout)["resume_options"]
    assert listing_s < LATENCY_BUDGET_S
    assert wait_s < LATENCY_BUDGET_S
