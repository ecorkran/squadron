"""Record what the author did with each review finding (slice 955, D1, D3, D4).

The review action opens the record. A lost measurement never fails a review or a
revision: a missing project identity or a broken store is one WARNING and the step's
result is unchanged.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from datetime import UTC, datetime

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.identity import derive_project_id
from squadron.metrology.project_id import ProjectId
from squadron.metrology.review_outcome_models import (
    FixBase,
    OutcomeFinding,
    OutcomeStore,
    ReviewOutcomes,
    outcome_record_id,
    review_file_key,
)
from squadron.pipeline.actions.review_outputs import (
    finding_input_file,
    finding_reviewers,
    latest_review,
    review_files,
    review_input_files,
)
from squadron.pipeline.guarded_commit import changed_paths
from squadron.pipeline.head_stamp import read_head
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.recipes.model_ref import RecipeRef
from squadron.recipes.recipe_record import recipe_hash
from squadron.review.addressed.screens import RoundDiff, compute_diff_since
from squadron.review.models import Severity, Verdict
from squadron.review.outcomes.answers import (
    NumberedFinding,
    ParsedAnswer,
    answerable,
    numbered,
    parse_answers,
)
from squadron.review.outcomes.fix_check import check_fixed
from squadron.review.outcomes.vocabulary import AuthorOutcome, OutcomeSource
from squadron.review.persistence import REVIEWS_DIR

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


async def start_answer(context: ActionContext, review: ActionResult) -> None:
    """Record where the revise dispatch answering *review* starts, once (D4).

    A record that already has a ``fix_base`` keeps it, so a dispatch resumed after a
    pause still measures the first attempt's commits.
    """
    try:
        found = await _answered_record(context, review)
        if found is None:
            return
        store, record = found
        if record.fix_base is None:
            base = await asyncio.to_thread(_fix_base, context.cwd, context.step_name)

            def set_once(current: ReviewOutcomes) -> None:
                current.fix_base = current.fix_base or base

            await _update(context, store, record.record_id, set_once)
    except _RECORDING_ERRORS as exc:
        _not_recorded(context, exc)


async def record_answers(context: ActionContext, dispatch_result: ActionResult) -> None:
    """Write the reply's outcome for each finding of the review *dispatch_result* answered.

    Called only for a dispatch that succeeded. An answer recorded after the run is kept.
    """
    review = latest_review(list(context.prior_outputs.values()))
    if review is None:
        return
    try:
        found = await _answered_record(context, review)
        if found is None:
            return
        store, record = found
        reply = dispatch_result.outputs.get("response")
        if not isinstance(reply, str):
            _logger.warning(
                "review outcomes: step %s: the dispatch kept no reply; not recorded",
                context.step_name,
            )
            return
        change = await _answers_of(context, record, review_input_files(review), reply)
        updated = await _update(context, store, record.record_id, change)
        if updated is not None:
            _warn_unanswered(context, updated)
    except _RECORDING_ERRORS as exc:
        _not_recorded(context, exc)


async def _answers_of(
    context: ActionContext, record: ReviewOutcomes, input_files: list[str], reply: str
) -> Callable[[ReviewOutcomes], None]:
    """The change that puts *reply*'s answers on the record as it is when it is applied.

    The diff is worked out here, so the store's lock is not held during a git call. The
    change clears ``fix_base``, so a later dispatch answering the same review measures
    from its own start.
    """
    answers = parse_answers(reply, [finding.number for finding in record.findings])
    diff = None
    if any(answer.outcome is AuthorOutcome.FIXED for answer in answers.values()):
        diff = await _round_diff(context, record.fix_base)
    base_clean = record.fix_base is not None and record.fix_base.clean

    def change(current: ReviewOutcomes) -> None:
        for finding in current.findings:
            if finding.source is OutcomeSource.AFTER_RUN:
                continue
            _set_answer(finding, answers[finding.number])
            finding.fix_check = None
            if finding.outcome is AuthorOutcome.FIXED:
                finding.fix_check = check_fixed(
                    finding.location, finding.input_file, input_files, diff, base_clean
                )
        current.updated = datetime.now(UTC)
        current.fix_base = None

    return change


def _warn_unanswered(context: ActionContext, record: ReviewOutcomes) -> None:
    if unanswered := sum(f.outcome is AuthorOutcome.UNANSWERED for f in record.findings):
        _logger.warning(
            "review outcomes: step %s: %d finding(s) got no answer line",
            context.step_name,
            unanswered,
        )


def _set_answer(finding: OutcomeFinding, answer: ParsedAnswer) -> None:
    finding.outcome = answer.outcome
    finding.reason = answer.reason
    finding.answer_text = answer.answer_text
    answered = answer.outcome is not AuthorOutcome.UNANSWERED
    finding.source = OutcomeSource.REVISER if answered else None


async def _round_diff(context: ActionContext, fix_base: FixBase | None) -> RoundDiff | None:
    """What changed since the dispatch started; ``None`` when HEAD was not read then."""
    if fix_base is None or fix_base.sha is None:
        _logger.warning(
            "review outcomes: step %s: HEAD was not read at the start; 'fixed' is not checked",
            context.step_name,
        )
        return None
    diff = await asyncio.to_thread(compute_diff_since, fix_base.sha, cwd=context.cwd)
    if diff.failed_command is not None:
        _logger.warning(
            "review outcomes: step %s: %s failed; 'fixed' is not checked",
            context.step_name,
            diff.failed_command,
        )
    return diff


async def _answered_record(
    context: ActionContext, review: ActionResult
) -> tuple[OutcomeStore, ReviewOutcomes] | None:
    """The store and *review*'s record, or ``None`` when there is nothing to record.

    A review with answerable findings but no record (its open failed, or the record is
    gone) logs one WARNING.
    """
    store = context.outcome_store
    if store is None or not _answerable_of(review):
        return None
    record_id = review.metadata.get(OUTCOME_RECORD_KEY)
    record = None
    if record_id is not None:
        record = await asyncio.to_thread(store.load, str(record_id))
    if record is None:
        _warn_no_record(context)
        return None
    return store, record


async def _update(
    context: ActionContext,
    store: OutcomeStore,
    record_id: str,
    change: Callable[[ReviewOutcomes], None],
) -> ReviewOutcomes | None:
    """Apply *change* to the record as it is now; one WARNING when it is gone (483 D6)."""
    updated = await asyncio.to_thread(store.update, record_id, change)
    if updated is None:
        _warn_no_record(context)
    return updated


def _warn_no_record(context: ActionContext) -> None:
    _logger.warning(
        "review outcomes: step %s: the review has no outcome record; not recorded",
        context.step_name,
    )


def _fix_base(cwd: str, step_name: str) -> FixBase:
    """HEAD and whether the tree is clean. Saved review files do not make it dirty:
    a review step leaves its file uncommitted. A git error reads as not clean."""
    changed = changed_paths(cwd)
    if isinstance(changed, str):
        _logger.warning(
            "review outcomes: step %s: git status failed, so 'fixed' is not checked: %s",
            step_name,
            changed.strip(),
        )
        return FixBase(sha=read_head(cwd), clean=False)
    reviews = f"{REVIEWS_DIR.as_posix()}/"
    return FixBase(sha=read_head(cwd), clean=all(path.startswith(reviews) for path in changed))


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
    try:
        project_id = await asyncio.to_thread(derive_project_id, context.cwd)
    except MetrologyIdentityError:
        if findings:
            raise
        # Without an identity no earlier attempt wrote a record, so nothing to delete.
        return
    files = [review_file_key(path, context.cwd) for path in review_files(result)]
    if not (review_input_files(result) or files):
        # Nothing tells a batch's items apart, so a write or delete could hit another's record.
        if findings:
            _logger.warning(
                "review outcomes: step %s: no input file and no saved review; not recorded",
                context.step_name,
            )
        return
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
        carried=finding.get("carried_from") is not None,
    )
