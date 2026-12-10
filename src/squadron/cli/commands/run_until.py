"""CLI side of ``sq run --until STEP`` (slice 428 D5).

``run.py`` carries the flag and calls in here; the definition transform itself lives in
``squadron.pipeline.until``.
"""

from __future__ import annotations

import typer

from squadron.pipeline.control_params import RUN_UNTIL
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.until import UNTIL_FLAG, UntilError, until_definition


def check_until_flags(until: str | None, *, producer_only: bool) -> None:
    """Refuse ``--until`` beside ``--producer-only``, before anything runs.

    ``--producer-only`` keeps one step, so a stop point has nothing to choose between.
    """
    if until is not None and producer_only:
        raise typer.BadParameter(
            f"{UNTIL_FLAG} cannot be combined with --producer-only.", param_hint=UNTIL_FLAG
        )


def apply_until(
    definition: PipelineDefinition, params: dict[str, object], until: str | None
) -> PipelineDefinition:
    """*definition* cut after step *until*, with *params* marked so a resume repeats the cut.

    Returns *definition* unchanged when *until* is ``None``. A name that is not a
    top-level step is refused as a bad parameter, naming the step and the choices.
    """
    if until is None:
        return definition
    try:
        narrowed = until_definition(definition, until)
    except UntilError as exc:
        raise typer.BadParameter(str(exc), param_hint=UNTIL_FLAG) from exc
    params[RUN_UNTIL] = until
    return narrowed
