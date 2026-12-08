"""The line that tells a dispatched agent it is one step of a pipeline.

The project guide has an agent review its own work unless a pipeline is running
it. Only squadron knows that one is, so every pipeline dispatch says so.
"""

from __future__ import annotations

from typing import Final

#: Opens every prompt the dispatch action delivers. The last sentence keeps a stuck
#: step asking, which pauses the run, instead of ending quietly.
PIPELINE_STEP_NOTICE: Final = (
    "You are running one step of a squadron pipeline. Do this step and end. The "
    "pipeline runs the reviews, the next phase and the merge. If you cannot continue "
    "without an answer, ask; the pipeline pauses."
)


def with_pipeline_step_notice(prompt: str) -> str:
    """Return *prompt* opened by the pipeline step notice."""
    return f"{PIPELINE_STEP_NOTICE}\n\n{prompt}"
