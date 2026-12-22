"""A loop that stops converging pauses (slice 952 D2)."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.config.keys import DOCUMENT_MAX_LINES_KEY
from squadron.pipeline.actions import ActionType
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.models import ActionResult
from squadron.pipeline.run_outcome import CheckpointKind, checkpoint_kind
from squadron.pipeline.state import StateManager
from squadron.review.models import Verdict
from tests.pipeline.convergence_support import (
    DESIGN_LINES,
    convergence_pipeline,
    convergence_registry,
    counted_review,
    make_repo,
)
from tests.pipeline.parent_conflict_support import (
    conflict_finding,
    contexts,
    review_result,
    run_recorded,
)


class _Run:
    """Recorded runs of the convergence loop in a throwaway repository."""

    def __init__(self, tmp_path: Path, root: Path) -> None:
        self.root = make_repo(root)
        self.sm = StateManager(runs_dir=tmp_path / "runs")
        self.run_id = ""
        self.registry: dict[str, object] = {}

    async def start(
        self,
        *reviews: ActionResult,
        max_rounds: int = 3,
        params: dict[str, object] | None = None,
        **loop_keys: object,
    ) -> PipelineResult:
        self.registry = convergence_registry(list(reviews))
        definition = convergence_pipeline(max_rounds, **loop_keys)
        self.run_id, result = await run_recorded(
            self.sm, definition, self.registry, self.root, params=params
        )
        return result

    def dispatches(self) -> int:
        return len(contexts(self.registry, ActionType.DISPATCH))


@pytest.fixture
def run(tmp_path: Path, temp_git_repo: Path, patch_config_paths: dict[str, Path]) -> _Run:
    return _Run(tmp_path, temp_git_repo)


def _loop_step(result: PipelineResult) -> StepResult:
    return result.step_results[-1]


def _passing() -> ActionResult:
    return counted_review(verdict=Verdict.PASS)


@pytest.mark.asyncio
async def test_a_round_that_is_no_better_pauses_before_the_next(
    run: _Run, caplog: pytest.LogCaptureFixture
) -> None:
    result = await run.start(counted_review(2, 8), counted_review(2, 10))

    assert result.status == ExecutionStatus.PAUSED
    step = _loop_step(result)
    assert (step.iteration, len(step.prior_rounds), step.action_results) == (2, 1, [])
    assert not step.exhausted
    assert run.dispatches() == 1
    [warning] = [r for r in caplog.records if "is not converging" in r.getMessage()]
    assert warning.levelno == logging.WARNING
    assert step.error == warning.getMessage()
    pause = step.not_converging
    assert pause is not None and pause.resume_round == 2
    assert [c.counts["concern"] for c in pause.compared_reviews] == [8, 10]
    assert pause.document_lines == DESIGN_LINES
    assert pause.max_lines is None and not pause.split_advised
    assert checkpoint_kind(run.sm.load(run.run_id)) is CheckpointKind.NOT_CONVERGING


@pytest.mark.asyncio
async def test_round_one_runs_with_only_the_review_before_the_loop(run: _Run) -> None:
    result = await run.start(counted_review(2, 8), _passing())

    assert result.status == ExecutionStatus.COMPLETED
    assert run.dispatches() == 1


@pytest.mark.asyncio
async def test_a_pre_loop_review_of_another_file_is_not_compared(run: _Run) -> None:
    other = counted_review(2, 8, input_file="docs/arch.md")

    result = await run.start(other, counted_review(2, 10), _passing())

    assert result.status == ExecutionStatus.COMPLETED
    assert run.dispatches() == 2


@pytest.mark.asyncio
async def test_a_review_that_meets_accept_if_is_not_paused_and_is_accepted(run: _Run) -> None:
    concerns = [counted_review(0, 8, verdict=Verdict.CONCERNS) for _ in range(2)]

    result = await run.start(
        counted_review(0, 8),
        *concerns,
        max_rounds=2,
        accept_if="review.concerns_or_better",
    )

    assert result.status == ExecutionStatus.COMPLETED
    assert _loop_step(result).accepted
    assert run.dispatches() == 2


@pytest.mark.parametrize("on_exhaust", ["checkpoint", "fail", "skip"])
@pytest.mark.asyncio
async def test_not_converging_at_exhaustion_pauses_whatever_on_exhaust_says(
    run: _Run, on_exhaust: str
) -> None:
    result = await run.start(
        counted_review(2, 8), counted_review(2, 10), max_rounds=1, on_exhaust=on_exhaust
    )

    assert result.status == ExecutionStatus.PAUSED
    step = _loop_step(result)
    assert step.exhausted and step.not_converging is not None
    assert len(step.action_results) == 3  # revise, review and the round commit
    assert checkpoint_kind(run.sm.load(run.run_id)) is CheckpointKind.NOT_CONVERGING


@pytest.mark.asyncio
async def test_a_repeated_parent_conflict_is_asked_about_first(run: _Run) -> None:
    """Both reviews name the parent, and the second has no fewer flaws than the first."""
    before = review_result(conflict_finding())

    result = await run.start(before, review_result(conflict_finding()))

    step = _loop_step(result)
    assert step.parent_conflict is not None and step.not_converging is None
    assert checkpoint_kind(run.sm.load(run.run_id)) is CheckpointKind.PARENT_CONFLICT


@pytest.mark.asyncio
async def test_a_missing_document_still_records_the_pause(
    run: _Run, caplog: pytest.LogCaptureFixture
) -> None:
    gone = "docs/gone.md"

    await run.start(counted_review(2, 8, input_file=gone), counted_review(2, 10, input_file=gone))

    checkpoint = run.sm.load(run.run_id).checkpoint
    assert checkpoint is not None and checkpoint.not_converging
    assert (checkpoint.document_path, checkpoint.document_lines) == (gone, None)
    assert any(r.levelno == logging.WARNING and gone in r.getMessage() for r in caplog.records)


@pytest.mark.asyncio
async def test_the_limit_comes_from_the_runs_directory(
    tmp_path: Path, temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path, temp_git_repo)
    (run.root / ".squadron.toml").write_text(
        f'"{DOCUMENT_MAX_LINES_KEY}" = {DESIGN_LINES - 1}\n', encoding="utf-8"
    )
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)

    with patch("squadron.config.manager.user_config_path", return_value=tmp_path / "none.toml"):
        result = await run.start(counted_review(2, 8), counted_review(2, 10))

    pause = _loop_step(result).not_converging
    assert pause is not None
    assert pause.max_lines == DESIGN_LINES - 1
    assert pause.split_advised


@pytest.mark.asyncio
async def test_a_limit_of_zero_fails_before_any_round(
    run: _Run, patch_config_paths: dict[str, Path]
) -> None:
    patch_config_paths["project"].write_text(f'"{DOCUMENT_MAX_LINES_KEY}" = 0\n', encoding="utf-8")

    with pytest.raises(ValueError, match=DOCUMENT_MAX_LINES_KEY):
        await run.start(counted_review(2, 8))

    assert run.dispatches() == 0


@pytest.mark.asyncio
async def test_accept_if_resolving_to_action_success_fails_before_any_round(run: _Run) -> None:
    with pytest.raises(ValueError, match="on_not_converging"):
        await run.start(counted_review(2, 8), params={"accept": "action.success"}, accept_if="{accept}")

    assert run.dispatches() == 0


@pytest.mark.asyncio
async def test_without_the_key_the_loop_runs_out_of_rounds(run: _Run) -> None:
    reviews = [counted_review(2, concern) for concern in (8, 10, 12, 14)]

    result = await run.start(*reviews, on_not_converging=None)

    assert result.status == ExecutionStatus.PAUSED
    assert _loop_step(result).exhausted
    assert run.dispatches() == 3
    assert checkpoint_kind(run.sm.load(run.run_id)) is CheckpointKind.LOOP_EXHAUSTED
