"""Finish a later review round: compose its findings and verdict (954 D5 steps 3-6, D7).

``finish_later_round`` runs on the reviewer's result before the review is saved; the same
module builds the result of a round that changed no reviewable file, which calls no reviewer.
"""

from __future__ import annotations

import asyncio
import dataclasses
import logging
from collections.abc import Mapping, Sequence
from typing import cast

from squadron.core.usage import UsageRecord
from squadron.pipeline.actions.review_open_check import OpenCheck, open_check
from squadron.pipeline.actions.review_outputs import FINDING_REVIEWERS
from squadron.pipeline.actions.review_rounds import RoundPlan
from squadron.pipeline.models import ActionContext
from squadron.pipeline.usage_capture import combine_usage, stamp
from squadron.providers.base import USAGE_KEY
from squadron.review.addressed.models import concern_plus, records_from_dicts
from squadron.review.coverage import hold_from_pass
from squadron.review.models import (
    RecipeReviewInfo,
    ReviewFinding,
    ReviewResult,
    Verdict,
    VerdictSource,
)
from squadron.review.parsers import merged_verdict
from squadron.review.rounds.earlier import EarlierFinding, carried_finding, compose
from squadron.review.rounds.gating_scope import apply_gating_scope
from squadron.review.rounds.sections import NO_REVIEWER_CALLED_LINE

_logger = logging.getLogger(__name__)


def no_reviewer_result(
    template_name: str, inputs: Mapping[str, str], recipe_name: str | None
) -> ReviewResult:
    """The result of a round that changed no reviewable file: no findings of its own.

    With a recipe name it carries a ``RecipeReviewInfo`` (complete, no stage section), so the
    carried findings can bring their reviewers and the result reads as a recipe review's.
    """
    recipe = (
        None
        if recipe_name is None
        else RecipeReviewInfo(name=recipe_name, complete=True, stage_section="")
    )
    return ReviewResult(
        verdict=Verdict.PASS,
        findings=[],
        raw_output=NO_REVIEWER_CALLED_LINE,
        template_name=template_name,
        input_files=dict(inputs),
        recipe=recipe,
    )


def _earlier_dicts(plan: RoundPlan) -> dict[str, Mapping[str, object]]:
    """The earlier result's finding dicts by id."""
    assert plan.earlier is not None  # a later round always has one
    by_id: dict[str, Mapping[str, object]] = {}
    for raw in plan.earlier.findings:
        if isinstance(raw, dict):
            entry = {str(key): value for key, value in cast("dict[object, object]", raw).items()}
            by_id[str(entry.get("id"))] = entry
    return by_id


def _carried(
    plan: RoundPlan, earlier: Sequence[EarlierFinding], earlier_round: int
) -> tuple[list[ReviewFinding], list[tuple[str, ...]]]:
    """The open earlier findings rebuilt from their dicts, with their reviewers."""
    by_id = _earlier_dicts(plan)
    findings: list[ReviewFinding] = []
    reviewers: list[tuple[str, ...]] = []
    for entry in earlier:
        if not entry.open:
            continue
        raw = by_id[entry.finding_id]
        findings.append(carried_finding(raw, earlier_round))
        named = raw.get(FINDING_REVIEWERS)
        names = cast("Sequence[object]", named) if isinstance(named, (list, tuple)) else ()
        reviewers.append(tuple(str(name) for name in names))
    return findings, reviewers


def _without_repeats(result: ReviewResult, repeats: frozenset[str]) -> None:
    """Drop the findings that repeat an earlier one; ids are positions in ``result.findings``."""
    if not repeats:
        return
    kept = [index for index in range(len(result.findings)) if f"F{index + 1:03d}" not in repeats]
    result.findings = [result.findings[index] for index in kept]
    if result.recipe is not None and result.recipe.finding_reviewers:
        reviewers = tuple(result.recipe.finding_reviewers[index] for index in kept)
        result.recipe = dataclasses.replace(result.recipe, finding_reviewers=reviewers)


def _apply_composition(
    result: ReviewResult,
    plan: RoundPlan,
    checked: OpenCheck,
    earlier_round: int,
) -> None:
    carried, carried_reviewers = _carried(plan, checked.earlier, earlier_round)
    recipe = result.recipe
    new_reviewers = recipe.finding_reviewers if recipe is not None else ()
    findings, reviewers = compose(carried, carried_reviewers, result.findings, new_reviewers)
    result.findings = findings
    if recipe is not None:
        result.recipe = dataclasses.replace(recipe, finding_reviewers=reviewers)
    verdict = merged_verdict(findings, recipe.complete if recipe is not None else True)
    result.verdict = hold_from_pass(result, verdict)
    result.verdict_source = VerdictSource.DERIVED
    result.earlier_findings = list(checked.earlier)


async def finish_later_round(
    context: ActionContext,
    plan: RoundPlan,
    result: ReviewResult,
    *,
    judge_model: str | None,
) -> UsageRecord | None:
    """Turn the reviewer's result into the later round's: the open earlier findings, then new.

    Clears ``carried_from`` on what the reviewer returned (its text never marks a finding
    carried), moves findings outside the round's lines, runs the open check, drops repeats
    and composes. A carried finding is never classified again: it is added after the move.
    Returns the judge's usage record, for the caller to add to the reviewer's.
    """
    for finding in result.findings:
        finding.carried_from = None
    await asyncio.to_thread(apply_gating_scope, result, plan.whole_range, context.cwd, plan.round_range)
    # Only CONCERN and FAIL findings gate, so only they can repeat or answer an earlier one.
    new_records = concern_plus(records_from_dicts([sf.__dict__ for sf in result.structured_findings]))
    checked = await open_check(context, plan, new_records, judge_model=judge_model)
    _without_repeats(result, checked.repeats)
    _apply_composition(result, plan, checked, context.iteration - 1)
    _logger.info(
        "review: step %s round %d: %d earlier finding(s) checked, %d open, %d new",
        context.step_name,
        context.iteration,
        len(checked.earlier),
        sum(1 for entry in checked.earlier if entry.open),
        len(result.findings) - sum(1 for entry in checked.earlier if entry.open),
    )
    return checked.usage


def add_judge_usage(metadata: dict[str, object], judge: UsageRecord | None) -> None:
    """The step's usage record as the reviewer's plus the judge's (D6); the judge's alone when
    the reviewer reported none. Nothing changes when the round made no judge call."""
    if judge is None:
        return
    reviewer = metadata.get(USAGE_KEY)
    if reviewer is None:
        stamp(metadata, judge)
        return
    stamp(metadata, combine_usage(UsageRecord.from_dict(cast("Mapping[str, object]", reviewer)), judge))
