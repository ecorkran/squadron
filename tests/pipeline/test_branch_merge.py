"""Tests for ``branch merge`` (slice 196 D6): merge, already merged, abort-to-clean.

What the merge gate refuses is in ``test_gated_merge.py``; here the slice has its review and
its checks (slice 204 D5).
"""

from __future__ import annotations

import logging
import subprocess
from collections.abc import Callable
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.integrations.context_forge import ProjectInfo, SliceEntry, TaskEntry
from squadron.pipeline.actions.branch import BranchAction
from squadron.pipeline.branch_ops import (
    BranchFailure,
    MergeFailedError,
    MergeOutcome,
    merge_slice_branch,
)
from squadron.pipeline.git_ops import GitEnvironmentError, GitStateUnknownError
from squadron.pipeline.loop_config import LoopCondition
from squadron.pipeline.models import ActionContext
from tests.conftest import run_test_git
from tests.pipeline.merge_support import commit, tree, write_checks, write_review

SLICE = 105
DESIGN_FILE = "project-documents/user/slices/105-slice.batch-foo.md"
BRANCH = "105-slice.batch-foo"
TASK_FILE = "105-tasks.batch-foo.md"
ACCEPT = LoopCondition.REVIEW_CONCERNS_OR_BETTER


def _cf() -> MagicMock:
    client = MagicMock()
    client.list_slices.return_value = [
        SliceEntry(
            index=SLICE,
            name="Batch Foo",
            design_file=DESIGN_FILE,
            status="in_progress",
            retroactive=False,
        )
    ]
    client.list_tasks.return_value = [TaskEntry(index=SLICE, files=[TASK_FILE])]
    client.get_project.return_value = ProjectInfo(
        arch_file="a.md", slice_plan="p", phase="Phase 6", slice=str(SLICE), name="squadron"
    )
    client.get_config.return_value = ""
    return client


def _commit_file(repo: Path, name: str, text: str = "content\n") -> None:
    (repo / name).write_text(text)
    run_test_git(repo, "add", name)
    run_test_git(repo, "commit", "-q", "-m", f"add {name}")


def _commit_tasks(repo: Path, text: str) -> None:
    tasks_dir = repo / "project-documents/user/tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    (tasks_dir / TASK_FILE).write_text(text)
    run_test_git(repo, "add", "-A")
    run_test_git(repo, "commit", "-q", "-m", "tasks")


@pytest.fixture
def slice_repo(temp_git_repo: Path) -> Path:
    """A repo on its slice branch, ahead of main: tasks finished, code reviewed and checked."""
    run_test_git(temp_git_repo, "checkout", "-q", "-b", BRANCH)
    _commit_file(temp_git_repo, "feature.py")
    _commit_tasks(temp_git_repo, "- [x] done\n")
    write_review(temp_git_repo, reviewed_tree=tree(temp_git_repo))
    commit(temp_git_repo, {}, "review")
    write_checks(temp_git_repo)
    return temp_git_repo


def _evidence(repo: Path) -> str:
    """The merge commit's lines about the review and the checks (slice 204 D5)."""
    reviewed = run_test_git(repo, "log", BRANCH, "-1", "--skip=1", "--format=%T").strip()[:7]
    return f"Reviewed: PASS, tree {reviewed}\nChecks: none configured"


def _branch(repo: Path) -> str:
    return run_test_git(repo, "branch", "--show-current").strip()


def _merge(repo: Path):  # type: ignore[no-untyped-def]
    return merge_slice_branch(SLICE, str(repo), _cf(), accept=ACCEPT)


def _snapshot(repo: Path) -> tuple[str, str, str]:
    return (
        _branch(repo),
        run_test_git(repo, "status", "--porcelain", "-uall"),
        run_test_git(repo, "rev-parse", "main"),
    )


# ---------------------------------------------------------------------------
# Happy path and already merged
# ---------------------------------------------------------------------------


def test_clean_merge_ends_on_the_target_with_a_merge_commit(slice_repo: Path) -> None:
    result = _merge(slice_repo)

    assert result.outcome is MergeOutcome.MERGED
    assert _branch(slice_repo) == "main"
    assert (slice_repo / "feature.py").exists()
    assert run_test_git(slice_repo, "log", "-1", "--format=%s").strip() == (
        "merge: slice 105 — Batch Foo"
    )
    parents = run_test_git(slice_repo, "log", "-1", "--format=%p").split()
    assert len(parents) == 2  # --no-ff: a real merge commit
    assert run_test_git(slice_repo, "branch", "--list", BRANCH).strip() == BRANCH


def test_merge_commit_names_the_issues_the_design_closes(slice_repo: Path) -> None:
    evidence = _evidence(slice_repo)
    design = slice_repo / DESIGN_FILE
    design.parent.mkdir(parents=True, exist_ok=True)
    design.write_text("# Batch Foo\n\nCloses `ecorkran/squadron#44` and #40.\n")
    run_test_git(slice_repo, "add", "-A")
    run_test_git(slice_repo, "commit", "-q", "-m", "design")

    _merge(slice_repo)

    assert run_test_git(slice_repo, "log", "-1", "--format=%B").strip() == (
        f"merge: slice 105 — Batch Foo\n\n{evidence}\n\nCloses ecorkran/squadron#44\nCloses #40"
    )


def test_missing_design_file_merges_with_the_plain_subject_and_warns(
    slice_repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    evidence = _evidence(slice_repo)

    with caplog.at_level(logging.WARNING, logger="squadron.pipeline.branch_ops"):
        result = _merge(slice_repo)

    assert result.outcome is MergeOutcome.MERGED
    assert run_test_git(slice_repo, "log", "-1", "--format=%B").strip() == (
        f"merge: slice 105 — Batch Foo\n\n{evidence}"
    )
    assert any("closing refs" in r.getMessage() for r in caplog.records)


def test_already_merged_succeeds_without_a_new_commit(slice_repo: Path) -> None:
    run_test_git(slice_repo, "checkout", "-q", "main")
    run_test_git(slice_repo, "merge", "-q", "--no-ff", "-m", "merged by the agent", BRANCH)
    head = run_test_git(slice_repo, "rev-parse", "HEAD")

    result = _merge(slice_repo)

    assert result.outcome is MergeOutcome.ALREADY
    assert run_test_git(slice_repo, "rev-parse", "HEAD") == head


@pytest.mark.asyncio
async def test_action_reports_branch_target_and_outcome(slice_repo: Path) -> None:
    context = ActionContext(
        pipeline_name="p",
        run_id="r",
        params={"op": "merge", "slice": str(SLICE), "accept": ACCEPT.value},
        step_name="s",
        step_index=0,
        prior_outputs={},
        resolver=MagicMock(),
        cf_client=_cf(),
        cwd=str(slice_repo),
    )

    result = await BranchAction().execute(context)

    assert result.success is True
    assert result.outputs == {"branch": BRANCH, "target": "main", "merged": "merged"}


# ---------------------------------------------------------------------------
# Guards
# ---------------------------------------------------------------------------


def test_wrong_branch_raises_and_changes_nothing(slice_repo: Path) -> None:
    run_test_git(slice_repo, "checkout", "-q", "main")
    before = _snapshot(slice_repo)

    with pytest.raises(GitEnvironmentError, match=f"on main, expected {BRANCH} to merge it"):
        _merge(slice_repo)

    assert _snapshot(slice_repo) == before


def test_dirty_tree_raises_and_changes_nothing(slice_repo: Path) -> None:
    # Uncommitted code is a gate refusal (204 D6); any other dirty file still stops the run.
    (slice_repo / "project-documents/user/tasks" / TASK_FILE).write_text("- [x] edited\n")
    before = _snapshot(slice_repo)

    with pytest.raises(GitEnvironmentError, match="working tree not clean: .*105-tasks"):
        _merge(slice_repo)

    assert _snapshot(slice_repo) == before


def test_target_checked_out_in_another_worktree_raises(slice_repo: Path, tmp_path: Path) -> None:
    # main stays checked out in the primary checkout; the slice branch moves to a worktree.
    run_test_git(slice_repo, "checkout", "-q", "main")
    holder = tmp_path / "holder"
    run_test_git(slice_repo, "worktree", "add", "-q", str(holder), BRANCH)
    write_checks(holder)  # each worktree keeps its own record

    with pytest.raises(GitEnvironmentError, match="already"):
        _merge(holder)

    assert _branch(holder) == BRANCH


# ---------------------------------------------------------------------------
# Failure and abort
# ---------------------------------------------------------------------------


@pytest.fixture
def conflicting_repo(slice_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The slice branch and main both changed README.md differently.

    The gate refuses a branch that is behind the target, so a conflict here means the target
    moved after the gate looked. The gate is told to see no problem.
    """
    monkeypatch.setattr("squadron.pipeline.branch_ops.merge_problems", lambda *_: [])
    _commit_file(slice_repo, "README.md", "slice version\n")
    run_test_git(slice_repo, "checkout", "-q", "main")
    _commit_file(slice_repo, "README.md", "main version\n")
    run_test_git(slice_repo, "checkout", "-q", BRANCH)
    return slice_repo


def test_conflict_is_aborted_back_to_a_clean_target(conflicting_repo: Path) -> None:
    with pytest.raises(MergeFailedError) as excinfo:
        _merge(conflicting_repo)

    assert excinfo.value.failure is BranchFailure.CONFLICT
    message = str(excinfo.value)
    assert message.startswith("merge failed: ")
    # git prints conflict details on stdout; the reason carries them, not a generic line.
    assert "CONFLICT (content): Merge conflict in README.md" in message
    assert "README.md" in message
    assert f"slice branch {BRANCH} left unmerged" in message
    assert _branch(conflicting_repo) == "main"
    assert run_test_git(conflicting_repo, "status", "--porcelain", "-uall") == ""
    assert not (conflicting_repo / ".git" / "MERGE_HEAD").exists()
    unmerged = subprocess.run(
        ["git", "merge-base", "--is-ancestor", BRANCH, "main"], cwd=conflicting_repo, check=False
    )
    assert unmerged.returncode == 1


@pytest.mark.asyncio
async def test_action_turns_a_failed_merge_into_an_item_failure(conflicting_repo: Path) -> None:
    context = ActionContext(
        pipeline_name="p",
        run_id="r",
        params={"op": "merge", "slice": str(SLICE), "accept": ACCEPT.value},
        step_name="s",
        step_index=0,
        prior_outputs={},
        resolver=MagicMock(),
        cf_client=_cf(),
        cwd=str(conflicting_repo),
    )

    result = await BranchAction().execute(context)

    assert result.success is False
    assert "merge failed" in (result.error or "")
    assert result.outputs == {"failure": BranchFailure.CONFLICT}


def _fake_git(
    **overrides: subprocess.CompletedProcess[str] | None,
) -> Callable[..., subprocess.CompletedProcess[str] | None]:
    """A ``run_git`` that answers like git except for the commands named in ``overrides``."""
    from squadron.review.git_utils import run_git as real_run_git

    def fake(args: list[str], *, cwd: str) -> subprocess.CompletedProcess[str] | None:
        key = args[0] if args[0] != "merge" else " ".join(args[:2])
        if key in overrides:
            return overrides[key]
        return real_run_git(args, cwd=cwd)

    return fake


def test_a_refusal_without_a_conflict_is_an_item_failure_with_gits_text(slice_repo: Path) -> None:
    refusal = subprocess.CompletedProcess(
        [], 1, stdout="", stderr="error: untracked working tree files would be overwritten"
    )

    with patch(
        "squadron.pipeline.branch_ops.run_git_write",
        side_effect=_fake_git(**{"merge --no-ff": refusal}),
    ):
        with pytest.raises(MergeFailedError, match="untracked working tree files") as excinfo:
            _merge(slice_repo)

    assert excinfo.value.failure is BranchFailure.OTHER
    assert _branch(slice_repo) == "main"


def test_a_failing_abort_raises_state_unknown_and_logs_error(
    conflicting_repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    abort_fails = subprocess.CompletedProcess([], 1, stdout="", stderr="boom")

    with (
        patch(
            "squadron.pipeline.branch_ops.run_git",
            side_effect=_fake_git(**{"merge --abort": abort_fails}),
        ),
        caplog.at_level(logging.ERROR, logger="squadron.pipeline.branch_ops"),
    ):
        with pytest.raises(GitStateUnknownError, match="MERGE_HEAD present, abort failed: boom"):
            _merge(conflicting_repo)

    assert any(r.levelno == logging.ERROR for r in caplog.records)


# ---------------------------------------------------------------------------
# Timeouts
# ---------------------------------------------------------------------------


def test_checkout_timeout_with_a_settled_repo_is_an_environment_error(slice_repo: Path) -> None:
    with patch("squadron.pipeline.branch_ops.run_git", side_effect=_fake_git(checkout=None)):
        with pytest.raises(GitEnvironmentError, match="git timed out") as excinfo:
            _merge(slice_repo)

    assert not isinstance(excinfo.value, GitStateUnknownError)


def test_checkout_timeout_with_an_unverifiable_state_raises_state_unknown(
    slice_repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    from squadron.review.git_utils import run_git as real_run_git

    def status_hangs(args: list[str], *, cwd: str):  # type: ignore[no-untyped-def]
        return None if args[0] == "status" else real_run_git(args, cwd=cwd)

    with (
        patch("squadron.pipeline.branch_ops.run_git", side_effect=_fake_git(checkout=None)),
        patch("squadron.pipeline.git_ops.run_git", side_effect=status_hangs),
        caplog.at_level(logging.ERROR, logger="squadron.pipeline.git_ops"),
    ):
        with pytest.raises(GitStateUnknownError):
            _merge(slice_repo)

    assert any(r.levelno == logging.ERROR for r in caplog.records)


def test_merge_timeout_with_a_clean_target_is_an_item_failure(slice_repo: Path) -> None:
    with patch(
        "squadron.pipeline.branch_ops.run_git_write", side_effect=_fake_git(**{"merge --no-ff": None})
    ):
        with pytest.raises(MergeFailedError, match="git timed out"):
            _merge(slice_repo)


def test_merge_timeout_with_an_unverifiable_state_raises_state_unknown(
    slice_repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    from squadron.review.git_utils import run_git as real_run_git

    def status_hangs(args: list[str], *, cwd: str):  # type: ignore[no-untyped-def]
        return None if args[0] == "status" else real_run_git(args, cwd=cwd)

    with (
        patch(
            "squadron.pipeline.branch_ops.run_git_write",
            side_effect=_fake_git(**{"merge --no-ff": None}),
        ),
        patch("squadron.pipeline.git_ops.run_git", side_effect=status_hangs),
        caplog.at_level(logging.ERROR, logger="squadron.pipeline.git_ops"),
    ):
        with pytest.raises(GitStateUnknownError):
            _merge(slice_repo)

    assert any(r.levelno == logging.ERROR for r in caplog.records)


# ---------------------------------------------------------------------------
# Task checkbox gate (issue 189): no merge with unchecked task boxes
# ---------------------------------------------------------------------------


def test_merge_refuses_unchecked_task_boxes_and_leaves_the_branch_unmerged(
    slice_repo: Path,
) -> None:
    _commit_tasks(slice_repo, "- [x] first\n- [ ] second\n- [ ] third\n")
    before = _snapshot(slice_repo)

    with pytest.raises(MergeFailedError, match=r"2 unchecked.*second") as raised:
        merge_slice_branch(SLICE, str(slice_repo), _cf(), accept=ACCEPT)

    assert raised.value.failure is BranchFailure.UNFINISHED_TASKS
    assert _snapshot(slice_repo) == before  # still on the slice branch, main untouched


def test_merge_proceeds_when_every_task_box_is_checked(slice_repo: Path) -> None:
    _commit_tasks(slice_repo, "- [x] first\n  - [x] nested\n")

    result = merge_slice_branch(SLICE, str(slice_repo), _cf(), accept=ACCEPT)

    assert result.outcome is MergeOutcome.MERGED


def test_merge_fails_loudly_when_a_listed_task_file_is_missing(slice_repo: Path) -> None:
    run_test_git(slice_repo, "rm", "-q", f"project-documents/user/tasks/{TASK_FILE}")
    run_test_git(slice_repo, "commit", "-q", "-m", "remove tasks")

    with pytest.raises(MergeFailedError, match=TASK_FILE) as raised:
        merge_slice_branch(SLICE, str(slice_repo), _cf(), accept=ACCEPT)

    assert raised.value.failure is BranchFailure.OTHER  # unreadable, not unfinished


def test_merge_refuses_when_cf_lists_no_task_files(slice_repo: Path) -> None:
    """Slice 945 D6: an empty list must not pass the gate as if nothing were unchecked."""
    client = _cf()
    client.list_tasks.return_value = [TaskEntry(index=SLICE, files=[])]

    with pytest.raises(MergeFailedError) as raised:
        merge_slice_branch(SLICE, str(slice_repo), client, accept=ACCEPT)

    assert raised.value.failure is BranchFailure.UNFINISHED_TASKS
    assert str(raised.value) == (
        "slice 105 not merged: cf lists no task files for this slice, so its work cannot be verified."
    )


def _merge_context(repo: Path, client: MagicMock) -> ActionContext:
    return ActionContext(
        pipeline_name="p",
        run_id="r",
        params={"op": "merge", "slice": str(SLICE), "accept": ACCEPT.value},
        step_name="s",
        step_index=0,
        prior_outputs={},
        resolver=MagicMock(),
        cf_client=client,
        cwd=str(repo),
    )


@pytest.mark.asyncio
async def test_unfinished_tasks_failure_awaits_a_person(slice_repo: Path) -> None:
    _commit_tasks(slice_repo, "- [ ] open\n")

    result = await BranchAction().execute(_merge_context(slice_repo, _cf()))

    assert result.success is False
    assert result.outputs == {"failure": BranchFailure.UNFINISHED_TASKS}
    assert result.awaits_human is True


@pytest.mark.asyncio
async def test_other_failures_do_not_await_a_person(slice_repo: Path) -> None:
    run_test_git(slice_repo, "rm", "-q", f"project-documents/user/tasks/{TASK_FILE}")
    run_test_git(slice_repo, "commit", "-q", "-m", "remove tasks")

    result = await BranchAction().execute(_merge_context(slice_repo, _cf()))

    assert result.outputs == {"failure": BranchFailure.OTHER}
    assert result.awaits_human is False


@pytest.mark.asyncio
async def test_a_conflict_does_not_await_a_person(conflicting_repo: Path) -> None:
    result = await BranchAction().execute(_merge_context(conflicting_repo, _cf()))

    assert result.outputs == {"failure": BranchFailure.CONFLICT}
    assert result.awaits_human is False
