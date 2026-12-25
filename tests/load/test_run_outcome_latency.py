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
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.loader import project_pipelines_dir
from squadron.pipeline.state import StateManager
from tests.pipeline.liveness_support import exited_pid
from tests.pipeline.run_listing_support import (
    STEP_NAMES,
    begin,
    begin_owned,
    end,
    fail_at,
    mixed_records,
    pause_at,
    write_batch_pipeline,
    write_report,
    write_step_pipeline,
)

RUNS_OF_EACH_KIND = 25
LATENCY_BUDGET_S = 2.0


def _hundred_runs(sm: StateManager) -> list[str]:
    """Paused, failed, orphaned and completed batch runs, 25 of each.

    All are begun before any ends: ``init_run`` prunes older finished runs of a pipeline.
    """
    pid = exited_pid()
    orphaned = [begin_owned(sm, "steps", pid) for _ in range(RUNS_OF_EACH_KIND)]
    paused, failed = ([begin(sm, "steps") for _ in range(RUNS_OF_EACH_KIND)] for _ in range(2))
    batches = [begin(sm, "batch", {"plan": "180"}) for _ in range(RUNS_OF_EACH_KIND)]
    for run_id in paused:
        pause_at(sm, run_id, STEP_NAMES[1], done=[STEP_NAMES[0]])
    for run_id in failed:
        fail_at(sm, run_id, STEP_NAMES[1], done=[STEP_NAMES[0]])
    for run_id in batches:
        write_report(sm, "batch", run_id, mixed_records())
        end(sm, run_id, ExecutionStatus.COMPLETED)
    return [*orphaned, *paused, *failed, *batches]


def test_a_listing_and_a_wait_stay_within_two_seconds_with_a_hundred_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    write_step_pipeline(project_pipelines_dir(tmp_path), "steps")
    write_batch_pipeline(project_pipelines_dir(tmp_path), "batch")
    run_ids = _hundred_runs(StateManager())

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
