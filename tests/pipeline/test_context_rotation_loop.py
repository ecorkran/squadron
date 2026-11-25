"""``dispatch_within_ceiling``: the rotation loop (slice 951 Data Flow steps 8-13)."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, cast

import pytest
from claude_agent_sdk import ClaudeSDKError

from squadron.core.usage import RunTelemetry
from squadron.pipeline.context_ceiling import (
    MAX_ROTATIONS,
    ContextGauge,
    ContextLimits,
    RotationCause,
)
from squadron.pipeline.context_report import ContextReport
from squadron.pipeline.context_rotation import (
    ROTATION_NOTICE,
    dispatch_within_ceiling,
)
from squadron.pipeline.sdk_session import SDKExecutionSession, SeedSource
from squadron.pipeline.sdk_turns import SessionReply
from squadron.providers.errors import ContextCeilingError, ProviderError

LIMITS = ContextLimits(rotate_tokens=200, ceiling_tokens=500, warn_share=0.8)
STEP_PROMPT = "implement the slice"
INSTRUCTIONS = "summarise"
MODEL = "step-model"


def _spend(cost: float) -> RunTelemetry:
    telemetry = RunTelemetry()
    telemetry.fold_result(turns=1, usage=None, cost_usd=cost)
    return telemetry


@dataclass
class Dispatch:
    """One scripted dispatch: how it ends, what it says, what it counted, what it spent."""

    text: str = ""
    stop: RotationCause | None = None  # None: the dispatch finishes
    pre_check: bool = False  # stopped with no query: ceiling_reached and no stop_cause
    first_tokens: int = 100
    last_tokens: int = 250
    requests: int = 1
    cost: float = 1.0
    waited: int = 0
    stopped: int = 0
    shells: int = 0
    error: ProviderError | None = None


@dataclass
class Capture:
    text: str = "the summary"
    requests: int = 1
    cost: float = 0.5
    waited: int = 0
    error: ProviderError | None = None


@dataclass
class FakeSession:
    """A scripted stand-in for ``SDKExecutionSession`` around a real gauge."""

    dispatches: list[Dispatch]
    captures: list[Capture] = field(default_factory=lambda: [Capture() for _ in range(40)])
    seed_error: BaseException | None = None
    context_gauge: ContextGauge = field(default_factory=ContextGauge)
    background_tasks_waited: int = 0
    background_tasks_stopped: int = 0
    background_shells_running: int = 0
    prompts: list[str] = field(default_factory=list[str])
    seeds: list[tuple[str, SeedSource]] = field(default_factory=list[tuple[str, SeedSource]])
    models: list[str] = field(default_factory=list[str])
    capture_instructions: list[str] = field(default_factory=list[str])

    async def dispatch(self, prompt: str) -> SessionReply:
        self.prompts.append(prompt)
        step = self.dispatches.pop(0)
        gauge = self.context_gauge
        gauge.begin_dispatch(LIMITS, head=None)
        self.background_tasks_waited = step.waited
        self.background_tasks_stopped = step.stopped
        self.background_shells_running = step.shells
        if step.error is not None:
            step.error.telemetry = _spend(step.cost)
            raise step.error
        self._count(step.requests, step.last_tokens, step.first_tokens)
        if step.stop is not None:
            gauge.stopped, gauge.stop_cause = True, step.stop
        if step.pre_check:
            gauge.stopped, gauge.stop_cause = True, None
        return SessionReply(text=step.text, telemetry=_spend(step.cost), ceiling_reached=gauge.stopped)

    async def capture_summary(self, instructions: str) -> SessionReply:
        self.capture_instructions.append(instructions)
        step = self.captures.pop(0)
        self.context_gauge.begin_dispatch(LIMITS, head=None)
        self._count(step.requests, 260, None)
        self.background_tasks_waited = step.waited
        self.background_tasks_stopped = 0
        self.background_shells_running = 0
        if step.error is not None:
            raise step.error
        return SessionReply(text=step.text, telemetry=_spend(step.cost))

    async def seed_context(self, text: str, source: SeedSource) -> None:
        self.seeds.append((text, source))
        if self.seed_error is not None:
            raise self.seed_error
        self.context_gauge.reset_connection()

    async def set_model(self, model_id: str) -> None:
        self.models.append(model_id)

    def _count(self, requests: int, last: int, first: int | None) -> None:
        gauge = self.context_gauge
        gauge.requests += requests
        gauge.tokens_sum += last * requests
        gauge.peak_tokens = max(gauge.peak_tokens, last)
        gauge.last_tokens = last
        if first is not None and gauge.first_tokens is None:
            gauge.first_tokens = first


async def _run(
    session: FakeSession,
    *,
    prompt: str = STEP_PROMPT,
    report: ContextReport | None = None,
    after_rotation: str | None = None,
) -> SessionReply:
    return await dispatch_within_ceiling(
        cast(SDKExecutionSession, session),
        prompt,
        step_prompt=STEP_PROMPT,
        instructions=INSTRUCTIONS,
        model_id=MODEL,
        report=report or ContextReport(),
        after_rotation=after_rotation,
    )


def _stopped(cause: RotationCause = RotationCause.COMMIT, **kwargs: Any) -> Dispatch:
    return Dispatch(stop=cause, **kwargs)


@pytest.mark.asyncio
async def test_no_rotation_passes_the_reply_through() -> None:
    session = FakeSession([Dispatch(text='{"verdict": "PASS"}')])
    report = ContextReport()

    reply = await _run(session, report=report)

    assert reply.text == '{"verdict": "PASS"}'
    assert reply.telemetry.cost_usd == pytest.approx(1.0)
    assert not reply.ceiling_reached
    assert (report.rotations, report.ceiling_rotations) == (0, 0)
    assert session.seeds == []


@pytest.mark.asyncio
async def test_rotations_are_counted_by_cause_and_every_turn_is_the_same_size() -> None:
    causes = [RotationCause.COMMIT, RotationCause.CEILING] * 3
    session = FakeSession([*(_stopped(cause) for cause in causes), Dispatch(text="done")])
    report = ContextReport()

    reply = await _run(session, report=report)

    assert reply.text == "done"
    assert (report.rotations, report.ceiling_rotations) == (6, 3)
    assert len(session.prompts) == 7
    assert session.prompts[0] == STEP_PROMPT
    assert session.prompts[1] == session.prompts[6]
    assert session.prompts[1].startswith(ROTATION_NOTICE)
    assert session.models == [MODEL] * 6
    assert {source for _, source in session.seeds} == {SeedSource.COMPACT}


@pytest.mark.asyncio
async def test_a_first_request_over_the_ceiling_raises() -> None:
    session = FakeSession([_stopped(RotationCause.CEILING, first_tokens=500)])

    with pytest.raises(ContextCeilingError, match="pipeline.context_ceiling_tokens"):
        await _run(session)

    assert session.seeds == []


@pytest.mark.asyncio
async def test_the_rotation_cap_raises() -> None:
    session = FakeSession([_stopped() for _ in range(MAX_ROTATIONS + 1)])
    report = ContextReport()

    with pytest.raises(ContextCeilingError, match=str(MAX_ROTATIONS)) as raised:
        await _run(session, report=report)

    assert "pipeline.context_ceiling_tokens" in str(raised.value)
    assert report.rotations == MAX_ROTATIONS


@pytest.mark.asyncio
async def test_a_blank_summary_raises_and_seeds_nothing() -> None:
    session = FakeSession([_stopped()], captures=[Capture(text="   \n")])

    with pytest.raises(ContextCeilingError, match="empty"):
        await _run(session)

    assert session.seeds == []


@pytest.mark.asyncio
async def test_a_rotated_continuation_gets_its_rules_and_not_its_stale_prompt() -> None:
    session = FakeSession([_stopped(), _stopped(), Dispatch(text="done")])

    await _run(session, prompt="9 unchecked items; first: 4.1", after_rotation="keep going")

    assert session.prompts[0] == "9 unchecked items; first: 4.1"
    for rotated in session.prompts[1:]:
        assert rotated == f"{ROTATION_NOTICE}\n\n{STEP_PROMPT}\n\nkeep going"


@pytest.mark.asyncio
async def test_the_summary_text_is_not_part_of_the_reply() -> None:
    session = FakeSession(
        [_stopped(text="before"), Dispatch(text='{"ok": true}')],
        captures=[Capture(text="SECRET SUMMARY")],
    )

    reply = await _run(session)

    assert "SECRET SUMMARY" not in reply.text
    assert reply.text == 'before\n\n{"ok": true}'


@pytest.mark.asyncio
async def test_a_json_reply_after_a_rotation_survives_unchanged() -> None:
    session = FakeSession([_stopped(), Dispatch(text='{"ok": true}')])

    assert (await _run(session)).text == '{"ok": true}'


@pytest.mark.asyncio
async def test_telemetry_is_combined_over_dispatches_and_captures() -> None:
    session = FakeSession([_stopped(cost=1.0), Dispatch(cost=2.0)], captures=[Capture(cost=0.5)])

    reply = await _run(session)

    assert reply.telemetry.cost_usd == pytest.approx(3.5)
    assert reply.telemetry.turns == 3


@pytest.mark.asyncio
async def test_background_counters_are_summed_over_calls_sharing_one_report() -> None:
    first = FakeSession(
        [_stopped(waited=1, stopped=1, shells=2), Dispatch(waited=2)],
        captures=[Capture(waited=3)],
    )
    report = ContextReport()
    await _run(first, report=report)
    assert (
        first.background_tasks_waited,
        first.background_tasks_stopped,
        first.background_shells_running,
    ) == (6, 1, 2)

    second = FakeSession([Dispatch(waited=4)])
    await _run(second, report=report)

    assert second.background_tasks_waited == 10  # the report's step total, both calls


@pytest.mark.asyncio
async def test_a_capture_that_raises_is_still_absorbed() -> None:
    session = FakeSession(
        [_stopped(requests=2)],
        captures=[Capture(requests=3, error=ProviderError("capture failed"))],
    )
    report = ContextReport()

    with pytest.raises(ProviderError, match="capture failed"):
        await _run(session, report=report)

    assert report.requests == 5


@pytest.mark.parametrize("seed_error", [ClaudeSDKError("connect failed"), Exception("timed out")])
@pytest.mark.asyncio
async def test_a_failed_reseed_becomes_a_provider_error_carrying_the_spend(
    seed_error: BaseException,
) -> None:
    session = FakeSession([_stopped(cost=1.0)], captures=[Capture(cost=0.5)], seed_error=seed_error)

    with pytest.raises(ProviderError) as raised:
        await _run(session)

    assert type(raised.value) is ProviderError
    assert raised.value.telemetry is not None
    assert raised.value.telemetry.cost_usd == pytest.approx(1.5)


@pytest.mark.asyncio
async def test_a_provider_error_from_reseed_passes_through_with_the_spend() -> None:
    session = FakeSession([_stopped(cost=1.0)], seed_error=ProviderError("budget"))

    with pytest.raises(ProviderError, match="budget") as raised:
        await _run(session)

    assert raised.value.telemetry is not None
    assert raised.value.telemetry.cost_usd == pytest.approx(1.5)


@pytest.mark.asyncio
async def test_a_dispatch_error_carries_the_spend_of_earlier_rounds() -> None:
    session = FakeSession(
        [_stopped(cost=1.0), Dispatch(cost=2.0, error=ProviderError("stalled"))],
        captures=[Capture(cost=0.5)],
    )

    with pytest.raises(ProviderError) as raised:
        await _run(session)

    assert raised.value.telemetry is not None
    assert raised.value.telemetry.cost_usd == pytest.approx(3.5)


@pytest.mark.asyncio
async def test_a_pre_check_stop_rotates_as_a_ceiling_rotation_without_double_counting() -> None:
    session = FakeSession(
        [Dispatch(pre_check=True, requests=0), Dispatch(text="done", requests=2)],
        captures=[Capture(text="captured summary", requests=1)],
    )
    report = ContextReport()

    await _run(session, report=report)

    assert (report.rotations, report.ceiling_rotations) == (1, 1)
    assert session.seeds == [("captured summary", SeedSource.COMPACT)]
    assert report.requests == 3  # the capture's one and the second dispatch's two


@pytest.mark.asyncio
async def test_the_summary_is_requested_with_the_given_instructions() -> None:
    session = FakeSession([_stopped(), Dispatch()])

    await _run(session)

    assert session.capture_instructions == [INSTRUCTIONS]


@pytest.mark.parametrize(
    ("cause", "level", "fragment"),
    [
        (RotationCause.COMMIT, logging.INFO, "and a commit landed"),
        (RotationCause.CEILING, logging.WARNING, "reached the ceiling (500)"),
    ],
)
@pytest.mark.asyncio
async def test_each_rotation_logs_at_its_cause_level(
    caplog: pytest.LogCaptureFixture, cause: RotationCause, level: int, fragment: str
) -> None:
    session = FakeSession([_stopped(cause), Dispatch()])

    with caplog.at_level(logging.INFO):
        await _run(session)

    records = [r for r in caplog.records if "rotating the session" in r.getMessage()]
    assert len(records) == 1
    assert records[0].levelno == level
    assert fragment in records[0].getMessage()
    assert "rotation 1" in records[0].getMessage()
