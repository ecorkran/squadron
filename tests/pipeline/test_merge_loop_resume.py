"""P6's merge loop resumed after a pause or a kill, in a real repository (slice 204 D6, D7).

A kill raises ``Killed`` at the named point: nothing after it runs, and the run's file keeps
what it held, as when the process dies.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline import branch_ops
from squadron.pipeline.actions import branch as branch_action
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.review.saved_review import read_saved_review
from tests.conftest import run_test_git
from tests.pipeline.merge_loop_support import (
    Killed,
    P6Run,
    counted_check,
    failing,
    lines,
    loop_result,
    merge_loop_run,
    merges,
)
from tests.pipeline.merge_support import (
    BRANCH,
    REVIEW_PATH,
    commit,
    commit_on_main,
    configure_checks,
    current_branch,
    python_check,
    subjects,
    tree,
    write,
)


@pytest.fixture
def log(tmp_path: Path) -> Path:
    return tmp_path / "checks.log"


@pytest.fixture
def run(temp_git_repo: Path, tmp_path: Path, log: Path, monkeypatch: pytest.MonkeyPatch) -> P6Run:
    return merge_loop_run(temp_git_repo, tmp_path, monkeypatch, counted_check(log))


async def _start_and_kill(run: P6Run, module: object, function: str, dying: object) -> None:
    """Start ``run`` with ``function`` replaced by one that ends in a kill."""
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(module, function, dying)
        with pytest.raises(Killed):
            await run.start()


def _die(*_args: object, **_kwargs: object) -> object:
    raise Killed


def _assert_merged_once(run: P6Run, result: PipelineResult) -> None:
    assert result.status == ExecutionStatus.COMPLETED, loop_result(result).error
    assert (merges(run.repo), current_branch(run.repo)) == (1, "main")
    assert run_test_git(run.repo, "status", "--porcelain") == ""


@pytest.mark.asyncio
async def test_after_the_rounds_ran_out_the_fix_gets_the_saved_output(run: P6Run) -> None:
    command = "import sys; sys.exit('two is wrong' if 'two = 2' in open('slice.py').read() else 0)"
    configure_checks(run.repo, python_check(command))
    commit(run.repo, {})
    target = tree(run.repo, "main")
    run.params["merge-attempts"] = "2"

    paused = await run.start()

    assert (paused.status, paused.paused_at) == (ExecutionStatus.PAUSED, "merge")
    assert "failed" in (loop_result(paused).error or "")
    assert (tree(run.repo, "main"), current_branch(run.repo)) == (target, BRANCH)

    run.prompts.clear()
    run.work["fix"] = [lambda repo: write(repo, {"slice.py": "two = 3\n"})]
    result = await run.resume()

    _assert_merged_once(run, result)
    [prompt] = run.prompts["fix"]
    assert "two is wrong" in prompt


@pytest.mark.asyncio
async def test_killed_between_the_accept_and_the_update(run: P6Run) -> None:
    run.params["merge-attempts"] = "1"
    run.work["close-out"] = [lambda repo: commit(repo, {"late.py": "late = 1\n"})]
    run.reviews = [(), [failing("late is wrong", "late.py:1")]]
    paused = await run.start()
    assert (paused.status, paused.paused_at) == (ExecutionStatus.PAUSED, "merge")
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(branch_action, "update_slice_branch", _die)
        with pytest.raises(Killed):
            await run.resume(accept=True)
    assert REVIEW_PATH in run_test_git(run.repo, "status", "--porcelain")

    result = await run.resume()

    _assert_merged_once(run, result)
    saved = read_saved_review(run.repo / REVIEW_PATH)
    assert (saved["verdict"], saved["pm_accepted"] is not None) == ("FAIL", True)
    assert len(run.review_calls) == 2


@pytest.mark.asyncio
async def test_killed_between_the_catch_up_and_the_merge(run: P6Run, log: Path) -> None:
    run.work["close-out"] = [lambda repo: commit_on_main(repo, {"target.py": "target = 1\n"})]
    await _start_and_kill(run, branch_action, "merge_slice_branch", _die)
    assert (run.repo / "target.py").exists() and current_branch(run.repo) == BRANCH

    result = await run.resume()

    _assert_merged_once(run, result)
    assert len(run.review_calls) == 1
    assert len(lines(log)) == 1  # the passing record still holds


@pytest.mark.asyncio
async def test_killed_between_the_difference_review_and_the_merge(run: P6Run) -> None:
    run.work["close-out"] = [lambda repo: commit(repo, {"late.py": "late = 1\n"})]
    await _start_and_kill(run, branch_action, "merge_slice_branch", _die)
    assert [call.files for call in run.review_calls][1:] == [["late.py"]]
    assert REVIEW_PATH in run_test_git(run.repo, "status", "--porcelain")

    result = await run.resume()

    _assert_merged_once(run, result)
    assert len(run.review_calls) == 2
    assert "review: re-review slice 105 code (PASS)" in subjects(run.repo, "main")


def _stop_inside_the_merge(args: list[str], *, cwd: str) -> object:
    """git's merge as a kill leaves it: everything merged, nothing committed."""
    if args[0] == "merge":
        run_test_git(Path(cwd), "merge", "--no-ff", "--no-commit", BRANCH)
        raise Killed
    return _run_git_write(args, cwd=cwd)


_run_git_write = branch_ops.run_git_write


def _die_after_the_merge(*args: object, **kwargs: object) -> object:
    _merge_slice_branch(*args, **kwargs)  # type: ignore[arg-type]
    raise Killed


_merge_slice_branch = branch_ops.merge_slice_branch


@pytest.mark.asyncio
async def test_killed_during_the_merge(run: P6Run) -> None:
    await _start_and_kill(run, branch_ops, "run_git_write", _stop_inside_the_merge)
    assert (run.repo / ".git" / "MERGE_HEAD").exists() and merges(run.repo) == 0

    _assert_merged_once(run, await run.resume())


@pytest.mark.asyncio
@pytest.mark.parametrize("left_on", ["main", BRANCH])
async def test_killed_just_after_the_merge(run: P6Run, log: Path, left_on: str) -> None:
    await _start_and_kill(run, branch_action, "merge_slice_branch", _die_after_the_merge)
    assert merges(run.repo) == 1
    run_test_git(run.repo, "checkout", "-q", left_on)

    _assert_merged_once(run, await run.resume())
    assert (len(run.review_calls), len(lines(log))) == (1, 1)
