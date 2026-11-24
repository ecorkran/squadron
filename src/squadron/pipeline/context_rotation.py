"""Rotation instructions and prompt, and the rotation loop (slice 951 D5, D6).

When a dispatch is stopped for rotation, the session is asked for a summary, replaced by a
fresh one seeded with it, and the same step continues there. This module builds what is
asked of the old session and what is sent to the new one.
"""

from __future__ import annotations

from typing import Final

from squadron.config.keys import COMPACT_TEMPLATE_KEY
from squadron.config.manager import get_typed_config
from squadron.pipeline.summary_render import resolve_template_instructions
from squadron.providers.errors import ProviderError

# Appended to the rendered summary template, not passed through ``{keep_section}``:
# ``minimal`` and ``item-reset`` have no such slot (D5).
ROTATION_KEEP: Final = """\
This session is being replaced so the step can continue in a fresh one that reads your \
summary. Besides what the instructions above ask for, record for that session:
- the task item in progress and how far it got;
- any failing test or error being worked on, what was tried, and what was ruled out;
- uncommitted changes in the working tree, and what each one is for;
- the next step you intended to take."""

# The turn that opens a rotated session, before the step's own prompt (D6).
ROTATION_NOTICE: Final = """\
Your session was replaced to keep its context small. The summary in your system prompt \
describes the work so far.
- The working tree may hold uncommitted changes: some from this step's work before the \
replacement, and possibly some you did not make. Run `git status` and `git diff` before \
touching anything, and leave alone what the summary and the task file do not account for.
- Task items already checked are done. Do not redo them. Continue from where the work \
stopped.

The step's instructions follow."""


def rotation_instructions(params: dict[str, object], cwd: str) -> str:
    """The summary request for a rotation: the configured template, then ``ROTATION_KEEP``.

    The template named by ``compact.template`` is rendered with the step's *params*; a
    user template of that name is used as it is everywhere else. Its ``suffix`` is not
    sent: it tells the reader to wait, and the fresh session must continue.

    Raises:
        ProviderError: The template cannot be found.
    """
    name = get_typed_config(COMPACT_TEMPLATE_KEY, str, cwd=cwd)
    try:
        rendered = resolve_template_instructions(name, cwd=cwd, params=params)
    except FileNotFoundError as exc:
        raise ProviderError(
            f"{COMPACT_TEMPLATE_KEY} names a compaction template that does not exist: {name!r}"
        ) from exc
    return f"{rendered}\n\n{ROTATION_KEEP}"


def rotation_prompt(step_prompt: str, interrupted: str) -> str:
    """The turn sent to a rotated session: the notice, the step prompt, then a continuation.

    *interrupted* is the prompt the rotation loop was called with, never an earlier
    rotation prompt, so the turn after the sixth rotation is no larger than after the
    first. It follows the step prompt only when it differs (an unchecked-items
    continuation), since its rules are not in the task file.
    """
    parts = [ROTATION_NOTICE, step_prompt]
    if interrupted != step_prompt:
        parts.append(interrupted)
    return "\n\n".join(parts)
