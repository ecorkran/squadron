"""``round_scope: unreviewed``: review only the code no review has read (slice 204 D2, D7).

The merge loop's review. It starts from the tree the slice's saved code review names, leaves
out what came in with the target, and is skipped when nothing is left. When it cannot tell
what is new it reviews the whole slice: that costs a review, and never merges unread code.
"""

from __future__ import annotations

import dataclasses
import logging

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_outputs import latest_review
from squadron.pipeline.actions.review_rounds import (
    OWN_SUBJECT_PARAMS,
    RoundPlan,
    RoundScopeError,
    first_round,
    recorded_tree,
)
from squadron.pipeline.git_ops import read_integration_target
from squadron.pipeline.models import SKIPPED_KEY, ActionContext, ActionResult
from squadron.review.code_content import difference_base_tree, range_end_tree, unreviewed_files
from squadron.review.persistence import SliceInfo
from squadron.review.repeat_review import template_for_whole_slice
from squadron.review.rounds.scope import ROUND_SCOPE_KEY, RoundScope
from squadron.review.saved_review import (
    SavedReview,
    SavedReviewError,
    code_review_path,
    read_saved_review,
    vouched_tree,
)
from squadron.review.templates import BuiltinReviewTemplate, ReviewTemplate

_logger = logging.getLogger(__name__)

_SCOPE_TEXT = f"'{ROUND_SCOPE_KEY}: {RoundScope.UNREVIEWED}'"
NOTHING_UNREVIEWED = "no code has changed since the last review"


def plan_unreviewed(
    context: ActionContext, template: ReviewTemplate, info: SliceInfo | None, whole_range: str
) -> RoundPlan | None:
    """The round that reviews the slice's unreviewed files; ``None`` when there are none.

    A later round's range runs from the branch with those files put back as they were
    reviewed to the branch, so it shows exactly them and none of the target's changes.
    Without a usable earlier review it is a first round over ``whole_range``.

    Raises:
        RoundScopeError: the review is not the code review of a whole slice.
        GitEnvironmentError: cf cannot say what the target is.
    """
    _require_slice_code_review(context, template, info)
    assert info is not None  # checked above
    cwd = context.cwd
    try:
        saved = read_saved_review(code_review_path(info, cwd))
    except SavedReviewError as exc:
        return first_round(whole_range, context, str(exc))
    reviewed = vouched_tree(saved)
    if reviewed is None:
        lack = "names no reviewed tree" if saved["reviewed_tree"] is None else "has no usable verdict"
        return first_round(whole_range, context, f"{saved['review_file']} {lack}")
    branch = range_end_tree(whole_range, cwd)
    if branch is None:
        return first_round(whole_range, context, f"the range {whole_range!r} has no tree at its end")
    files = unreviewed_files(reviewed, branch, read_integration_target(context.cf_client), cwd)
    if files is None:
        return first_round(whole_range, context, f"git cannot compare the reviewed tree {reviewed}")
    if not files:
        return None
    earlier = _matching_review(context, template, saved)
    if earlier is None:
        why = f"this run has no '{template.name}' review of the reviewed tree {reviewed}"
        return first_round(whole_range, context, why)
    base = difference_base_tree(branch, reviewed, files, cwd)
    if base is None:
        return first_round(whole_range, context, "the base of the difference cannot be built")
    return RoundPlan(
        whole_range=whole_range,
        earlier=earlier,
        earlier_end=base,
        this_end=branch,
        round_range=f"{base}..{branch}",
        reviewable_files=tuple(files),
    )


def _require_slice_code_review(
    context: ActionContext, template: ReviewTemplate, info: SliceInfo | None
) -> None:
    where = f"step '{context.step_name}': {_SCOPE_TEXT}"
    if template.name != BuiltinReviewTemplate.CODE:
        raise RoundScopeError(
            f"{where} is for the '{BuiltinReviewTemplate.CODE}' template, not '{template.name}'"
        )
    if info is None:
        raise RoundScopeError(f"{where} needs a slice, and this review resolved none")
    if own := [key for key in OWN_SUBJECT_PARAMS if context.params.get(key) is not None]:
        raise RoundScopeError(f"{where} reviews a whole slice; remove {', '.join(own)}")


def _matching_review(
    context: ActionContext, template: ReviewTemplate, saved: SavedReview
) -> ActionResult | None:
    """The run's latest review when it is the one in the file, else ``None``.

    An accepted review's findings are closed (D7), so it comes back without them. Only the
    file records the acceptance.
    """
    latest = latest_review(list(context.prior_outputs.values()))
    if (
        latest is None
        or latest.metadata.get("template") != template.name
        or recorded_tree(latest) != saved["reviewed_tree"]
    ):
        return None
    if saved["pm_accepted"] is not None:
        return dataclasses.replace(latest, findings=[])
    return latest


def showing_every_file(template: ReviewTemplate) -> ReviewTemplate:
    """``template`` without its hidden file types: the difference is shown whole (D2)."""
    return dataclasses.replace(template, diff_exclude_patterns=None)


def whole_slice_template(
    context: ActionContext, template: ReviewTemplate, info: SliceInfo, whole_range: str
) -> ReviewTemplate:
    """``template`` for a round that reviews the whole slice, in place of any earlier review."""
    if template.name != BuiltinReviewTemplate.CODE:
        return template
    if any(context.params.get(key) is not None for key in OWN_SUBJECT_PARAMS):
        return template
    end = range_end_tree(whole_range, context.cwd)
    return template_for_whole_slice(template, code_review_path(info, context.cwd), end, context.cwd)


def skipped_review(context: ActionContext, reason: str) -> ActionResult:
    """A review that had nothing to read. It has no verdict: the saved review stands."""
    _logger.info("review: step %s skipped: %s", context.step_name, reason)
    return ActionResult(success=True, action_type=ActionType.REVIEW, outputs={SKIPPED_KEY: reason})
