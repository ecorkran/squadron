"""Plain ``sq run --resume`` with ``--decision`` / ``--instructions`` (#246)."""

from __future__ import annotations

from pathlib import Path

import pytest
import typer

from squadron.cli.commands.run import _resume_params  # pyright: ignore[reportPrivateUsage]
from squadron.cli.commands.run_item import USAGE_EXIT
from squadron.pipeline.batch_report import ItemDecision
from squadron.pipeline.control_params import (
    ACCEPT_DECISION,
    OVERRIDE_INSTRUCTIONS,
    PARENT_CONFLICT_RULING,
)
from squadron.pipeline.executor import ExecutionStatus, StepResult
from squadron.pipeline.models import PipelineDefinition, StepConfig
from squadron.pipeline.parent_conflict import ParentConflictPause
from squadron.pipeline.state import RunState, StateManager


def _definition() -> PipelineDefinition:
    return PipelineDefinition(
        name="p6",
        description="t",
        params={},
        steps=[
            StepConfig(step_type="implement", name="implement", config={}),
            StepConfig(step_type="loop", name="revise-code", config={}),
        ],
    )


def _state(tmp_path: Path) -> RunState:
    sm = StateManager(runs_dir=tmp_path / "runs")
    return sm.load(sm.init_run("p6", {"slice": "105"}))


def test_no_decision_keeps_the_run_params(tmp_path: Path) -> None:
    params = _resume_params(_state(tmp_path), _definition(), "revise-code", None, None)
    assert params == {"slice": "105"}


def test_retry_is_the_plain_resume(tmp_path: Path) -> None:
    params = _resume_params(_state(tmp_path), _definition(), "revise-code", ItemDecision.RETRY, None)
    assert ACCEPT_DECISION not in params


def test_accept_at_a_loop_sets_the_accept_decision(tmp_path: Path) -> None:
    params = _resume_params(_state(tmp_path), _definition(), "revise-code", ItemDecision.ACCEPT, None)
    assert params[ACCEPT_DECISION] is True


def test_accept_at_a_non_loop_step_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(typer.Exit) as exit_info:
        _resume_params(_state(tmp_path), _definition(), "implement", ItemDecision.ACCEPT, None)

    assert exit_info.value.exit_code == USAGE_EXIT
    assert "needs a run paused at a loop step" in " ".join(capsys.readouterr().err.split())


def test_instructions_reach_the_dispatches(tmp_path: Path) -> None:
    params = _resume_params(_state(tmp_path), _definition(), "revise-code", None, "fix the tests")
    assert params[OVERRIDE_INSTRUCTIONS] == "fix the tests"


def _recorded_state(tmp_path: Path, *records: StepResult) -> RunState:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("p6", {})
    for record in records:
        sm.record_step_completed(run_id, record)
    return sm.load(run_id)


def _record(name: str, status: ExecutionStatus, *, conflict: bool = False) -> StepResult:
    pause = ParentConflictPause(question="Which?", review_file=None, resume_round=1, verdict="FAIL")
    return StepResult(
        step_name=name,
        step_type="loop",
        status=status,
        action_results=[],
        parent_conflict=pause if conflict else None,
    )


def test_instructions_on_a_parent_conflict_pause_are_the_ruling(tmp_path: Path) -> None:
    state = _recorded_state(tmp_path, _record("revise-code", ExecutionStatus.PAUSED, conflict=True))

    params = _resume_params(state, _definition(), "revise-code", None, "the parent wins")

    assert params[PARENT_CONFLICT_RULING] == "the parent wins"
    assert OVERRIDE_INSTRUCTIONS not in params


@pytest.mark.parametrize(
    "records",
    [
        [_record("revise-code", ExecutionStatus.PAUSED)],
        [
            _record("revise-code", ExecutionStatus.PAUSED, conflict=True),
            _record("revise-code", ExecutionStatus.COMPLETED),
            _record("later", ExecutionStatus.FAILED),
        ],
    ],
    ids=["another-pause", "after-the-ruled-loop-finished"],
)
def test_instructions_on_any_other_resume_reach_the_dispatches(
    tmp_path: Path, records: list[StepResult]
) -> None:
    state = _recorded_state(tmp_path, *records)

    params = _resume_params(state, _definition(), records[-1].step_name, None, "fix it")

    assert params[OVERRIDE_INSTRUCTIONS] == "fix it"
    assert PARENT_CONFLICT_RULING not in params
