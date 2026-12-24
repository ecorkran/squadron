"""Tests for model resolution precedence in review CLI."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.review import (
    _code_review_model,  # pyright: ignore[reportPrivateUsage]
    _resolve_model,  # pyright: ignore[reportPrivateUsage]
)
from squadron.models.aliases import resolve_model_alias
from squadron.review.models import ReviewResult, Verdict
from squadron.review.templates import ReviewTemplate


@pytest.fixture
def cli_runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def mock_run_review() -> AsyncMock:
    """Patch run_review to return a minimal result."""
    result = ReviewResult(
        verdict=Verdict.PASS,
        findings=[],
        raw_output="## Summary\nPASS\n",
        template_name="arch",
        input_files={"input": "a.md", "against": "b.md"},
        model="opus",
    )
    with patch(
        "squadron.cli.commands.review.run_review_with_profile",
        new_callable=AsyncMock,
        return_value=result,
    ) as mock:
        yield mock


def _make_template(model: str | None = None) -> ReviewTemplate:
    return ReviewTemplate(
        name="test",
        description="Test",
        system_prompt="Review.",
        allowed_tools=["Read"],
        permission_mode="bypassPermissions",
        setting_sources=None,
        required_inputs=[],
        optional_inputs=[],
        model=model,
        prompt_template="Review all.",
    )


class TestResolveModel:
    """Test _resolve_model precedence: flag → config → template → None."""

    def test_flag_wins_over_all(self) -> None:
        template = _make_template(model="sonnet")
        with patch("squadron.cli.commands.review.get_config", return_value="haiku"):
            assert _resolve_model("opus", template) == "opus"

    def test_config_wins_over_template(self) -> None:
        template = _make_template(model="sonnet")
        with patch("squadron.cli.commands.review.get_config", return_value="haiku"):
            assert _resolve_model(None, template) == "haiku"

    def test_template_wins_over_none(self) -> None:
        template = _make_template(model="sonnet")
        with patch("squadron.cli.commands.review.get_config", return_value=None):
            assert _resolve_model(None, template) == "sonnet"

    def test_all_absent_returns_none(self) -> None:
        template = _make_template(model=None)
        with patch("squadron.cli.commands.review.get_config", return_value=None):
            assert _resolve_model(None, template) is None

    def test_no_template_falls_through(self) -> None:
        with patch("squadron.cli.commands.review.get_config", return_value=None):
            assert _resolve_model(None) is None


class TestCodeReviewModel:
    """``sq review code``: flag → config → the line-pass recipe where it can run."""

    def test_no_flag_and_no_config_gives_the_line_pass_recipe(self) -> None:
        with patch("squadron.cli.commands.review.get_config", return_value=None):
            assert _code_review_model(None, recipe_can_run=True) == "sonnet-high-behavior"

    def test_flag_wins(self) -> None:
        with patch("squadron.cli.commands.review.get_config", return_value=None):
            assert _code_review_model("opus", recipe_can_run=True) == "opus"

    @pytest.mark.parametrize("key", ["default_model_code", "default_model"])
    def test_config_wins(self, key: str) -> None:
        with patch(
            "squadron.cli.commands.review.get_config",
            side_effect=lambda name: "sonnet" if name == key else None,
        ):
            assert _code_review_model(None, recipe_can_run=True) == "sonnet"

    def test_where_the_recipe_cannot_run_the_template_model_is_left_to_decide(self) -> None:
        with patch("squadron.cli.commands.review.get_config", return_value=None):
            assert _code_review_model(None, recipe_can_run=False) is None


class TestModelCLIFlag:
    """Test --model flag passes through to run_review."""

    def test_arch_model_flag(
        self,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
        doc_files: tuple[str, str],
    ) -> None:
        input_doc, _ = doc_files
        result = cli_runner.invoke(
            app,
            ["review", "arch", input_doc, "--model", "sonnet", "--no-save"],
        )
        assert result.exit_code == 0
        call_kwargs = mock_run_review.call_args.kwargs
        # Alias "sonnet" resolves to full model ID
        assert call_kwargs["model"] == "claude-sonnet-5-6"

    def test_tasks_model_flag(
        self,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
        doc_files: tuple[str, str],
    ) -> None:
        mock_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="tasks",
            input_files={"input": "t.md", "against": "s.md"},
            model="claude-opus-4-6",
        )
        input_doc, against_doc = doc_files
        result = cli_runner.invoke(
            app,
            ["review", "tasks", input_doc, "--against", against_doc, "--model", "opus"],
        )
        assert result.exit_code == 0
        call_kwargs = mock_run_review.call_args.kwargs
        # Alias "opus" resolves to full model ID
        assert call_kwargs["model"] == "claude-opus-5-6"

    def test_code_model_flag(
        self,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
    ) -> None:
        mock_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="code",
            input_files={"cwd": "."},
            model="claude-haiku-5-5",
        )
        result = cli_runner.invoke(
            app,
            ["review", "code", "--model", "haiku", "--files", "**/*"],
        )
        assert result.exit_code == 0
        call_kwargs = mock_run_review.call_args.kwargs
        # Alias "haiku" resolves to full model ID
        assert call_kwargs["model"] == "claude-haiku-5-5"

    def test_config_default_model_resolves_alias(
        self,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
        doc_files: tuple[str, str],
    ) -> None:
        """Config default_model must go through alias resolution (bug fix)."""
        input_doc, against_doc = doc_files
        with patch(
            "squadron.cli.commands.review.get_config",
            side_effect=lambda key: "minimax31-flash" if key == "default_model" else None,
        ):
            result = cli_runner.invoke(
                app,
                ["review", "slice", input_doc, "--against", against_doc],
            )
        assert result.exit_code == 0
        call_kwargs = mock_run_review.call_args.kwargs
        # "minimax31-flash" alias should resolve to full model ID, not bare "minimax31-flash".
        # Read the expected target from the registry so retargeting the alias
        # to a newer model does not break this test.
        expected_model, _ = resolve_model_alias("minimax31-flash")
        assert call_kwargs["model"] == expected_model
        assert call_kwargs["model"] != "minimax31-flash"
        # Profile should be inferred from alias
        assert call_kwargs["profile"] == "openrouter"
