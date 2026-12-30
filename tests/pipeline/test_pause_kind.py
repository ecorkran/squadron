"""Why a run failed or paused, from its recorded state (slice 481)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionResult
from squadron.pipeline.owned_record import RUNNING_STATUS
from squadron.pipeline.pause_kind import (
    CheckpointKind,
    checkpoint_kind,
    failed_action,
    failure_kind_of,
    unfinished_pause_kind,
)
from squadron.pipeline.state import RunState, StateManager
from tests.pipeline.pause_support import over_limit_run, paused_run


def _failed_run(
    tmp_path: Path, metadata: dict[str, object], *, halt_message: str | None = None
) -> RunState:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("steps", {})
    actions = [
        ActionResult(success=False, action_type="work", outputs={}, error="first"),
        ActionResult(success=False, action_type="work", outputs={}, error="last", metadata=metadata),
        ActionResult(success=True, action_type="work", outputs={}),
    ]
    sm.record_step_completed(
        run_id,
        StepResult(
            step_name="implement",
            step_type="phase",
            status=ExecutionStatus.FAILED,
            action_results=actions,
        ),
    )
    failed = PipelineResult(pipeline_name="steps", status=ExecutionStatus.FAILED, step_results=[])
    sm.finalize(run_id, failed, halt_message=halt_message)
    return sm.load(run_id)


def test_the_failed_action_is_the_last_one_that_did_not_succeed(tmp_path: Path) -> None:
    (step,) = _failed_run(tmp_path, {}).completed_steps
    action = failed_action(step)

    assert action is not None and action["error"] == "last"


def test_a_cost_cap_failure_keeps_its_kind(tmp_path: Path) -> None:
    state = _failed_run(tmp_path, {FAILURE_KIND_KEY: FailureKind.COST_CAP.value})

    assert failure_kind_of(state) == FailureKind.COST_CAP.value


def test_an_untagged_failure_has_no_kind(tmp_path: Path) -> None:
    assert failure_kind_of(_failed_run(tmp_path, {})) is None


def test_a_git_halt_comes_ahead_of_an_earlier_failed_step(tmp_path: Path) -> None:
    metadata: dict[str, object] = {FAILURE_KIND_KEY: FailureKind.COST_CAP.value}
    state = _failed_run(tmp_path, metadata, halt_message="wrong branch")

    assert failure_kind_of(state) == FailureKind.GIT_ENVIRONMENT.value


@pytest.mark.parametrize("kind", list(CheckpointKind))
def test_the_shared_paused_run_has_its_kind(tmp_path: Path, kind: CheckpointKind) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id, _ = paused_run(sm, kind)
    state = sm.load(run_id)

    assert checkpoint_kind(state) is kind
    assert state.working_directory is not None and Path(state.working_directory).is_dir()


def test_the_over_limit_run_advises_a_split(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id, _ = over_limit_run(sm)
    state = sm.load(run_id)

    assert checkpoint_kind(state) is CheckpointKind.NOT_CONVERGING
    assert state.checkpoint is not None
    pause = state.checkpoint.not_converging_pause()
    assert pause is not None and pause.split_advised


@pytest.mark.parametrize("kind", [CheckpointKind.AGENT_QUESTION, CheckpointKind.PARENT_CONFLICT])
def test_a_resumed_run_owes_the_pause_until_its_step_is_recorded_again(
    tmp_path: Path, kind: CheckpointKind
) -> None:
    """The run died after a resume: in the paused step, or in a later one (481 D2)."""
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id, definition = paused_run(sm, kind)
    step, later = definition.steps[0].name, "later"
    state = sm.load(run_id)
    state.status = RUNNING_STATUS

    assert checkpoint_kind(state) is None
    assert unfinished_pause_kind(state, step) is kind
    assert unfinished_pause_kind(state, later) is None  # died in the later step, no record

    # The paused step finished, and the later one failed with a record.
    for name, status in ((step, ExecutionStatus.COMPLETED), (later, ExecutionStatus.FAILED)):
        done = StepResult(step_name=name, step_type="phase", status=status, action_results=[])
        sm.record_step_completed(run_id, done)
    recorded = sm.load(run_id)

    assert unfinished_pause_kind(recorded, step) is None
    assert unfinished_pause_kind(recorded, later) is None


def test_the_checkpoint_of_another_step_does_not_count(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id, definition = paused_run(sm, CheckpointKind.PARENT_CONFLICT)
    state = sm.load(run_id)
    assert state.checkpoint is not None
    state.checkpoint.step = "another"

    assert unfinished_pause_kind(state, definition.steps[0].name) is CheckpointKind.OTHER
