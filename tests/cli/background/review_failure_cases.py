"""How each reason a background review can fail to start is caused (slice 484 D3)."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

from squadron.pipeline.background_review import CREATE_LOCK_NAME
from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from tests.cli.background.code_host import NUMBER, Behavior, Call, CodeHost, add_code_host
from tests.cli.background.failure_cases import (
    READY,
    SLEEP,
    Arrange,
    Case,
    config_is_no_toml,
    no_platform,
    on_path,
)
from tests.cli.background.review_project import GATED_SLICE, SLICE
from tests.cli.background.support import CfMode, Scratch
from tests.pipeline.review_record_support import make_live, review_record

_SLICE = ["slice", str(SLICE)]
_PR = ["pr", str(NUMBER)]


def _code_host(scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> CodeHost:
    return add_code_host(scratch.project, scratch.cf.directory.parent / "host", monkeypatch)


def _host(call: Call, behavior: Behavior) -> Arrange:
    return lambda scratch, monkeypatch: _code_host(scratch, monkeypatch).set(call, behavior)


def _host_without(program: str) -> Arrange:
    def arrange(scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
        _code_host(scratch, monkeypatch)
        monkeypatch.setenv("PATH", _path_without(program, scratch.cf.directory.parent / "programs"))

    return arrange


def _path_without(name: str, directory: Path) -> str:
    """A ``PATH`` with everything of today's but the program *name*."""
    directory.mkdir()
    for entry in os.environ["PATH"].split(os.pathsep):
        for program in Path(entry).glob("*") if entry else ():
            link = directory / program.name
            if program.name != name and not link.is_symlink():
                link.symlink_to(program)
    assert shutil.which(name, path=str(directory)) is None
    return str(directory)


def _being_reviewed(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    root = str(scratch.project)
    record = review_record(
        scratch.reviews, target=str(SLICE), project_root=root, working_directory=root
    )
    make_live(scratch.reviews, record)


def _records_dir_is_a_file(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    records_dir = scratch.reviews.records_dir
    records_dir.parent.mkdir(parents=True, exist_ok=True)
    records_dir.write_text("in the way")


def _no_lock(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    (scratch.reviews.records_dir / CREATE_LOCK_NAME).mkdir(parents=True)


#: Records the review as the worker would, and says nothing more.
_RECORD = (
    READY + "from datetime import UTC, datetime\n"
    "from squadron.pipeline.background_review import BackgroundReview, BackgroundReviewStore\n"
    "from squadron.pipeline.owned_record import RUNNING_STATUS, RunOwner\n"
    "now, here = datetime.now(UTC), os.getcwd()\n"
    "BackgroundReviewStore().create(BackgroundReview(run_id=argument['run_id'],\n"
    "    status=RUNNING_STATUS, started_at=now, updated_at=now, heartbeat_at=now,\n"
    "    owner=RunOwner.current(30), review_type='slice', target='310', named=True, model=None,\n"
    "    working_directory=here, project_root=here, log_path=argument['log_path']))\n"
)

REVIEW_CASES = {
    "platform": Case(
        Kind.UNSUPPORTED_PLATFORM, _SLICE, "works on", no_platform, stand_in="sys.exit(9)\n"
    ),
    "a refused option": Case(Kind.INVALID_PARAMETER, [*_SLICE, "--no-save"], "--no-save cannot be"),
    "no such rules file": Case(
        Kind.INVALID_PARAMETER,
        ["code", "--files", "src/*.py", "--rules", "nosuch.md"],
        "Rules file not found: nosuch.md",
    ),
    "nothing to compare with": Case(
        Kind.MISSING_PARAMETER,
        ["slice", f"project-documents/user/slices/{GATED_SLICE}-slice.example.md"],
        "--against",
    ),
    "no such slice": Case(Kind.TARGET_NOT_FOUND, ["slice", "999"], "999"),
    "no such pull request": Case(
        Kind.TARGET_NOT_FOUND, _PR, "no such one", _host(Call.RESOLVE, Behavior.NOT_FOUND)
    ),
    "an empty diff": Case(Kind.NOTHING_TO_REVIEW, ["code", "--diff", "HEAD"], "HEAD"),
    "being reviewed": Case(Kind.REVIEW_RUNNING, _SLICE, "is still running", _being_reviewed),
    "unknown model": Case(Kind.CLASSIFICATION_FAILED, [*_SLICE, "--model", "nosuch"], "nosuch"),
    "no key": Case(Kind.MISSING_CREDENTIAL, [*_SLICE, "--model", "gpt54"], "no credential found"),
    "no cf": Case(Kind.CF_MISSING, _SLICE, "is not installed or not on PATH", on_path("/usr/bin:/bin")),
    "cf refuses": Case(
        Kind.CF_FAILED, _SLICE, "no project here", lambda scratch, _: scratch.cf.set(CfMode.FAIL)
    ),
    "no git for a diff": Case(Kind.GIT_MISSING, ["code", "--diff", "main"], "git", on_path("/nowhere")),
    "no git for a pull request": Case(Kind.GIT_MISSING, _PR, "git", _host_without("git")),
    "no gh": Case(Kind.GH_MISSING, _PR, "gh", _host_without("gh")),
    "not signed in to the host": Case(
        Kind.MISSING_CREDENTIAL, _PR, "gh auth login", _host(Call.RESOLVE, Behavior.UNAUTHENTICATED)
    ),
    "the host is away": Case(
        Kind.HOST_FAILED, _PR, "error connecting", _host(Call.RESOLVE, Behavior.UNREACHABLE)
    ),
    "no log": Case(Kind.LOG_FAILED, _SLICE, "cannot write the review's log", _records_dir_is_a_file),
    "no record": Case(Kind.START_FAILED, _SLICE, "the review cannot be recorded", _no_lock),
    "an error without a kind": Case(Kind.START_FAILED, _SLICE, "Expected '='", config_is_no_toml),
    "no ready": Case(Kind.START_TIMEOUT, _SLICE, "took too long", stand_in=SLEEP),
    "dies after go": Case(
        Kind.START_FAILED, _SLICE, "out of luck", stand_in=READY + "sys.exit('out of luck')\n"
    ),
    "dies after the record": Case(
        Kind.START_UNCONFIRMED, _SLICE, "ended with exit code 3", stand_in=_RECORD + "sys.exit(3)\n"
    ),
    "silent after the record": Case(
        Kind.START_UNCONFIRMED, _SLICE, "took too long to confirm it", stand_in=_RECORD + SLEEP
    ),
}
