"""``sq review pr --background``: the start (slice 484)."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

from squadron.cli.background import launcher
from squadron.cli.commands.review_start_checks import HOST_CALLS_LIMIT_S
from squadron.review.persistence import REVIEWS_DIR
from tests.cli.background.code_host import (
    NUMBER,
    REMOTE_URL,
    REPOSITORY,
    TARGET,
    Behavior,
    Call,
    CodeHost,
)
from tests.cli.background.review_project import (
    failure_of,
    refused_review,
    start_review,
    without_times,
)
from tests.cli.background.support import ALIAS, Scratch
from tests.conftest import run_test_git

PR = str(NUMBER)
DESCRIBED = {"type": "pr", "target": TARGET}


def _refused_kind(scratch: Scratch, *arguments: str, model: str = ALIAS) -> str:
    return str(failure_of(refused_review(scratch, "pr", *arguments, model=model))["kind"])


def _nothing_fetched(host: CodeHost) -> bool:
    return not (host.directory / "ssh-calls").exists()


def test_a_pull_request(review_scratch: Scratch, code_host: CodeHost) -> None:
    file = review_scratch.project / REVIEWS_DIR / f"pr-{PR}-review.code.md"
    assert review_scratch.run_sq("review", "pr", PR, "--model", ALIAS).code == 0
    in_the_foreground = without_times(file)
    file.unlink()
    receipt = start_review(review_scratch, "pr", PR)
    assert receipt["review"] == DESCRIBED
    assert receipt["working_directory"] == str(review_scratch.project)
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.named, record.model) == ("completed", True, ALIAS)
    assert (record.failure, record.post) == (None, None)
    assert [saved.path for saved in record.reviews] == [str(file)]
    assert without_times(file) == in_the_foreground
    assert code_host.writes() == []


@pytest.mark.usefixtures("code_host")
def test_one_pull_request_from_two_checkouts(review_scratch: Scratch, tmp_path: Path) -> None:
    other = tmp_path / "other-checkout"
    run_test_git(review_scratch.project, "clone", "-q", str(review_scratch.project), str(other))
    run_test_git(other, "remote", "set-url", "origin", REMOTE_URL)
    review_scratch.model.hold()
    receipt = start_review(review_scratch, "pr", PR)
    refused = refused_review(review_scratch, "pr", PR, "--cwd", str(other))
    assert failure_of(refused)["kind"] == "review_running"
    assert (refused["review"], refused["working_directory"]) == (DESCRIBED, str(other))
    review_scratch.model.release()
    assert review_scratch.wait_for_review(receipt).status == "completed"


@pytest.mark.parametrize(
    ("behavior", "kind"),
    [
        (Behavior.NOT_FOUND, "target_not_found"),
        (Behavior.UNAUTHENTICATED, "missing_credential"),
        (Behavior.UNREACHABLE, "host_failed"),
        (Behavior.HANG, "host_failed"),
    ],
)
def test_the_host_does_not_give_the_pull_request(
    review_scratch: Scratch, code_host: CodeHost, behavior: Behavior, kind: str
) -> None:
    code_host.set(Call.RESOLVE, behavior)
    refused = refused_review(review_scratch, "pr", PR)
    assert failure_of(refused)["kind"] == kind
    assert (refused["review"], refused["working_directory"]) == ({"type": "pr", "target": None}, None)
    assert _nothing_fetched(code_host)


def test_an_option_after_the_dashes_is_a_target(review_scratch: Scratch, code_host: CodeHost) -> None:
    result = review_scratch.run_sq("review", "pr", "--background", "--model", ALIAS, "--", "--post")
    assert failure_of(result.document)["kind"] == "target_not_found"
    assert code_host.writes() == []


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


@pytest.mark.usefixtures("code_host")
@pytest.mark.parametrize(("program", "kind"), [("gh", "gh_missing"), ("git", "git_missing")])
def test_a_program_is_missing(
    review_scratch: Scratch,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    program: str,
    kind: str,
) -> None:
    monkeypatch.setenv("PATH", _path_without(program, tmp_path / "programs"))
    assert _refused_kind(review_scratch, PR) == kind


@pytest.mark.parametrize(
    ("arguments", "kind"),
    [
        ([], "missing_parameter"),
        (["  "], "missing_parameter"),
        ([PR, "--inline"], "invalid_parameter"),
        ([PR, "--post", "--judge"], "invalid_parameter"),  # no judge is configured
        ([PR, "--post", "--from", "saved.json"], "invalid_parameter"),
        ([PR, "--drop", "F001"], "invalid_parameter"),
        ([PR, "--post", "--dry-run"], "invalid_parameter"),
        ([PR, "--no-save"], "invalid_parameter"),
    ],
)
def test_options_that_cannot_work(
    review_scratch: Scratch, code_host: CodeHost, arguments: list[str], kind: str
) -> None:
    assert _refused_kind(review_scratch, *arguments) == kind
    assert code_host.calls() == []


def test_checks_that_come_before_the_fetch(review_scratch: Scratch, code_host: CodeHost) -> None:
    assert _refused_kind(review_scratch, PR, model="nosuch") == "classification_failed"
    assert _refused_kind(review_scratch, PR, "--rules", "nosuch.md") == "invalid_parameter"
    assert _nothing_fetched(code_host)


def test_the_host_is_given_up_on_before_the_start_is() -> None:
    assert HOST_CALLS_LIMIT_S < launcher.READY_TIMEOUT_S


@pytest.mark.usefixtures("code_host")
def test_a_pull_request_is_named_in_full(review_scratch: Scratch) -> None:
    receipt = start_review(review_scratch, "pr", f"{REPOSITORY}#{NUMBER}")
    assert receipt["review"] == DESCRIBED
    assert review_scratch.wait_for_review(receipt).status == "completed"
