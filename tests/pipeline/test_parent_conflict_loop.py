"""A loop pauses on a parent conflict instead of revising (slice 438 D4, D5)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.executor import ExecutionStatus, StepResult
from squadron.pipeline.run_outcome import run_outcome
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import StateManager
from squadron.review.models import Severity, Verdict
from tests.pipeline.parent_conflict_support import (
    LOOP_STEP,
    PARENT,
    PRE_STEP,
    conflict_finding,
    conflict_pipeline,
    contexts,
    fake_registry,
    make_project,
    review_result,
    run_recorded,
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return make_project(tmp_path)


@pytest.fixture
def sm(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path / "runs")


def _untagged(review_file: str):
    return review_result(conflict_finding(conflicts_with=None), review_file=review_file)


def _tagged(review_file: str, verdict: Verdict = Verdict.FAIL):
    return review_result(conflict_finding(), verdict=verdict, review_file=review_file)


async def _loop_result(
    sm: StateManager, root: Path, registry: dict[str, object], **loop: object
) -> tuple[str, StepResult]:
    definition = conflict_pipeline(**loop)  # type: ignore[arg-type]
    run_id, result = await run_recorded(sm, definition, registry, root)
    return run_id, result.step_results[-1]


@pytest.mark.asyncio
async def test_a_conflict_in_the_pre_loop_review_pauses_before_round_1(
    sm: StateManager, root: Path, caplog: pytest.LogCaptureFixture
) -> None:
    registry = fake_registry([_tagged("reviews/pre.md")])

    with caplog.at_level(logging.WARNING):
        _, loop = await _loop_result(sm, root, registry)

    assert loop.status == ExecutionStatus.PAUSED and not loop.exhausted
    assert contexts(registry, ActionType.DISPATCH) == []
    assert (loop.iteration, loop.action_results, loop.prior_rounds) == (1, [], [])
    assert loop.parent_conflict is not None
    assert (loop.parent_conflict.review_file, loop.parent_conflict.resume_round) == (
        "reviews/pre.md",
        1,
    )
    assert loop.error == f"loop {LOOP_STEP} paused before round 1: parent conflict with {PARENT}"
    assert loop.error in caplog.text


@pytest.mark.asyncio
async def test_a_conflict_in_round_1_pauses_before_round_2(sm: StateManager, root: Path) -> None:
    registry = fake_registry([_untagged("reviews/pre.md"), _tagged("reviews/r1.md")])

    run_id, loop = await _loop_result(sm, root, registry)

    assert len(contexts(registry, ActionType.DISPATCH)) == 1
    assert (loop.iteration, loop.action_results) == (2, [])
    assert [[a.action_type for a in r] for r in loop.prior_rounds] == [["dispatch", "review"]]
    assert loop.parent_conflict is not None
    assert loop.parent_conflict.review_file == "reviews/r1.md"

    doc = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id))
    reviews = doc["reviews"]
    assert isinstance(reviews, list)
    assert [(r["step"], r["round"], r["path"]) for r in reviews] == [
        (PRE_STEP, None, "reviews/pre.md"),
        (LOOP_STEP, 1, "reviews/r1.md"),
    ]
    checkpoint = doc["checkpoint"]
    assert isinstance(checkpoint, dict)
    assert (checkpoint["kind"], checkpoint["round"]) == ("parent_conflict", 2)
    assert checkpoint["question"] == loop.parent_conflict.question
    assert PARENT in str(checkpoint["question"])
    assert checkpoint["review_file"] == "reviews/r1.md"


@pytest.mark.parametrize("accept_if", [None, "review.concerns_or_better"])
@pytest.mark.asyncio
async def test_a_conflict_in_the_final_round_pauses_ahead_of_accept_if(
    sm: StateManager, root: Path, accept_if: str | None
) -> None:
    final = _tagged("reviews/r2.md", Verdict.CONCERNS)
    registry = fake_registry([_untagged("pre.md"), _untagged("r1.md"), final])
    extra = {} if accept_if is None else {"accept_if": accept_if}

    _, loop = await _loop_result(sm, root, registry, max_rounds=2, **extra)

    assert loop.status == ExecutionStatus.PAUSED
    assert loop.exhausted and not loop.accepted
    assert loop.iteration == 2 and len(loop.prior_rounds) == 1
    assert loop.action_results[-1] is final
    assert loop.parent_conflict is not None and loop.parent_conflict.resume_round == 2
    assert loop.error is not None and "exhausted at round 2" in loop.error


@pytest.mark.asyncio
async def test_findings_that_do_not_pause_leave_the_loop_as_it_was(
    sm: StateManager, root: Path
) -> None:
    registry = fake_registry(
        [
            review_result(conflict_finding(severity=Severity.CONCERN)),
            review_result(conflict_finding(conflicts_with="docs/missing.md")),
            review_result(verdict=Verdict.PASS),
        ]
    )

    _, loop = await _loop_result(sm, root, registry)

    assert loop.status == ExecutionStatus.COMPLETED
    assert loop.iteration == 2 and loop.parent_conflict is None


@pytest.mark.asyncio
async def test_without_the_key_a_tagged_review_changes_nothing(sm: StateManager, root: Path) -> None:
    registry = fake_registry([_tagged("pre.md"), _tagged("r1.md"), _tagged("r2.md")])

    _, loop = await _loop_result(sm, root, registry, max_rounds=2, on_parent_conflict=None)

    assert loop.status == ExecutionStatus.PAUSED and loop.exhausted
    assert len(contexts(registry, ActionType.DISPATCH)) == 2
    assert loop.parent_conflict is None
