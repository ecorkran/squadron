"""One case for each reason a background start can fail (slice 482 D4).

Each runs the real command, and the real worker unless it has a ``stand_in``. Whatever the
reason: exit 1, a complete document and no worker. A failed new run leaves nothing behind,
and a failed resume leaves the record as it was.
"""

from __future__ import annotations

import json
import sys

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background import launcher
from squadron.pipeline.run_lock import project_run_lock
from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from tests.cli.background.failure_cases import NEW_RUN_CASES, REVIEW_KINDS, RUN, Case
from tests.cli.background.resume_failure_cases import EARLIER_OUTPUT, NO_RECORD, RESUME_CASES
from tests.cli.background.stand_in import COMMAND, StandIn
from tests.cli.background.support import Finished, Scratch

WITH_HOLDER = {Kind.CHECKOUT_LOCKED, Kind.RUN_LIVE}


def _run(case: Case, scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> Finished:
    arguments = ["run", *case.arguments, "--background"]
    if case.kind is Kind.CHECKOUT_LOCKED:
        with project_run_lock(str(scratch.project)):
            return scratch.run_sq(*arguments)
    if case.stand_in is None:
        return scratch.run_sq(*arguments)
    monkeypatch.setattr(COMMAND, StandIn(case.stand_in))
    # Long enough for a loaded machine to start Python and to write a record.
    monkeypatch.setattr(launcher, "READY_TIMEOUT_S", 3.0)
    monkeypatch.setattr(launcher, "END_TIMEOUT_S", 30.0)
    monkeypatch.setattr(sys, "argv", ["sq", *arguments])
    result = CliRunner().invoke(app, arguments)
    return Finished(result.exit_code, result.stdout, result.stderr)


def _contents(scratch: Scratch) -> dict[str, bytes | None]:
    return {
        path.name: path.read_bytes() if path.is_file() else None
        for path in scratch.runs_dir.iterdir()
        if path.suffix in (".json", ".log")
    }


def _failed_start(
    case: Case, scratch: Scratch, monkeypatch: pytest.MonkeyPatch
) -> tuple[dict[str, object], dict[str, object], dict[str, bytes | None]]:
    """The start document, its failure, and the records and logs from before the start."""
    with monkeypatch.context() as during:  # PATH must be back for the ``ps`` below
        case.arrange(scratch, during)
        before = _contents(scratch)
        result = _run(case, scratch, during)

    assert (result.code, result.stderr) == (1, "")
    document = result.document
    failure = document["failure"]
    assert isinstance(failure, dict)
    assert failure["kind"] == case.kind, failure
    assert case.message in failure["message"]
    assert (failure["holder"] is None) is (case.kind not in WITH_HOLDER)
    assert (failure["paused_run"] is None) is (case.kind is not Kind.PAUSED_RUN_EXISTS)
    assert (document["started"], document["pid"]) == (False, None)
    assert scratch.workers() == []
    return document, failure, before


def test_every_kind_has_a_case() -> None:
    cases = [*NEW_RUN_CASES.values(), *RESUME_CASES.values()]
    assert {case.kind for case in cases} == set(Kind) - REVIEW_KINDS


@pytest.mark.parametrize("case", NEW_RUN_CASES.values(), ids=NEW_RUN_CASES)
def test_a_new_run_that_fails(case: Case, scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
    document, failure, before = _failed_start(case, scratch, monkeypatch)
    assert document["resumed"] is False
    assert document["pipeline"] == case.arguments[0]
    assert document["working_directory"] == str(scratch.project)
    if case.kind is not Kind.START_UNCONFIRMED:
        assert (document["run_id"], document["log_path"]) == (None, None)
        assert _contents(scratch) == before
        return
    run_id = document["run_id"]
    assert document["log_path"] == str(scratch.runs_dir / f"{run_id}.log")
    assert scratch.files() == {f"{run_id}.json", f"{run_id}.log"}
    assert f"sq run --resume {run_id}" in str(failure["message"])


@pytest.mark.parametrize("case", RESUME_CASES.values(), ids=RESUME_CASES)
def test_a_resume_that_fails(case: Case, scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
    document, failure, before = _failed_start(case, scratch, monkeypatch)
    after = _contents(scratch)
    assert document["resumed"] is True
    assert document["run_id"] == case.arguments[1]
    recorded = {} if case.kind in NO_RECORD else json.loads(before[f"{RUN}.json"] or b"")
    for key in ("pipeline", "working_directory"):
        assert document[key] == recorded.get(key)
    has_log = f"{RUN}.log" in before
    assert document["log_path"] == (str(scratch.runs_dir / f"{RUN}.log") if has_log else None)
    if has_log:
        assert (after.pop(f"{RUN}.log") or b"").startswith(EARLIER_OUTPUT.encode())
        before.pop(f"{RUN}.log")
    assert EARLIER_OUTPUT.strip() not in str(failure["message"])
    assert (after == before) is (case.kind is not Kind.START_UNCONFIRMED)
