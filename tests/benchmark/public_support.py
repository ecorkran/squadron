"""Test doubles for the public-case slice: a scripted ``docker`` and a scripted harness.

Both are ``ProcessRunner``s that handle only their own program and pass every other
argv to an inner runner, a real ``SubprocessRunner`` by default, so git runs for real
in fixture repositories. Both record every call they handle. ``public_row`` is a stored
dataset row, built from the row captured from the real dataset.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from squadron.core.process_runner import (
    ProcessNotFoundError,
    ProcessResult,
    ProcessRunner,
    ProcessTimedOutError,
    SubprocessRunner,
)

#: Real harness 5.0.2 output and the trial instance's row (see its README).
PUBLIC_HARNESS_FIXTURES = Path(__file__).parent / "fixtures" / "public_harness"
PUBLIC_ROW_FIXTURE = PUBLIC_HARNESS_FIXTURES / "row_sympy__sympy-20590.json"

DOCKER_PROGRAM = "docker"
HARNESS_PROGRAM = "uv"

#: Docker subcommands the double matches. A two-word entry is a command group plus verb.
DOCKER_SUBCOMMANDS = (
    "create",
    "cp",
    "run",
    "rm",
    "inspect",
    "image inspect",
    "exec",
    "ps",
    "pull",
    "version",
    "info",
)
_GROUPS = ("image", "container", "context", "volume", "network")


@dataclass(frozen=True)
class Call:
    """One handled call: the argv plus the keyword arguments the runner received."""

    argv: tuple[str, ...]
    cwd: str | None
    timeout: float


#: A scripted outcome: a result to return, an error to raise, or a function of the call.
Outcome = ProcessResult | Exception | Callable[[Call], ProcessResult]


def docker_ok(argv: Sequence[str] = (), stdout: str = "", stderr: str = "") -> ProcessResult:
    return ProcessResult(tuple(argv), 0, stdout, stderr)


def docker_failed(argv: Sequence[str] = (), code: int = 1, stderr: str = "") -> ProcessResult:
    return ProcessResult(tuple(argv), code, "", stderr)


def docker_timeout(argv: Sequence[str] = (), timeout: float = 1.0) -> ProcessTimedOutError:
    return ProcessTimedOutError(argv, timeout)


def docker_missing() -> ProcessNotFoundError:
    return ProcessNotFoundError(DOCKER_PROGRAM)


def docker_subcommand(argv: Sequence[str]) -> str:
    """The subcommand of a ``docker`` argv, such as ``cp`` or ``image inspect``."""
    if len(argv) < 2 or argv[0] != DOCKER_PROGRAM:
        raise ValueError(f"not a docker argv: {list(argv)}")
    if argv[1] in _GROUPS and len(argv) > 2:
        return f"{argv[1]} {argv[2]}"
    return argv[1]


def _resolve(outcome: Outcome, call: Call) -> ProcessResult:
    if isinstance(outcome, Exception):
        raise outcome
    if isinstance(outcome, ProcessResult):
        return outcome
    return outcome(call)


class DockerScript:
    """A ``ProcessRunner`` that answers ``docker`` argv from a per-subcommand script.

    ``script("cp", docker_ok(), docker_failed())`` answers the first ``cp`` with the
    first outcome, the second with the next, and every later one with the last. A
    docker subcommand with no script fails the test loudly rather than answering.
    """

    def __init__(self, inner: ProcessRunner | None = None) -> None:
        self._inner = inner or SubprocessRunner()
        self._scripts: dict[str, list[Outcome]] = {}
        self._counts: dict[str, int] = {}
        self.calls: list[Call] = []

    def script(self, subcommand: str, *outcomes: Outcome) -> DockerScript:
        if subcommand not in DOCKER_SUBCOMMANDS:
            raise ValueError(f"unknown docker subcommand {subcommand!r}")
        if not outcomes:
            raise ValueError("script needs at least one outcome")
        self._scripts[subcommand] = list(outcomes)
        self._counts[subcommand] = 0
        return self

    def calls_to(self, subcommand: str) -> list[Call]:
        return [c for c in self.calls if docker_subcommand(c.argv) == subcommand]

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
        if not argv or argv[0] != DOCKER_PROGRAM:
            return self._inner.run(
                argv, cwd=cwd, timeout=timeout, env=env, stdin=stdin, replace_env=replace_env
            )
        call = Call(tuple(argv), cwd, timeout)
        self.calls.append(call)
        subcommand = docker_subcommand(argv)
        outcomes = self._scripts.get(subcommand)
        if outcomes is None:
            raise AssertionError(f"no script for docker {subcommand}: {list(argv)}")
        index = min(self._counts[subcommand], len(outcomes) - 1)
        self._counts[subcommand] += 1
        return _resolve(outcomes[index], call)


class HarnessScript:
    """A ``ProcessRunner`` standing in for the ``uv``-run evaluation harness.

    On each ``uv`` call it writes ``files`` (relative path to content) under the call's
    working directory, which is the run's log directory, then answers with ``outcome``
    (a successful empty result by default). The report layout is the caller's, so the
    double does not know it. Every other argv goes to the inner runner.
    """

    def __init__(
        self,
        files: Mapping[str, str] | None = None,
        outcome: Outcome | None = None,
        inner: ProcessRunner | None = None,
    ) -> None:
        self._inner = inner or SubprocessRunner()
        self._files = dict(files or {})
        self._outcome = outcome
        self.calls: list[Call] = []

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
        if not argv or argv[0] != HARNESS_PROGRAM:
            return self._inner.run(
                argv, cwd=cwd, timeout=timeout, env=env, stdin=stdin, replace_env=replace_env
            )
        call = Call(tuple(argv), cwd, timeout)
        self.calls.append(call)
        if cwd is None:
            raise AssertionError("the harness is run with its log directory as cwd")
        for relative, content in self._files.items():
            target = Path(cwd) / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        if self._outcome is None:
            return docker_ok(argv)
        return _resolve(self._outcome, call)


def public_row(**overrides: Any) -> dict[str, Any]:
    """The captured row of ``sympy__sympy-20590``, with *overrides* replacing its fields."""
    row: dict[str, Any] = json.loads(PUBLIC_ROW_FIXTURE.read_text(encoding="utf-8"))
    row.update(overrides)
    return row
