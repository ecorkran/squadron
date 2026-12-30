"""``run_command_review``: attempts, and runs that did not review the diff (slice 957 Task 9)."""

from __future__ import annotations

import dataclasses
from pathlib import Path
from typing import Any

import pytest
from claude_agent_sdk import CLIConnectionError, Message, ProcessError, ResultMessage

from squadron.config.keys import REVIEW_CALL_TIMEOUT_KEY
from squadron.config.manager import set_config
from squadron.core.usage import CostBasis, RunTelemetry
from squadron.providers.errors import (
    ProviderAPIError,
    ProviderError,
    ProviderTimeoutError,
    ReviewNotPerformedError,
)
from tests.providers.sdk.command_streams import CommandStream, command_stream
from tests.providers.sdk.scripted_client import HANG, ScriptedClient, ScriptedReply
from tests.review.command_review.support import answered, finding, review

_GOOD_TOOL_CALLS = 4


def _cost(stream: list[Message]) -> float:
    result = stream[-1]
    assert isinstance(result, ResultMessage) and result.total_cost_usd is not None
    return result.total_cost_usd


def _continued(stream: list[Message], earlier: list[Message]) -> list[Message]:
    """*stream* as the second command of a connection, whose result reports running totals."""
    result, before = stream[-1], earlier[-1]
    assert isinstance(result, ResultMessage) and isinstance(before, ResultMessage)
    total: Any = {model: dict(entry) for model, entry in (result.model_usage or {}).items()}
    for model, entry in (before.model_usage or {}).items():
        for key, value in entry.items():
            total[model][key] += value
    cost = _cost(stream) + _cost(earlier)
    return [*stream[:-1], dataclasses.replace(result, model_usage=total, total_cost_usd=cost)]


NO_ANSWER = command_stream(CommandStream.NO_ANSWER)


@pytest.mark.parametrize(
    ("replies", "reason", "sent"),
    [
        ([command_stream(CommandStream.DIFF_NOT_READ)], "did not read the diff", 1),
        ([answered(findings=[finding(severity="grave")])], r"schema \(findings\.0\.severity", 1),
        ([answered(tools=False)], "no tool call succeeded", 1),
        ([command_stream(CommandStream.TOP_LEVEL)] * 2, "structured answer", 2),
        ([command_stream(CommandStream.LOGIN_FAILURE)] * 2, "Not logged in", 2),
        ([NO_ANSWER, _continued(answered(tools=False), NO_ANSWER)], "no tool call succeeded", 2),
        ([NO_ANSWER[:-1]], "ended before its result", 1),
        ([answered()[:-1]], "ended before its result", 1),
    ],
    ids=[
        "diff not read",
        "wrong schema",
        "no tool call",
        "top level",
        "login",
        "only the first attempt read the diff",
        "no result message",
        "an answer but no result message",
    ],
)
async def test_the_diff_was_not_reviewed(
    changed_repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    replies: list[ScriptedReply],
    reason: str,
    sent: int,
) -> None:
    client = ScriptedClient(*replies).install(monkeypatch)

    with pytest.raises(ReviewNotPerformedError, match=reason) as caught:
        await review(changed_repo)

    assert len(client.queries) == sent
    assert len(set(client.queries)) == 1
    assert client.disconnects == 1
    assert caught.value.duration_seconds is not None


async def test_the_second_attempt_answers(changed_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    good = _continued(answered(findings=[finding()]), NO_ANSWER)
    client = ScriptedClient(NO_ANSWER, good).install(monkeypatch)

    result = await review(changed_repo)

    assert len(client.queries) == 2 and len(client.options) == 1
    assert [f.title for f in result.findings] == ["It crashes on an empty list."]
    assert result.cost_usd == pytest.approx(_cost(good))
    assert result.tool_calls_made == 2 * _GOOD_TOOL_CALLS


async def test_two_misses_carry_what_both_cost(
    changed_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    second = _continued(NO_ANSWER, NO_ANSWER)
    ScriptedClient(NO_ANSWER, second).install(monkeypatch)

    with pytest.raises(ReviewNotPerformedError) as caught:
        await review(changed_repo)

    error = caught.value
    assert error.cost_usd == pytest.approx(_cost(second))
    assert error.cost_basis is CostBasis.PROVIDER
    assert error.tool_calls_made == 2 * _GOOD_TOOL_CALLS
    assert error.telemetry is not None and error.telemetry.turns and error.telemetry.usage.reported


async def test_a_second_attempt_that_crashes_carries_the_firsts_cost(
    changed_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A crash comes before the attempt's result message, so its own cost is never reported.
    crash = ProcessError("the CLI exited", exit_code=1)
    ScriptedClient(NO_ANSWER, [*NO_ANSWER[:-1], crash]).install(monkeypatch)

    with pytest.raises(ProviderAPIError) as caught:
        await review(changed_repo)

    assert caught.value.cost_usd == pytest.approx(_cost(NO_ANSWER))
    assert caught.value.tool_calls_made == _GOOD_TOOL_CALLS


async def test_a_second_attempts_reported_cost_is_added(
    changed_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    failed = ProviderAPIError("overloaded")
    failed.telemetry = RunTelemetry(turns=1, cost_usd=0.5)
    ScriptedClient(NO_ANSWER, [failed]).install(monkeypatch)

    with pytest.raises(ProviderAPIError) as caught:
        await review(changed_repo)

    assert caught.value.cost_usd == pytest.approx(_cost(NO_ANSWER) + 0.5)


@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        (HANG, ProviderTimeoutError),
        (ProcessError("the CLI exited", exit_code=1), ProviderAPIError),
        (CLIConnectionError("gone"), ProviderError),
    ],
    ids=["deadline", "process", "connection"],
)
async def test_other_failures_keep_their_type(
    changed_repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure: object,
    expected: type[ProviderError],
) -> None:
    set_config(REVIEW_CALL_TIMEOUT_KEY, "1")
    client = ScriptedClient([*NO_ANSWER[:-1], failure]).install(monkeypatch)

    with pytest.raises(expected) as caught:
        await review(changed_repo)

    assert type(caught.value) is expected
    assert len(client.queries) == 1
    assert client.disconnects == 1
