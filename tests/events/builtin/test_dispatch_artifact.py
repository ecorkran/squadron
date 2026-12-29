"""Initiative-scoped (``plan``, no slice) dispatch post-condition: the
architecture document must have been written this run."""

from __future__ import annotations

import dataclasses
import logging
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from squadron.events import EventType
from squadron.events.builtin.dispatch_artifact import (
    _check_dispatch_artifact_written,  # pyright: ignore[reportPrivateUsage]
    _dispatch_artifact_post_condition_error,  # pyright: ignore[reportPrivateUsage]
)
from squadron.events.contexts import PostActionContext
from squadron.events.dispatcher import (  # pyright: ignore[reportPrivateUsage]
    OutcomeErrorKind,
    _run_binding,
)
from squadron.events.manifest import Binding
from squadron.integrations.context_forge import ContextForgeError
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    AGENT_TEXT_KEY,
    FAILURE_KIND_KEY,
    FailureKind,
)
from squadron.pipeline.models import ActionResult
from squadron.pipeline.steps.phase import ArtifactKind

_ARCH = Path("project-documents/user/architecture/100-arch.tally-core.md")


def _check(cwd: Path, started: datetime) -> str | None:
    failure = _dispatch_artifact_post_condition_error(
        kind=ArtifactKind.DESIGN,
        slice_param=None,
        plan_param="100",
        cf_client=MagicMock(),
        cwd=str(cwd),
        run_started_at=started,
        run_state_error=None,
    )
    return None if failure is None else failure.message


def _write_arch(cwd: Path, mtime: datetime) -> None:
    path = cwd / _ARCH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\ndocType: architecture\n---\n\n# Architecture\n")
    os.utime(path, (mtime.timestamp(), mtime.timestamp()))


def test_arch_doc_written_this_run_passes(tmp_path: Path) -> None:
    started = datetime.now(tz=UTC) - timedelta(minutes=1)
    _write_arch(tmp_path, datetime.now(tz=UTC))
    assert _check(tmp_path, started) is None


def test_stale_arch_doc_fails(tmp_path: Path) -> None:
    started = datetime.now(tz=UTC)
    _write_arch(tmp_path, started - timedelta(hours=1))
    error = _check(tmp_path, started)
    assert error is not None
    assert "initiative 100" in error


def test_missing_arch_doc_fails(tmp_path: Path) -> None:
    error = _check(tmp_path, datetime.now(tz=UTC))
    assert error is not None
    assert "100-arch.*.md" in error


# --- ContextForgeError is a one-line failure (slice 945 D5, #202) ---

_CF_MESSAGE = "No slice plan configured. Set one with: cf set slicePlan <path>"


def _cf_failing_context(response: str = "done") -> PostActionContext:
    cf_client = MagicMock()
    cf_client.list_slices.side_effect = ContextForgeError(_CF_MESSAGE)
    return PostActionContext(
        event=EventType.POST_ACTION,
        cwd=".",
        params={"slice": "127"},
        action_type="dispatch",
        result=ActionResult(success=True, action_type="dispatch", outputs={"response": response}),
        run_id="run-1",
        run_started_at=datetime.now(tz=UTC),
        run_state_error=None,
        step_name="design",
        step_type="design",
        expected_artifact_kind=ArtifactKind.DESIGN,
        iteration=0,
        cf_client=cf_client,
    )


async def test_cf_error_is_a_failed_outcome_with_the_cf_text_and_no_traceback(
    caplog: pytest.LogCaptureFixture,
) -> None:
    binding = Binding(
        event=EventType.POST_ACTION,
        action="squadron.dispatch-artifact",
        params={},
        source="built-in",
    )

    with caplog.at_level(logging.WARNING):
        outcome = await _run_binding(binding, _cf_failing_context(), 5)

    assert outcome.error_kind is OutcomeErrorKind.NONE
    assert outcome.result is not None
    assert outcome.result.success is False
    assert outcome.result.error is not None
    assert _CF_MESSAGE in outcome.result.error
    assert outcome.result.metadata["failure_kind"] == FailureKind.ARTIFACT_MISSING.value
    errors = [r for r in caplog.records if r.levelno == logging.ERROR]
    assert any(_CF_MESSAGE in r.getMessage() for r in errors)
    assert all(r.exc_info is None for r in errors)


# --- no artifact plus some text is an agent waiting for an answer (#249, #406) ---

_QUESTION_BINDING = Binding(
    event=EventType.POST_ACTION,
    action="squadron.dispatch-artifact",
    params={},
    source="built-in",
)


def _no_artifact_context(response: str, monkeypatch: pytest.MonkeyPatch) -> PostActionContext:
    """A design dispatch whose expected file was never written."""
    monkeypatch.setattr(
        "squadron.events.builtin.dispatch_artifact.dispatch_artifact_paths",
        lambda *_args: ["never-written.md"],
    )
    return dataclasses.replace(_cf_failing_context(response), cf_client=MagicMock())


@pytest.mark.parametrize(
    "response",
    [
        "Two options.\n\nWhich option do you want?",
        # The #406 run: the question is followed by another sentence on the same line.
        "Which do you want? Once you decide, I'll record it in D5 and write the task file.",
        # Punctuation decides nothing: a statement with no artifact waits on a person too.
        "I wrote nothing. Why? Unknown.",
        "The design has a gap in D5, so I stopped.",
    ],
)
async def test_no_artifact_and_some_agent_text_is_an_agent_question(
    response: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    outcome = await _run_binding(_QUESTION_BINDING, _no_artifact_context(response, monkeypatch), 5)

    assert outcome.result is not None
    assert outcome.result.success is False
    assert outcome.result.metadata[FAILURE_KIND_KEY] == FailureKind.AGENT_QUESTION.value
    assert outcome.result.metadata[AGENT_QUESTION_KEY] == " ".join(response.split())
    assert outcome.result.metadata[AGENT_REPLY_KEY] == response


async def test_a_long_agent_question_keeps_the_whole_reply_beside_its_tail(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """amoeba#49: the 400-character tail can cut off the options the question asks about."""
    response = "Option A: " + "a" * 600 + "\nOption B: " + "b" * 600 + "\nWhich one?"

    outcome = await _run_binding(_QUESTION_BINDING, _no_artifact_context(response, monkeypatch), 5)

    assert outcome.result is not None
    assert "Option A" not in str(outcome.result.metadata[AGENT_QUESTION_KEY])
    assert outcome.result.metadata[AGENT_REPLY_KEY] == response


@pytest.mark.parametrize("response", ["", "  \n"])
async def test_no_artifact_and_no_agent_text_is_artifact_missing(
    response: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    outcome = await _run_binding(_QUESTION_BINDING, _no_artifact_context(response, monkeypatch), 5)

    assert outcome.result is not None
    assert outcome.result.metadata[FAILURE_KIND_KEY] == FailureKind.ARTIFACT_MISSING.value
    assert AGENT_QUESTION_KEY not in outcome.result.metadata


async def test_a_cf_error_fails_whatever_the_agent_said() -> None:
    """The check itself could not run: that is an error, not an agent waiting (#406)."""
    response = "Which option do you want?"

    outcome = await _run_binding(_QUESTION_BINDING, _cf_failing_context(response), 5)

    assert outcome.result is not None
    assert outcome.result.metadata[FAILURE_KIND_KEY] == FailureKind.ARTIFACT_MISSING.value
    assert AGENT_QUESTION_KEY not in outcome.result.metadata
    assert outcome.result.metadata[AGENT_TEXT_KEY] == response


# --- a step with no artifact is not judged by its text; its task file decides (#406) ---


@pytest.mark.parametrize("step_type", ["implement", "dispatch"])
async def test_a_step_without_an_artifact_that_ends_on_a_question_succeeds(step_type: str) -> None:
    context = PostActionContext(
        event=EventType.POST_ACTION,
        cwd=".",
        params={"slice": "127"},
        action_type="dispatch",
        result=ActionResult(
            success=True,
            action_type="dispatch",
            outputs={"response": "All tasks done. Want me to open the PR?"},
        ),
        run_id="run-1",
        run_started_at=None,
        run_state_error=None,
        step_name=step_type,
        step_type=step_type,
        expected_artifact_kind=None,
        iteration=0,
        cf_client=MagicMock(),
    )

    outcome = await _run_binding(_QUESTION_BINDING, context, 5)

    assert outcome.result is not None
    assert outcome.result.success is True


# --- an artifact written with frontmatter that no longer parses fails the dispatch (#385) ---

_VALID_ARCH = "---\ndocType: architecture\nstatus: in_progress\n---\n\n# Architecture\n"
# What a revise round left behind in amoeba's 261 task file: the closing fence dropped.
_UNCLOSED_ARCH = "---\ndocType: architecture\nrevision_number: 1\n\n# Architecture\n"


def _plan_context(cwd: Path) -> PostActionContext:
    return PostActionContext(
        event=EventType.POST_ACTION,
        cwd=str(cwd),
        params={"plan": "100"},
        action_type="dispatch",
        result=ActionResult(success=True, action_type="dispatch", outputs={"response": "Revised."}),
        run_id="run-1",
        run_started_at=datetime.now(tz=UTC) - timedelta(minutes=1),
        run_state_error=None,
        step_name="design",
        step_type="design",
        expected_artifact_kind=ArtifactKind.DESIGN,
        iteration=1,
        cf_client=MagicMock(),
    )


def _write_arch_text(cwd: Path, text: str) -> None:
    path = cwd / _ARCH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


async def test_an_artifact_whose_frontmatter_is_not_closed_fails_the_dispatch(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _write_arch_text(tmp_path, _UNCLOSED_ARCH)

    with caplog.at_level(logging.WARNING):
        outcome = await _run_binding(_QUESTION_BINDING, _plan_context(tmp_path), 5)

    assert outcome.result is not None
    assert outcome.result.success is False
    assert outcome.result.metadata[FAILURE_KIND_KEY] == FailureKind.ARTIFACT_INVALID.value
    assert str(_ARCH) in (outcome.result.error or "")
    assert "frontmatter" in (outcome.result.error or "")
    assert any("dispatch post-condition" in r.getMessage() for r in caplog.records)


async def test_invalid_yaml_in_the_frontmatter_is_reported_with_the_parsers_error(
    tmp_path: Path,
) -> None:
    """An unquoted ` #` starts a comment, so the folded line after it no longer parses (#442)."""
    _write_arch_text(
        tmp_path,
        "---\ndocType: architecture\nprojectState: released; #424 fixed. 389 shipped the\n"
        "  keep-or-drop judge\n---\n\n# Architecture\n",
    )

    outcome = await _run_binding(_QUESTION_BINDING, _plan_context(tmp_path), 5)

    assert outcome.result is not None
    assert outcome.result.metadata[FAILURE_KIND_KEY] == FailureKind.ARTIFACT_INVALID.value
    error = outcome.result.error or ""
    assert "not valid YAML" in error
    assert f'"{_ARCH}", line 4' in error


def test_every_file_written_this_run_is_checked(tmp_path: Path) -> None:
    """A split task breakdown's second part is held to the same rule as its first (#442)."""
    names = ["100-tasks.a-1.md", "100-tasks.a-2.md"]
    (tmp_path / names[0]).write_text(_VALID_ARCH)
    (tmp_path / names[1]).write_text(_UNCLOSED_ARCH)

    failure = _check_dispatch_artifact_written(
        kind=ArtifactKind.TASKS,
        scope="slice 100",
        paths=names,
        cwd=str(tmp_path),
        run_started_at=datetime.now(tz=UTC) - timedelta(minutes=1),
    )

    assert failure is not None
    assert failure.kind is FailureKind.ARTIFACT_INVALID
    assert names[1] in failure.message


async def test_an_artifact_with_readable_frontmatter_passes(tmp_path: Path) -> None:
    _write_arch_text(tmp_path, _VALID_ARCH)

    outcome = await _run_binding(_QUESTION_BINDING, _plan_context(tmp_path), 5)

    assert outcome.result is not None
    assert outcome.result.success is True
