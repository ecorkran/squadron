"""``sq run --until STEP``: the definition transform that stops a pipeline after a step (slice 428 D5).

Only top-level step names are valid: a step inside a ``loop`` or ``each`` body is not
a place a run can stop. The value lives in the run's params under ``RUN_UNTIL``, so a
resume applies the same cut.
"""

from __future__ import annotations

import logging
from dataclasses import replace

from squadron.pipeline.control_params import RUN_UNTIL
from squadron.pipeline.models import PipelineDefinition

_logger = logging.getLogger(__name__)

UNTIL_FLAG = "--until"


class UntilError(ValueError):
    """The named step is not a top-level step of the pipeline."""


def until_definition(definition: PipelineDefinition, step_name: str) -> PipelineDefinition:
    """A copy of *definition* keeping its top-level steps up to and including *step_name*.

    The input is not mutated; params, model and ``max_cost_usd`` carry over.

    Raises:
        UntilError: when *step_name* is not the name of a top-level step.
    """
    names = [step.name for step in definition.steps]
    if step_name not in names:
        message = (
            f"{UNTIL_FLAG} '{step_name}' is not a top-level step of pipeline "
            f"'{definition.name}'; top-level steps: {', '.join(names)}"
        )
        _logger.warning("until refused: %s", message)
        raise UntilError(message)
    kept = definition.steps[: names.index(step_name) + 1]
    return replace(definition, steps=kept)


def narrow_until_for_params(
    definition: PipelineDefinition, params: dict[str, object]
) -> PipelineDefinition:
    """*definition* cut at the step *params* name under ``RUN_UNTIL``; unchanged without one."""
    step_name = params.get(RUN_UNTIL)
    if step_name is None:
        return definition
    return until_definition(definition, str(step_name))
