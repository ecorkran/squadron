"""The executor records a revise reply once the dispatch has passed its checks (955 D3).

The executor, git and the outcome recording are real; the review and dispatch actions are
scripted, and the store is in memory.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import squadron.pipeline.steps.dispatch  # noqa: F401  # pyright: ignore[reportUnusedImport] — registers the step type
import squadron.pipeline.steps.loop  # noqa: F401  # pyright: ignore[reportUnusedImport] — registers the step type
from squadron.events.contexts import PostActionContext
from squadron.metrology.review_outcome_models import OutcomeFinding
from squadron.pipeline.actions.review_outcomes import open_outcomes
from squadron.pipeline.dispatch_keys import FEEDBACK_KEY
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.steps import register_step_type
from squadron.review.outcomes.vocabulary import AuthorOutcome, OutcomeSource
from tests.metrology.outcome_store_fake import FakeOutcomeStore
from tests.pipeline.actions.review_outcome_support import finding, project_repo, review_of

_REPLY = "Revised.\n\nFinding 1: wrong - cannot occur"


@dataclass
class Script:
    """The scripted review and dispatch; the review opens its record as the real one does."""

    prompts: list[str] = field(default_factory=lambda: [])

    async def review(self, ctx: ActionContext) -> ActionResult:
        result = review_of(finding(), input_files=["app.py"])
        await open_outcomes(ctx, result, None, "sonnet")
        return result

    async def commit(self, _ctx: ActionContext) -> ActionResult:
        return ActionResult(success=True, action_type="commit", outputs={})

    async def dispatch(self, ctx: ActionContext) -> ActionResult:
        self.prompts.append(str(ctx.params.get("prompt")))
        return ActionResult(success=True, action_type="dispatch", outputs={"response": _REPLY})


def _action(effect: object) -> MagicMock:
    action = MagicMock()
    action.execute = AsyncMock(side_effect=effect)
    return action


def _register(name: str, action_type: str, params: dict[str, object]) -> str:
    step_type = MagicMock()
    step_type.expand.return_value = [(action_type, params)]
    register_step_type(name, step_type)
    return name


def _revise_pipeline(feedback: str = "review") -> PipelineDefinition:
    review = _register("_ro_review", "review", {"template": "code"})
    revise = _register("_ro_revise", "dispatch", {FEEDBACK_KEY: feedback})
    steps = [
        StepConfig(step_type=review, name="review", config={}),
        StepConfig(step_type=revise, name="revise", config={}),
    ]
    return PipelineDefinition(name="ro-revise", description="test", params={}, steps=steps)


def _resolve_pipeline() -> PipelineDefinition:
    """A loop accepted at CONCERNS, so its resolve dispatch answers the final review."""
    # The resolve step runs only in a loop that commits its rounds, so the review names
    # what a round's commit would be.
    review = _register("_ro_loop_review", "review", {"template": "slice", "slice": "1"})
    loop = StepConfig(
        step_type="loop",
        name="code-loop",
        config={
            "max": 1,
            "until": "review.pass",
            "accept_if": "review.concerns_or_better",
            "resolve": {"model": "sonnet"},
            "commit_each_iteration": True,
            "steps": [{review: {}}],
        },
    )
    return PipelineDefinition(name="ro-resolve", description="test", params={}, steps=[loop])


async def _execute(
    pipeline: PipelineDefinition, repo: Path, store: FakeOutcomeStore, script: Script
) -> PipelineResult:
    cf_client = MagicMock()
    cf_client.get_config.return_value = ""
    return await execute_pipeline(
        pipeline,
        {},
        resolver=MagicMock(),
        cf_client=cf_client,
        cwd=str(repo),
        runs_dir=repo.parent / "runs",
        outcome_store=store,
        _action_registry={
            "review": _action(script.review),
            "dispatch": _action(script.dispatch),
            # The loop's round and resolve commits are not what these tests read.
            "commit": _action(script.commit),
        },
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    return project_repo(root)


def _findings(store: FakeOutcomeStore) -> list[OutcomeFinding]:
    (record,) = store.records.values()
    return record.findings


@pytest.mark.asyncio
async def test_revise_dispatch_records_the_reply(repo: Path) -> None:
    store = FakeOutcomeStore()
    result = await _execute(_revise_pipeline(), repo, store, Script())

    assert result.status == ExecutionStatus.COMPLETED
    (recorded,) = _findings(store)
    assert (recorded.outcome, recorded.source) == (AuthorOutcome.WRONG, OutcomeSource.REVISER)


@pytest.mark.asyncio
async def test_a_merge_feedback_reply_answers_no_finding(repo: Path) -> None:
    store = FakeOutcomeStore()
    result = await _execute(_revise_pipeline("merge"), repo, store, Script())

    assert result.status == ExecutionStatus.COMPLETED
    assert _findings(store)[0].outcome is AuthorOutcome.UNANSWERED


@pytest.mark.asyncio
async def test_dispatch_failing_a_post_action_check_records_nothing(repo: Path) -> None:
    store = FakeOutcomeStore()
    failed_check = MagicMock(
        result=ActionResult(success=False, action_type="event", outputs={}, error="no artifact")
    )

    async def check(ctx: PostActionContext) -> list[MagicMock]:
        return [failed_check] if ctx.action_type == "dispatch" else []

    with patch("squadron.pipeline.executor.run_event", side_effect=check):
        result = await _execute(_revise_pipeline(), repo, store, Script())

    assert result.status == ExecutionStatus.FAILED
    assert _findings(store)[0].outcome is AuthorOutcome.UNANSWERED


@pytest.mark.asyncio
async def test_loop_resolve_dispatch_records_the_final_reviews_outcomes(repo: Path) -> None:
    store = FakeOutcomeStore()
    script = Script()
    result = await _execute(_resolve_pipeline(), repo, store, script)

    assert result.status == ExecutionStatus.COMPLETED
    assert len(script.prompts) == 1  # the resolve dispatch
    assert _findings(store)[0].outcome is AuthorOutcome.WRONG
