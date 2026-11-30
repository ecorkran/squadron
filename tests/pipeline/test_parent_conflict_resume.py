"""Resuming a run paused on a parent conflict (slice 438 D5)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_outputs import latest_review
from squadron.pipeline.batch_report import ItemDecision
from squadron.pipeline.control_params import OVERRIDE_INSTRUCTIONS, PARENT_CONFLICT_RULING
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionContext, ActionResult, StepConfig
from squadron.pipeline.state import StateManager
from squadron.pipeline.steps import register_step_type
from squadron.review.models import Verdict
from tests.pipeline.parent_conflict_support import (
    LOOP_STEP,
    conflict_finding,
    conflict_pipeline,
    contexts,
    dispatched,
    fake_action,
    fake_registry,
    make_project,
    resume_recorded,
    review_result,
    run_recorded,
)

_RULING = "The parent wins."


def _tagged(review_file: str) -> ActionResult:
    return review_result(conflict_finding(), review_file=review_file)


def _untagged(review_file: str) -> ActionResult:
    return review_result(conflict_finding(conflicts_with=None), review_file=review_file)


def _passing() -> ActionResult:
    return review_result(verdict=Verdict.PASS, review_file="pass.md")


def _resumed(*reviews: ActionResult) -> dict[str, object]:
    """Fakes for resumed rounds: every round dispatches before its review."""
    return fake_registry(list(reviews), [dispatched() for _ in reviews])


def _latest_file(ctx: ActionContext) -> object:
    review = latest_review(list(ctx.prior_outputs.values()))
    assert review is not None
    return review.outputs["review_file"]


def _after_step_type() -> MagicMock:
    step_type = MagicMock()
    step_type.expand.return_value = [("after", {})]
    return step_type


class _Run:
    """One recorded run in a throwaway project, paused by its first invocation."""

    def __init__(self, tmp_path: Path) -> None:
        self.root = make_project(tmp_path)
        self.runs_dir = tmp_path / "runs"
        self.sm = StateManager(runs_dir=self.runs_dir)
        self.definition = conflict_pipeline()
        self.run_id = ""

    async def pause(self, *reviews: ActionResult, max_rounds: int = 3) -> PipelineResult:
        self.definition = conflict_pipeline(max_rounds)
        self.run_id, result = await run_recorded(
            self.sm, self.definition, fake_registry(list(reviews)), self.root
        )
        assert result.status == ExecutionStatus.PAUSED
        assert result.step_results[-1].parent_conflict is not None
        return result

    async def resume(self, registry: dict[str, object], **options: object) -> PipelineResult:
        return await resume_recorded(
            self.runs_dir,
            self.run_id,
            self.definition,
            registry,
            self.root,
            **options,  # type: ignore[arg-type]
        )


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


@pytest.mark.parametrize(
    ("reviews", "paused_file"),
    [
        ([_tagged("pre.md")], "pre.md"),
        ([_untagged("pre.md"), _tagged("r1.md")], "r1.md"),
    ],
    ids=["before-round-1", "before-round-2"],
)
@pytest.mark.asyncio
async def test_a_ruling_runs_the_paused_round_from_the_review_that_paused(
    run: _Run, reviews: list[ActionResult], paused_file: str
) -> None:
    await run.pause(*reviews)
    after = fake_action([ActionResult(success=True, action_type="after", outputs={})])
    register_step_type("_pc_after", _after_step_type())
    run.definition.steps.append(StepConfig(step_type="_pc_after", name="after", config={}))
    registry = {**_resumed(_passing()), "after": after}

    result = await run.resume(registry, instructions=_RULING)

    assert result.status == ExecutionStatus.COMPLETED
    [revise] = contexts(registry, ActionType.DISPATCH)
    [review] = contexts(registry, ActionType.REVIEW)
    assert _latest_file(revise) == paused_file
    assert revise.params[PARENT_CONFLICT_RULING] == _RULING
    assert review.params[PARENT_CONFLICT_RULING] == _RULING
    assert OVERRIDE_INSTRUCTIONS not in revise.params
    later = after.execute.await_args.args[0].params
    assert PARENT_CONFLICT_RULING not in later and OVERRIDE_INSTRUCTIONS not in later


@pytest.mark.parametrize("implicit", [False, True], ids=["--resume", "implicit"])
@pytest.mark.asyncio
async def test_a_resume_without_instructions_runs_the_round_without_pausing_again(
    run: _Run, implicit: bool
) -> None:
    await run.pause(_tagged("pre.md"))
    registry = _resumed(_passing())

    result = await run.resume(registry, implicit=implicit)

    assert result.status == ExecutionStatus.COMPLETED
    [revise] = contexts(registry, ActionType.DISPATCH)
    assert revise.params[PARENT_CONFLICT_RULING] == ""


@pytest.mark.asyncio
async def test_accept_completes_the_loop_with_no_rounds(run: _Run) -> None:
    await run.pause(_tagged("pre.md"))
    registry = _resumed()

    result = await run.resume(registry, decision=ItemDecision.ACCEPT)

    assert result.status == ExecutionStatus.COMPLETED
    assert result.step_results[-1].accepted
    assert contexts(registry, ActionType.DISPATCH) == []


@pytest.mark.parametrize(
    ("max_rounds", "exhausted"), [(3, False), (1, True)], ids=["mid-loop", "exhaustion"]
)
@pytest.mark.asyncio
async def test_only_the_resumed_round_skips_the_check(
    run: _Run, max_rounds: int, exhausted: bool
) -> None:
    await run.pause(_tagged("pre.md"), max_rounds=max_rounds)
    registry = _resumed(_tagged("ruled.md"))

    result = await run.resume(registry, instructions=_RULING)

    assert result.status == ExecutionStatus.PAUSED
    paused = result.step_results[-1]
    assert paused.parent_conflict is not None
    assert paused.parent_conflict.review_file == "ruled.md"
    assert paused.exhausted is exhausted
    assert len(contexts(registry, ActionType.DISPATCH)) == 1


@pytest.mark.parametrize("max_rounds", [1, 2])
@pytest.mark.asyncio
async def test_an_exhaustion_pause_resumes_its_final_round_from_the_paused_review(
    run: _Run, max_rounds: int
) -> None:
    earlier = [_untagged(f"r{n}.md") for n in range(max_rounds)]
    await run.pause(*earlier, _tagged("final.md"), max_rounds=max_rounds)
    registry = _resumed(_untagged("ruled.md"))

    result = await run.resume(registry, instructions=_RULING)

    [revise] = contexts(registry, ActionType.DISPATCH)
    assert _latest_file(revise) == "final.md"
    assert revise.iteration == max_rounds
    # Exhausted again, and the new review names no conflict: an ordinary exhaustion.
    assert result.status == ExecutionStatus.PAUSED
    assert result.step_results[-1].exhausted
    assert result.step_results[-1].parent_conflict is None


@pytest.mark.asyncio
async def test_a_second_resume_revises_from_the_newest_review(run: _Run) -> None:
    """A later record's results must sit after an earlier record's when restored."""
    await run.pause(_untagged("pre.md"), _untagged("r1.md"), _tagged("r2.md"), max_rounds=2)
    await run.resume(_resumed(_tagged("ruled.md")), instructions=_RULING)
    registry = _resumed(_passing())

    await run.resume(registry, instructions=_RULING)

    [revise] = contexts(registry, ActionType.DISPATCH)
    assert _latest_file(revise) == "ruled.md"


@pytest.mark.asyncio
async def test_a_ruled_round_stopped_by_a_usage_limit_pauses_on_the_conflict_again(
    run: _Run,
) -> None:
    """The ruling is not stored: as for a killed run, it is given again (D5)."""
    await run.pause(_untagged("pre.md"), _tagged("r1.md"))
    limited = ActionResult(
        success=False,
        action_type=ActionType.DISPATCH,
        outputs={},
        error="usage limit",
        metadata={FAILURE_KIND_KEY: FailureKind.USAGE_LIMIT.value},
    )
    stopped = await run.resume(fake_registry([], [limited]), instructions=_RULING)
    assert stopped.status == ExecutionStatus.PAUSED
    assert stopped.step_results[-1].parent_conflict is None

    nothing = _resumed()
    repaused = await run.resume(nothing)

    assert contexts(nothing, ActionType.DISPATCH) == []
    pause = repaused.step_results[-1].parent_conflict
    assert pause is not None and pause.review_file == "r1.md"

    registry = _resumed(_passing())
    finished = await run.resume(registry, instructions=_RULING)

    assert finished.status == ExecutionStatus.COMPLETED
    [revise] = contexts(registry, ActionType.DISPATCH)
    assert revise.params[PARENT_CONFLICT_RULING] == _RULING
    assert _latest_file(revise) == "r1.md"
    assert run.sm.load(run.run_id).completed_steps[-1].step_name == LOOP_STEP
