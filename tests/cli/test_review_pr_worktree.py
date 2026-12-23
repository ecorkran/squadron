"""Worktree integration tests for ``sq review pr`` (slice 382, Task G.4).

Sequenced immediately after the worktree branch it tests (review finding, part 3,
F004) — this is the slice's most security-relevant wiring: the worktree jail,
``convention_root``, and ``setting_sources_override`` all converge in one command
branch (Task G.3).

Uses a real throwaway git checkout and real ``git worktree``/``git submodule``
subprocesses (via ``SubprocessRunner``) so the worktree lifecycle is genuinely
exercised, not scripted. Only the GitHub-side calls (``gh api graphql``) are faked —
there is no live GitHub API here. The SDK boundary is stubbed the way
``tests/review/test_pr_settings_isolation.py`` does: patch
``squadron.providers.sdk.agent.ClaudeSDKAgent``'s constructor and assert against the
``ClaudeAgentOptions``/``AgentConfig`` it was built from — no live model call.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from tests.cli.pr_worktree_support import GITHUB, patch_host_with_hybrid_runner

_AGENT_PATCH = "squadron.providers.sdk.agent.ClaudeSDKAgent"


@pytest.fixture
def hosts_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    config_dir = tmp_path / "gh"
    config_dir.mkdir()
    (config_dir / "hosts.yml").write_text(f"{GITHUB}:\n  user: acme\n")
    monkeypatch.setenv("GH_CONFIG_DIR", str(config_dir))
    return config_dir


def _mock_sdk_agent():
    """Patch ClaudeSDKAgent's constructor; no live model call is ever made."""
    mock_instance = MagicMock()

    async def _empty_handle(message: object):
        return
        yield  # pragma: no cover - makes this an async generator

    mock_instance.handle_message = _empty_handle
    mock_instance.shutdown = AsyncMock()
    return mock_instance


@pytest.mark.usefixtures("hosts_file")
@pytest.mark.usefixtures("conventions_injected")
def test_tools_enabled_worktree_cwd_and_checkout_conventions(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, cli_runner: CliRunner
) -> None:
    """With tools enabled: cwd is a worktree distinct from the checkout, and
    injected CLAUDE.md content comes from the checkout even when the worktree
    carries a different one (design's rules/CLAUDE.md provenance criterion)."""
    patch_host_with_hybrid_runner(monkeypatch, real_checkout)

    captured_options: list[object] = []
    with patch(_AGENT_PATCH, create=True) as mock_cls:

        def _capture(*_args: object, **kwargs: object):
            captured_options.append(kwargs.get("options"))
            return _mock_sdk_agent()

        mock_cls.side_effect = _capture

        result = cli_runner.invoke(
            app,
            [
                "review",
                "pr",
                "83",
                "--cwd",
                str(real_checkout),
                "--profile",
                "sdk",
                "-vvv",
                "--no-save",
            ],
        )

    assert result.exit_code in (0, 1, 2), result.output
    assert captured_options, "SDK agent was never constructed"
    options = captured_options[0]
    assert options.cwd is not None
    assert Path(options.cwd) != real_checkout
    assert options.setting_sources == []

    # The design's provenance criterion: CLAUDE.md content injected into the prompt
    # (visible in the -vvv debug output) matches the checkout's version, never the
    # worktree's own planted one.
    assert "Trusted." in result.output
    assert "PLANTED" not in result.output

    # The rules-directory half of the same criterion (Task G.6, review finding part 3
    # F001). This fails against an implementation that resolves the rules directory via
    # _resolve_review_cwd with the worktree path instead of the checkout.
    assert "TRUSTEDRULE." in result.output
    assert "PLANTEDRULE" not in result.output


@pytest.mark.usefixtures("hosts_file")
def test_two_invocations_against_the_same_target_produce_distinct_worktree_paths(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, cli_runner: CliRunner
) -> None:
    """Two sq review pr runs against the same PR get distinct, non-colliding worktrees.

    run_id is generated per-invocation (uuid4, not CLI-controllable), so two real
    invocations already exercise distinct paths — this is the same guarantee
    tests/codehost/test_worktree.py proves at the ScratchWorktree level, now through
    the actual command.
    """
    captured_paths: list[str] = []

    def _capture(*_args: object, **kwargs: object):
        options = kwargs.get("options")
        if options is not None:
            captured_paths.append(options.cwd)
        return _mock_sdk_agent()

    for _ in range(2):
        patch_host_with_hybrid_runner(monkeypatch, real_checkout)
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.side_effect = _capture
            result = cli_runner.invoke(
                app,
                [
                    "review",
                    "pr",
                    "83",
                    "--cwd",
                    str(real_checkout),
                    "--profile",
                    "sdk",
                    "--no-save",
                ],
            )
        assert result.exit_code in (0, 1, 2), result.output

    assert len(captured_paths) == 2
    assert captured_paths[0] != captured_paths[1]
    # Both worktrees were cleaned up on exit — neither leaks past its own run.
    for path in captured_paths:
        assert not Path(path).exists()


@pytest.mark.usefixtures("hosts_file")
def test_no_tools_uses_checkout_alone_no_worktree(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, cli_runner: CliRunner
) -> None:
    """--no-tools: no git worktree add call, review still completes against the checkout."""
    hybrid = patch_host_with_hybrid_runner(monkeypatch, real_checkout)

    with patch(_AGENT_PATCH, create=True) as mock_cls:
        mock_cls.side_effect = lambda *a, **k: _mock_sdk_agent()  # noqa: ARG005

        result = cli_runner.invoke(
            app,
            [
                "review",
                "pr",
                "83",
                "--cwd",
                str(real_checkout),
                "--no-tools",
                "--profile",
                "sdk",
                "--no-save",
            ],
        )

    assert result.exit_code in (0, 1, 2), result.output
    worktree_add_calls = [c for c in hybrid.calls if c[:3] == ("git", "worktree", "add")]
    assert worktree_add_calls == []


@pytest.mark.usefixtures("hosts_file")
def test_checkout_unchanged_after_forced_mid_review_failure(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, cli_runner: CliRunner
) -> None:
    """A forced failure mid-review leaves the checkout's branches and status untouched."""
    patch_host_with_hybrid_runner(monkeypatch, real_checkout)

    status_before = subprocess.run(
        ["git", "status", "--porcelain"], cwd=real_checkout, capture_output=True, text=True
    ).stdout
    refs_before = subprocess.run(
        ["git", "for-each-ref", "refs/heads"], cwd=real_checkout, capture_output=True, text=True
    ).stdout

    with patch(_AGENT_PATCH, create=True) as mock_cls:
        mock_cls.side_effect = RuntimeError("forced mid-review failure")

        result = cli_runner.invoke(
            app,
            ["review", "pr", "83", "--cwd", str(real_checkout), "--profile", "sdk", "--no-save"],
        )

    assert result.exit_code != 0

    status_after = subprocess.run(
        ["git", "status", "--porcelain"], cwd=real_checkout, capture_output=True, text=True
    ).stdout
    refs_after = subprocess.run(
        ["git", "for-each-ref", "refs/heads"], cwd=real_checkout, capture_output=True, text=True
    ).stdout

    assert status_after == status_before
    assert refs_after == refs_before
