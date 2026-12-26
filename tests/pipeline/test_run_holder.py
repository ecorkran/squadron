"""Which process is in the way of a start (slice 482 D7)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.run_holder import Holder, lock_holder, run_holder
from squadron.pipeline.state import StateManager
from tests.pipeline.liveness_support import exited_pid


@pytest.fixture
def manager(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path)


def test_the_holders_run_is_named(manager: StateManager) -> None:
    manager.init_run("p", {}, owner=RunOwner.current(30).model_copy(update={"pid": exited_pid()}))
    run_id = manager.init_run("p", {}, owner=RunOwner.current(30))

    holder = lock_holder(os.getpid(), manager)

    assert holder is not None
    assert holder.document() == {"pid": os.getpid(), "run_id": run_id}


def test_a_process_without_a_running_run_has_no_run_id(manager: StateManager) -> None:
    """``sq review --max``, a holder that has not recorded its run, and one whose run ended."""
    ended = manager.init_run("p", {}, owner=RunOwner.current(30))
    manager.finalize(ended, PipelineResult("p", ExecutionStatus.COMPLETED, []))

    assert lock_holder(os.getpid(), manager) == Holder(os.getpid(), None)


def test_a_run_of_another_host_with_the_same_id_is_not_the_holders(manager: StateManager) -> None:
    manager.init_run("p", {}, owner=RunOwner.current(30).model_copy(update={"hostname": "elsewhere"}))

    assert lock_holder(os.getpid(), manager) == Holder(os.getpid(), None)


def test_no_id_or_an_id_whose_process_is_gone_is_nobody(manager: StateManager) -> None:
    assert lock_holder(None, manager) is None
    assert lock_holder(exited_pid(), manager) is None


def test_a_runs_holder_comes_from_its_owner() -> None:
    owner = RunOwner.current(30)

    assert run_holder("run-a", owner) == Holder(owner.pid, "run-a")
    assert run_holder("run-a", None) is None
