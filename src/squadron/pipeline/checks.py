"""Run the project's configured commands on its code, and remember the result (slice 204 D3, D4).

A record names the git tree its commands ran on. It lives in the checkout's git directory:
never committed, one per worktree, overwritten by each run. ``merge_gate`` reads it back and
trusts it only while the code and the configured commands are still the same.
"""

from __future__ import annotations

import logging
import shlex
from collections.abc import Sequence
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ValidationError

from squadron.config.keys import CHECKS_COMMANDS_KEY
from squadron.core.file_write import write_new_file
from squadron.core.process_runner import (
    ProcessNotFoundError,
    ProcessResult,
    ProcessRunner,
    ProcessTimedOutError,
)
from squadron.review.code_content import (
    differing_code_files,
    missing_files,
    same_code,
    working_code_tree,
)
from squadron.review.git_utils import run_git

_logger = logging.getLogger(__name__)

#: The record's file name in the git directory.
RECORD_FILE = "squadron-checks.json"

#: How many of its last lines a command's stdout and its stderr each keep.
OUTPUT_TAIL_LINES = 80


class ChecksStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"


class CommandResult(BaseModel):
    """What one configured command did."""

    command: str
    #: ``None``: it timed out or could not start; ``error`` says which.
    exit_code: int | None
    #: ``False``: the program could not be started, so no change to the code can help.
    started: bool
    error: str | None
    #: The last lines of stdout, then those of stderr.
    output_tail: str

    @property
    def passed(self) -> bool:
        return self.exit_code == 0


class ChecksRecord(BaseModel):
    """One run of all the commands on one state of the code."""

    status: ChecksStatus
    #: The git tree of the code the commands ran on.
    tree: str
    commands: list[CommandResult]
    #: Code files the commands created.
    created_files: list[str]


def run_checks(
    commands: Sequence[str], cwd: str, runner: ProcessRunner, *, timeout_s: float
) -> tuple[ChecksRecord, str | None]:
    """Run every command, also after one fails; the record, and why it is a failed one.

    The commands must leave the code as it was. When a code file differs afterwards the
    record is a failed one, because no command saw the code that is there now.

    Raises:
        DiffRangeUnresolvedError: git cannot snapshot the code before or after the commands.
        OSError: the snapshot's scratch index could not be written.
    """
    before = working_code_tree(cwd)
    results = [_run_command(command, cwd, runner, timeout_s) for command in commands]
    changed = differing_code_files(before, working_code_tree(cwd), cwd) if commands else []
    created = missing_files(before, changed, cwd) if changed else []

    problems = [_failure_text(result) for result in results if not result.passed]
    if changed is None or created is None:
        problems.append("git cannot say whether the commands changed the code")
    elif changed:
        problems.append(f"the commands changed code files: {', '.join(changed)}")
    record = ChecksRecord(
        status=ChecksStatus.FAILED if problems else ChecksStatus.PASSED,
        tree=before,
        commands=results,
        created_files=created or [],
    )
    return record, f"checks failed: {'; '.join(problems)}" if problems else None


def _failure_text(result: CommandResult) -> str:
    reason = result.error if result.error is not None else f"exit code {result.exit_code}"
    return f"`{result.command}` ({reason})"


def _run_command(command: str, cwd: str, runner: ProcessRunner, timeout_s: float) -> CommandResult:
    try:
        # Split like a shell line and run without a shell. An open quote is a ValueError.
        done = runner.run(shlex.split(command), cwd=cwd, timeout=timeout_s)
    except ProcessTimedOutError:
        error = f"timed out after {timeout_s:g} s"
        _logger.warning("check %r %s", command, error)
        return _without_exit_code(command, error, started=True)
    except (ProcessNotFoundError, OSError, ValueError) as exc:
        _logger.error("check %r could not start: %s; correct %s", command, exc, CHECKS_COMMANDS_KEY)
        return _without_exit_code(command, f"could not start: {exc}", started=False)
    if done.returncode != 0:
        _logger.warning("check %r failed with exit code %d", command, done.returncode)
    return CommandResult(
        command=command,
        exit_code=done.returncode,
        started=True,
        error=None,
        output_tail=_output_tail(done),
    )


def _without_exit_code(command: str, error: str, *, started: bool) -> CommandResult:
    return CommandResult(command=command, exit_code=None, started=started, error=error, output_tail="")


def _output_tail(done: ProcessResult) -> str:
    tails = (
        "\n".join(text.rstrip().splitlines()[-OUTPUT_TAIL_LINES:])
        for text in (done.stdout, done.stderr)
    )
    return "\n".join(tail for tail in tails if tail)


def record_path(cwd: str) -> Path:
    """Where this checkout's record is.

    Raises:
        OSError: git cannot say where the git directory is.
    """
    done = run_git(["rev-parse", "--absolute-git-dir"], cwd=cwd)
    if done is None or done.returncode != 0:
        detail = done.stderr.strip() if done is not None else "git did not answer"
        raise OSError(f"no git directory for {cwd}: {detail}")
    return Path(done.stdout.rstrip("\n")) / RECORD_FILE


def write_record(record: ChecksRecord, cwd: str) -> Path:
    """Replace the checkout's record; a kill leaves the old one or the new one.

    Raises:
        OSError: it cannot be written. The error names the path.
    """
    path = record_path(cwd)
    return write_new_file(path, f"{record.model_dump_json(indent=2)}\n".encode(), force=True)


def read_record(cwd: str) -> ChecksRecord | None:
    """The checkout's record; ``None`` when it is missing, unreadable or invalid."""
    try:
        return ChecksRecord.model_validate_json(record_path(cwd).read_bytes())
    except FileNotFoundError:
        return None  # nothing ran here yet
    except (OSError, ValidationError) as exc:
        _logger.warning("the record of the last checks cannot be used: %s", exc)
        return None


def reusable(record: ChecksRecord, commands: Sequence[str], tree: str, cwd: str) -> bool:
    """Whether ``record`` proves that ``commands`` pass on the code in ``tree``.

    A failed record never does: what failed may have been fixed outside the code.
    """
    return (
        record.status is ChecksStatus.PASSED
        and [result.command for result in record.commands] == list(commands)
        and same_code(record.tree, tree, cwd)
    )
