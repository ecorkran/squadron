"""Context limits, the gauge and the step report for dispatch rotation (slice 951).

A pipeline session's context only grows, and nothing compacts it. The gauge counts each
main-agent request's context as the SDK streams it, and sets the flags the
``PostToolUse`` hook reads to stop the dispatch at a commit past the rotate line, or at
the next tool call past the ceiling (D2, D4). This module imports no SDK client.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Final, cast

from claude_agent_sdk import HookContext

from squadron.config.keys import (
    CONTEXT_CEILING_TOKENS_KEY,
    CONTEXT_ROTATE_TOKENS_KEY,
    CONTEXT_WARN_SHARE_KEY,
)
from squadron.config.manager import get_open_unit_interval_config, get_positive_int_config
from squadron.logging import get_logger
from squadron.pipeline.background_shell_guard import BASH_TOOL
from squadron.pipeline.head_stamp import read_head
from squadron.providers.errors import ProviderError

_log = get_logger("squadron.pipeline.context_ceiling")

# Rotations one step may make before it fails with ContextCeilingError (D8).
MAX_ROTATIONS = 20


class RotationCause(StrEnum):
    """Why a dispatch was stopped for rotation (D2)."""

    COMMIT = "commit"
    CEILING = "ceiling"


# The agent reads the hook's stop reason and writes the rotation summary next, so the
# reason says what is happening: a bare cause was summarized as an unexplained stop.
STOP_EXPLAINED: Final = (
    "Squadron is replacing this session with a fresh one to keep its context small. "
    "Nothing is wrong and nothing is lost: you are asked for a summary next, and the "
    "work continues from it."
)
_STOP_CAUSES: Final[dict[RotationCause, str]] = {
    RotationCause.COMMIT: "a commit landed past the rotate line",
    RotationCause.CEILING: "the context ceiling was reached",
}


@dataclass(frozen=True)
class ContextLimits:
    """The rotate line, the ceiling and the warn share for one dispatch (D9)."""

    rotate_tokens: int
    ceiling_tokens: int
    warn_share: float

    @classmethod
    def from_config(cls, cwd: str) -> ContextLimits:
        """Read the three keys for *cwd*; a rotate line above the ceiling is an error.

        Equal is valid: the ceiling then fires before the rotate line can (D9).
        """
        limits = cls(
            rotate_tokens=get_positive_int_config(CONTEXT_ROTATE_TOKENS_KEY, cwd=cwd),
            ceiling_tokens=get_positive_int_config(CONTEXT_CEILING_TOKENS_KEY, cwd=cwd),
            warn_share=get_open_unit_interval_config(CONTEXT_WARN_SHARE_KEY, cwd=cwd),
        )
        if limits.rotate_tokens > limits.ceiling_tokens:
            raise ProviderError(
                f"{CONTEXT_ROTATE_TOKENS_KEY} ({limits.rotate_tokens}) is above "
                f"{CONTEXT_CEILING_TOKENS_KEY} ({limits.ceiling_tokens}); "
                "the rotate line must not exceed the ceiling"
            )
        return limits


@dataclass
class ContextGauge:
    """Context state for the life of one pipeline session, shared with its hook (D3, D4).

    The hook is built before the session exists, so the flags live here and not on the
    session. Session state is cleared when the connection is replaced; dispatch state
    and the flags are cleared by ``begin_dispatch``.
    """

    # Session state.
    first_tokens: int | None = None
    last_tokens: int | None = None
    warn_logged: bool = False
    window: int | None = None
    head: str | None = None
    head_unreadable_logged: bool = False
    hook_input_warned: bool = False
    # The dispatch in progress.
    limits: ContextLimits | None = None
    requests: int = 0
    peak_tokens: int = 0
    tokens_sum: int = 0
    seen_message_ids: set[str] = field(default_factory=lambda: set[str]())
    # Flags the hook reads and writes.
    rotate_wanted: bool = False
    stop_requested: bool = False
    stopped: bool = False
    stop_cause: RotationCause | None = None

    def begin_dispatch(self, limits: ContextLimits | None, head: str | None) -> None:
        """Store the dispatch's limits and starting sha; zero the counters, ids and flags."""
        self.limits = limits
        self.head = head
        self.requests = 0
        self.peak_tokens = 0
        self.tokens_sum = 0
        self.seen_message_ids = set()
        self.rotate_wanted = False
        self.stop_requested = False
        self.stopped = False
        self.stop_cause = None

    def reset_connection(self) -> None:
        """Clear the session state when the connection is replaced.

        Dispatch counters are kept: the step's report still has them to absorb. The
        unreadable-HEAD flag is kept too: that WARNING is once per session, not per
        connection.
        """
        self.first_tokens = None
        self.last_tokens = None
        self.warn_logged = False
        self.window = None
        self.head = None

    def at_ceiling(self, tokens: int | None) -> bool:
        """Whether *tokens* is at or over the ceiling; ``False`` when unknown or no limits."""
        return tokens is not None and self.limits is not None and (tokens >= self.limits.ceiling_tokens)

    def _past_rotate_line(self, tokens: int) -> bool:
        return self.limits is not None and tokens > self.limits.rotate_tokens

    def _past_warn_line(self, tokens: int) -> bool:
        if self.limits is None or self.window is None:
            return False
        return tokens > self.limits.warn_share * self.window

    def observe(self, tokens: int, message_id: str | None, *, enforce: bool) -> None:
        """Count one main-agent request's context; set the rotate and stop flags (D2, D3).

        A repeated *message_id* is the same request and counts once; a ``None`` id always
        counts. With *enforce* false (summary capture) the request is counted and may
        warn, but neither flag is set.
        """
        if message_id is not None:
            if message_id in self.seen_message_ids:
                return
            self.seen_message_ids.add(message_id)
        self.requests += 1
        self.peak_tokens = max(self.peak_tokens, tokens)
        self.tokens_sum += tokens
        self.last_tokens = tokens
        if self.first_tokens is None:
            self.first_tokens = tokens
        self._warn_once(tokens)
        if not enforce:
            return
        if self.limits is None:
            raise RuntimeError("ContextGauge.observe(enforce=True) before begin_dispatch set limits")
        if self._past_rotate_line(tokens):
            self.rotate_wanted = True
        if self.at_ceiling(tokens):
            self.stop_requested = True

    def _warn_once(self, tokens: int) -> None:
        if self.warn_logged or self.limits is None or self.window is None:
            return
        if not self._past_warn_line(tokens):
            return
        self.warn_logged = True
        _log.warning(
            "dispatch: context %d tokens is past %s of the %d-token window",
            tokens,
            self.limits.warn_share,
            self.window,
        )


def note_head_unreadable(gauge: ContextGauge, cwd: str) -> None:
    """Log once per session that HEAD cannot be read, so the rotate line is inactive (D4)."""
    if gauge.head_unreadable_logged:
        return
    gauge.head_unreadable_logged = True
    _log.warning("HEAD cannot be read in %s; the rotate line is inactive", cwd)


async def read_start_head(gauge: ContextGauge, cwd: str) -> str | None:
    """HEAD at a dispatch's start, read off the event loop; an unreadable one logs once."""
    head = await asyncio.to_thread(read_head, cwd)
    if head is None:
        note_head_unreadable(gauge, cwd)
    return head


RotationHook = Callable[[Any, str | None, HookContext], Awaitable[Any]]


def rotation_hook(gauge: ContextGauge, cwd: str) -> RotationHook:
    """Build the ``PostToolUse`` hook that stops a dispatch for rotation (D4).

    The hook reads its input with ``.get`` only and raises nothing. A stop is
    ``continue_: False``, never ``client.interrupt()``, so no tool call is cut short.
    """

    async def hook(raw_input: Any, tool_use_id: str | None, context: HookContext) -> Any:
        fields = _input_fields(raw_input)
        tool_name = fields.get("tool_name")
        if tool_name is None and not gauge.hook_input_warned:
            gauge.hook_input_warned = True
            _log.warning(
                "PostToolUse hook input has no tool_name; the commit check cannot run: %.200r",
                raw_input,
            )
        head_moved = False
        if tool_name == BASH_TOOL:
            head_moved = await _refresh_head(gauge, cwd)
        if fields.get("agent_id") is not None:
            return {}  # a subagent's tool calls never stop the dispatch
        if gauge.stop_requested:
            return _stop(gauge, RotationCause.CEILING)
        if head_moved and gauge.rotate_wanted:
            return _stop(gauge, RotationCause.COMMIT)
        return {}

    return hook


def _input_fields(raw_input: object) -> dict[str, Any]:
    """The hook input as a dict; anything else is empty, so ``.get`` never raises."""
    return cast(dict[str, Any], raw_input) if isinstance(raw_input, dict) else {}


async def _refresh_head(gauge: ContextGauge, cwd: str) -> bool:
    """Read HEAD, store it on the gauge, and say whether it moved since the last sha seen."""
    head = await asyncio.to_thread(read_head, cwd)
    if head is None:
        # Unreadable is never a move. The last readable sha is kept as the baseline, so a
        # transient git failure does not hide the next commit.
        note_head_unreadable(gauge, cwd)
        return False
    moved = gauge.head is not None and head != gauge.head
    gauge.head = head
    return moved


def _stop(gauge: ContextGauge, cause: RotationCause) -> dict[str, Any]:
    gauge.stop_cause = cause
    gauge.stopped = True
    return {"continue_": False, "stopReason": f"{STOP_EXPLAINED} Cause: {_STOP_CAUSES[cause]}."}


@dataclass
class ContextReport:
    """The step's accumulator, written to step metadata as the ``context`` block.

    One per step, a local of the dispatch action. ``absorb`` takes each dispatch's
    counters off the gauge; the rotation loop counts ``rotations`` itself.
    """

    requests: int = 0
    peak_tokens: int = 0
    tokens_sum: int = 0
    rotations: int = 0
    ceiling_rotations: int = 0
    window: int | None = None
    limits: ContextLimits | None = None
    last_tokens: int | None = None
    # Step totals of the session's per-dispatch background counters; not in the block.
    background_tasks_waited: int = 0
    background_tasks_stopped: int = 0
    background_shells_running: int = 0

    def absorb(self, gauge: ContextGauge) -> None:
        """Take the gauge's counters and zero them, so absorbing twice adds nothing."""
        self.requests += gauge.requests
        self.tokens_sum += gauge.tokens_sum
        self.peak_tokens = max(self.peak_tokens, gauge.peak_tokens)
        if gauge.window is not None:
            self.window = gauge.window
        if gauge.limits is not None:
            self.limits = gauge.limits
        if gauge.last_tokens is not None:
            self.last_tokens = gauge.last_tokens
        gauge.requests = 0
        gauge.tokens_sum = 0
        gauge.peak_tokens = 0

    def add_background(self, waited: int, stopped: int, shells: int) -> None:
        """Add one call's background counters to the step totals."""
        self.background_tasks_waited += waited
        self.background_tasks_stopped += stopped
        self.background_shells_running += shells

    def to_dict(self) -> dict[str, int | None]:
        """The metadata block (design § Step metadata). Never raises."""
        limits, window = self.limits, self.window
        warn_tokens = (
            int(limits.warn_share * window) if limits is not None and window is not None else None
        )
        return {
            "window_tokens": window,
            "rotate_tokens": limits.rotate_tokens if limits is not None else None,
            "ceiling_tokens": limits.ceiling_tokens if limits is not None else None,
            "warn_tokens": warn_tokens,
            "requests": self.requests,
            "peak_tokens": self.peak_tokens,
            "mean_tokens": self.tokens_sum // self.requests if self.requests else None,
            "last_tokens": self.last_tokens,
            "rotations": self.rotations,
            "ceiling_rotations": self.ceiling_rotations,
        }


def stamp_context(metadata: dict[str, Any], report: ContextReport) -> None:
    """Write the step's ``context`` block into *metadata*."""
    metadata["context"] = report.to_dict()
