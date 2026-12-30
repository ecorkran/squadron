"""``clipboard-optional`` and ``summary.clipboard`` (#380)."""

from __future__ import annotations

from importlib import resources
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import yaml
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.pipeline.emit import (
    EmitDestination,
    EmitKind,
    clipboard_enabled,
    parse_emit_list,
    resolve_optional_clipboard,
)
from squadron.pipeline.prompt_renderer import _render_summary  # pyright: ignore[reportPrivateUsage]
from tests.pipeline.actions.test_summary import _make_action, _make_context

BUILT_IN_SUMMARY_PIPELINES = ("P2", "P4", "P5", "P45", "P6")


class TestResolve:
    def test_on_makes_it_a_clipboard_copy(self) -> None:
        resolved = resolve_optional_clipboard(["stdout", "clipboard-optional"], True)
        assert resolved == ["stdout", "clipboard"]

    def test_off_drops_it(self) -> None:
        resolved = resolve_optional_clipboard(["stdout", {"file": "x.md"}, "clipboard-optional"], False)
        assert resolved == ["stdout", {"file": "x.md"}]

    def test_an_explicit_clipboard_stays_when_off(self) -> None:
        assert resolve_optional_clipboard(["clipboard"], False) == ["clipboard"]

    def test_parse_accepts_the_optional_kind(self) -> None:
        assert parse_emit_list(["clipboard-optional"]) == [EmitDestination(EmitKind.CLIPBOARD_OPTIONAL)]

    @pytest.mark.parametrize(("value", "expected"), [(True, True), (False, False)])
    def test_clipboard_enabled_reads_the_key(self, value: bool, expected: bool) -> None:
        with patch("squadron.pipeline.emit.get_config", return_value=value) as get:
            assert clipboard_enabled("/repo") is expected
        get.assert_called_once_with("summary.clipboard", cwd="/repo")


@pytest.mark.parametrize("name", BUILT_IN_SUMMARY_PIPELINES)
def test_built_in_pipelines_copy_only_when_enabled(name: str) -> None:
    text = resources.files("squadron.data.pipelines").joinpath(f"{name}.yaml").read_text()
    summaries = [step["summary"] for step in yaml.safe_load(text)["steps"] if "summary" in step]
    assert summaries, f"{name} has no summary step"
    for summary in summaries:
        assert "clipboard" not in summary["emit"]
        assert "clipboard-optional" in summary["emit"]


class TestSummaryAction:
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        ("enabled", "expected"),
        [
            (True, [EmitDestination(EmitKind.STDOUT), EmitDestination(EmitKind.CLIPBOARD)]),
            (False, [EmitDestination(EmitKind.STDOUT)]),
        ],
    )
    async def test_destinations_follow_the_key(
        self, enabled: bool, expected: list[EmitDestination]
    ) -> None:
        ctx = _make_context(
            params={"template": "minimal-sdk", "emit": ["stdout", "clipboard-optional"]}
        )
        run = AsyncMock(return_value=MagicMock())
        with (
            patch("squadron.pipeline.actions.summary.clipboard_enabled", return_value=enabled),
            patch("squadron.pipeline.actions.summary._execute_summary", run),
        ):
            await _make_action().execute(ctx)
        assert run.call_args.kwargs["emit_destinations"] == expected

    @pytest.mark.asyncio
    async def test_only_the_optional_kind_with_the_key_off_emits_nowhere(self) -> None:
        ctx = _make_context(params={"template": "minimal-sdk", "emit": ["clipboard-optional"]})
        run = AsyncMock(return_value=MagicMock())
        with (
            patch("squadron.pipeline.actions.summary.clipboard_enabled", return_value=False),
            patch("squadron.pipeline.actions.summary._execute_summary", run),
        ):
            await _make_action().execute(ctx)
        assert run.call_args.kwargs["emit_destinations"] == []


@pytest.mark.parametrize(
    ("enabled", "expected"), [(True, ["stdout", "file", "clipboard"]), (False, ["stdout", "file"])]
)
def test_prompt_only_instruction_resolves_the_optional_kind(enabled: bool, expected: list[str]) -> None:
    config: dict[str, object] = {
        "template": "minimal",
        "emit": ["stdout", "file", "clipboard-optional"],
    }
    with patch("squadron.pipeline.prompt_renderer.clipboard_enabled", return_value=enabled):
        result = _render_summary(config, {}, MagicMock())
    assert result.emit == expected


@pytest.mark.parametrize(("enabled", "word"), [(True, "on"), (False, "off")])
def test_summary_instructions_clipboard_prints_the_setting(enabled: bool, word: str) -> None:
    with patch("squadron.cli.commands.summary_instructions.clipboard_enabled", return_value=enabled):
        result = CliRunner().invoke(app, ["_summary-instructions", "--clipboard"])
    assert result.exit_code == 0
    assert result.stdout.strip() == word
