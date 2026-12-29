"""The ``feedback: review`` prompt of a one-shot revise that cannot read files (268 D4)."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.core.models import Message
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.findings_block import REVISE_GUIDANCE
from squadron.pipeline.actions.review_fold import fold_review_parts
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.actions.revise_context import LEAD_IN
from squadron.pipeline.loop_resolve import resolve_step
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.providers.base import ProviderCapabilities
from tests.pipeline.actions.dispatch_helpers import DISPATCH_MODULE as _P
from tests.pipeline.actions.dispatch_helpers import (
    make_context,
    make_registry,
    openrouter_profile,
)
from tests.pipeline.actions.test_dispatch_session import (
    _make_session,  # pyright: ignore[reportPrivateUsage]
)
from tests.pipeline.conftest import below_step_notice

_DESIGN = "docs/design.md"
_ARCH = "docs/arch.md"
_PLAN = "docs/plan.md"
_PARTS = ["docs/tasks-1.md", "docs/tasks-2.md"]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / "docs").mkdir()
    for path in (_DESIGN, _ARCH, _PLAN, *_PARTS):
        (tmp_path / path).write_text(f"BODY OF {path}\n")
    return tmp_path


def _review(input_file: str | None = _DESIGN, context_files: list[str] | None = None) -> ActionResult:
    outputs: dict[str, object] = {ReviewOutputKey.RESPONSE: "r", ReviewOutputKey.REVIEW_FILE: "r.md"}
    if input_file is not None:
        outputs[ReviewOutputKey.INPUT_FILE] = input_file
    if context_files is not None:
        outputs[ReviewOutputKey.CONTEXT_FILES] = context_files
    return ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs=outputs,
        verdict="CONCERNS",
        findings=[{"severity": "concern", "summary": "Fix it"}],
    )


def _context(
    project: Path, review: ActionResult, params: dict[str, object] | None = None
) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve.return_value = ("some-model", "openrouter")
    resolver.resolve_full.return_value = ResolvedModel("some-model", "openrouter")
    return make_context(
        params=params or {"feedback": "review"},
        prior_outputs={"review-0": review},
        resolver=resolver,
        cwd=str(project),
    )


async def _send(context: ActionContext, *, can_read_files: bool) -> tuple[ActionResult, list[str]]:
    """Run a one-shot dispatch; return its result and every prompt the agent received."""
    sent: list[str] = []

    async def _handle(message: Message) -> AsyncIterator[Message]:
        sent.append(message.content)
        yield Message(sender="bot", recipients=["pipeline"], content="done")

    agent = AsyncMock()
    agent.handle_message = _handle
    provider = SimpleNamespace(capabilities=ProviderCapabilities(can_read_files=can_read_files))
    with (
        patch(f"{_P}.get_registry", return_value=make_registry(agent)),
        patch(f"{_P}.get_profile", return_value=openrouter_profile()),
        patch(f"{_P}.ensure_provider_loaded"),
        patch(f"{_P}.get_provider", return_value=provider),
    ):
        result = await DispatchAction().execute(context)
    return result, sent


def _plain_prompt(context: ActionContext) -> str:
    """The prompt the session route sends: no embedding."""
    return DispatchAction()._resolve_prompt(context).text  # pyright: ignore[reportPrivateUsage]


def _begin(path: str) -> str:
    return f"--- BEGIN FILE: {path} ---\nBODY OF {path}\n--- END FILE: {path} ---"


@pytest.mark.asyncio
async def test_prompt_embeds_the_file_and_its_parents_after_the_revise_line(project: Path) -> None:
    context = _context(
        project, _review(context_files=[_ARCH, _PLAN]), {"feedback": "review", "prompt": "Mind X."}
    )

    _, [prompt] = await _send(context, can_read_files=False)

    expected_order = [
        "Mind X.",
        REVISE_GUIDANCE,
        f"Revise `{_DESIGN}` in place; do not create a new file.",
        LEAD_IN,
        _begin(_DESIGN),
        _begin(_ARCH),
        _begin(_PLAN),
    ]
    positions = [prompt.index(text) for text in expected_order]
    assert positions == sorted(positions)


@pytest.mark.asyncio
async def test_provider_that_reads_files_gets_the_session_prompt(project: Path) -> None:
    context = _context(project, _review(context_files=[_ARCH, _PLAN]))

    _, [prompt] = await _send(context, can_read_files=True)

    assert prompt == _plain_prompt(context)
    assert LEAD_IN not in prompt


@pytest.mark.asyncio
async def test_session_route_prompt_is_unchanged(project: Path) -> None:
    context = _context(project, _review(context_files=[_ARCH, _PLAN]))
    context.resolver = MagicMock()
    context.resolver.resolve.return_value = ("claude-model", None)
    context.resolver.resolve_full.return_value = ResolvedModel("claude-model", None)
    session = _make_session()
    context.sdk_session = session

    result = await DispatchAction().execute(context)

    assert result.success is True, result.error
    sent = session.dispatch.call_args.args[0]
    assert sent.endswith(f"Revise `{_DESIGN}` in place; do not create a new file.")


@pytest.mark.asyncio
async def test_review_without_context_files_embeds_the_input_alone_and_warns(
    project: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING)

    _, [prompt] = await _send(_context(project, _review()), can_read_files=False)

    assert prompt.endswith(f"{LEAD_IN}\n\n{_begin(_DESIGN)}")
    assert any("no parent documents" in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize(
    ("review", "missing"),
    [
        (_review("docs/gone.md", [_ARCH]), "docs/gone.md"),
        (_review(context_files=["docs/gone-arch.md"]), "docs/gone-arch.md"),
    ],
    ids=["file-under-revision", "context-file"],
)
@pytest.mark.asyncio
async def test_a_missing_document_fails_the_step_naming_it(
    project: Path, review: ActionResult, missing: str, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING)

    result, sent = await _send(_context(project, review), can_read_files=False)

    assert result.success is False
    assert f"'{missing}'" in (result.error or "")
    assert sent == []
    assert any(missing in r.getMessage() for r in caplog.records if r.levelno == logging.WARNING)


@pytest.mark.parametrize("form", ["absolute", "parent-segment"])
@pytest.mark.asyncio
async def test_a_document_path_outside_the_key_rules_fails_the_step(project: Path, form: str) -> None:
    """The same path check prompt files get; both forms name a file that exists."""
    path = str(project / _ARCH) if form == "absolute" else f"docs/../{_ARCH}"

    result, sent = await _send(_context(project, _review(context_files=[path])), can_read_files=False)

    assert result.success is False
    assert f"path '{path}' must" in (result.error or "")
    assert sent == []


@pytest.mark.asyncio
async def test_review_with_no_input_file_leaves_the_prompt_unchanged(project: Path) -> None:
    context = _context(project, _review(input_file=None))

    _, [prompt] = await _send(context, can_read_files=False)

    assert prompt == _plain_prompt(context)


@pytest.mark.asyncio
async def test_loop_resolve_dispatch_puts_its_prompt_first_then_the_block(project: Path) -> None:
    review = _review(context_files=[_ARCH])
    context = _context(project, review, resolve_step({}, review).config)

    _, [prompt] = await _send(context, can_read_files=False)

    assert below_step_notice(prompt).startswith("The review of this artifact completed")
    assert prompt.index("Fix it") < prompt.index(LEAD_IN) < prompt.index(_begin(_DESIGN))


@pytest.mark.asyncio
async def test_split_review_embeds_both_parts_and_the_context_once(project: Path) -> None:
    parts = [_review(path, [_DESIGN, _ARCH]) for path in _PARTS]
    for part in parts:
        part.verdict = "CONCERNS"
    context = _context(project, fold_review_parts(parts))

    _, [prompt] = await _send(context, can_read_files=False)

    for path in (*_PARTS, _DESIGN, _ARCH):
        assert prompt.count(f"--- BEGIN FILE: {path} ---") == 1


@pytest.mark.asyncio
async def test_capabilities_are_read_after_loading_the_provider(project: Path) -> None:
    """A provider not yet registered in this process must not raise ``KeyError``."""
    registered: dict[str, object] = {}
    provider = SimpleNamespace(capabilities=ProviderCapabilities(can_read_files=False))

    def _load(name: str) -> None:
        registered[name] = provider

    agent = AsyncMock()

    async def _handle(_message: Message) -> AsyncIterator[Message]:
        yield Message(sender="bot", recipients=["pipeline"], content="done")

    agent.handle_message = _handle
    with (
        patch(f"{_P}.get_registry", return_value=make_registry(agent)),
        patch(f"{_P}.get_profile", return_value=openrouter_profile()),
        patch(f"{_P}.ensure_provider_loaded", side_effect=_load),
        patch(f"{_P}.get_provider", side_effect=registered.__getitem__),
    ):
        result = await DispatchAction().execute(_context(project, _review(context_files=[])))

    assert result.success is True, result.error
