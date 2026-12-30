"""Tests for the runner whose calls share one time limit."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import pytest

from squadron.core import limited_runner
from squadron.core.limited_runner import LimitedRunner
from squadron.core.process_runner import ProcessNotFoundError, ProcessResult, ProcessTimedOutError

ARGV = ("gh", "api")


class Clock:
    def __init__(self) -> None:
        self.now = 100.0

    def monotonic(self) -> float:
        return self.now


class SlowRunner:
    """Each call takes *seconds*, or the time it is given when that is less."""

    def __init__(self, clock: Clock, seconds: float) -> None:
        self._clock = clock
        self._seconds = seconds
        self.timeouts: list[float] = []
        self.others: list[tuple[object, ...]] = []

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        self.timeouts.append(timeout)
        self.others.append((tuple(argv), cwd, env, stdin, replace_env))
        self._clock.now += min(self._seconds, timeout)
        if self._seconds > timeout:
            raise ProcessTimedOutError(argv, timeout)
        return ProcessResult(tuple(argv), 0, "out", "")


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    clock = Clock()
    monkeypatch.setattr(limited_runner, "time", clock)
    return clock


def test_calls_share_the_time(clock: Clock) -> None:
    inner = SlowRunner(clock, seconds=6)
    runner = LimitedRunner(inner)
    with runner.limit(15):
        runner.run(ARGV, cwd=None, timeout=30)
        runner.run(ARGV, cwd=None, timeout=30)
        with pytest.raises(ProcessTimedOutError):
            runner.run(ARGV, cwd=None, timeout=30)
        assert inner.timeouts == [15, 9, 3]
        # Nothing is left, so nothing is started.
        with pytest.raises(ProcessTimedOutError):
            runner.run(ARGV, cwd=None, timeout=30)
    assert len(inner.timeouts) == 3


def test_a_call_keeps_a_shorter_timeout_of_its_own(clock: Clock) -> None:
    inner = SlowRunner(clock, seconds=1)
    runner = LimitedRunner(inner)
    with runner.limit(15):
        runner.run(ARGV, cwd=None, timeout=5)
    assert inner.timeouts == [5]


def test_the_limit_ends_with_the_block(clock: Clock) -> None:
    inner = SlowRunner(clock, seconds=20)
    runner = LimitedRunner(inner)
    with pytest.raises(ProcessTimedOutError), runner.limit(1):
        runner.run(ARGV, cwd=None, timeout=30)
    runner.run(ARGV, cwd=None, timeout=300)
    assert inner.timeouts == [1, 300]


def test_every_argument_reaches_the_inner_runner(clock: Clock) -> None:
    inner = SlowRunner(clock, seconds=0)
    result = LimitedRunner(inner).run(
        ARGV, cwd="/repo", timeout=3, env={"A": "b"}, stdin="in", replace_env=True
    )
    assert inner.others == [(ARGV, "/repo", {"A": "b"}, "in", True)]
    assert result.stdout == "out"


def test_an_inner_error_passes_through() -> None:
    class Missing:
        def run(self, argv: Sequence[str], **_: object) -> ProcessResult:
            raise ProcessNotFoundError(argv[0])

    runner = LimitedRunner(Missing())
    with runner.limit(15), pytest.raises(ProcessNotFoundError):
        runner.run(ARGV, cwd=None, timeout=3)
