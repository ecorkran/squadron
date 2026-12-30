"""A process runner whose calls can share one time limit."""

from __future__ import annotations

import time
from collections.abc import Generator, Mapping, Sequence
from contextlib import contextmanager

from squadron.core.process_runner import ProcessResult, ProcessRunner, ProcessTimedOutError


class LimitedRunner:
    """A ``ProcessRunner`` that can hold a group of calls to one limit.

    Each call has a timeout of its own, so several slow calls together can take far
    longer than any of them may. Inside ``limit()`` a call gets at most what is left.
    """

    def __init__(self, runner: ProcessRunner) -> None:
        self._runner = runner
        self._ends_at: float | None = None

    @contextmanager
    def limit(self, seconds: float) -> Generator[None]:
        """Let the calls made in this block take *seconds* together."""
        before = self._ends_at
        self._ends_at = time.monotonic() + seconds
        try:
            yield
        finally:
            self._ends_at = before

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
        if self._ends_at is not None:
            left = self._ends_at - time.monotonic()
            if left <= 0:
                raise ProcessTimedOutError(argv, 0)
            timeout = min(timeout, left)
        return self._runner.run(
            argv, cwd=cwd, timeout=timeout, env=env, stdin=stdin, replace_env=replace_env
        )
