"""The checks action in real repositories: what it runs, reuses and reports (slice 204 D4)."""

from __future__ import annotations

import asyncio
import logging
import threading
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from squadron.pipeline.actions import ActionType, checks
from squadron.pipeline.actions.checks import ChecksAction
from squadron.pipeline.branch_ops import MERGED_OUTPUT, MergeOutcome
from squadron.pipeline.checks import ChecksStatus, read_record, record_path
from squadron.pipeline.models import SKIPPED_KEY, ActionContext, ActionResult
from squadron.review.git_utils import DiffRangeUnresolvedError
from tests.pipeline.merge_support import commit, configure_checks, python_check, slice_repo, tree, write

_LOGGER = "squadron.pipeline.actions.checks"
PASSING = python_check("print('fine')")
FAILING = python_check("import sys; print('broken'); sys.exit(3)")


@pytest.fixture
def repo(temp_git_repo: Path) -> Path:
    return slice_repo(temp_git_repo)


def _run(cwd: Path, *earlier: ActionResult) -> ActionResult:
    context = ActionContext(
        pipeline_name="p",
        run_id="r",
        params={},
        step_name="checks",
        step_index=0,
        prior_outputs={str(index): result for index, result in enumerate(earlier)},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        cwd=str(cwd),
    )
    return asyncio.run(ChecksAction().execute(context))


def _branch_step(**outputs: object) -> ActionResult:
    return ActionResult(success=True, action_type=ActionType.BRANCH, outputs=dict(outputs))


def _logged(caplog: pytest.LogCaptureFixture) -> list[tuple[str, str]]:
    return [
        (r.levelname, r.getMessage())
        for r in caplog.records
        if r.name == _LOGGER and r.levelno >= logging.WARNING
    ]


def test_passing_commands_are_recorded_and_then_reused(repo: Path) -> None:
    configure_checks(repo, PASSING)
    code = commit(repo, {})

    first = _run(repo)

    assert (first.success, first.error) == (True, None)
    assert first.outputs == {
        "status": "passed",
        "tree": code,
        "commands": [
            {"command": PASSING, "exit_code": 0, "started": True, "error": None, "output_tail": "fine"}
        ],
        "created_files": [],
        "reused": False,
    }
    assert _run(repo).outputs == {**first.outputs, "reused": True}


def test_changed_code_and_changed_commands_run_again(repo: Path) -> None:
    configure_checks(repo, PASSING)
    commit(repo, {})
    _run(repo)

    commit(repo, {"slice.py": "one = 11\n"})
    assert _run(repo).outputs["reused"] is False
    configure_checks(repo, PASSING, PASSING)
    assert _run(repo).outputs["reused"] is False


def test_failed_commands_fail_and_run_again(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    configure_checks(repo, FAILING, PASSING)

    result = _run(repo)

    assert not result.success
    assert result.error is not None and "exit code 3" in result.error
    assert _logged(caplog) == [("ERROR", result.error)]
    record = read_record(str(repo))
    assert record is not None and record.status is ChecksStatus.FAILED
    assert result.outputs["status"] == "failed"
    assert _run(repo).outputs["reused"] is False


def test_a_created_file_is_in_the_outputs(repo: Path) -> None:
    configure_checks(repo, python_check("open('report.txt', 'w').write('x')"))

    result = _run(repo)

    assert not result.success
    assert result.outputs["created_files"] == ["report.txt"]


def test_no_commands_succeeds_with_a_warning(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    result = _run(repo)

    assert result.success
    assert (result.outputs["status"], result.outputs["commands"]) == ("passed", [])
    assert _logged(caplog) == [("WARNING", "no checks configured (checks.commands)")]


@pytest.mark.parametrize(
    "config",
    ['"checks.commands" = "pytest"\n', '"checks.commands" = ["pytest"]\n"checks.timeout_s" = 0\n'],
)
def test_an_invalid_config_fails_before_any_command(
    repo: Path, caplog: pytest.LogCaptureFixture, config: str
) -> None:
    write(repo, {".squadron.toml": config})

    result = _run(repo)

    assert not result.success
    assert result.error is not None and "checks." in result.error
    assert _logged(caplog) == [("ERROR", result.error)]
    assert not record_path(str(repo)).exists()


@pytest.mark.parametrize("error", [DiffRangeUnresolvedError("no snapshot"), OSError("no snapshot")])
def test_a_failed_snapshot_writes_no_record(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, error: Exception
) -> None:
    configure_checks(repo, PASSING)
    monkeypatch.setattr("squadron.pipeline.checks.working_code_tree", MagicMock(side_effect=error))

    result = _run(repo)

    assert (result.success, result.error) == (False, "checks did not run: no snapshot")
    assert _logged(caplog) == [("ERROR", "checks did not run: no snapshot")]
    assert not record_path(str(repo)).exists()


def test_a_record_that_cannot_be_written_fails(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    configure_checks(repo, PASSING)
    monkeypatch.setattr(checks, "write_record", MagicMock(side_effect=OSError("disk full")))

    result = _run(repo)

    assert not result.success
    [(level, message)] = _logged(caplog)
    assert (level, message) == ("ERROR", result.error)
    assert str(record_path(str(repo))) in message and "disk full" in message


def test_a_merged_branch_is_not_checked(repo: Path) -> None:
    configure_checks(repo, FAILING)

    result = _run(repo, _branch_step(), _branch_step(**{MERGED_OUTPUT: MergeOutcome.MERGED}))

    assert result.success
    assert result.outputs[SKIPPED_KEY]
    assert not record_path(str(repo)).exists()


def test_an_earlier_merge_does_not_skip_the_checks(repo: Path) -> None:
    configure_checks(repo, PASSING)

    result = _run(repo, _branch_step(**{MERGED_OUTPUT: MergeOutcome.MERGED}), _branch_step())

    assert SKIPPED_KEY not in result.outputs
    assert result.outputs["tree"] != tree(repo)  # the uncommitted config is part of the code


def test_the_work_is_off_the_event_loop(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    threads: list[threading.Thread] = []

    def record_thread(cwd: str) -> list[str]:
        threads.append(threading.current_thread())
        return []

    monkeypatch.setattr(checks, "read_check_commands", record_thread)
    _run(repo)

    assert threads and threads[0] is not threading.main_thread()
