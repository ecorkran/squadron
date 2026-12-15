"""Record what the author did with each review finding (slice 955, D1, D3, D4).

The review action opens the record. A lost measurement never fails a review or a
revision: a missing project identity or a broken store is one WARNING and the step's
result is unchanged.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.identity import derive_project_id
from squadron.metrology.project_id import ProjectId
from squadron.metrology.review_outcome_models import (
    OutcomeFinding,
    OutcomeStore,
    ReviewOutcomes,
    outcome_record_id,
    review_file_key,
)
from squadron.pipeline.actions.review_outputs import (
    finding_input_file,
    finding_reviewers,
    review_files,
    review_input_files,
)
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.recipes.model_ref import RecipeRef
from squadron.recipes.recipe_record import recipe_hash
from squadron.review.models import Severity, Verdict
from squadron.review.outcomes.answers import NumberedFinding, answerable, numbered

_logger = logging.getLogger(__name__)

#: The review result's metadata key naming its outcome record.
OUTCOME_RECORD_KEY = "outcome_record"

#: What makes recording give up with a WARNING; anything else is a bug and propagates.
_RECORDING_ERRORS = (MetrologyIdentityError, MetrologyStoreError, OSError)


async def open_outcomes(
    context: ActionContext, result: ActionResult, recipe: RecipeRef | None, alias: str | None
) -> None:
    """Write the review's record, every finding ``unanswered``, and name it in *result*.

    *recipe* is set for a recipe review, else *alias* names the single model. A review with
    no answerable finding opens none, and deletes the one an earlier attempt of this step
    left.

    Raises:
        TypeError: A recipe review's finding names no reviewers, or a single-model review
            came with no alias (both writer bugs).
    """
    store = context.outcome_store
    if store is None or not result.success:
        return
    findings = [_outcome_finding(n, f, recipe, alias) for n, f in _answerable_of(result)]
    try:
        await _save_or_delete(context, store, result, recipe, findings)
    except _RECORDING_ERRORS as exc:
        _not_recorded(context, exc)


def _answerable_of(result: ActionResult) -> list[NumberedFinding]:
    return answerable(numbered(result.findings))


def _not_recorded(context: ActionContext, exc: Exception) -> None:
    _logger.warning(
        "review outcomes: step %s: not recorded: %s: %s",
        context.step_name,
        type(exc).__name__,
        exc,
    )


async def _save_or_delete(
    context: ActionContext,
    store: OutcomeStore,
    result: ActionResult,
    recipe: RecipeRef | None,
    findings: list[OutcomeFinding],
) -> None:
    project_id = await asyncio.to_thread(derive_project_id, context.cwd)
    files = [review_file_key(path, context.cwd) for path in review_files(result)]
    record_id = _record_id(context, result, project_id, files)
    if not findings:
        await asyncio.to_thread(store.delete, record_id)
        return
    now = datetime.now(UTC)
    record = ReviewOutcomes(
        record_id=record_id,
        project_id=project_id,
        created=now,
        updated=now,
        run_id=context.run_id,
        pipeline=context.pipeline_name,
        step_name=context.step_name,
        iteration=context.iteration,
        template=str(result.metadata["template"]),
        verdict=Verdict(result.verdict),
        recipe=recipe.recipe.name if recipe is not None else None,
        recipe_hash=recipe_hash(recipe.recipe) if recipe is not None else None,
        review_files=files,
        findings=findings,
    )
    await asyncio.to_thread(store.save, record)
    result.metadata[OUTCOME_RECORD_KEY] = record_id


def _record_id(
    context: ActionContext, result: ActionResult, project_id: ProjectId, files: list[str]
) -> str:
    # A diff review has no input file, and a batch runs it under one step name for every
    # item, so its saved review file is what tells the items apart.
    targets = review_input_files(result) or files
    return outcome_record_id(project_id, context.run_id, context.step_name, context.iteration, targets)


def _outcome_finding(
    number: int, finding: dict[str, object], recipe: RecipeRef | None, alias: str | None
) -> OutcomeFinding:
    reviewers = finding_reviewers(finding) if recipe is not None else None
    if reviewers is None:
        if recipe is not None or alias is None:
            raise TypeError(f"review outcomes: finding {number} names no reviewer")
        reviewers = (alias,)
    location = finding.get("location")
    category = finding.get("category")
    return OutcomeFinding(
        number=number,
        finding_id=str(finding["id"]),
        input_file=finding_input_file(finding),
        severity=Severity(str(finding["severity"]).upper()),
        category=None if category is None else str(category),
        location=None if location is None else str(location),
        title=str(finding["summary"]),
        reviewers=list(reviewers),
    )
