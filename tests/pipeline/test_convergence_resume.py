"""Resuming a run paused as not converging (slice 952 D6)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.config.keys import DOCUMENT_MAX_LINES_KEY
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_outputs import latest_review
from squadron.pipeline.batch_report import ItemDecision
from squadron.pipeline.control_params import OVERRIDE_INSTRUCTIONS, PARENT_CONFLICT_RULING
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.state import StateManager
from squadron.review.models import Verdict
from tests.pipeline.convergence_support import (
    convergence_pipeline,
    convergence_registry,
    counted_review,
    make_repo,
)
from tests.pipeline.parent_conflict_support import (
    LOOP_STEP,
    contexts,
    dispatched,
    resume_recorded,
    run_recorded,
)


def _review(concern: int, review_file: str) -> ActionResult:
    return counted_review(2, concern, 1, review_file=review_file)


def _passing() -> ActionResult:
    return counted_review(verdict=Verdict.PASS, review_file="pass.md")


def _resumed(*reviews: ActionResult) -> dict[str, object]:
    """Fakes for resumed rounds: every round dispatches before its review."""
    return convergence_registry(list(reviews), [dispatched() for _ in reviews])


def _latest_file(ctx: ActionContext) -> object:
    review = latest_review(list(ctx.prior_outputs.values()))
    assert review is not None
    return review.outputs["review_file"]


class _Run:
    """One recorded run in a throwaway repository, paused by its first invocation."""

    def __init__(self, tmp_path: Path, root: Path) -> None:
        self.root = make_repo(root)
        self.runs_dir = tmp_path / "runs"
        self.sm = StateManager(runs_dir=self.runs_dir)
        self.definition = convergence_pipeline()
        self.run_id = ""

    async def pause(self, max_rounds: int = 3, **loop_keys: object) -> PipelineResult:
        """Run until the loop stops converging: before round 2, or at exhaustion."""
        self.definition = convergence_pipeline(max_rounds, **loop_keys)
        registry = convergence_registry([_review(8, "pre.md"), _review(10, "r1.md")])
        self.run_id, result = await run_recorded(self.sm, self.definition, registry, self.root)
        assert result.status == ExecutionStatus.PAUSED
        assert result.step_results[-1].not_converging is not None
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
def run(tmp_path: Path, temp_git_repo: Path, patch_config_paths: dict[str, Path]) -> _Run:
    return _Run(tmp_path, temp_git_repo)


@pytest.mark.asyncio
async def test_the_resumed_round_runs_unchecked_from_the_paused_review(run: _Run) -> None:
    await run.pause()
    registry = _resumed(_passing())

    result = await run.resume(registry)

    assert result.status == ExecutionStatus.COMPLETED
    [revise] = contexts(registry, ActionType.DISPATCH)
    assert revise.iteration == 2
    assert _latest_file(revise) == "r1.md"
    assert PARENT_CONFLICT_RULING not in revise.params


@pytest.mark.parametrize(
    ("max_rounds", "exhausted"), [(3, False), (2, True)], ids=["rounds remain", "last round"]
)
@pytest.mark.asyncio
async def test_a_resumed_round_that_is_no_better_pauses_again(
    run: _Run, max_rounds: int, exhausted: bool
) -> None:
    await run.pause(max_rounds)
    registry = _resumed(_review(11, "r2.md"))

    result = await run.resume(registry)

    assert result.status == ExecutionStatus.PAUSED
    step = result.step_results[-1]
    assert step.exhausted is exhausted
    assert step.iteration == (2 if exhausted else 3)
    pause = step.not_converging
    assert pause is not None and pause.review_file == "r2.md"
    assert [c.counts["concern"] for c in pause.compared_reviews] == [10, 11]
    assert len(contexts(registry, ActionType.DISPATCH)) == 1


@pytest.mark.asyncio
async def test_an_exhaustion_pause_at_max_one_resumes_from_the_paused_review(run: _Run) -> None:
    await run.pause(max_rounds=1)
    registry = _resumed(_review(12, "again.md"))

    result = await run.resume(registry)

    [revise] = contexts(registry, ActionType.DISPATCH)
    assert (revise.iteration, _latest_file(revise)) == (1, "r1.md")
    pause = result.step_results[-1].not_converging
    assert pause is not None and result.step_results[-1].exhausted
    assert [c.counts["concern"] for c in pause.compared_reviews] == [10, 12]


@pytest.mark.asyncio
async def test_accept_completes_the_loop_and_resolves_nothing(run: _Run) -> None:
    await run.pause(resolve={"model": "opus"})
    registry = _resumed()

    result = await run.resume(registry, decision=ItemDecision.ACCEPT)

    assert result.status == ExecutionStatus.COMPLETED
    assert result.step_results[-1].accepted
    assert result.step_results[-1].iteration == 0
    # The paused record stays beside the accept record: producer stats read its rounds.
    records = [s for s in run.sm.load(run.run_id).completed_steps if s.step_type == "loop"]
    assert [s.iteration for s in records] == [2, 0]
    assert contexts(registry, ActionType.DISPATCH) == []


@pytest.mark.asyncio
async def test_instructions_are_an_ordinary_override(run: _Run) -> None:
    await run.pause()
    registry = _resumed(_passing())

    await run.resume(registry, instructions="Cut the history section.")

    [revise] = contexts(registry, ActionType.DISPATCH)
    assert revise.params[OVERRIDE_INSTRUCTIONS] == "Cut the history section."
    assert PARENT_CONFLICT_RULING not in revise.params


@pytest.mark.asyncio
async def test_a_resume_with_a_bad_limit_keeps_the_pause(
    run: _Run, patch_config_paths: dict[str, Path]
) -> None:
    await run.pause()
    config = patch_config_paths["project"]
    config.write_text(f'"{DOCUMENT_MAX_LINES_KEY}" = 0\n', encoding="utf-8")

    with pytest.raises(ValueError, match=DOCUMENT_MAX_LINES_KEY):
        await run.resume(_resumed())
    failed = PipelineResult("convergence", ExecutionStatus.FAILED, [], run_id=run.run_id)
    run.sm.finalize(run.run_id, failed)

    state = run.sm.load(run.run_id)
    assert state.paused_not_converging(LOOP_STEP)
    config.write_text("", encoding="utf-8")
    registry = _resumed(_passing())

    result = await run.resume(registry)

    assert result.status == ExecutionStatus.COMPLETED
    [revise] = contexts(registry, ActionType.DISPATCH)
    assert (revise.iteration, _latest_file(revise)) == (2, "r1.md")
