"""A pull request from a fork is reviewed without its submodules.

Real git throughout: the repository has a submodule that the pull request does not touch, so
a ``git submodule`` call would fetch it with the operator's credentials all the same.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import review_pr_judge
from squadron.codehost.models import PullRequestRecord
from squadron.codehost.worktree import ScratchWorktree
from squadron.review.review_client import _run_git_diff  # pyright: ignore[reportPrivateUsage]
from tests.cli.pr_judge_support import (
    CONCERN,
    JUDGE_OPTIONS,
    FakeReview,
    JudgeHarness,
    save_judged_review,
)
from tests.cli.pr_worktree_support import (
    GITHUB,
    patch_host_with_hybrid_runner,
    rev_parse,
    run_git,
)

_SUBMODULE = "vendor/lib"


@pytest.fixture
def checkout(real_checkout: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """``real_checkout`` with a submodule on both branches, which the pull request leaves alone."""
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.setattr("squadron.codehost.worktree._worktree_root", lambda: tmp_path / "worktrees")
    library = tmp_path / "library"
    library.mkdir()
    run_git(["init", "-q", "-b", "main"], library)
    run_git(["config", "user.email", "test@example.com"], library)
    run_git(["config", "user.name", "Test"], library)
    (library / "secret.txt").write_text("private\n")
    run_git(["add", "-A"], library)
    run_git(["commit", "-q", "-m", "init"], library)

    run_git(["submodule", "add", "-q", str(library), _SUBMODULE], real_checkout)
    run_git(["commit", "-q", "-m", "add a submodule"], real_checkout)
    run_git(["checkout", "-q", "feature/x"], real_checkout)
    run_git(["merge", "-q", "--no-edit", "main"], real_checkout)
    run_git(["update-ref", "refs/pull/83/head", "feature/x"], real_checkout)
    run_git(["checkout", "-q", "main"], real_checkout)
    return real_checkout


@pytest.fixture
def seen(
    judge_harness: JudgeHarness, monkeypatch: pytest.MonkeyPatch, checkout: Path
) -> list[list[str]]:
    """What the submodule's directory holds for the reviewer and for the judge."""
    held: list[list[str]] = []

    def _look(directory: Path) -> None:
        held.append(sorted(p.name for p in (directory / _SUBMODULE).iterdir() if p.name != ".git"))

    class _Review(FakeReview):
        def __call__(self, _type: str, inputs: dict[str, str], *args: object, **kwargs: object):  # type: ignore[no-untyped-def]
            if Path(inputs["cwd"]) != checkout:
                _look(Path(inputs["cwd"]))
            return super().__call__(_type, inputs, *args, **kwargs)

    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _Review())
    # The judge makes a real worktree here.
    monkeypatch.setattr(review_pr_judge, "ScratchWorktree", ScratchWorktree)
    judge_harness.call.on_call = lambda: None
    judge_harness.answers("BLOCK", "BLOCK")
    scripted = judge_harness.call

    async def _judge(template: object, inputs: dict[str, str], **kwargs: object):  # type: ignore[no-untyped-def]
        _look(Path(inputs["cwd"]))
        return await scripted(template, inputs, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(review_pr_judge, "run_review_with_profile", _judge)
    return held


def _options(way: str, checkout: Path, tmp_path: Path) -> list[str]:
    if way == "new":
        return ["--no-rules", "--no-save"]
    if way == "no-tools":
        return ["--no-rules", "--no-tools", "--reviews-dir", str(tmp_path / "out"), *JUDGE_OPTIONS]
    record = PullRequestRecord(
        host=GITHUB,
        owner="acme",
        repository="widgets",
        number=83,
        base_ref="main",
        head_ref="feature/x",
        head_sha=rev_parse(checkout, "feature/x"),
        url=f"https://{GITHUB}/acme/widgets/pull/83",
    )
    saved = save_judged_review(tmp_path / "saved", CONCERN, record=record)
    return ["--from", str(saved), *JUDGE_OPTIONS]


@pytest.mark.usefixtures("hosts_file")
@pytest.mark.parametrize("from_fork", [True, False], ids=["fork", "own-branch"])
@pytest.mark.parametrize("way", ["new", "no-tools", "from"])
def test_only_a_branch_of_the_repository_gets_its_submodules(
    cli_runner: CliRunner,
    monkeypatch: pytest.MonkeyPatch,
    checkout: Path,
    tmp_path: Path,
    seen: list[list[str]],
    way: str,
    from_fork: bool,
) -> None:
    host = patch_host_with_hybrid_runner(monkeypatch, checkout, from_fork=from_fork)

    result = cli_runner.invoke(
        app, ["review", "pr", "83", "--cwd", str(checkout), *_options(way, checkout, tmp_path)]
    )

    assert result.exception is None or isinstance(result.exception, SystemExit), result.output
    assert seen == [[] if from_fork else ["secret.txt"]], result.output
    calls = [argv for argv in host.calls if argv[:2] == ("git", "submodule")]
    assert len(calls) == (0 if from_fork else 1)


def test_a_moved_submodule_shows_no_content_in_the_diff_a_model_reads(checkout: Path) -> None:
    """The operator's ``diff.submodule=diff`` prints a populated submodule's own changes."""
    library = checkout / _SUBMODULE
    run_git(["config", "user.email", "test@example.com"], library)
    run_git(["config", "user.name", "Test"], library)
    (library / "secret.txt").write_text("PRIVATE-4242\n")
    run_git(["commit", "-q", "-am", "change"], library)
    run_git(["config", "diff.submodule", "diff"], checkout)

    by_default = subprocess.run(
        ["git", "diff", "HEAD"], cwd=checkout, check=True, capture_output=True, text=True
    )
    assert "PRIVATE-4242" in by_default.stdout
    reviewed = _run_git_diff("HEAD", str(checkout))
    assert reviewed is not None and "Subproject commit" in reviewed
    assert "PRIVATE-4242" not in reviewed
