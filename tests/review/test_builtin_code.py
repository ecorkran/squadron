"""Tests for the code built-in review template and prompt builder."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.review.builders.code import code_review_prompt
from squadron.review.templates import load_template


def _code_yaml() -> Path:
    from squadron.data import data_dir

    return data_dir() / "templates" / "code.yaml"


class TestCodeTemplate:
    """Test code.yaml template loading."""

    def test_load_template(self) -> None:
        t = load_template(_code_yaml())
        assert t.name == "code"
        assert t.prompt_builder is not None
        assert callable(t.prompt_builder)
        assert t.prompt_template is None
        # Bash is deliberately absent post-migration (slice 265, design D6): it gates the
        # emitted --allowedTools string, not the SDK reviewer's actual capability.
        assert t.allowed_tools == ["read_file", "list_files", "grep"]
        assert t.permission_mode == "bypassPermissions"
        assert t.setting_sources == []
        assert t.model == "haiku-xhigh"

    def test_no_required_inputs(self) -> None:
        t = load_template(_code_yaml())
        assert t.required_inputs == []

    def test_optional_inputs(self) -> None:
        t = load_template(_code_yaml())
        names = [i.name for i in t.optional_inputs]
        assert "cwd" in names
        assert "files" in names
        assert "diff" in names
        assert "earlier_findings" in names


class TestCodeReviewPrompt:
    """Test code_review_prompt builder function."""

    def test_diff_only(self) -> None:
        prompt = code_review_prompt({"diff": "main", "cwd": "."})
        assert "git diff main" in prompt
        assert "." in prompt
        assert "Treat the diff as partial evidence" in prompt
        assert "code outside the shown hunk" in prompt

    @pytest.mark.parametrize(
        "inputs",
        [{"diff": "main"}, {"files": "src/**/*.py"}, {}],
    )
    def test_requires_reads_before_pass(self, inputs: dict[str, str]) -> None:
        prompt = code_review_prompt({**inputs, "cwd": "."})
        assert "Before you report PASS, use your tools to read the files" in prompt

    @pytest.mark.parametrize("exclude", [None, "*.md,*.yaml"])
    def test_earlier_findings_put_the_round_instructions_in_place_of_git_diff(
        self, exclude: str | None
    ) -> None:
        inputs = {"diff": "abc..def", "cwd": ".", "earlier_findings": "- [CONCERN] a.py:3 — bad"}
        if exclude is not None:
            inputs["diff_exclude_patterns"] = exclude
        prompt = code_review_prompt(inputs)
        assert "what the last revision changed" in prompt
        assert "Do not report any of them again" in prompt
        assert "Earlier findings:\n```\n- [CONCERN] a.py:3 — bad\n```" in prompt
        assert "git diff" not in prompt
        assert "Treat the diff as partial evidence" in prompt

    def test_earlier_findings_with_backticks_stay_inside_their_fence(self) -> None:
        findings = "- [CONCERN] a.py:3 — uses ```fence``` text"
        prompt = code_review_prompt({"diff": "a..b", "earlier_findings": findings})
        assert f"````\n{findings}\n````" in prompt

    def test_a_first_review_prompt_is_unchanged(self) -> None:
        prompt = code_review_prompt({"diff": "main", "cwd": "."})
        assert "Run `git diff main` to identify changed files" in prompt
        assert "last revision" not in prompt

    def test_files_only(self) -> None:
        prompt = code_review_prompt({"files": "src/**/*.py", "cwd": "/proj"})
        assert "src/**/*.py" in prompt
        assert "/proj" in prompt

    def test_neither_diff_nor_files(self) -> None:
        prompt = code_review_prompt({"cwd": "/project"})
        assert "Survey" in prompt
        assert "/project" in prompt

    def test_both_diff_and_files(self) -> None:
        prompt = code_review_prompt({"diff": "HEAD~3", "files": "src/**/*.py", "cwd": "."})
        assert "git diff HEAD~3" in prompt
        assert "src/**/*.py" in prompt

    def test_default_cwd(self) -> None:
        prompt = code_review_prompt({})
        assert "." in prompt

    def test_build_prompt_via_template(self) -> None:
        t = load_template(_code_yaml())
        prompt = t.build_prompt({"cwd": "/myproject", "diff": "main"})
        assert "/myproject" in prompt
        assert "git diff main" in prompt
        assert "partial evidence" in prompt
