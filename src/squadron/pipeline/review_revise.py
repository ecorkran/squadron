"""Compose a review-then-revise pipeline from a shipped pipeline's loop (slice 941).

``sq review <kind> --max N`` runs one review, then the revise loop that P4, P5 or P6
already carries. This module builds that two-step definition, ``[review, loop]``,
from the loaded pipeline so the loop YAML is never restated here (D1, D2).
"""

from __future__ import annotations

import copy
from typing import cast

from squadron.core.models import Effort
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.loop_config import (
    NOT_CONVERGING_KEY,
    PARENT_CONFLICT_KEY,
    ExhaustBehavior,
)
from squadron.pipeline.loop_rules import is_merge_loop
from squadron.pipeline.models import PipelineDefinition, StepConfig
from squadron.pipeline.step_effort import EFFORT_KEY
from squadron.pipeline.steps import StepTypeName, unpack_inner_steps
from squadron.review.templates import BuiltinReviewTemplate

# Which shipped pipeline's loop revises which kind of artifact.
REVISE_PIPELINE_BY_KIND: dict[BuiltinReviewTemplate, str] = {
    BuiltinReviewTemplate.SLICE: "P4",
    BuiltinReviewTemplate.TASKS: "P5",
    BuiltinReviewTemplate.CODE: "P6",
}

REVIEW_STEP_NAME = "review"


def build_review_revise_definition(
    kind: BuiltinReviewTemplate, review_effort: Effort | None = None
) -> PipelineDefinition:
    """Return ``[review, loop]`` for *kind*, taken from its mapped pipeline.

    The loaded pipeline's steps are copied, never mutated. Each of the loop's pauses
    waits for ``sq run --resume``, and no resumable state is written here, so its
    ``on_exhaust`` becomes ``fail`` and its ``on_parent_conflict`` and
    ``on_not_converging`` are removed (D4, slice 438 D4, slice 952 D3).

    *review_effort* is the level of every round's review: it goes on the leading review and
    on the loop's own, never on the revise step (slice 958 D7).

    Raises:
        ValueError: *kind* has no mapped pipeline, or the loaded pipeline's loop does
            not have the shape this composition relies on (D2). The message names
            the pipeline.
    """
    pipeline_name = REVISE_PIPELINE_BY_KIND.get(kind)
    if pipeline_name is None:
        raise ValueError(f"No revise pipeline is mapped for review kind '{kind}'")
    base = load_pipeline(pipeline_name)
    loop_step = _single_revise_loop(base, pipeline_name)
    review_config = copy.deepcopy(_body_review_config(loop_step, pipeline_name))
    loop_config = copy.deepcopy(loop_step.config)
    loop_config["on_exhaust"] = ExhaustBehavior.FAIL.value
    loop_config.pop(PARENT_CONFLICT_KEY, None)
    loop_config.pop(NOT_CONVERGING_KEY, None)
    if review_effort is not None:
        review_config[EFFORT_KEY] = review_effort.value
        _set_body_review_effort(loop_config, review_effort)
    return PipelineDefinition(
        name=f"review-revise-{kind}",
        description=f"Review, then revise until the {kind} review passes (from {pipeline_name})",
        params=dict(base.params),
        steps=[
            StepConfig(
                step_type=StepTypeName.REVIEW,
                name=REVIEW_STEP_NAME,
                config=review_config,
            ),
            StepConfig(
                step_type=StepTypeName.LOOP,
                name=loop_step.name,
                config=loop_config,
            ),
        ],
        model=base.model,
        auth_policy=base.auth_policy,
        max_cost_usd=base.max_cost_usd,
    )


def _single_revise_loop(pipeline: PipelineDefinition, pipeline_name: str) -> StepConfig:
    """The pipeline's one loop, not counting a merge loop, which revises nothing (slice 204)."""
    loops = [
        step
        for step in pipeline.steps
        if step.step_type == StepTypeName.LOOP and not is_merge_loop(step)
    ]
    if len(loops) != 1:
        raise ValueError(
            f"Pipeline '{pipeline_name}' must have exactly one loop step to revise with, "
            f"found {len(loops)}"
        )
    return loops[0]


def _set_body_review_effort(loop_config: dict[str, object], effort: Effort) -> None:
    """Put *effort* on the one review step in *loop_config*'s body, which is a copy."""
    for step in cast(list[dict[str, dict[str, object]]], loop_config["steps"]):
        if StepTypeName.REVIEW in step:
            step[StepTypeName.REVIEW][EFFORT_KEY] = effort.value


def _body_review_config(loop_step: StepConfig, pipeline_name: str) -> dict[str, object]:
    """The loop body's single review step config, after checking the loop's shape (D2)."""
    raw_body = loop_step.config.get("steps", [])
    body = unpack_inner_steps(
        [cast(dict[str, object], s) for s in cast(list[object], raw_body) if isinstance(s, dict)]
    )
    reviews = [step for step in body if step.step_type == StepTypeName.REVIEW]
    if len(reviews) != 1:
        raise ValueError(
            f"Pipeline '{pipeline_name}': the loop body must have exactly one review step, "
            f"found {len(reviews)}"
        )
    if loop_step.config.get("until") is None:
        raise ValueError(f"Pipeline '{pipeline_name}': the loop must set 'until'")
    if loop_step.config.get("commit_each_iteration") is not True:
        raise ValueError(
            f"Pipeline '{pipeline_name}': the loop must set 'commit_each_iteration: true' "
            "so every round's revision is committed"
        )
    if loop_step.config.get("skip_if_met") is not True:
        raise ValueError(
            f"Pipeline '{pipeline_name}': the loop must set 'skip_if_met: true' "
            "so a passing first review runs zero rounds"
        )
    return reviews[0].config
