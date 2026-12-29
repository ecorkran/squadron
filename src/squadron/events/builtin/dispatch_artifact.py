"""squadron.dispatch-artifact — POST_ACTION check that a phase-step dispatch
wrote its expected artifact this run.

Also decides the follow-up a phase step gets before that check can pause the run on
its text, or fail it on unreadable frontmatter (``artifact_reprompt``, audit 2026-12-22
F12 and #442); the dispatch action sends it.

Migrated from squadron.pipeline.executor (slice 909), unchanged in
behavior. The "dispatch post-condition" log prefix is asserted by existing
tests and must survive.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Final

from squadron.documents.frontmatter import frontmatter_problem
from squadron.events import EventType, register_event_action
from squadron.events.builtin.artifact_paths import dispatch_artifact_paths, dispatch_scope
from squadron.events.contexts import EventContext, PostActionContext
from squadron.integrations.context_forge import ContextForgeError
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.dispatch import SKIPPED_KEY
from squadron.pipeline.commit_plan import PLAN_PARAM, SLICE_PARAM
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    AGENT_TEXT_KEY,
    FAILURE_KIND_KEY,
    FailureKind,
)
from squadron.pipeline.models import ActionResult, ValidationError
from squadron.pipeline.steps.phase import ArtifactKind
from squadron.pipeline.text_tail import tail_text
from squadron.pr.tasks import block_reasons_sentence
from squadron.review.persistence import CfClientProtocol

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _PostConditionFailure:
    """Why the post-condition failed.

    ``kind`` is ``ARTIFACT_MISSING`` when the check ran and the agent wrote nothing, and
    None when the check itself could not run (a Context Forge error, an unreadable path).
    """

    message: str
    kind: FailureKind | None = None


def _fail(msg: str, kind: FailureKind | None = None) -> _PostConditionFailure:
    _logger.warning("dispatch post-condition: %s", msg)
    return _PostConditionFailure(msg, kind)


def _frontmatter_failure(
    kind: ArtifactKind, rel_path: str, full_path: Path
) -> _PostConditionFailure | None:
    """The failure when the artifact just written has no readable frontmatter block (#385).

    A producer that rewrites a document can drop the closing ``---``. Everything that reads
    the document afterwards (the stamps, ``cf``, the next round) depends on that block, so
    the dispatch fails here and the damaged file is not committed or reviewed.
    """
    try:
        problem = frontmatter_problem(full_path.read_text(encoding="utf-8"), rel_path)
    except (OSError, UnicodeDecodeError) as exc:
        return _fail(f"could not read {kind.value} artifact at {rel_path}: {exc}")
    if problem is None:
        return None
    return _fail(
        f"{kind.value} artifact at {rel_path} has no readable YAML frontmatter: {problem}",
        FailureKind.ARTIFACT_INVALID,
    )


def _resolve_paths(
    kind: ArtifactKind, scope: str, resolve: Callable[[], list[str]]
) -> list[str] | _PostConditionFailure:
    """Run *resolve*; the paths, or the failure (logged at WARNING, or ERROR for a cf error)."""
    try:
        paths = resolve()
    except ContextForgeError as exc:
        # Expected, named failure (D5, #202): the cf message already says what to fix, so
        # it is the whole error: logged at ERROR without a traceback.
        _logger.error("dispatch post-condition: %s", exc)
        return _PostConditionFailure(str(exc))
    except (ValueError, TypeError, FileNotFoundError) as exc:
        return _fail(f"could not resolve expected {kind.value} artifact path for {scope}: {exc}")
    if not paths:
        return _fail(
            f"agent wrote no {kind.value} artifact for {scope} "
            f"(Context Forge lists no {kind.value} files for it)",
            FailureKind.ARTIFACT_MISSING,
        )
    return paths


def _check_dispatch_artifact_written(
    *,
    kind: ArtifactKind,
    scope: str,
    paths: list[str],
    cwd: str,
    run_started_at: datetime,
) -> _PostConditionFailure | None:
    """Verify at least one of *paths* was written this run, and that the frontmatter of
    each one written still parses.

    Returns None if the post-condition is satisfied, else the failure. Every failure
    mode fails closed and is logged at WARNING — never a silent pass.
    """

    base_dir = Path(cwd) if cwd else Path(".")
    written = False
    for rel_path in paths:
        full_path = base_dir / rel_path
        try:
            if not full_path.exists():
                continue
            mtime = datetime.fromtimestamp(full_path.stat().st_mtime, tz=UTC)
        except OSError as exc:
            return _fail(f"could not verify {kind.value} artifact at {rel_path}: {exc}")
        if mtime >= run_started_at:
            written = True
            if (failure := _frontmatter_failure(kind, rel_path, full_path)) is not None:
                return failure

    if written:
        return None
    return _fail(
        f"phase dispatch completed but no {kind.value} artifact was written "
        f"for {scope} (expected one of: {', '.join(paths)})",
        FailureKind.ARTIFACT_MISSING,
    )


def _dispatch_artifact_post_condition_error(
    *,
    kind: ArtifactKind,
    slice_param: object,
    plan_param: object,
    cf_client: CfClientProtocol,
    cwd: str,
    run_started_at: datetime | None,
    run_state_error: str | None,
) -> _PostConditionFailure | None:
    """Resolve the dispatch artifact post-condition for one dispatch action.

    Returns None if satisfied, else the failure message. Every branch fails
    closed and is logged at WARNING, or ERROR for a Context Forge error (see the
    helpers it calls).
    """
    if run_state_error is not None:
        return _PostConditionFailure(run_state_error)
    if run_started_at is None:
        # Only reachable if a future caller sets expected_kind without also
        # resolving run_started_at/run_state_error — guards the invariant.
        return _fail("run start time unavailable")
    try:
        scope = dispatch_scope(slice_param, plan_param).label
    except ValueError as exc:
        return _fail(f"could not resolve expected {kind.value} artifact path: {exc}")
    paths = _resolve_paths(
        kind, scope, lambda: dispatch_artifact_paths(kind, slice_param, plan_param, cf_client, cwd)
    )
    if isinstance(paths, _PostConditionFailure):
        return paths
    return _check_dispatch_artifact_written(
        kind=kind, scope=scope, paths=paths, cwd=cwd, run_started_at=run_started_at
    )


class ArtifactDefect(StrEnum):
    """What a phase step's session is sent back to put right."""

    MISSING = "wrote no artifact"
    UNREADABLE_FRONTMATTER = "wrote frontmatter that does not parse"


@dataclass(frozen=True)
class ArtifactReprompt:
    """A follow-up for the step's session, and the defect it is about."""

    defect: ArtifactDefect
    prompt: str


#: Follow-up turns a phase step gets for each ``ArtifactDefect`` before the
#: post-condition judges it: a missing artifact then pauses the run on the agent's final
#: text, unreadable frontmatter fails it. An implement step is held to its task file
#: instead (#293).
MAX_ARTIFACT_REPROMPTS: Final = 1


def _written_since(paths: list[str], cwd: str, since: datetime) -> list[str]:
    """Those of *paths* modified at or after *since*, to the whole second."""
    floor = since.replace(microsecond=0)
    base_dir = Path(cwd) if cwd else Path(".")
    written: list[str] = []
    for rel_path in paths:
        full_path = base_dir / rel_path
        if full_path.is_file() and datetime.fromtimestamp(full_path.stat().st_mtime, tz=UTC) >= floor:
            written.append(rel_path)
    return written


def _frontmatter_reprompt(written: list[str], cwd: str) -> ArtifactReprompt | None:
    """The follow-up naming each of *written* whose frontmatter does not parse (#442)."""
    problems: list[str] = []
    for rel_path in written:
        problem = frontmatter_problem((Path(cwd) / rel_path).read_text(encoding="utf-8"), rel_path)
        if problem is not None:
            problems.append(f"{rel_path}: {problem}")
    if not problems:
        return None
    listing = "\n\n".join(problems)
    return ArtifactReprompt(
        ArtifactDefect.UNREADABLE_FRONTMATTER,
        f"The YAML frontmatter you wrote cannot be read:\n\n{listing}\n\n"
        "Correct the frontmatter and change nothing else in the document. Quote a value "
        "that holds ` #` or `: `.",
    )


def artifact_reprompt(
    *,
    kind: ArtifactKind,
    slice_param: object,
    plan_param: object,
    cf_client: CfClientProtocol,
    cwd: str,
    dispatch_began: datetime,
    in_loop: bool,
) -> ArtifactReprompt | None:
    """The follow-up for a dispatch that wrote no *kind* artifact, or one whose
    frontmatter does not parse; None when it needs none.

    None when the files cannot be resolved or read: the post-condition reports that error
    itself. A round of a loop that
    left an existing document alone is not sent back either, because the document may
    have been written earlier in the run, which the post-condition accepts.
    """
    try:
        scope = dispatch_scope(slice_param, plan_param).label
        paths = dispatch_artifact_paths(kind, slice_param, plan_param, cf_client, cwd)
        if written := _written_since(paths, cwd, dispatch_began):
            return _frontmatter_reprompt(written, cwd)
        untouched = any((Path(cwd) / path).is_file() for path in paths)
    except (ContextForgeError, ValueError, TypeError, OSError) as exc:
        # Not swallowed: the post-condition resolves the same paths when the action
        # ends and fails the step with this error. Only the follow-up is skipped.
        _logger.warning("dispatch artifact follow-up skipped: %s", exc)
        return None
    if untouched and in_loop:
        return None
    return ArtifactReprompt(
        ArtifactDefect.MISSING,
        f"You wrote no {kind.value} file for {scope}. Decide the open point yourself and "
        "write the file. End on a question only when going on needs "
        f"{block_reasons_sentence()}; say which.",
    )


def _failure_metadata(failure: _PostConditionFailure, response: str) -> dict[str, object]:
    """The failure's kind and the agent's final text.

    An agent that wrote no artifact but said something is waiting for an answer, not
    broken (#249), whatever its punctuation (#406): the run pauses and its final text is
    the question. A session step has already been sent back ``MAX_ARTIFACT_REPROMPTS``
    time(s) by then. No text at all, or a check that could not run, fails the run.
    """
    final_text = tail_text(response)
    if failure.kind is FailureKind.ARTIFACT_MISSING and response.strip():
        return {
            FAILURE_KIND_KEY: FailureKind.AGENT_QUESTION.value,
            AGENT_QUESTION_KEY: final_text,
            AGENT_REPLY_KEY: response,
        }
    return {FAILURE_KIND_KEY: FailureKind.ARTIFACT_MISSING.value, AGENT_TEXT_KEY: final_text}


class DispatchArtifactAction:
    """POST_ACTION event action: fail a dispatch that wrote no artifact."""

    name = "squadron.dispatch-artifact"
    events = frozenset({EventType.POST_ACTION})

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        return []

    async def execute(self, context: EventContext) -> ActionResult:
        assert isinstance(context, PostActionContext)

        if (
            context.action_type != ActionType.DISPATCH
            or not context.result.success
            # A step that kept its existing artifact wrote nothing this run, by design.
            or context.result.outputs.get(SKIPPED_KEY)
        ):
            return ActionResult(success=True, action_type=self.name, outputs={})
        if context.expected_artifact_kind is None:
            # No artifact to miss. An implement step is held to its task file by the
            # dispatch itself (#293, #406); nothing is read from the agent's text here.
            return ActionResult(success=True, action_type=self.name, outputs={})

        failure = _dispatch_artifact_post_condition_error(
            kind=context.expected_artifact_kind,
            slice_param=context.params.get(SLICE_PARAM),
            plan_param=context.params.get(PLAN_PARAM),
            cf_client=context.cf_client,
            cwd=context.cwd,
            run_started_at=context.run_started_at,
            run_state_error=context.run_state_error,
        )
        if failure is not None and failure.kind is FailureKind.ARTIFACT_INVALID:
            return ActionResult(
                success=False,
                action_type=self.name,
                outputs={},
                error=failure.message,
                metadata={FAILURE_KIND_KEY: failure.kind.value},
            )
        if failure is not None:
            # The agent's last words say why no artifact exists (D7). Appended
            # here, once, so every such failure carries it.
            response = str(context.result.outputs.get("response", ""))
            return ActionResult(
                success=False,
                action_type=self.name,
                outputs={},
                error=f'{failure.message}; agent\'s final text: "{tail_text(response)}"',
                metadata=_failure_metadata(failure, response),
            )
        return ActionResult(success=True, action_type=self.name, outputs={})


register_event_action(DispatchArtifactAction())
