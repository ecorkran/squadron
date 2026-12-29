"""Holding an implement dispatch to its task file (issue #293).

An SDK implementer can end its turn with task items still unchecked, most often to
wait for a background task-checker whose notification a one-shot dispatch never
delivers. This reads the slice's task files after the dispatch and re-prompts the same
session until every item is checked, a ``BLOCKED:`` line hands off to the Project
Manager, or the session stops making progress.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from squadron.pipeline.branch_ops import dirty_paths, slice_task_paths
from squadron.pipeline.commit_plan import SLICE_PARAM
from squadron.pipeline.git_ops import GitEnvironmentError, parse_slice_index
from squadron.pipeline.sdk_turns import SessionReply
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.steps.phase import RULES_STEP_PARAM
from squadron.pr.tasks import (
    BLOCKED_MARKER,
    block_reason,
    block_reasons_sentence,
    parse_blocked_markers,
    parse_task_items,
)
from squadron.providers.errors import ProviderError

if TYPE_CHECKING:
    from squadron.review.persistence import CfClientProtocol

_logger = logging.getLogger(__name__)

#: Consecutive continuations that leave no fewer unchecked items before the step gives up.
MAX_STALLED_CONTINUATIONS = 2

_ITEMS_NAMED = 3  # unchecked items quoted in a prompt or failure message


@dataclass(frozen=True)
class TaskProgress:
    """The unchecked items and ``BLOCKED`` markers across a slice's task files.

    ``blocked`` markers name a ``BlockReason`` and hand off to the Project Manager;
    ``unfounded`` ones name none, so the agent is sent back to do the work.
    """

    unchecked: tuple[str, ...]
    blocked: tuple[str, ...]
    unfounded: tuple[str, ...] = ()

    @property
    def needs_continuation(self) -> bool:
        """Work remains and nothing has been handed to the Project Manager."""
        return bool(self.unchecked or self.unfounded) and not self.blocked

    @property
    def open_work(self) -> int:
        """Unchecked items plus unfounded markers: what a continuation must bring down."""
        return len(self.unchecked) + len(self.unfounded)

    def preview(self) -> str:
        """The first few unchecked items, for a prompt or message."""
        return "; ".join(self.unchecked[:_ITEMS_NAMED])


def implement_slice_index(params: Mapping[str, object]) -> int | None:
    """The slice an implement dispatch works on; ``None`` for any other dispatch."""
    if params.get(RULES_STEP_PARAM) != StepTypeName.IMPLEMENT or params.get(SLICE_PARAM) is None:
        return None
    return parse_slice_index(params[SLICE_PARAM])


def read_task_progress(cf_client: CfClientProtocol, slice_index: int, cwd: str) -> TaskProgress:
    """Read the slice's task files; a cf error or unreadable file propagates."""
    unchecked: list[str] = []
    blocked: list[str] = []
    unfounded: list[str] = []
    for path in slice_task_paths(cf_client, slice_index, cwd):
        text = path.read_text(encoding="utf-8")
        unchecked.extend(parse_task_items(text).unchecked)
        for marker in parse_blocked_markers(text):
            (blocked if block_reason(marker) else unfounded).append(marker)
    return TaskProgress(unchecked=tuple(unchecked), blocked=tuple(blocked), unfounded=tuple(unfounded))


#: When an implementer may hand a task to the Project Manager: the guide's five
#: reasons (rules/general.md, "BLOCKED"). Sent with every implement dispatch and
#: every continuation.
BLOCKED_RULES: Final = (
    f"A `{BLOCKED_MARKER}:` line under a task pauses the whole run until the Project "
    f"Manager answers. Write one only when going on needs {block_reasons_sentence()}. "
    "Say which in the line. Never use it for anything else: anything that merely looks unusual, "
    "a failed test or step you can diagnose, git topology, checkout location or branch "
    "refs, a design detail inside the slice (update the design to match), or anything "
    "a local, reversible command fixes. Fix it, write one line under the task saying "
    f"what you decided, and keep going. A `{BLOCKED_MARKER}:` line that names none of "
    "those reasons does not pause the run; you will be sent back to the task."
)


#: Opens an implement prompt whose working tree is already dirty (#399). It says "may":
#: a pipeline without a branch step can start on somebody else's changes.
UNCOMMITTED_WORK_NOTICE: Final = (
    "The working tree already has uncommitted changes. An earlier attempt at this step may "
    "have stopped partway and left them. Before you change anything, run `git status` and "
    "`git diff` and compare what you find with the task file. Continue from the work that "
    "belongs to this slice: do not redo it or discard it. Leave alone any change you cannot "
    "account for. Task items already checked are done."
)


def uncommitted_work_notice(cwd: str) -> str | None:
    """``UNCOMMITTED_WORK_NOTICE`` when the tree at *cwd* is dirty, else ``None``.

    When git cannot say, the step still runs without the notice, with a WARNING: the
    notice only helps the agent, and the step's commit reports a broken checkout.
    """
    try:
        paths = dirty_paths(cwd)
    except GitEnvironmentError as exc:
        _logger.warning("implement: cannot tell whether the working tree is clean: %s", exc)
        return None
    if not paths:
        return None
    _logger.info("implement: telling the agent about uncommitted changes: %s", paths)
    return UNCOMMITTED_WORK_NOTICE


#: What a stopped implementer must do. It follows the count of unchecked items in a
#: continuation, and stands alone after a context rotation, when that count is stale.
CONTINUATION_RULES: Final = (
    "You have not finished. For each unchecked "
    "item: if its work is done, check it off; otherwise do the work, then check it off. "
    "Run the task-checker agent in the foreground, never in the background, or edit "
    "the checkboxes directly: this session never delivers a background agent's "
    "notification, so do not end your turn to wait for one. Keep going until every "
    "item is checked. Do not end your turn for any other reason. "
    f"{BLOCKED_RULES}"
)


def continuation_prompt(progress: TaskProgress) -> str:
    """The follow-up that sends a stopped implementer back to its unchecked items."""
    unfounded = ""
    if progress.unfounded:
        shown = "; ".join(progress.unfounded[:_ITEMS_NAMED])
        unfounded = (
            f"Your {BLOCKED_MARKER} line(s) name no reason that needs the Project Manager "
            f"({shown}). Remove them and do that work yourself. "
        )
    return (
        f"{unfounded}The task file(s) for this slice still have {len(progress.unchecked)} "
        f"unchecked item(s); first: {progress.preview()}. {CONTINUATION_RULES}"
    )


def unfinished_message(progress: TaskProgress, *, continued: bool) -> str:
    """The failure text for an implement step that stopped with items still unchecked.

    ``continued`` is False for a one-shot dispatch, which has no session to send back.
    """
    after = (
        f" after {MAX_STALLED_CONTINUATIONS} continuations that checked off none" if continued else ""
    )
    return (
        f"implement dispatch ended with {len(progress.unchecked)} unchecked task item(s)"
        f"{after}; "
        f"first: {progress.preview()}. Resume the run to continue; give --instructions "
        "to answer the agent."
    )


async def send_follow_up(
    dispatch: Callable[[str], Awaitable[SessionReply]], reply: SessionReply, prompt: str
) -> SessionReply:
    """Send *prompt* to the session that gave *reply*; return the two replies combined.

    A provider error carries the spend of *reply* as well as its own.
    """
    try:
        more = await dispatch(prompt)
    except ProviderError as exc:
        if exc.telemetry is not None:
            exc.telemetry = reply.telemetry.plus(exc.telemetry)
        else:
            exc.telemetry = reply.telemetry
        raise
    return SessionReply(
        text=f"{reply.text}\n\n{more.text}", telemetry=reply.telemetry.plus(more.telemetry)
    )


async def continue_until_finished(
    dispatch: Callable[[str], Awaitable[SessionReply]],
    reply: SessionReply,
    read_progress: Callable[[], TaskProgress],
) -> tuple[SessionReply, TaskProgress]:
    """Re-prompt the session through ``dispatch`` while task items remain.

    ``dispatch`` sends a prompt to the step's session and returns its reply; the dispatch
    action passes the callable that rotates the session at the context ceiling (slice 951),
    so a continuation is bounded too. Returns the combined reply.

    ``read_progress`` is blocking (cf and file reads) and runs off the event loop. The
    loop ends when nothing needs continuing, or after ``MAX_STALLED_CONTINUATIONS`` in a
    row that leave no fewer unchecked items; each round that checks something off resets
    the count. A provider error carries the spend of every round so far.
    """
    progress = await asyncio.to_thread(read_progress)
    stalled = 0
    while progress.needs_continuation and stalled < MAX_STALLED_CONTINUATIONS:
        before = progress.open_work
        _logger.warning(
            "implement: %d unchecked task item(s) after the dispatch ended; continuing "
            "the session (first: %s)",
            before,
            progress.preview(),
        )
        reply = await send_follow_up(dispatch, reply, continuation_prompt(progress))
        progress = await asyncio.to_thread(read_progress)
        stalled = stalled + 1 if progress.open_work >= before else 0
    return reply, progress
