"""Why a run failed or paused, from its recorded state (slice 481)."""

from __future__ import annotations

from pathlib import Path

from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionResult
from squadron.pipeline.pause_kind import failed_action, failure_kind_of
from squadron.pipeline.state import RunState, StateManager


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
