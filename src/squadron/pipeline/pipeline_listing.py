"""What ``sq pipelines list --json`` and ``show --json`` say about a pipeline (slice 481 D9)."""

from __future__ import annotations

from collections.abc import Mapping

from squadron.pipeline.loader import PipelineSource
from squadron.pipeline.models import REQUIRED_PARAM


def pipeline_document(
    name: str, description: str, source: PipelineSource, params: Mapping[str, object]
) -> dict[str, object]:
    """The JSON object of one pipeline; its keys are documented in docs/COMMANDS.md.

    The params keep their order: ``sq run NAME TARGET`` gives ``TARGET`` to the first
    required one.
    """
    return {
        "name": name,
        "description": description,
        "source": source.value,
        "params": [_param_document(param, value) for param, value in params.items()],
    }


def _param_document(name: str, value: object) -> dict[str, object]:
    required = value == REQUIRED_PARAM
    return {"name": name, "required": required, "default": None if required else value}
