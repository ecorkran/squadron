"""Rotation instructions and prompt, and the rotation loop (slice 951 D5, D6).

When a dispatch is stopped for rotation, the session is asked for a summary, replaced by a
fresh one seeded with it, and the same step continues there. This module builds what is
asked of the old session and what is sent to the new one.
"""

from __future__ import annotations

from collections.abc import Awaitable
from dataclasses import dataclass, field
from typing import Final, Protocol

from squadron.config.keys import COMPACT_TEMPLATE_KEY, CONTEXT_CEILING_TOKENS_KEY
from squadron.config.manager import get_typed_config
from squadron.core.usage import RunTelemetry
from squadron.logging import get_logger
from squadron.pipeline.context_ceiling import MAX_ROTATIONS, RotationCause
from squadron.pipeline.context_report import ContextReport
from squadron.pipeline.sdk_session import SDKExecutionSession, SeedSource
from squadron.pipeline.sdk_turns import SessionReply
from squadron.pipeline.summary_render import (
    configured_instructions,
    resolve_template_instructions,
)
from squadron.providers.errors import ContextCeilingError, ProviderError

_log = get_logger("squadron.pipeline.context_rotation")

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

    ``compact.instructions``, when set, is used in place of the template (issue #403).
    The template named by ``compact.template`` is rendered with the step's *params*; a
    user template of that name is used as it is everywhere else. Its ``suffix`` is not
    sent: it tells the reader to wait, and the fresh session must continue.

    Raises:
        ProviderError: The template cannot be found.
    """
    literal = configured_instructions(cwd=cwd, params=params)
    if literal is not None:
        return f"{literal}\n\n{ROTATION_KEEP}"
    name = get_typed_config(COMPACT_TEMPLATE_KEY, str, cwd=cwd)
    try:
        rendered = resolve_template_instructions(name, cwd=cwd, params=params)
    except FileNotFoundError as exc:
        raise ProviderError(
            f"{COMPACT_TEMPLATE_KEY} names a compaction template that does not exist: {name!r}"
        ) from exc
    return f"{rendered}\n\n{ROTATION_KEEP}"


def rotation_prompt(step_prompt: str, after_rotation: str | None) -> str:
    """The turn sent to a rotated session: the notice, the step prompt, then *after_rotation*.

    The interrupted prompt itself is never resent: what it said about the work (an
    unchecked-items count, the next item) was read before the rotation and is stale
    after it. *after_rotation* is the part of it that still holds, such as the
    continuation's rules, which are not in the task file. Every rotation of a dispatch
    sends the same turn, so the sixth is no larger than the first.
    """
    parts = [ROTATION_NOTICE, step_prompt]
    if after_rotation is not None:
        parts.append(after_rotation)
    return "\n\n".join(parts)


@dataclass
class _RotationTotals:
    """What the loop has gathered so far: reply text and spend, captures included."""

    parts: list[str] = field(default_factory=list[str])
    telemetry: RunTelemetry = field(default_factory=RunTelemetry)
    # Whether any call has returned yet; before that there is no spend to fold into an error.
    has_spend: bool = False

    def add_dispatch(self, reply: SessionReply) -> None:
        """A dispatch's text (when it has any) and spend."""
        if reply.text:
            self.parts.append(reply.text)
        self.telemetry = self.telemetry.plus(reply.telemetry)
        self.has_spend = True

    def add_capture(self, reply: SessionReply) -> None:
        """A summary capture's spend only: its text is agent state, not the step's reply."""
        self.telemetry = self.telemetry.plus(reply.telemetry)
        self.has_spend = True

    def reply(self) -> SessionReply:
        return SessionReply(text="\n\n".join(self.parts), telemetry=self.telemetry)

    def charge(self, exc: ProviderError) -> None:
        """Fold the spend so far into *exc*, as ``continue_until_finished`` does.

        An error with no telemetry of its own, before any call has returned, stays without
        any: there is nothing to record, and an empty record would read as a drained turn.
        """
        if exc.telemetry is not None:
            exc.telemetry = self.telemetry.plus(exc.telemetry)
        elif self.has_spend:
            exc.telemetry = self.telemetry


class CeilingDispatch(Protocol):
    """``dispatch_within_ceiling`` bound to a step: send a prompt through the rotation loop."""

    def __call__(
        self, prompt: str, *, after_rotation: str | None = None
    ) -> Awaitable[SessionReply]: ...


async def dispatch_within_ceiling(
    session: SDKExecutionSession,
    prompt: str,
    *,
    step_prompt: str,
    instructions: str,
    model_id: str,
    report: ContextReport,
    after_rotation: str | None = None,
) -> SessionReply:
    """Send *prompt*, rotating the session each time a dispatch is stopped for context (D2).

    A stopped dispatch is followed by a summary capture, a fresh session seeded with it,
    and the step's prompt again, then *after_rotation* (D5, D6). The reply's text is the
    dispatches' own: the summary is never part of it. Spend, captures included, rides any
    ``ProviderError`` that leaves the loop. The session's background counters are set to the step totals
    before the loop returns or raises.

    Raises:
        ContextCeilingError: A rotation cannot help (D8), or the summary came back blank.
        ProviderError: The reconnect or model switch failed, or a dispatch did.
    """
    totals = _RotationTotals()
    try:
        current = prompt
        while True:
            reply = await _dispatch_once(session, current, report)
            totals.add_dispatch(reply)
            if not reply.ceiling_reached:
                return totals.reply()
            cause = _check_rotation_allowed(session, report)
            _log_rotation(session, report, cause)
            summary_text = await _capture_summary(session, instructions, report, totals)
            await _reseed(session, summary_text, model_id)
            report.rotations += 1
            if cause is RotationCause.CEILING:
                report.ceiling_rotations += 1
            current = rotation_prompt(step_prompt, after_rotation)
    except ProviderError as exc:
        totals.charge(exc)
        raise
    finally:
        session.background_tasks_waited = report.background_tasks_waited
        session.background_tasks_stopped = report.background_tasks_stopped
        session.background_shells_running = report.background_shells_running


async def _dispatch_once(
    session: SDKExecutionSession, prompt: str, report: ContextReport
) -> SessionReply:
    """One dispatch; its gauge counters and background counters go to the report."""
    try:
        reply = await session.dispatch(prompt)
    finally:
        report.absorb(session.context_gauge)
    _note_background(session, report)
    return reply


def _note_background(session: SDKExecutionSession, report: ContextReport) -> None:
    report.add_background(
        session.background_tasks_waited,
        session.background_tasks_stopped,
        session.background_shells_running,
    )


def _check_rotation_allowed(session: SDKExecutionSession, report: ContextReport) -> RotationCause:
    """Note why the dispatch stopped, and refuse a rotation that cannot help (D8).

    Read before anything resets the gauge: ``stop_cause`` is unset when the pre-check
    returned without a query, which is a ceiling stop.
    """
    gauge = session.context_gauge
    limits = gauge.limits
    if limits is None:
        raise RuntimeError("a dispatch reported ceiling_reached without limits on the gauge")
    cause = gauge.stop_cause or RotationCause.CEILING
    if gauge.first_tokens is not None and gauge.at_ceiling(gauge.first_tokens):
        raise ContextCeilingError(
            f"the session's first request already carried {gauge.first_tokens} tokens, at or "
            f"over {CONTEXT_CEILING_TOKENS_KEY} ({limits.ceiling_tokens}); rotating cannot "
            "make the prompt fit under it"
        )
    if report.rotations == MAX_ROTATIONS:
        raise ContextCeilingError(
            f"the step has rotated its session {MAX_ROTATIONS} times and is still reaching "
            f"the context line; stopping (ceiling {CONTEXT_CEILING_TOKENS_KEY} = "
            f"{limits.ceiling_tokens})"
        )
    return cause


def _log_rotation(session: SDKExecutionSession, report: ContextReport, cause: RotationCause) -> None:
    gauge = session.context_gauge
    limits = gauge.limits
    assert limits is not None  # _check_rotation_allowed
    rotation = report.rotations + 1
    if cause is RotationCause.COMMIT:
        _log.info(
            "dispatch: context %s tokens is past the rotate line (%d) and a commit landed; "
            "rotating the session (rotation %d)",
            gauge.last_tokens,
            limits.rotate_tokens,
            rotation,
        )
        return
    _log.warning(
        "dispatch: context %s tokens reached the ceiling (%d) with no commit since the "
        "rotate line; rotating the session (rotation %d)",
        gauge.last_tokens,
        limits.ceiling_tokens,
        rotation,
    )


async def _capture_summary(
    session: SDKExecutionSession,
    instructions: str,
    report: ContextReport,
    totals: _RotationTotals,
) -> str:
    """Ask the old session for its summary; a blank one raises, so nothing is seeded (D5)."""
    try:
        summary = await session.capture_summary(instructions)
    finally:
        report.absorb(session.context_gauge)
    _note_background(session, report)
    totals.add_capture(summary)
    if not summary.text.strip():
        raise ContextCeilingError("the rotation summary came back empty; the session is not reseeded")
    return summary.text


async def _reseed(session: SDKExecutionSession, summary_text: str, model_id: str) -> None:
    """Replace the session with a fresh one seeded with the summary, on the step's model."""
    try:
        await session.seed_context(summary_text, SeedSource.COMPACT)
        await session.set_model(model_id)
    except ProviderError:
        raise
    # The SDK raises a bare Exception for a timed-out control request during the
    # reconnect, not only ClaudeSDKError; the step must fail through its result.
    except Exception as exc:  # noqa: BLE001
        _log.exception("rotation: could not reseed the session")
        raise ProviderError(f"rotation could not reseed the session: {exc}") from exc
