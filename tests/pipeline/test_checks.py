"""Running the configured checks and their record, in real repositories (slice 204 D3, D4)."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import pytest

from squadron.core.process_runner import SubprocessRunner
from squadron.pipeline import checks
from squadron.pipeline.checks import (
    OUTPUT_TAIL_LINES,
    ChecksRecord,
    ChecksStatus,
    read_record,
    record_path,
    reusable,
    run_checks,
    write_record,
)
from squadron.review.git_utils import DiffRangeUnresolvedError
from tests.conftest import run_test_git
from tests.pipeline.merge_support import commit, slice_repo, tree, write

_LOGGER = "squadron.pipeline.checks"


def python_check(code: str) -> str:
    """A check command that runs *code*; it must hold no double quote."""
    return f'{sys.executable} -c "{code}"'


PASSING = python_check("print('fine')")
FAILING = python_check("import sys; print('out'); print('err', file=sys.stderr); sys.exit(3)")


@pytest.fixture
def repo(temp_git_repo: Path) -> Path:
    return slice_repo(temp_git_repo)


def _run(repo: Path, *commands: str, timeout_s: float = 60) -> tuple[ChecksRecord, str | None]:
    return run_checks(commands, str(repo), SubprocessRunner(), timeout_s=timeout_s)


def _logged(caplog: pytest.LogCaptureFixture) -> list[tuple[str, str]]:
    return [(r.levelname, r.getMessage()) for r in caplog.records if r.name == _LOGGER]


def test_every_command_runs_after_one_fails(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        record, error = _run(repo, FAILING, PASSING)

    assert (record.status, record.tree) == (ChecksStatus.FAILED, tree(repo))
    assert [(r.exit_code, r.started, r.error) for r in record.commands] == [
        (3, True, None),
        (0, True, None),
    ]
    assert [r.output_tail for r in record.commands] == ["out\nerr", "fine"]
    assert error is not None and f"`{FAILING}` (exit code 3)" in error
    assert _logged(caplog) == [("WARNING", f"check {FAILING!r} failed with exit code 3")]


def test_only_the_last_lines_of_the_output_are_kept(repo: Path) -> None:
    record, _ = _run(repo, python_check("print(*range(1000), sep=chr(10))"))

    lines = record.commands[0].output_tail.splitlines()
    assert (len(lines), lines[-1]) == (OUTPUT_TAIL_LINES, "999")


def test_a_command_that_hangs_is_stopped(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    command = python_check("import time; time.sleep(60)")
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        record, error = _run(repo, command, timeout_s=0.5)

    result = record.commands[0]
    assert (record.status, result.exit_code, result.started) == (ChecksStatus.FAILED, None, True)
    assert result.error == "timed out after 0.5 s"
    assert error is not None and "timed out after 0.5 s" in error
    assert _logged(caplog) == [("WARNING", f"check {command!r} timed out after 0.5 s")]


@pytest.mark.parametrize("command", ["no-such-program-204 --flag", "pytest 'open quote", "''"])
def test_a_command_that_cannot_start(
    repo: Path, caplog: pytest.LogCaptureFixture, command: str
) -> None:
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        record, error = _run(repo, command, PASSING)

    result = record.commands[0]
    assert (record.status, result.exit_code, result.started) == (ChecksStatus.FAILED, None, False)
    assert error is not None and "could not start" in error
    [(level, message)] = _logged(caplog)
    assert level == "ERROR"
    assert repr(command) in message and "checks.commands" in message
    assert record.commands[1].passed


def test_no_commands_is_a_passed_record(repo: Path) -> None:
    record, error = _run(repo)

    assert error is None
    assert (record.status, record.commands, record.tree) == (ChecksStatus.PASSED, [], tree(repo))


# --- commands that write files ---------------------------------------------------------


def test_a_command_that_edits_a_tracked_file_fails(repo: Path) -> None:
    record, error = _run(repo, python_check("open('slice.py', 'a').write('four = 4')"))

    assert (record.status, record.created_files) == (ChecksStatus.FAILED, [])
    assert error == "checks failed: the commands changed code files: slice.py"
    assert record.commands[0].passed


def test_a_command_that_creates_a_file_fails_and_the_record_names_it(repo: Path) -> None:
    code = "open('report.txt', 'w').write('x'); open('slice.py', 'a').write('four = 4')"
    record, error = _run(repo, python_check(code))

    assert (record.status, record.created_files) == (ChecksStatus.FAILED, ["report.txt"])
    assert error is not None and "report.txt, slice.py" in error


def test_a_command_that_leaves_only_ignored_files_passes(repo: Path) -> None:
    commit(repo, {".gitignore": ".cache/\n"})
    code = "import os; os.mkdir('.cache'); open('.cache/x', 'w').write('x')"

    record, error = _run(repo, python_check(code))

    assert (repo / ".cache" / "x").exists()
    assert (record.status, record.created_files, error) == (ChecksStatus.PASSED, [], None)


def test_uncommitted_work_is_what_the_record_names(repo: Path) -> None:
    write(repo, {"slice.py": "one = 10\n"})
    record, error = _run(repo, PASSING)

    assert error is None
    assert record.tree != tree(repo)
    assert commit(repo, {}) == record.tree


def test_a_comparison_git_cannot_make_fails(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(checks, "differing_code_files", lambda *_args: None)

    record, error = _run(repo, PASSING)

    assert record.status is ChecksStatus.FAILED
    assert error is not None and "git cannot say" in error


def test_outside_a_repository_nothing_runs(tmp_path: Path) -> None:
    with pytest.raises(DiffRangeUnresolvedError):
        _run(tmp_path, python_check("open('ran', 'w')"))
    assert not (tmp_path / "ran").exists()


# --- the record ------------------------------------------------------------------------


def test_the_record_is_in_the_git_directory_and_leaves_the_tree_clean(repo: Path) -> None:
    record, _ = _run(repo, PASSING)
    path = write_record(record, str(repo))

    assert path == (repo / ".git" / "squadron-checks.json").resolve()
    assert read_record(str(repo)) == record
    assert run_test_git(repo, "status", "--porcelain") == ""

    failed, _ = _run(repo, FAILING)
    write_record(failed, str(repo))
    assert read_record(str(repo)) == failed
    assert [p.name for p in path.parent.iterdir() if "squadron-checks" in p.name] == [path.name]


def test_each_worktree_has_its_own_record(repo: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    run_test_git(repo, "worktree", "add", "-q", str(other), "main")
    record, _ = _run(repo, PASSING)
    write_record(record, str(repo))

    assert record_path(str(other)) != record_path(str(repo))
    assert read_record(str(other)) is None


@pytest.mark.parametrize("content", [b"", b'{"status": "passed"', b'{"status": "maybe"}', b"\xff\xfe"])
def test_a_damaged_record_is_no_record(
    repo: Path, caplog: pytest.LogCaptureFixture, content: bytes
) -> None:
    record_path(str(repo)).write_bytes(content)
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        assert read_record(str(repo)) is None
    assert [level for level, _ in _logged(caplog)] == ["WARNING"]


def test_a_missing_record_is_no_record(repo: Path, tmp_path: Path) -> None:
    assert read_record(str(repo)) is None
    assert read_record(str(tmp_path)) is None  # not a repository


def test_a_record_is_reused_for_the_same_code_and_commands_only(repo: Path) -> None:
    write(repo, {"slice.py": "one = 10\n"})
    record, _ = _run(repo, PASSING)
    cwd = str(repo)

    committed = commit(repo, {"DEVLOG.md": "# Log\n"})  # the same code, and a document
    assert reusable(record, [PASSING], committed, cwd)
    assert not reusable(record, [PASSING, PASSING], committed, cwd)
    assert not reusable(record, [], committed, cwd)
    failed, _ = _run(repo, FAILING)
    assert not reusable(failed, [FAILING], committed, cwd)
    assert not reusable(record, [PASSING], commit(repo, {"slice.py": "one = 11\n"}), cwd)
