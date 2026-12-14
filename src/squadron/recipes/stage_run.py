"""The context one recipe run's stages share, and how a stage's result is built (slice 435).

Moved from ``recipe_runner`` with no change in behavior, so the dedupe stage
(``dedupe_stage``) can use it without the runner growing. Slice 953 adds
``run_decision_stage``, the call-and-record body a comb stage and a verify stage share,
and ``ok_runs``.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

from squadron.core.usage import TokenUsage
from squadron.metrology.recall_run_models import (
    CombDecision,
    RecallFinding,
    StageConfig,
    StageKind,
    StageOutcome,
    StageUsage,
)
from squadron.providers.errors import ProviderError
from squadron.recipes.comb_call import StageModel
from squadron.recipes.kept_findings import decisions_by_finding
from squadron.recipes.recipe import Recipe, RequiredStage
from squadron.recipes.recipe_outcome import (
    RecipeProgress,
    RecipeStageResult,
    ReviewerOutcome,
    failure_usage,
    stage_label,
    stage_usage,
)
from squadron.review.models import ReviewResult
from squadron.review.templates import ReviewTemplate

if TYPE_CHECKING:
    from squadron.recipes.recipe_runner import RecipeReviewCall

#: Stage logs keep the runner's logger name, which callers and tests filter on.
_logger = logging.getLogger("squadron.recipes.recipe_runner")
_T = TypeVar("_T")
#: Who answered, as a failed stage's reason names it, per stage kind that asks for decisions.
_DECIDERS = {StageKind.COMB: "comb", StageKind.VERIFY: "verifier"}


@dataclass(frozen=True)
class StageRun:
    """What every stage of one recipe run shares: the plan, the call and the progress."""

    recipe: Recipe
    call: RecipeReviewCall
    comb_template: ReviewTemplate
    models: dict[str, StageModel]
    configs: dict[RequiredStage, StageConfig]
    changed: str
    cwd: Path
    slow_after_s: float
    progress: RecipeProgress

    async def timed(self, label: str, alias: str, awaitable: Awaitable[_T]) -> _T:
        """Await one stage call; past ``slow_after_s`` log one WARNING, never stop it."""
        started = time.monotonic()
        _logger.info("recipe %s: stage %s (%s) started", self.recipe.name, label, alias)
        handle = asyncio.get_running_loop().call_later(
            self.slow_after_s, self._warn_slow, label, alias, started
        )
        try:
            return await awaitable
        finally:
            handle.cancel()
            _logger.info("recipe %s: stage %s (%s) finished", self.recipe.name, label, alias)

    def _warn_slow(self, label: str, alias: str, started: float) -> None:
        _logger.warning(
            "recipe %s: stage %s (%s) still running after %.0fs",
            self.recipe.name,
            label,
            alias,
            time.monotonic() - started,
        )

    def repeat_count(self, required: RequiredStage) -> int:
        """How many runs the stage's reviewer has; 1 for a dedupe stage, whose alias may
        also be a reviewer's."""
        if required.kind is StageKind.DEDUPE:
            return 1
        return self.recipe.repeats(required.reviewer)

    def label(self, required: RequiredStage) -> str:
        return stage_label(
            required.kind,
            required.reviewer,
            required.chain,
            required.repeat,
            self.repeat_count(required),
        )

    def record(self, stage: RecipeStageResult) -> None:
        if stage.outcome is not StageOutcome.OK:
            _logger.warning(
                "recipe %s: stage %s failed (%s): %s",
                self.recipe.name,
                stage.label,
                stage.outcome.value,
                stage.reason,
            )
        self.progress.stages.append(stage)


def stage_result(
    run: StageRun,
    required: RequiredStage,
    *,
    outcome: StageOutcome,
    result: ReviewResult | None = None,
    error: ProviderError | None = None,
    **fields: Any,
) -> RecipeStageResult:
    """One stage's result: its identity and config from *run*, its usage from the call."""
    alias = required.chain[-1] if required.chain else required.reviewer
    defaults: dict[str, Any] = {
        "findings": (),
        "decisions": {},
        "duplicate_decisions": 0,
        "unknown_ids": 0,
        "reason": None,
        "raw_output": result.raw_output if result is not None else "",
    }
    defaults.update(fields)
    usage, tokens = StageUsage(), TokenUsage()
    if result is not None:
        usage, tokens = stage_usage(result), result.usage
    elif error is not None:
        usage, tokens = failure_usage(error)
    return RecipeStageResult(
        repeat=required.repeat,
        repeat_count=run.repeat_count(required),
        kind=required.kind,
        reviewer=required.reviewer,
        alias=alias,
        chain=required.chain,
        config=run.configs[required],
        effort_sent=result.effort if result is not None else None,
        usage=usage,
        outcome=outcome,
        result=result,
        tokens=tokens,
        **defaults,
    )


def ok_runs(run: StageRun, outcomes: Sequence[ReviewerOutcome]) -> list[ReviewerOutcome]:
    """The reviewer runs whose review stage succeeded, in recipe order."""
    ok = {
        (stage.reviewer, stage.repeat)
        for stage in run.progress.stages
        if stage.kind is StageKind.REVIEW and stage.outcome is StageOutcome.OK
    }
    return [outcome for outcome in outcomes if (outcome.reviewer, outcome.repeat) in ok]


async def run_decision_stage(
    run: StageRun, required: RequiredStage, findings: tuple[RecallFinding, ...]
) -> dict[str, CombDecision] | None:
    """Ask the stage's alias to decide each of *findings* and record the stage.

    Returns the decisions by finding id, or ``None`` when the stage failed (a provider
    error or an answer with no decision line). With no findings it records an OK stage,
    makes no call and returns an empty dict. Any other exception propagates.
    """
    if not findings:
        run.record(stage_result(run, required, outcome=StageOutcome.OK))
        return {}
    alias = required.chain[-1]
    passed = tuple(f.finding_id for f in findings)
    call = run.call.comb_call(
        template=run.comb_template,
        findings=list(findings),
        changed=run.changed,
        cwd=run.cwd,
        model=run.models[alias],
        review_call=run.call.review_call,
    )
    label = run.label(required)
    try:
        answer = await run.timed(label, alias, call)
    except ProviderError as exc:
        failed = stage_result(
            run,
            required,
            outcome=StageOutcome.HARNESS_FAILURE,
            error=exc,
            findings=findings,
            reason=str(exc),
            not_combed=passed,
        )
        run.record(failed)
        return None
    if answer.parsed.is_empty:
        reason = f"the {_DECIDERS[required.kind]}'s output has no parseable decision line"
        failed = stage_result(
            run,
            required,
            outcome=StageOutcome.CONFIG_FAILURE,
            result=answer.result,
            findings=findings,
            reason=reason,
            not_combed=passed,
        )
        run.record(failed)
        return None
    decisions = decisions_by_finding(findings, answer.parsed.decisions)
    _warn_counts(run, label, answer.parsed.duplicate_decisions, answer.parsed.unknown_ids)
    run.record(
        stage_result(
            run,
            required,
            outcome=StageOutcome.OK,
            result=answer.result,
            findings=findings,
            decisions=decisions,
            duplicate_decisions=answer.parsed.duplicate_decisions,
            unknown_ids=answer.parsed.unknown_ids,
        )
    )
    return decisions


def _warn_counts(run: StageRun, label: str, duplicates: int, unknown: int) -> None:
    if duplicates or unknown:
        _logger.warning(
            "recipe %s: stage %s repeated %d decision(s) and named %d unknown id(s); "
            "the first decision per id was used",
            run.recipe.name,
            label,
            duplicates,
            unknown,
        )
