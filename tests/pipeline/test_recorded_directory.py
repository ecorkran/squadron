"""The run to resume and the directory it recorded (slice 483 D9)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.recorded_directory import (
    RecordedRunError,
    load_recorded_run,
    recorded_directory,
)
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager

RUN = "run-1"


@pytest.fixture
def manager(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path / "runs")


def test_a_run_with_its_directory(manager: StateManager, tmp_path: Path) -> None:
    manager.init_run("p5", {}, RUN, working_directory=str(tmp_path))

    state = load_recorded_run(RUN, manager)

    assert state.run_id == RUN
    assert recorded_directory(state) == tmp_path


def test_a_run_without_a_record(manager: StateManager) -> None:
    with pytest.raises(RecordedRunError, match=f"Run '{RUN}' not found") as raised:
        load_recorded_run(RUN, manager)

    assert raised.value.kind is StartFailureKind.RUN_NOT_FOUND


@pytest.mark.parametrize("content", [b"{", b"\xff", b'{"schema_version": 99}'])
def test_a_damaged_record(manager: StateManager, content: bytes) -> None:
    (manager.runs_dir / f"{RUN}.json").write_bytes(content)

    with pytest.raises(RecordedRunError, match="cannot be read") as raised:
        load_recorded_run(RUN, manager)

    assert raised.value.kind is StartFailureKind.RUN_UNREADABLE


def test_a_run_that_recorded_no_directory(manager: StateManager) -> None:
    manager.init_run("p5", {}, RUN)

    with pytest.raises(RecordedRunError, match=f"use: sq run --resume {RUN}") as raised:
        recorded_directory(load_recorded_run(RUN, manager))

    assert raised.value.kind is StartFailureKind.DIRECTORY_UNKNOWN


def test_a_directory_that_is_gone(manager: StateManager, tmp_path: Path) -> None:
    gone = tmp_path / "gone"
    manager.init_run("p5", {}, RUN, working_directory=str(gone))

    with pytest.raises(RecordedRunError) as raised:
        recorded_directory(load_recorded_run(RUN, manager))

    assert raised.value.kind is StartFailureKind.DIRECTORY_MISSING
    assert str(gone) in str(raised.value)
