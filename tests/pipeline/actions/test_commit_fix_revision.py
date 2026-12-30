"""The ``fix-revision`` commit subject (slice 429 D4): every changed path but review files."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.pipeline.actions.commit import CommitAction
from squadron.pipeline.commit_plan import (
    MESSAGE_PARAM,
    SUBJECT_PARAM,
    CommitSubject,
    CommitTarget,
    CommitTargetError,
    build_commit_plan,
)
from squadron.pipeline.fix_commit import fix_revision_commit_plan
from squadron.pipeline.models import ActionContext
from squadron.review.persistence import REVIEWS_DIR
from tests.conftest import run_test_git

MESSAGE = "fix: revise after review"
REVIEW_FILE = f"{REVIEWS_DIR.as_posix()}/code-review.md"

runner = CliRunner()


def _write(repo: Path, relative: str, text: str = "x\n") -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def _context(repo: Path, message: object = MESSAGE) -> ActionContext:
    params: dict[str, object] = {SUBJECT_PARAM: CommitSubject.FIX_REVISION.value}
    if message is not None:
        params[MESSAGE_PARAM] = message
    return ActionContext(
        pipeline_name="fix-reviewed",
        run_id="run-1",
        params=params,
        step_name="commit",
        step_index=2,
        prior_outputs={},
        resolver=MagicMock(),
        cf_client=MagicMock(),  # a cf call here would return a MagicMock and fail loudly
        cwd=str(repo),
    )


@pytest.mark.asyncio
async def test_commits_changed_source_and_leaves_the_review_file_untracked(temp_git_repo: Path) -> None:
    _write(temp_git_repo, "src/module.py")
    _write(temp_git_repo, REVIEW_FILE)

    result = await CommitAction().execute(_context(temp_git_repo))

    assert result.success, result.error
    assert result.outputs["committed"] is True
    assert run_test_git(temp_git_repo, "log", "-1", "--format=%s").strip() == MESSAGE
    shown = run_test_git(temp_git_repo, "show", "--name-only", "--format=", "HEAD")
    assert shown.split() == ["src/module.py"]
    status = run_test_git(temp_git_repo, "status", "--porcelain", "--untracked-files=all")
    assert status.strip() == f"?? {REVIEW_FILE}"


@pytest.mark.asyncio
async def test_no_changes_is_a_success_without_a_commit(temp_git_repo: Path) -> None:
    before = run_test_git(temp_git_repo, "rev-parse", "HEAD")

    result = await CommitAction().execute(_context(temp_git_repo))

    assert result.success, result.error
    assert result.outputs == {"committed": False}
    assert run_test_git(temp_git_repo, "rev-parse", "HEAD") == before


@pytest.mark.asyncio
async def test_only_a_review_file_changed_makes_no_commit(temp_git_repo: Path) -> None:
    _write(temp_git_repo, REVIEW_FILE)

    result = await CommitAction().execute(_context(temp_git_repo))

    assert result.success, result.error
    assert result.outputs == {"committed": False}


@pytest.mark.asyncio
async def test_a_missing_message_fails(temp_git_repo: Path) -> None:
    _write(temp_git_repo, "src/module.py")

    result = await CommitAction().execute(_context(temp_git_repo, message=None))

    assert not result.success
    assert result.error is not None and "message" in result.error


def test_plan_stages_a_deleted_tracked_file(temp_git_repo: Path) -> None:
    (temp_git_repo / "README.md").unlink()

    plan = fix_revision_commit_plan(temp_git_repo, MESSAGE)

    assert plan.paths == ("README.md",)
    assert plan.message == MESSAGE


def test_plan_raises_when_git_cannot_list_paths(tmp_path: Path) -> None:
    with pytest.raises(CommitTargetError, match="cannot list the changed paths"):
        fix_revision_commit_plan(tmp_path, MESSAGE)  # not a git repository


def test_candidate_planning_refuses_the_subject(temp_git_repo: Path) -> None:
    target = CommitTarget(
        subject=CommitSubject.FIX_REVISION,
        slice_index=None,
        plan=None,
        review_template=None,
        round=0,
    )

    with pytest.raises(CommitTargetError, match="fix_revision_commit_plan"):
        build_commit_plan(target, temp_git_repo, MagicMock())


def test_sq_commit_makes_the_same_commit(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write(temp_git_repo, "src/module.py")
    _write(temp_git_repo, REVIEW_FILE)
    monkeypatch.chdir(temp_git_repo)

    with patch("squadron.cli.commands.commit_run.ContextForgeClient", return_value=MagicMock()):
        result = runner.invoke(
            app, ["_commit", "--subject", CommitSubject.FIX_REVISION.value, "--message", MESSAGE]
        )

    assert result.exit_code == 0, result.output
    assert run_test_git(temp_git_repo, "log", "-1", "--format=%s").strip() == MESSAGE
    shown = run_test_git(temp_git_repo, "show", "--name-only", "--format=", "HEAD")
    assert shown.split() == ["src/module.py"]
