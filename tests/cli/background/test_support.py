"""The support itself: a plain ``sq run`` against the stub model (slice 482)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from squadron.pipeline.run_liveness import is_live
from tests.cli.background.support import LOCKING, NEEDS_CF, ONE_CALL, PAUSING, Scratch, finish


def test_a_plain_run_completes_with_one_request(scratch: Scratch) -> None:
    scratch.model.hold()
    process = scratch.start_sq("run", ONE_CALL, "--run-id", "plain")
    scratch.model.wait_for_request()
    state = scratch.wait_for_status("plain", "running")
    assert state.owner is not None and state.owner.pid == process.pid
    assert is_live(state, now=datetime.now(UTC), hostname=state.owner.hostname)

    scratch.model.release()
    result = finish(process)
    assert result.code == 0, result.stdout + result.stderr
    assert scratch.manager.load("plain").status == "completed"
    assert scratch.model.requests == 1


@pytest.mark.parametrize(
    ("pipeline", "status"), [(LOCKING, "failed"), (PAUSING, "paused"), (NEEDS_CF, "completed")]
)
def test_the_other_pipelines(scratch: Scratch, pipeline: str, status: str) -> None:
    result = scratch.run_sq("run", pipeline, "--run-id", "plain")
    assert scratch.manager.load("plain").status == status, result.stdout + result.stderr
    assert scratch.model.requests == 1
