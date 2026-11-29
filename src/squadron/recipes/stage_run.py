"""The context one recipe run's stages share, and how a stage's result is built (slice 435).

Moved from ``recipe_runner`` with no change in behavior, so the dedupe stage
(``dedupe_stage``) can use it without the runner growing.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

from squadron.core.usage import TokenUsage
from squadron.metrology.recall_run_models import StageConfig, StageKind, StageOutcome, StageUsage
from squadron.providers.errors import ProviderError
from squadron.recipes.comb_call import StageModel
from squadron.recipes.recipe import Recipe, RequiredStage
from squadron.recipes.recipe_outcome import (
    RecipeProgress,
    RecipeStageResult,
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
