"""Load test: a background start that fails still returns in time (slice 482 D3).

It uses the launcher's real bounds, so each case takes about half a minute. A caller such
as an MCP client gives up on its call after 60 seconds; the design promises 35.
"""

from __future__ import annotations

import os
import signal
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from squadron.cli.background.launcher import READY_TIMEOUT_S, StartResult, start_worker
from squadron.pipeline.run_liveness import process_alive
from tests.cli.background.stand_in import COMMAND, StandIn
from tests.cli.background.support import NEEDS_CF, CfMode, Scratch, scratch_project, wait_for_end

LONGEST_START_S = 35.0
#: So long before the bound that a loaded machine still delivers ``ready`` in time.
MARGIN_S = 2.0
SLEEP = "time.sleep(600)\n"


@pytest.fixture
def scratch(temp_git_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Scratch]:
    with scratch_project(temp_git_repo, tmp_path / "bin", monkeypatch) as made:
        yield made


def test_a_cf_that_hangs(scratch: Scratch) -> None:
    scratch.cf.set(CfMode.HANG)
    started_at = time.monotonic()
    result = scratch.run_sq("run", NEEDS_CF, "--background")
    elapsed = time.monotonic() - started_at

    failure = result.document["failure"]
    assert isinstance(failure, dict) and failure["kind"] == "start_timeout"
    assert READY_TIMEOUT_S <= elapsed < LONGEST_START_S
    assert (scratch.workers(), scratch.files()) == ([], set())
    wait_for_end(scratch.cf.wait_for_hanging())


@pytest.mark.parametrize(
    "script",
    [
        pytest.param("ignore_sigterm()\n" + SLEEP, id="no ready"),
        pytest.param(
            f"ignore_sigterm()\ntime.sleep({READY_TIMEOUT_S - MARGIN_S})\nsay('ready')\n" + SLEEP,
            id="late ready and no started",
        ),
    ],
)
def test_a_worker_that_ignores_sigterm(
    script: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(COMMAND, StandIn(script))
    started_at = time.monotonic()
    with (tmp_path / "run-1.log").open("ab") as log_file:
        start = start_worker(["run", "x"], "run-1", log_file)
    elapsed = time.monotonic() - started_at

    assert start.result is StartResult.TIMED_OUT
    assert start.go_sent is ("ready" in script)
    assert start.exit_code == -signal.SIGKILL
    assert elapsed < LONGEST_START_S
    assert process_alive(start.pid) is False
    with pytest.raises((ProcessLookupError, PermissionError)):
        os.killpg(start.pid, 0)
