"""P6's merge loop end to end, in a real repository (slice 204 D6).

``merge_loop_support`` says what is scripted. A change made by the close-out step is a
change the revise loop's review never saw.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.pipeline.actions.checks import NO_CHECKS_TEXT
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.providers.errors import ProviderError
from squadron.review.saved_review import read_saved_review
from tests.conftest import run_test_git
from tests.pipeline.merge_loop_support import (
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
    TASK_PATH,
    commit,
    commit_on_main,
    configure_checks,
    current_branch,
    python_check,
    tree,
    write,
)

#: Fails while slice.py holds ``two = 2``, and says so.
_TWO_IS_WRONG = python_check(
    "import sys; sys.exit('two is wrong' if 'two = 2' in open('slice.py').read() else 0)"
)


@pytest.fixture
def log(tmp_path: Path) -> Path:
    """Where the project's check command writes a line per run."""
    return tmp_path / "checks.log"


@pytest.fixture
def run(temp_git_repo: Path, tmp_path: Path, log: Path, monkeypatch: pytest.MonkeyPatch) -> P6Run:
    return merge_loop_run(temp_git_repo, tmp_path, monkeypatch, counted_check(log))


def _assert_merged(run: P6Run, result: PipelineResult, *, rounds: int) -> None:
    loop = loop_result(result)
    assert result.status == ExecutionStatus.COMPLETED, loop.error
    assert (loop.iteration, merges(run.repo), current_branch(run.repo)) == (rounds, 1, "main")
    assert run_test_git(run.repo, "status", "--porcelain") == ""


def _assert_not_merged(run: P6Run, result: PipelineResult, target: str) -> None:
    assert result.status == ExecutionStatus.PAUSED
    assert tree(run.repo, "main") == target
    assert (merges(run.repo), current_branch(run.repo)) == (0, BRANCH)


def _files(run: P6Run) -> list[list[str]]:
    """The files each review was shown."""
    return [call.files for call in run.review_calls]


def _reviewed_tree(repo: Path) -> str | None:
    return read_saved_review(repo / REVIEW_PATH)["reviewed_tree"]


# --- what is reviewed ---------------------------------------------------------------------


@pytest.mark.asyncio
async def test_unchanged_code_merges_in_one_round(run: P6Run, log: Path) -> None:
    result = await run.start()

    _assert_merged(run, result, rounds=1)
    assert "slice.py" in _files(run)[0]
    assert (len(run.review_calls), "fix" in run.prompts) == (1, False)
    assert lines(log) == ["shared.py slice.py"]


@pytest.mark.asyncio
async def test_a_change_after_the_review_is_reviewed_alone(run: P6Run) -> None:
    run.work["close-out"] = [lambda repo: commit(repo, {"late.py": "late = 1\n"})]

    result = await run.start()

    _assert_merged(run, result, rounds=1)
    assert _files(run)[1:] == [["late.py"]]
    # The file names the code that merged: only documents were committed after it.
    reviewed = _reviewed_tree(run.repo)
    assert reviewed is not None
    changed = run_test_git(run.repo, "diff", "--name-only", reviewed, "main").splitlines()
    assert changed and all(name.startswith("project-documents/") for name in changed)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("name", "difference"), [("pyproject.toml", [["pyproject.toml", "slice.py"]]), ("slice.py", [])]
)
async def test_what_a_revise_round_hid_is_reviewed_before_the_merge(
    run: P6Run, name: str, difference: list[list[str]]
) -> None:
    """The revise loop's review shows no ``*.toml`` file, so it does not vouch for its round."""
    run.reviews = [[failing()]]
    changes: dict[str, str | None] = {"slice.py": "one = 10\n", name: "changed = 1\n"}
    run.work["revise"] = [lambda repo: write(repo, changes)]

    result = await run.start()

    _assert_merged(run, result, rounds=1)
    assert _files(run)[1:] == [["slice.py"], *difference]


@pytest.mark.asyncio
async def test_the_targets_files_are_checked_and_not_reviewed(run: P6Run, log: Path) -> None:
    run.work["close-out"] = [lambda repo: commit_on_main(repo, {"target.py": "target = 1\n"})]

    result = await run.start()

    _assert_merged(run, result, rounds=1)
    assert lines(log) == ["shared.py slice.py target.py"]
    assert len(run.review_calls) == 1


@pytest.mark.asyncio
async def test_a_failed_difference_review_is_fixed_and_closed(run: P6Run) -> None:
    run.work["close-out"] = [lambda repo: commit(repo, {"late.py": "late = 1\n"})]
    run.reviews = [(), [failing("late is wrong", "late.py:1")]]
    run.work["fix"] = [lambda repo: write(repo, {"late.py": "late = 2\n"})]

    result = await run.start()

    _assert_merged(run, result, rounds=2)
    [prompt] = run.prompts["fix"]
    assert "late is wrong" in prompt
    assert _files(run)[1:] == [["late.py"], ["late.py"]]
    saved = (run.repo / REVIEW_PATH).read_text(encoding="utf-8")
    [row] = [line for line in saved.splitlines() if line.startswith("|") and "late is wrong" in line]
    assert "closed" in row


@pytest.mark.asyncio
async def test_after_a_provider_failure_the_whole_slice_is_reviewed(run: P6Run) -> None:
    run.work["close-out"] = [lambda repo: commit(repo, {"late.py": "late = 1\n"})]
    run.reviews = [(), ProviderError("overloaded")]

    result = await run.start()

    _assert_merged(run, result, rounds=2)
    assert _files(run)[1] == ["late.py"]
    assert {"late.py", "slice.py"} <= set(_files(run)[2])
    assert "fix" not in run.prompts


# --- the checks ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_failed_checks_are_fixed_once(run: P6Run) -> None:
    configure_checks(run.repo, _TWO_IS_WRONG)
    commit(run.repo, {})
    run.work["fix"] = [lambda repo: write(repo, {"slice.py": "two = 3\n"})]

    result = await run.start()

    _assert_merged(run, result, rounds=2)
    [prompt] = run.prompts["fix"]
    assert "two is wrong" in prompt
    assert _files(run)[1:] == [["slice.py"]]


@pytest.mark.asyncio
async def test_a_formatters_change_is_committed_without_a_dispatch(run: P6Run) -> None:
    configure_checks(
        run.repo,
        python_check(
            "import pathlib; p = pathlib.Path('slice.py'); "
            "p.write_text(p.read_text().replace('one=1', 'one = 1'))"
        ),
    )
    commit(run.repo, {"slice.py": "one=1\n"})

    result = await run.start()

    _assert_merged(run, result, rounds=2)
    assert "fix" not in run.prompts
    assert (run.repo / "slice.py").read_text() == "one = 1\n"
    assert _files(run)[1:] == [["slice.py"]]


@pytest.mark.asyncio
async def test_a_file_a_check_creates_is_dealt_with_before_the_merge(run: P6Run) -> None:
    configure_checks(run.repo, python_check("open('report.xml', 'w').write('x')"))
    commit(run.repo, {})
    run.work["fix"] = [lambda repo: write(repo, {".gitignore": "report.xml\n"})]

    result = await run.start()

    _assert_merged(run, result, rounds=2)
    [prompt] = run.prompts["fix"]
    assert "- `report.xml`" in prompt
    merged = run_test_git(run.repo, "ls-tree", "-r", "--name-only", "main").splitlines()
    assert ".gitignore" in merged and "report.xml" not in merged


@pytest.mark.asyncio
async def test_without_configured_checks_the_merge_says_so(
    temp_git_repo: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    run = merge_loop_run(temp_git_repo, tmp_path, monkeypatch)

    result = await run.start()

    _assert_merged(run, result, rounds=1)
    [record] = [r for r in caplog.records if r.name == "squadron.pipeline.actions.checks"]
    assert (record.levelno, record.getMessage()) == (logging.WARNING, NO_CHECKS_TEXT)
    assert "Checks: none configured" in run_test_git(run.repo, "log", "-1", "--format=%B", "main")


# --- acceptance, and runs that do not merge -----------------------------------------------


async def _accept_a_failed_review(run: P6Run) -> PipelineResult:
    """The revise loop pauses at FAIL, and the Project Manager accepts it."""
    run.params["max-revisions"] = "1"
    run.reviews = [[failing()], [failing()]]
    paused = await run.start()
    assert (paused.status, paused.paused_at) == (ExecutionStatus.PAUSED, "revise-code")
    return await run.resume(accept=True)


@pytest.mark.asyncio
async def test_an_accepted_review_of_unchanged_code_merges(run: P6Run) -> None:
    result = await _accept_a_failed_review(run)

    _assert_merged(run, result, rounds=1)
    assert len(run.review_calls) == 1  # the revise round changed nothing to read
    saved = read_saved_review(run.repo / REVIEW_PATH)
    assert (saved["verdict"], saved["pm_accepted"] is not None) == ("FAIL", True)
    assert "accepted by the PM" in run_test_git(run.repo, "log", "-1", "--format=%B", "main")


@pytest.mark.asyncio
async def test_an_accepted_review_does_not_cover_failed_checks(run: P6Run) -> None:
    configure_checks(run.repo, _TWO_IS_WRONG)
    commit(run.repo, {})
    target = tree(run.repo, "main")

    result = await _accept_a_failed_review(run)

    _assert_not_merged(run, result, target)
    assert loop_result(result).iteration == 3
    assert len(run.prompts["fix"]) == 2
    assert all("the first defect" not in prompt for prompt in run.prompts["fix"])


@pytest.mark.asyncio
async def test_with_merge_false_the_branch_is_left_alone(run: P6Run, log: Path) -> None:
    run.params["merge"] = "false"

    result = await run.start()

    assert result.status == ExecutionStatus.COMPLETED
    assert loop_result(result).iteration == 0
    assert (merges(run.repo), current_branch(run.repo), lines(log)) == (0, BRANCH, [])


@pytest.mark.asyncio
async def test_unchecked_tasks_pause_before_any_check(run: P6Run, log: Path) -> None:
    run.work["close-out"] = [lambda repo: commit(repo, {TASK_PATH: "- [ ] Task 1\n"})]
    target = tree(run.repo, "main")

    result = await run.start()

    _assert_not_merged(run, result, target)
    assert loop_result(result).iteration == 1
    assert lines(log) == []
