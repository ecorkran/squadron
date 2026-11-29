"""Run a recipe's stages (slice 434, D3-D5; chains concurrent since #372).

Each reviewer run is one chain: its review stage (the step's own template, inputs and
rules, the reviewer's own ``reviewer_options`` (tools, rules file; 437) and its alias), then
its comb chain. The chains run at once, since none reads another's result; their stages
reach the caller's ``RecipeProgress`` in recipe order, as a serial run's did. A dedupe
stage runs after every chain. A ``ProviderError`` or an unusable answer fails the stage
(D5's first table); anything else cancels the other chains and propagates, with every
finished stage already in the caller's ``RecipeProgress``. The runner runs no ``git``
of its own: ``changed_files`` comes from the caller's scope check.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from squadron.metrology.recall_run_models import (
    RecallFinding,
    StageKind,
    StageOutcome,
)
from squadron.providers.errors import ProviderError
from squadron.recipes.comb_call import CombCall, ReviewCall
from squadron.recipes.dedupe import DedupeCall
from squadron.recipes.dedupe_stage import run_dedupe_stage
from squadron.recipes.kept_findings import (
    CombStep,
    apply_comb,
    chain_result,
    comb_input,
    decisions_by_finding,
    pass_through,
    split_by_category,
)
from squadron.recipes.recipe import Recipe, RequiredStage, required_stages
from squadron.recipes.recipe_outcome import (
    RecipeOutcome,
    RecipeProgress,
    ReviewerOutcome,
    recall_findings,
)
from squadron.recipes.reviewer_options import reviewer_call_options
from squadron.recipes.stage_config import RecipePlan
from squadron.recipes.stage_run import StageRun, stage_result
from squadron.review.models import ReviewResult, Verdict
from squadron.review.templates import ReviewTemplate

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RecipeReviewCall:
    """The review the step would run: template, inputs and the caller's own call options
    (rules, allowed tools, pricing set). Per-alias settings are added per stage."""

    template: ReviewTemplate
    inputs: Mapping[str, str]
    options: Mapping[str, Any]
    review_call: ReviewCall
    comb_call: CombCall
    #: The dedupe call (slice 435); a recipe with ``dedupe`` refuses to run without it.
    dedupe_call: DedupeCall | None = None


async def run_recipe(
    recipe: Recipe,
    *,
    call: RecipeReviewCall,
    plan: RecipePlan,
    changed_files: Sequence[str],
    cwd: Path,
    slow_after_s: float,
    progress: RecipeProgress,
) -> RecipeOutcome:
    """Run every stage of *recipe* to *plan*, resolved by the caller before the first call."""
    if recipe.dedupe is not None and (call.dedupe_call is None or plan.dedupe_template is None):
        raise ValueError(f"recipe {recipe.name} has dedupe but no dedupe call or template")
    run = StageRun(
        recipe=recipe,
        call=call,
        comb_template=plan.comb_template,
        models=plan.models,
        configs=dict(zip(required_stages(recipe), plan.planned, strict=True)),
        changed="\n".join(changed_files),
        cwd=cwd,
        slow_after_s=slow_after_s,
        progress=progress,
    )
    chains = [
        RequiredStage(StageKind.REVIEW, reviewer, (), repeat)
        for reviewer in recipe.reviewers
        for repeat in range(1, recipe.repeats(reviewer) + 1)
    ]
    reviewers = await _run_chains(run, chains)
    if recipe.dedupe is not None:
        await run_dedupe_stage(run, recipe.dedupe, plan, reviewers)
    return RecipeOutcome(
        stages=tuple(progress.stages),
        reviewers=tuple(reviewers),
        complete=progress.complete,
        planned=plan.planned,
    )


async def _run_chains(run: StageRun, chains: Sequence[RequiredStage]) -> list[ReviewerOutcome]:
    """Run every chain at once, each recording into its own progress; the caller's gets
    them in *chains* order, finished stages included when a chain raises."""
    own = [replace(run, progress=RecipeProgress()) for _ in chains]
    try:
        async with asyncio.TaskGroup() as group:
            tasks = [
                group.create_task(_run_reviewer(chain_run, chain))
                for chain_run, chain in zip(own, chains, strict=True)
            ]
    except ExceptionGroup as failed:
        for extra in failed.exceptions[1:]:
            _logger.error("recipe %s: another chain also raised: %r", run.recipe.name, extra)
        # The first error alone, as a serial run raised it; callers catch it by its type.
        raise failed.exceptions[0] from None
    finally:
        for chain_run in own:
            run.progress.stages.extend(chain_run.progress.stages)
    return [task.result() for task in tasks]


def _no_findings(run: StageRun, required: RequiredStage) -> ReviewerOutcome:
    return ReviewerOutcome(
        reviewer=required.reviewer,
        kept=(),
        uncombed=(),
        source={},
        not_combed={},
        repeat=required.repeat,
        repeat_count=run.repeat_count(required),
    )


async def _run_reviewer(run: StageRun, required: RequiredStage) -> ReviewerOutcome:
    reviewer = required.reviewer
    model = run.models[reviewer]
    call = run.call
    review = call.review_call(
        call.template,
        dict(call.inputs),
        **reviewer_call_options(call.options, run.recipe.reviewer_options.get(reviewer)),
        profile=model.profile,
        model=model.model,
        model_allows_tools=model.allows_tools,
        max_output_tokens=model.max_output_tokens,
        effort=model.effort,
        alias=reviewer,
    )
    try:
        result = await run.timed(run.label(required), reviewer, review)
    except ProviderError as exc:
        run.record(
            stage_result(
                run, required, outcome=StageOutcome.HARNESS_FAILURE, error=exc, reason=str(exc)
            )
        )
        return _no_findings(run, required)
    findings = recall_findings(result.findings)
    if result.verdict is Verdict.UNKNOWN:
        reason = "the review's verdict is UNKNOWN; its findings are not used"
        run.record(
            stage_result(
                run,
                required,
                outcome=StageOutcome.CONFIG_FAILURE,
                result=result,
                findings=findings,
                reason=reason,
            )
        )
        return _no_findings(run, required)
    run.record(stage_result(run, required, outcome=StageOutcome.OK, result=result, findings=findings))
    return await _run_chain(run, required, findings, result)


async def _run_chain(
    run: StageRun, required: RequiredStage, findings: tuple[RecallFinding, ...], result: ReviewResult
) -> ReviewerOutcome:
    reviewer = required.reviewer
    split = comb_input(findings)
    gating, not_gating = split_by_category(split.scored, run.recipe.keep_categories)
    chain_in: tuple[RecallFinding, ...] = gating
    steps: list[CombStep] = []
    not_combed: dict[str, str] = {}
    combs = run.recipe.combs
    for depth in range(1, len(combs) + 1):
        comb_stage = RequiredStage(StageKind.COMB, reviewer, combs[:depth], required.repeat)
        step = await _run_comb(run, comb_stage, chain_in)
        stage = run.progress.stages[-1]
        not_combed.update(dict.fromkeys(stage.not_combed, stage.alias))
        steps.append(step)
        chain_in = step.kept
    source = {f.finding_id: original for f, original in zip(findings, result.findings, strict=True)}
    return ReviewerOutcome(
        reviewer=reviewer,
        kept=chain_result(gating, steps),
        uncombed=split.unscored,
        source=source,
        not_combed=not_combed,
        not_gating=not_gating,
        repeat=required.repeat,
        repeat_count=run.repeat_count(required),
    )


async def _run_comb(
    run: StageRun, required: RequiredStage, findings: tuple[RecallFinding, ...]
) -> CombStep:
    if not findings:
        run.record(stage_result(run, required, outcome=StageOutcome.OK))
        return CombStep(kept=(), dropped=(), undecided=())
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
        return pass_through(findings)
    if answer.parsed.is_empty:
        reason = "the comb's output has no parseable decision line"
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
        return pass_through(findings)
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
    return apply_comb(findings, decisions)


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
