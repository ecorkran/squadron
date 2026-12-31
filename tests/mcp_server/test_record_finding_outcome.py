"""``record_finding_outcome`` (slice 483 D6): ``sq review outcome set --json``."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import anyio
import pytest

from squadron.core.file_lock import lock_exclusive_nowait
from squadron.mcp_server.tool_spec import ToolErrorKind
from squadron.metrology.review_outcome_models import OutcomeFinding
from squadron.metrology.review_outcome_store import (
    OUTCOME_LOCK_NAME,
    MetrologyOutcomeStore,
    metrology_outcome_store,
)
from squadron.metrology.store import resolve_store_dir
from squadron.pipeline.actions.review_outcomes import OUTCOME_RECORD_KEY, record_answers
from squadron.pipeline.models import ActionResult
from squadron.review.outcomes.vocabulary import AuthorOutcome, OutcomeSource
from tests.cli.background.support import Scratch, finish, wait_until
from tests.mcp_server.support import Caller, connected_to_squadron, save_review_file
from tests.metrology.review_outcome_builders import outcome_finding, save_record
from tests.pipeline.actions.review_outcome_support import (
    REVIEW_FILE,
    action_context,
    finding,
    review_of,
)

_RECORD = "rout-a"


def _record(project: Path, *findings: OutcomeFinding) -> MetrologyOutcomeStore:
    store = metrology_outcome_store(str(project))
    save_record(project, store, _RECORD, 1, *findings)
    return store


def _outcomes(store: MetrologyOutcomeStore) -> list[AuthorOutcome]:
    record = store.load(_RECORD)
    assert record is not None
    return [recorded.outcome for recorded in record.findings]


def _arguments(project: Path, number: int, **changed: object) -> dict[str, object]:
    return {
        "directory": str(project),
        "review_file": REVIEW_FILE,
        "number": number,
        "outcome": "intended",
        "reason": "by design",
        **changed,
    }


async def _set_all(caller: Caller, project: Path, numbers: Sequence[int]) -> None:
    async with anyio.create_task_group() as calls:
        for number in numbers:
            arguments = _arguments(project, number)
            calls.start_soon(lambda a=arguments: caller.call("record_finding_outcome", **a))


async def test_it_equals_the_command_and_is_read_back(scratch: Scratch, reviewed_project: Path) -> None:
    _record(reviewed_project, outcome_finding(1))
    options = ["--reason", "by design", "--json"]
    printed = scratch.run_sq("review", "outcome", "set", REVIEW_FILE, "1", "intended", *options)
    _record(reviewed_project, outcome_finding(1))
    async with connected_to_squadron() as caller:
        document = await caller.call("record_finding_outcome", **_arguments(reviewed_project, 1))
        review = await caller.call(
            "read_review", directory=str(reviewed_project), review_file=REVIEW_FILE
        )
    assert document == printed.document
    assert document["outcome"] == "intended"
    assert review["findings"][0]["outcome"] == document


async def test_refusals(reviewed_project: Path) -> None:
    answered = outcome_finding(
        2, outcome=AuthorOutcome.FIXED, source=OutcomeSource.REVISER, reason="done"
    )
    async with connected_to_squadron() as caller:

        async def refusal(number: int) -> str:
            kind, message = await caller.failure(
                "record_finding_outcome", **_arguments(reviewed_project, number)
            )
            assert kind == ToolErrorKind.OUTCOME_REFUSED
            return message

        assert "no outcome record for" in await refusal(1)
        store = _record(reviewed_project, outcome_finding(1), answered)
        assert "has no finding 7" in await refusal(7)
        assert "reviser's answer (fixed: done)" in await refusal(2)
    assert _outcomes(store) == [AuthorOutcome.UNANSWERED, AuthorOutcome.FIXED]


async def test_a_project_without_an_identity(temp_git_repo: Path) -> None:
    save_review_file(temp_git_repo)
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure("record_finding_outcome", **_arguments(temp_git_repo, 1))
    assert kind == ToolErrorKind.STORE_FAILED
    assert message


@pytest.mark.parametrize(
    ("changed", "named"),
    [
        ({"reason": " "}, "reason: "),
        ({"outcome": "unanswered"}, "outcome: "),
        ({"outcome": "other"}, "outcome: "),
    ],
)
async def test_wrong_arguments(tmp_path: Path, changed: dict[str, object], named: str) -> None:
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure(
            "record_finding_outcome", **_arguments(tmp_path, 1, **changed)
        )
    assert kind == ToolErrorKind.INVALID_ARGUMENTS
    assert named in message


async def test_calls_at_once_and_a_pipelines_answers_are_all_kept(reviewed_project: Path) -> None:
    by_hand = range(1, 6)
    save_review_file(reviewed_project, findings=7)
    store = _record(reviewed_project, *(outcome_finding(number) for number in range(1, 8)))
    review = review_of(finding(number=6), finding(number=7))
    review.metadata[OUTCOME_RECORD_KEY] = _RECORD
    context = action_context(reviewed_project, store)
    context.prior_outputs["review"] = review
    reply = "Finding 6: wrong - no\nFinding 7: wrong - no"
    dispatched = ActionResult(True, "dispatch", {"response": reply})

    async with connected_to_squadron() as caller, anyio.create_task_group() as writers:
        writers.start_soon(_set_all, caller, reviewed_project, by_hand)
        writers.start_soon(record_answers, context, dispatched)
    assert _outcomes(store) == [AuthorOutcome.INTENDED] * 5 + [AuthorOutcome.WRONG] * 2


async def test_the_command_in_another_process_loses_nothing(
    scratch: Scratch, reviewed_project: Path
) -> None:
    save_review_file(reviewed_project, findings=6)
    store = _record(reviewed_project, *(outcome_finding(number) for number in range(1, 7)))
    commands = [
        scratch.start_sq("review", "outcome", "set", REVIEW_FILE, n, "wrong", "--reason", "no")
        for n in ("1", "2", "3")
    ]
    async with connected_to_squadron() as caller:
        # Set again and again until the commands have ended, so that they do meet.
        while any(command.poll() is None for command in commands):
            await _set_all(caller, reviewed_project, (4, 5, 6))
    for command in commands:
        done = finish(command)
        assert done.code == 0, done.stderr
    assert _outcomes(store) == [AuthorOutcome.WRONG] * 3 + [AuthorOutcome.INTENDED] * 3


async def test_a_cancelled_call_still_finishes_its_write(reviewed_project: Path) -> None:
    store = _record(reviewed_project, outcome_finding(1))
    lock_path = resolve_store_dir(str(reviewed_project)) / OUTCOME_LOCK_NAME
    async with connected_to_squadron() as caller:
        with lock_path.open("a") as held:  # noqa: ASYNC230 - a small local file
            lock_exclusive_nowait(held)
            with anyio.move_on_after(0.5) as call:
                await caller.result("record_finding_outcome", **_arguments(reviewed_project, 1))
            assert call.cancelled_caught
            assert _outcomes(store) == [AuthorOutcome.UNANSWERED]
        await anyio.to_thread.run_sync(
            lambda: wait_until(
                lambda: _outcomes(store) == [AuthorOutcome.INTENDED], "the write", timeout_s=3
            )
        )
