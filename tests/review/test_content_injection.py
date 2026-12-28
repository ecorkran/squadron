"""Tests for _inject_file_contents() in review_client.py."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from squadron.config.keys import CONFIG_KEYS
from squadron.project_rules.conventions import ConventionsReadError, ConventionsSource
from squadron.project_rules.render import demote_headings
from squadron.review.review_client import (
    _inject_file_contents,
)

_MAX_FILE_SIZE = CONFIG_KEYS["review.max_file_size_bytes"].default
_MAX_TOTAL_INJECTION = CONFIG_KEYS["review.max_total_injection_bytes"].default

# ---------------------------------------------------------------------------
# Basic injection
# ---------------------------------------------------------------------------


def test_file_contents_appear_in_prompt(tmp_path: Path) -> None:
    """File contents from inputs are injected into the prompt."""
    file_a = tmp_path / "design.md"
    file_a.write_text("# Slice Design\nSome content here.")

    prompt = "Review the following document: {input}"
    inputs = {"input": str(file_a), "cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert "## File Contents" in result
    assert "# Slice Design" in result
    assert "Some content here." in result


def test_cwd_key_is_skipped(tmp_path: Path) -> None:
    """The cwd key is skipped even if its value is a valid file path."""
    # Create a file that cwd points to (unlikely but possible)
    cwd_file = tmp_path / "cwd"
    cwd_file.write_text("should not appear")

    prompt = "Review this"
    inputs = {"cwd": str(cwd_file)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert result == prompt  # no injection
    assert "should not appear" not in result


def test_pr_key_is_skipped(tmp_path: Path) -> None:
    """The pr key is skipped even if its value happens to be a real, readable file path.

    A pr input value is rendered text from the PR-metadata builder (slice 382, design D4),
    never a file path — without the skip, a PR body could name a real file on disk and have
    it injected as if it were a reviewed document (Scope corrections table, design row 3).
    """
    pr_file = tmp_path / "pr"
    pr_file.write_text("should not appear")

    prompt = "Review this"
    inputs = {"pr": str(pr_file), "cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert result == prompt  # no injection
    assert "should not appear" not in result


def test_nonexistent_file_is_skipped(tmp_path: Path) -> None:
    """Non-existent file paths are skipped without error."""
    prompt = "Review this"
    inputs = {"input": "/nonexistent/path/to/file.md", "cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert result == prompt


def test_nonexistent_input_skip_logs_warning(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Skipping a missing input/against document must be observable (issue
    #18) — a silent skip means the model reviews a document it never saw."""
    inputs = {"input": "/nonexistent/path/to/file.md", "cwd": str(tmp_path)}

    with caplog.at_level("WARNING", logger="squadron.review.review_client"):
        _inject_file_contents("Review this", inputs)

    assert any(
        "file not found" in record.message and "input" in record.getMessage()
        for record in caplog.records
    )


def test_nonexistent_non_document_key_skips_silently(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Keys outside input/against may hold non-path values by design — no
    warning noise for those."""
    inputs = {"cwd": str(tmp_path), "some_key": "not-a-file"}

    with caplog.at_level("WARNING", logger="squadron.review.review_client"):
        _inject_file_contents("Review this", inputs)

    assert not caplog.records


def test_non_file_values_are_skipped(tmp_path: Path) -> None:
    """Non-file values like directories or bare strings are skipped."""
    prompt = "Review this"
    inputs = {
        "cwd": str(tmp_path),
        "some_key": "not-a-file",
    }

    result = _inject_file_contents(prompt, inputs).prompt
    assert result == prompt


# ---------------------------------------------------------------------------
# Size limits
# ---------------------------------------------------------------------------


def test_large_file_is_truncated(tmp_path: Path) -> None:
    """Files exceeding _MAX_FILE_SIZE are truncated with a message."""
    large_file = tmp_path / "big.md"
    content = "x" * (_MAX_FILE_SIZE + 10_000)
    large_file.write_text(content)

    prompt = "Review this"
    inputs = {"input": str(large_file), "cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert "truncated" in result.lower()
    assert "file too large" in result.lower()
    # Truncated content should not exceed limit + truncation message
    assert len(result) < _MAX_FILE_SIZE + 500


def test_total_injection_capped(tmp_path: Path) -> None:
    """Total injection is capped at _MAX_TOTAL_INJECTION."""
    # Create multiple files that together exceed the limit
    per_file = _MAX_TOTAL_INJECTION // 3
    files: dict[str, str] = {}
    for i in range(5):
        f = tmp_path / f"file{i}.md"
        f.write_text("y" * per_file)
        files[f"input{i}"] = str(f)

    prompt = "Review this"
    result = _inject_file_contents(prompt, files).prompt

    # Should have some files but not all (total limit reached)
    injected_count = result.count("### input")
    assert injected_count < 5
    assert injected_count >= 1


# ---------------------------------------------------------------------------
# Multiple files
# ---------------------------------------------------------------------------


def test_multiple_files_injected(tmp_path: Path) -> None:
    """Multiple input files are all injected."""
    file_a = tmp_path / "tasks.md"
    file_a.write_text("# Tasks\nTask content.")
    file_b = tmp_path / "design.md"
    file_b.write_text("# Design\nDesign content.")

    prompt = "Review these"
    inputs = {
        "input": str(file_a),
        "against": str(file_b),
        "cwd": str(tmp_path),
    }

    result = _inject_file_contents(prompt, inputs).prompt
    assert "Task content." in result
    assert "Design content." in result
    assert result.count("### ") == 2  # two file sections


# ---------------------------------------------------------------------------
# Git diff injection
# ---------------------------------------------------------------------------


def test_diff_input_triggers_git_diff() -> None:
    """diff input triggers git diff subprocess."""
    prompt = "Review code"
    inputs = {"diff": "main", "cwd": "."}

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = "diff --git a/foo.py\n+new line"
        _inject_file_contents(prompt, inputs)

    mock_run.assert_called_once()
    args = mock_run.call_args
    assert args[0][0] == ["git", "diff", "--submodule=short", "main"]


def test_diff_output_in_prompt() -> None:
    """Diff output appears in the enriched prompt."""
    prompt = "Review code"
    inputs = {"diff": "main", "cwd": "."}

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = "diff --git a/foo.py\n+added line"
        result = _inject_file_contents(prompt, inputs).prompt

    assert "Git Diff" in result
    assert "+added line" in result


def test_large_diff_is_truncated(tmp_path: Path) -> None:
    """Large diffs are truncated at _MAX_FILE_SIZE."""
    prompt = "Review code"
    inputs = {"diff": "main", "cwd": str(tmp_path)}

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = "x" * (_MAX_FILE_SIZE + 5000)
        result = _inject_file_contents(prompt, inputs).prompt

    assert "truncated" in result.lower()


def test_max_file_size_config_override(patch_config_paths, tmp_path: Path) -> None:
    """Raising review.max_file_size_bytes lets larger content through untruncated (issue #19)."""
    from squadron.config.manager import set_config

    set_config("review.max_file_size_bytes", str(_MAX_FILE_SIZE * 2))

    large_file = tmp_path / "big.md"
    content = "x" * (_MAX_FILE_SIZE + 10_000)
    large_file.write_text(content)

    prompt = "Review this"
    inputs = {"input": str(large_file), "cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert "truncated" not in result.lower()
    assert content in result


def test_diff_failure_is_skipped(tmp_path: Path) -> None:
    """Failed git diff is silently skipped."""
    prompt = "Review code"
    inputs = {"diff": "nonexistent-ref", "cwd": str(tmp_path)}

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 128
        mock_run.return_value.stderr = "fatal: bad ref"
        mock_run.return_value.stdout = ""
        result = _inject_file_contents(prompt, inputs).prompt

    assert result == prompt


# ---------------------------------------------------------------------------
# DiffInjection accounting (slice 927 D1-D3)
# ---------------------------------------------------------------------------


def test_diff_under_limit_not_truncated() -> None:
    """A diff under the file-size limit is injected whole and not truncated."""
    prompt = "Review code"
    inputs = {"diff": "main", "cwd": "."}
    diff_text = "diff --git a/foo.py\n+small change"

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = diff_text
        result = _inject_file_contents(prompt, inputs)

    assert result.diff is not None
    assert result.diff.truncated is False
    assert result.diff.total_chars == len(diff_text)
    assert result.diff.injected_chars == len(diff_text)


def test_diff_over_file_limit_is_truncated(patch_config_paths) -> None:
    """A diff over review.max_file_size_bytes is truncated at the limit (D1)."""
    from squadron.config.manager import set_config

    set_config("review.max_file_size_bytes", "100")

    prompt = "Review code"
    inputs = {"diff": "main", "cwd": "."}
    diff_text = "x" * 500

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = diff_text
        result = _inject_file_contents(prompt, inputs)

    assert result.diff is not None
    assert result.diff.truncated is True
    assert result.diff.total_chars == 500
    assert result.diff.injected_chars == 100


def test_diff_over_total_limit_is_skipped_entirely(patch_config_paths) -> None:
    """A diff dropped by review.max_total_injection_bytes counts as truncated to zero (D3)."""
    from squadron.config.manager import set_config

    set_config("review.max_file_size_bytes", "1000")
    set_config("review.max_total_injection_bytes", "10")

    prompt = "Review code"
    inputs = {"diff": "main", "cwd": "."}
    diff_text = "x" * 500

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = diff_text
        result = _inject_file_contents(prompt, inputs)

    assert result.diff is not None
    assert result.diff.truncated is True
    assert result.diff.total_chars == 500
    assert result.diff.injected_chars == 0


def test_empty_diff_is_not_truncated() -> None:
    """An empty diff (nothing changed) records (0, 0), not truncated (D2)."""
    prompt = "Review code"
    inputs = {"diff": "main", "cwd": "."}

    with patch("squadron.review.review_client.subprocess.run") as mock_run:
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = ""
        result = _inject_file_contents(prompt, inputs)

    assert result.diff is not None
    assert result.diff.truncated is False
    assert result.diff.total_chars == 0
    assert result.diff.injected_chars == 0


def test_no_diff_key_yields_none_diff_injection(tmp_path: Path) -> None:
    """A review with no diff input at all reports diff=None (D2)."""
    prompt = "Review this"
    inputs = {"cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs)

    assert result.diff is None


# ---------------------------------------------------------------------------
# Heading demotion
# ---------------------------------------------------------------------------


def test_demote_headings_shifts_by_two() -> None:
    """H1→H3, H2→H4, H3→H5 with default levels=2."""
    content = "# Title\n## Section\n### Sub\nPlain text."
    result = demote_headings(content, levels=2)
    assert result == "### Title\n#### Section\n##### Sub\nPlain text."


def test_demote_headings_clamps_at_h6() -> None:
    """Headings that would exceed H6 are clamped to H6."""
    content = "##### Deep\n###### Already max"
    result = demote_headings(content, levels=2)
    assert result == "###### Deep\n###### Already max"


def test_demote_headings_leaves_non_headings_unchanged() -> None:
    """Lines that are not headings pass through unmodified."""
    content = "Normal line\n  # indented (not a heading)\n#NoSpace"
    result = demote_headings(content, levels=2)
    # Only ATX headings at column 0 with a space after # are demoted
    assert "Normal line" in result
    assert "  # indented (not a heading)" in result
    assert "#NoSpace" in result


def test_demote_headings_empty_string() -> None:
    """Empty input returns empty output without error."""
    assert demote_headings("", levels=2) == ""


def test_demote_headings_levels_zero() -> None:
    """levels=0 returns content unchanged."""
    content = "# Title\n## Section"
    assert demote_headings(content, levels=0) == content


# ---------------------------------------------------------------------------
# CLAUDE.md injection
# ---------------------------------------------------------------------------


@pytest.mark.usefixtures("conventions_injected")
def test_claude_md_injected_when_present(tmp_path: Path) -> None:
    """CLAUDE.md in cwd is injected so API-only models can read conventions."""
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text("# Project conventions\nNo magic defaults.")

    prompt = "Review code"
    inputs = {"cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert "CLAUDE.md (project conventions)" in result
    assert "No magic defaults." in result


@pytest.mark.usefixtures("conventions_injected")
def test_claude_md_headings_are_demoted(tmp_path: Path) -> None:
    """CLAUDE.md H1/H2 headings are demoted by 2 levels on injection."""
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text("# Core Principles\n## Code Style\n### Detail")

    result = _inject_file_contents("Review", {"cwd": str(tmp_path)}).prompt
    assert "### Core Principles" in result
    assert "#### Code Style" in result
    assert "##### Detail" in result
    # Original H1 must not appear
    assert "\n# Core Principles" not in result


def test_claude_md_absent_is_silently_skipped(tmp_path: Path) -> None:
    """No CLAUDE.md in cwd → no injection, no error."""
    prompt = "Review code"
    inputs = {"cwd": str(tmp_path)}

    injected = _inject_file_contents(prompt, inputs)
    assert injected.prompt == prompt
    assert injected.conventions is ConventionsSource.NONE


@pytest.mark.usefixtures("conventions_injected")
def test_agents_md_only_is_injected(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("Agents rules here.")
    injected = _inject_file_contents("Review", {"cwd": str(tmp_path)})
    assert "AGENTS.md (project conventions)" in injected.prompt
    assert "Agents rules here." in injected.prompt
    assert injected.conventions is ConventionsSource.AGENTS_MD


@pytest.mark.usefixtures("conventions_injected")
def test_agents_md_wins_over_claude_md_once(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("Agents rules here.")
    (tmp_path / "CLAUDE.md").write_text("Claude rules here.")
    injected = _inject_file_contents("Review", {"cwd": str(tmp_path)})
    assert injected.prompt.count("Agents rules here.") == 1
    assert "Claude rules here." not in injected.prompt
    assert injected.conventions is ConventionsSource.AGENTS_MD


@pytest.mark.usefixtures("conventions_injected")
def test_claude_md_records_its_source(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text("Claude rules here.")
    injected = _inject_file_contents("Review", {"cwd": str(tmp_path)})
    assert injected.conventions is ConventionsSource.CLAUDE_MD


@pytest.mark.usefixtures("conventions_injected")
def test_convention_root_is_honored(tmp_path: Path) -> None:
    worktree = tmp_path / "worktree"
    trusted = tmp_path / "trusted"
    worktree.mkdir()
    trusted.mkdir()
    (worktree / "AGENTS.md").write_text("Untrusted rules.")
    (trusted / "AGENTS.md").write_text("Trusted rules.")
    injected = _inject_file_contents("Review", {"cwd": str(worktree)}, convention_root=str(trusted))
    assert "Trusted rules." in injected.prompt
    assert "Untrusted rules." not in injected.prompt


@pytest.mark.usefixtures("conventions_injected")
def test_unreadable_conventions_file_raises(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").symlink_to(tmp_path / "missing.md")
    (tmp_path / "CLAUDE.md").write_text("Claude rules here.")
    with pytest.raises(ConventionsReadError, match="AGENTS.md"):
        _inject_file_contents("Review", {"cwd": str(tmp_path)})


# ---------------------------------------------------------------------------
# Files glob injection
# ---------------------------------------------------------------------------


def test_files_glob_resolves_and_injects(tmp_path: Path) -> None:
    """files glob input resolves and injects matching file contents."""
    (tmp_path / "a.py").write_text("print('a')")
    (tmp_path / "b.py").write_text("print('b')")
    (tmp_path / "c.txt").write_text("not matching")

    prompt = "Review code"
    inputs = {"files": "*.py", "cwd": str(tmp_path)}

    result = _inject_file_contents(prompt, inputs).prompt
    assert "print('a')" in result
    assert "print('b')" in result
    assert "not matching" not in result


# ---------------------------------------------------------------------------
# Integration test — full non-SDK review path
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_non_sdk_review_injects_file_contents(tmp_path: Path) -> None:
    """Full path: content injection → enriched prompt reaches the agent
    with file contents, not just paths."""
    from collections.abc import AsyncIterator
    from unittest.mock import MagicMock

    from squadron.core.models import AgentState, Message, MessageType
    from squadron.providers.base import ProviderCapabilities
    from squadron.providers.profiles import ProviderProfile
    from squadron.review.review_client import run_review_with_profile
    from squadron.review.templates import InputDef, ReviewTemplate

    # Create test files
    task_file = tmp_path / "tasks.md"
    task_file.write_text("# Tasks\n- [ ] Implement feature X")
    design_file = tmp_path / "design.md"
    design_file.write_text("# Design\nFeature X overview")

    template = ReviewTemplate(
        name="tasks",
        description="Test template",
        system_prompt="You are a reviewer.",
        allowed_tools=[],
        permission_mode="bypassPermissions",
        setting_sources=None,
        required_inputs=[
            InputDef(name="input", description="doc"),
            InputDef(name="against", description="ref"),
        ],
        optional_inputs=[
            InputDef(name="cwd", description="dir", default="."),
        ],
        prompt_template="Review {input} against {against}",
        profile=None,
        model=None,
    )

    inputs = {
        "input": str(task_file),
        "against": str(design_file),
        "cwd": str(tmp_path),
    }

    # Capture the prompt sent to the agent
    captured_prompts: list[str] = []
    review_output = "## Summary\nPASS\n\n## Findings\n\n### [PASS] Coverage\nAll tasks covered."

    mock_agent = MagicMock()
    mock_agent.state = AgentState.idle
    mock_agent.shutdown = AsyncMock()

    async def capture_handle(message: Message) -> AsyncIterator[Message]:
        captured_prompts.append(message.content)
        yield Message(
            sender="mock",
            recipients=[],
            content=review_output,
            message_type=MessageType.chat,
        )

    mock_agent.handle_message = capture_handle

    mock_provider = MagicMock()
    mock_provider.capabilities = ProviderCapabilities(can_read_files=False)
    mock_provider.create_agent = AsyncMock(return_value=mock_agent)

    with (
        patch(
            "squadron.review.review_client.get_profile",
            return_value=ProviderProfile(
                name="openai",
                provider="openai",
                api_key_env="OPENAI_API_KEY",
            ),
        ),
        patch("squadron.review.review_client.get_provider", return_value=mock_provider),
        patch("squadron.review.review_client.ensure_provider_loaded"),
    ):
        result = await run_review_with_profile(
            template,
            inputs,
            profile="openai",
            model="gpt-4o",
        )

    # Verify file contents were injected into the prompt
    assert len(captured_prompts) == 1
    user_prompt = captured_prompts[0]
    assert "Implement feature X" in user_prompt
    assert "Feature X overview" in user_prompt
    assert "## File Contents" in user_prompt
    assert result.verdict is not None
