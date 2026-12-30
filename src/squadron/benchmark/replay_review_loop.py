"""What a loop-on replay's review loop did, read from the run state (slice 429 D7).

The ``fix-reviewed`` run records the loop in its state: the fix step's review, then a
``loop`` step whose rounds each hold a revision, its commit and a review. Pure over that
state; the summary is ``None`` for a run with no review action.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass

from squadron.benchmark.bench_plan import BenchConfig, BenchmarkRefusal
from squadron.metrology.benchmark_replay_models import ImplementationReplay, ReviewLoopOutcome
from squadron.pipeline.actions import ActionType
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.state import RunState, StepState
from squadron.pipeline.steps import StepTypeName
from squadron.recipes.model_ref import RecipeRef, ReviewModelRef, classify_review_model
from squadron.recipes.recipe_search import shipped_recipes_dir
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


#: Joins the models of a recipe's reviewers in a ``LoopReviewer``.
MODEL_JOIN = "+"


@dataclass(frozen=True)
class LoopReviewer:
    """The reviewer a loop-on replay uses: its alias, the model the alias resolves to, and
    whether the alias is a recipe (a recipe's review sends no single effort)."""

    alias: str
    model: str
    recipe: bool


PipelineLoader = Callable[[str], PipelineDefinition]
#: Says whether a review model name is a model alias or a recipe (``classify_review_model``).
ReviewModelClassifier = Callable[[str], ReviewModelRef]


def classify_shipped_reviewer(name: str) -> ReviewModelRef:
    """A review model name as a replay's own ``sq run`` sees it: its scrubbed home and a project
    that is not squadron's leave only the shipped recipes."""
    return classify_review_model(name, profile_source=False, search_dirs=[shipped_recipes_dir()])


def resolve_loop_reviewer(
    pipeline: str,
    pipelines: PipelineLoader,
    classify: ReviewModelClassifier,
    config_for: Callable[[str], BenchConfig],
) -> LoopReviewer:
    """*pipeline*'s ``review-model`` default, resolved to a model as a benchmark config is.

    The default is a model alias or a recipe. An alias resolves to its model; a recipe keeps its
    name as the alias and its model is its reviewers' models in recipe order, joined by ``+``.
    """
    declared = pipelines(pipeline).params.get(REVIEW_MODEL_PARAM)
    if not isinstance(declared, str) or not declared:
        raise ValueError(f"pipeline {pipeline} declares no '{REVIEW_MODEL_PARAM}' default")
    ref = classify(declared)
    if isinstance(ref, RecipeRef):
        models = [config_for(alias).model for alias in ref.recipe.reviewers]
        return LoopReviewer(alias=ref.recipe.name, model=MODEL_JOIN.join(models), recipe=True)
    return LoopReviewer(alias=declared, model=config_for(ref.name).model, recipe=False)


def refuse_changed_reviewer(
    pipeline: str, current: LoopReviewer, recorded: Iterable[ImplementationReplay]
) -> None:
    """Raise ``BenchmarkRefusal`` when a recorded loop-on replay used another reviewer.

    Loop-on replays of one benchmark are compared with each other, so they must share a
    reviewer; the message names the recorded one and the current one. The alias decides: a
    review call records the model that answered, which is not always the one requested.
    """
    for replay in recorded:
        loop = replay.review_loop
        if loop is None:
            continue
        if loop.reviewer_alias != current.alias:
            raise BenchmarkRefusal(
                f"the benchmark's recorded review-loop replays used reviewer "
                f"'{loop.reviewer_alias}' ({loop.reviewer_model}), but {pipeline} "
                f"now reviews with '{current.alias}' ({current.model}); a benchmark keeps one "
                f"reviewer, so restore the reviewer or start a new benchmark"
            )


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


def review_loop_outcome(
    state: RunState, reviewer: LoopReviewer | None = None
) -> ReviewLoopOutcome | None:
    """The loop's summary, ``None`` when the run has no review action.

    With a *reviewer* (a slice replay's, resolved from its pipeline's default) the alias and
    model come from it, and a recipe's review sends no single effort; without one they are
    read from the run state's param and the first review call.
    """
    reviews = [
        (step.step_name, action)
        for step in state.completed_steps
        for action in step_actions(step)
        if action.get("action_type") == ActionType.REVIEW
    ]
    if not reviews:
        return None
    alias = reviewer.alias if reviewer is not None else _param(state, REVIEW_MODEL_PARAM)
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
    model = reviewer.model if reviewer is not None else _model(first, alias, state.run_id)
    recipe = reviewer is not None and reviewer.recipe
    return ReviewLoopOutcome(
        reviewer_alias=alias,
        reviewer_model=model,
        effort_sent=None if recipe else effort_sent_value(first, records[0]),
        max_revisions=_max_revisions(state),
        reviews_run=len(reviews),
        revisions_run=revisions,
        final_verdict=verdicts[-1] if verdicts else None,
        review_cost_usd=sum(costs) if costs else None,
    )
