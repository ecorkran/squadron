"""Load test: a background review answers in time, also when many start at once (slice 484).

It uses the real bounds of the start, so each case of a start that hangs takes them.
"""

from __future__ import annotations

import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.pipeline.background_review import ReviewType
from tests.cli.background.code_host import NUMBER, Behavior, Call, add_code_host
from tests.cli.background.review_project import (
    GATED_SLICE,
    INITIATIVE,
    PASSING,
    SLICE,
    SPLIT_SLICE,
    failure_of,
    refused_review,
    write_review_project,
)
from tests.cli.background.stand_in import COMMAND, StandIn
from tests.cli.background.support import (
    ALIAS,
    CfMode,
    Finished,
    Scratch,
    finish,
    scratch_project,
    wait_for_end,
)
from tests.pipeline.review_record_support import make_completed, review_record

LONGEST_START_S = 35.0
FINISHED_RECORDS = 200

#: What each type reviews, so that it has to ask ``cf`` or ``gh``.
ASKING = {
    ReviewType.SLICE: str(SLICE),
    ReviewType.TASKS: str(SLICE),
    ReviewType.ARCH: str(INITIATIVE),
    ReviewType.CODE: str(SLICE),
    ReviewType.PR: str(NUMBER),
}

#: Eight reviews of which no two have the same target.
AT_ONCE = [
    ("slice", str(SLICE)),
    ("slice", str(GATED_SLICE)),
    ("slice", str(SPLIT_SLICE)),
    ("tasks", str(SLICE)),
    ("tasks", str(SPLIT_SLICE)),
    ("arch", str(INITIATIVE)),
    ("code", str(SLICE)),
    ("code", "--files", "src/*.py"),
]


@pytest.fixture
def scratch(temp_git_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Scratch]:
    with scratch_project(temp_git_repo, tmp_path / "bin", monkeypatch) as made:
        write_review_project(made)
        made.model.reply = lambda _: PASSING
        yield made


def test_every_type_has_a_case() -> None:
    assert set(ASKING) == set(ReviewType)


@pytest.mark.parametrize(
    "review_type",
    # The host's own time limit ends a pull request's start only just before the start's limit.
    [
        pytest.param(kind, marks=pytest.mark.timing if kind is ReviewType.PR else ())
        for kind in ReviewType
    ],
)
def test_a_program_that_hangs(
    review_type: ReviewType, scratch: Scratch, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    host = add_code_host(scratch.project, tmp_path / "host", monkeypatch)
    host.set(Call.RESOLVE, Behavior.HANG)
    scratch.cf.set(CfMode.HANG)
    started_at = time.monotonic()
    refused = refused_review(scratch, review_type.value, ASKING[review_type])
    elapsed = time.monotonic() - started_at

    is_pr = review_type is ReviewType.PR
    assert failure_of(refused)["kind"] == ("host_failed" if is_pr else "start_timeout")
    assert elapsed < LONGEST_START_S
    assert scratch.workers() == []
    wait_for_end(host.calls()[0].pid if is_pr else scratch.cf.wait_for_hanging())


def test_a_worker_that_says_nothing_and_ignores_sigterm(
    scratch: Scratch, monkeypatch: pytest.MonkeyPatch
) -> None:
    # One type is enough: the worker's command line never gets to run.
    monkeypatch.setattr(COMMAND, StandIn("ignore_sigterm()\ntime.sleep(600)\n"))
    arguments = ["review", "slice", str(SLICE), "--background"]
    monkeypatch.setattr(sys, "argv", ["sq", *arguments])
    started_at = time.monotonic()
    result = CliRunner().invoke(app, arguments)
    elapsed = time.monotonic() - started_at

    document = Finished(result.exit_code, result.stdout, result.stderr).document
    assert failure_of(document)["kind"] == "start_timeout"
    assert elapsed < LONGEST_START_S
    assert scratch.workers() == []


def test_many_reviews_at_once(scratch: Scratch) -> None:
    root = str(scratch.project)
    for _ in range(FINISHED_RECORDS):
        record = review_record(
            scratch.reviews, target=str(SLICE), project_root=root, working_directory=root
        )
        make_completed(scratch.reviews, record)
    scratch.model.hold()

    started_at = time.monotonic()
    starts = [
        scratch.start_sq("review", *target, "--background", "--model", ALIAS) for target in AT_ONCE
    ]
    results = [finish(start) for start in starts]
    elapsed = time.monotonic() - started_at

    assert [result.code for result in results] == [0] * len(AT_ONCE), [r.stdout for r in results]
    assert elapsed < LONGEST_START_S
    receipts = [result.document for result in results]
    assert sorted(scratch.workers()) == sorted(receipt["pid"] for receipt in receipts)
    scratch.model.release()
    assert {scratch.wait_for_review(receipt).status for receipt in receipts} == {"completed"}
    scan = scratch.reviews.scan()
    assert (len(scan.reviews), scan.unreadable) == (FINISHED_RECORDS + len(AT_ONCE), [])
