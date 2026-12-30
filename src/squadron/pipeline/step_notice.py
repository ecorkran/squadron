"""The line that tells a dispatched agent it is one step of a pipeline.

The project guide has an agent review its own work unless a pipeline is running
it. Only squadron knows that one is, so every pipeline dispatch says so.
"""

from __future__ import annotations

from typing import Final

from squadron.pr.tasks import block_reasons_sentence

#: Opens every prompt the dispatch action delivers. The last sentences keep a step
#: deciding for itself: a question pauses the run, so one is allowed only for a reason
#: that needs the Project Manager (audit 2026-12-22 F01).
PIPELINE_STEP_NOTICE: Final = (
    "You are running one step of a squadron pipeline. Do this step and end. The "
    "pipeline runs the reviews, the next phase and the merge. Decide what you can and "
    "note the decision. End on a question only when going on needs "
    f"{block_reasons_sentence()}; say which."
)


def with_pipeline_step_notice(prompt: str) -> str:
    """Return *prompt* opened by the pipeline step notice."""
    return f"{PIPELINE_STEP_NOTICE}\n\n{prompt}"
