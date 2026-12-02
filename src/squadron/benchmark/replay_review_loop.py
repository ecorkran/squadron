"""What a loop-on replay's review loop did, read from the run state (slice 429 D7).

The ``fix-reviewed`` run records the loop in its state: the fix step's review, then a
``loop`` step whose rounds each hold a revision, its commit and a review. Pure over that
state; the summary is ``None`` for a run with no review action.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator, Mapping

from squadron.metrology.benchmark_replay_models import ReviewLoopOutcome
from squadron.pipeline.actions import ActionType
from squadron.pipeline.state import RunState, StepState
from squadron.pipeline.steps import StepTypeName
from squadron.review.models import Verdict
from squadron.stats.producer_units import action_metadata, effort_sent_value
from squadron.stats.usage_report import action_usage_row

#: The ``fix-reviewed`` params the summary reads from the run state. Defined once; the public
#: runner and the tests import them.
REVIEW_MODEL_PARAM = "review-model"
MAX_REVISIONS_PARAM = "max-revisions"

_logger = logging.getLogger(__name__)


class ReviewLoopStateError(ValueError):
    """The run state lacks a param or holds a value the review-loop summary cannot read."""


def step_actions(step: StepState) -> Iterator[Mapping[str, object]]:
    """Every action of *step*: a loop's earlier rounds first, then the final round."""
    for round_actions in (*step.prior_round_results, step.action_results):
        yield from round_actions


def _param(state: RunState, name: str) -> str:
    value = state.params.get(name)
    if value is None or str(value) == "":
        raise ReviewLoopStateError(f"run {state.run_id} has no '{name}' param")
    return str(value)


def _max_revisions(state: RunState) -> int:
    text = _param(state, MAX_REVISIONS_PARAM)
    try:
        return int(text)
    except ValueError as exc:
        raise ReviewLoopStateError(
            f"run {state.run_id} '{MAX_REVISIONS_PARAM}' is not an integer: {text!r}"
        ) from exc


def _model(metadata: Mapping[str, object], alias: str, run_id: str) -> str:
    """The model the first review call used, else the model it asked for; the alias if neither."""
    for key in ("model", "requested_model"):
        value = metadata.get(key)
        if isinstance(value, str) and value:
            return value
    _logger.warning("run %s: the first review call recorded no model; using alias %r", run_id, alias)
    return alias


def _verdict(action: Mapping[str, object]) -> Verdict | None:
    raw = action.get("verdict")
    return None if raw is None else Verdict(str(raw))


def review_loop_outcome(state: RunState) -> ReviewLoopOutcome | None:
    """The loop's summary, ``None`` when the run has no review action."""
    reviews = [
        (step.step_name, action)
        for step in state.completed_steps
        for action in step_actions(step)
        if action.get("action_type") == ActionType.REVIEW
    ]
    if not reviews:
        return None
    alias = _param(state, REVIEW_MODEL_PARAM)
    first = action_metadata(reviews[0][1])
    records = [action_usage_row(state.run_id, name, action).record for name, action in reviews]
    costs = [r.cost_usd for r in records if r is not None and r.cost_usd is not None]
    verdicts = [verdict for _, action in reviews if (verdict := _verdict(action)) is not None]
    revisions = sum(
        1
        for step in state.completed_steps
        if step.step_type == StepTypeName.LOOP
        for action in step_actions(step)
        if action.get("action_type") == ActionType.DISPATCH
    )
    return ReviewLoopOutcome(
        reviewer_alias=alias,
        reviewer_model=_model(first, alias, state.run_id),
        effort_sent=effort_sent_value(first, records[0]),
        max_revisions=_max_revisions(state),
        reviews_run=len(reviews),
        revisions_run=revisions,
        final_verdict=verdicts[-1] if verdicts else None,
        review_cost_usd=sum(costs) if costs else None,
    )
