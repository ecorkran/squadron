"""The trailer that names which model wrote a pipeline commit's work.

Squadron's own commits (``feat: implement slice N``, a fix pipeline's ``fix:``) hold
whatever the dispatched agent left uncommitted. Without a trailer nothing in git says
which model wrote those lines, and ``sq stats defects`` (slice 427) cannot attribute them.
"""

from __future__ import annotations

from collections.abc import Mapping

from squadron.pipeline.actions import ActionType
from squadron.pipeline.models import DISPATCH_MODEL_KEY, ActionResult
from squadron.pipeline.usage_capture import read_effort_sent

# The key agent sessions already write, so one reader covers both kinds of commit.
WRITER_TRAILER_KEY = "Co-Authored-By"


def writer_models(prior_outputs: Mapping[str, ActionResult]) -> tuple[str, ...]:
    """The models dispatched since the run's last commit, in dispatch order, no repeats.

    Each is the model id, followed by the effort in parentheses when the dispatch sent
    one (``claude-sonnet-5-5 (high)``), so the same model at two efforts is two writers.
    ``prior_outputs`` is in execution order. A dispatch that failed still counts: it may
    have edited files before it failed. An earlier commit already carried the work of
    the dispatches before it.
    """
    models: list[str] = []
    for result in reversed(list(prior_outputs.values())):
        if result.action_type == ActionType.COMMIT and result.outputs.get("committed") is True:
            break
        if result.action_type == ActionType.DISPATCH and (
            model := result.metadata.get(DISPATCH_MODEL_KEY)
        ):
            effort = read_effort_sent(result.metadata)
            models.append(str(model) if effort is None else f"{model} ({effort.value})")
    return tuple(dict.fromkeys(reversed(models)))


def with_writer_trailers(message: str, writers: tuple[str, ...]) -> str:
    """``message`` with one trailer line per writer, as its last paragraph.

    A writer is a trailer value: a model id from a dispatch, or the value an agent
    session wrote on a commit that a loop collapse replaces.
    """
    if not writers:
        return message
    trailers = "\n".join(f"{WRITER_TRAILER_KEY}: {writer}" for writer in writers)
    return f"{message.rstrip()}\n\n{trailers}"
