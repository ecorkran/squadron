"""Tests for the hidden ``sq _summary-instructions`` CLI command."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner, Result

from squadron.cli.app import app
from squadron.config.keys import COMPACT_INSTRUCTIONS_KEY, COMPACT_TEMPLATE_KEY
from squadron.config.manager import set_config

runner = CliRunner()


class TestSummaryInstructions:
    def test_not_listed_in_top_level_help(self) -> None:
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "_summary-instructions" not in result.output

    def test_default_template_returns_rendered_text(self) -> None:
        """No args → uses configured or 'minimal' default."""
        result = runner.invoke(app, ["_summary-instructions"])
        assert result.exit_code == 0
        assert len(result.output.strip()) > 0

    def test_explicit_minimal_sdk_template(self) -> None:
        result = runner.invoke(app, ["_summary-instructions", "minimal-sdk"])
        assert result.exit_code == 0
        # minimal-sdk.yaml references third-person summary style
        assert len(result.output.strip()) > 0

    def test_missing_template_exits_with_error(self) -> None:
        result = runner.invoke(app, ["_summary-instructions", "nonexistent"])
        assert result.exit_code == 1
        assert "nonexistent" in result.output  # stderr captured in output by CliRunner

    def test_help_accessible(self) -> None:
        result = runner.invoke(app, ["_summary-instructions", "--help"])
        assert result.exit_code == 0
        assert "template" in result.output.lower()  # typer changed the case

    def test_suffix_flag_returns_suffix_for_minimal_sdk(self) -> None:
        result = runner.invoke(app, ["_summary-instructions", "minimal-sdk", "--suffix"])
        assert result.exit_code == 0
        assert "Do not take any action" in result.output

    def test_suffix_flag_returns_empty_for_template_without_suffix(self) -> None:
        result = runner.invoke(app, ["_summary-instructions", "minimal", "--suffix"])
        assert result.exit_code == 0
        assert result.output.strip() == ""

    def test_suffix_flag_errors_on_missing_template(self) -> None:
        result = runner.invoke(app, ["_summary-instructions", "nonexistent", "--suffix"])
        assert result.exit_code == 1
        assert "nonexistent" in result.output


class TestLiteralInstructions:
    """Issue #403: ``compact.instructions`` is read, and wins over ``compact.template``."""

    _LITERAL = "Keep only the open questions for {project}."

    @pytest.fixture(autouse=True)
    def _config(self, patch_config_paths: dict[str, Path]) -> None:
        """Config reads go to temp files, so the developer's own settings never leak in."""
        set_config(COMPACT_INSTRUCTIONS_KEY, self._LITERAL)

    def _invoke(self, *args: str) -> Result:
        with patch(
            "squadron.pipeline.summary_render.gather_cf_params",
            return_value={"project": "squadron"},
        ):
            return runner.invoke(app, ["_summary-instructions", *args])

    def test_configured_instructions_are_printed_with_params_filled_in(self) -> None:
        result = self._invoke()

        assert result.exit_code == 0
        assert result.output.strip() == "Keep only the open questions for squadron."

    def test_they_win_over_a_configured_template(self) -> None:
        set_config(COMPACT_TEMPLATE_KEY, "minimal-sdk")

        assert self._invoke().output.strip() == "Keep only the open questions for squadron."

    def test_a_template_named_on_the_command_line_wins(self) -> None:
        result = self._invoke("minimal")

        assert result.exit_code == 0
        assert "Keep only the open questions" not in result.output

    def test_the_suffix_still_comes_from_the_template(self) -> None:
        set_config(COMPACT_TEMPLATE_KEY, "minimal-sdk")

        assert "Do not take any action" in self._invoke("--suffix").output
