"""A merge loop in prompt-only mode: one attempt instead of rounds (slice 204 D9).

Prompt-only mode renders no loops (#145), and a merge inside one would never happen. The
harness gets the loop's ``branch`` and ``checks`` commands once; a person answers a failure.
"""

from __future__ import annotations

import logging

from squadron.pipeline.actions import ActionType
from squadron.pipeline.loop_rules import loop_body, loop_is_on
from squadron.pipeline.models import StepConfig
from squadron.pipeline.steps import StepTypeName, get_step_type

_logger = logging.getLogger(__name__)

_RENDERED = (StepTypeName.BRANCH, StepTypeName.CHECKS)

CHECKS_INSTRUCTION = (
    "Run the project's configured checks. If they fail, show what failed and stop. After a "
    "fix, run this step's commands again from the first."
)


def merge_loop_actions(
    step: StepConfig, resolved_config: dict[str, object]
) -> list[tuple[str, dict[str, object]]]:
    """The actions of one attempt, in order; none when the loop's ``when`` is false.

    Raises:
        ValueError: ``when`` is neither true nor false.
    """
    if not loop_is_on(resolved_config):
        _logger.info("step '%s' is not rendered: its when is false", step.name)
        return []
    body = loop_body(step)
    if left_out := [inner.name for inner in body if inner.step_type not in _RENDERED]:
        _logger.info(
            "step '%s' is rendered as one attempt in prompt-only mode, without: %s",
            step.name,
            ", ".join(left_out),
        )
    return [
        action
        for inner in body
        if inner.step_type in _RENDERED
        for action in get_step_type(inner.step_type).expand(inner)
        if action[0] in (ActionType.BRANCH, ActionType.CHECKS)
    ]
