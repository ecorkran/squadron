"""The public-case doubles behave as their docstrings say."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.core.process_runner import ProcessNotFoundError, ProcessTimedOutError
from tests.benchmark.public_support import (
    DockerScript,
    HarnessScript,
    docker_failed,
    docker_missing,
    docker_ok,
    docker_subcommand,
    docker_timeout,
)


def _run(runner: DockerScript | HarnessScript, *argv: str, cwd: str | None = None):  # type: ignore[no-untyped-def]
    return runner.run(argv, cwd=cwd, timeout=5.0)


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (("docker", "cp", "a", "b"), "cp"),
        (("docker", "image", "inspect", "x"), "image inspect"),
        (("docker", "ps", "-a"), "ps"),
        (("docker", "exec", "c", "ls"), "exec"),
    ],
)
def test_docker_subcommand(argv: tuple[str, ...], expected: str) -> None:
    assert docker_subcommand(argv) == expected


def test_scripted_outcomes_are_consumed_in_order_and_the_last_repeats() -> None:
    docker = DockerScript().script("cp", docker_ok(), docker_failed(code=3))
    assert _run(docker, "docker", "cp", "a", "b").returncode == 0
    assert _run(docker, "docker", "cp", "a", "b").returncode == 3
    assert _run(docker, "docker", "cp", "a", "b").returncode == 3
    assert len(docker.calls_to("cp")) == 3


def test_errors_and_functions_are_raised_and_called() -> None:
    docker = (
        DockerScript()
        .script("pull", docker_timeout())
        .script("version", docker_missing())
        .script("ps", lambda call: docker_ok(call.argv, stdout="listed"))
    )
    with pytest.raises(ProcessTimedOutError):
        _run(docker, "docker", "pull", "img")
    with pytest.raises(ProcessNotFoundError):
        _run(docker, "docker", "version")
    assert _run(docker, "docker", "ps").stdout == "listed"


def test_unscripted_subcommand_fails_loudly() -> None:
    with pytest.raises(AssertionError, match="no script for docker rm"):
        _run(DockerScript(), "docker", "rm", "c")


def test_other_programs_run_for_real_and_are_not_recorded() -> None:
    docker = DockerScript()
    result = _run(docker, "git", "--version")
    assert result.returncode == 0
    assert docker.calls == []


def test_harness_writes_files_into_its_working_directory(tmp_path: Path) -> None:
    harness = HarnessScript(files={"run/inst/report.json": "{}"})
    result = _run(harness, "uv", "run", "x", cwd=str(tmp_path))
    assert result.returncode == 0
    assert (tmp_path / "run" / "inst" / "report.json").read_text() == "{}"
    assert len(harness.calls) == 1


def test_harness_outcome_can_fail_or_time_out(tmp_path: Path) -> None:
    failing = HarnessScript(outcome=docker_failed(code=2, stderr="boom"))
    assert _run(failing, "uv", "run", cwd=str(tmp_path)).returncode == 2
    timing_out = HarnessScript(outcome=docker_timeout())
    with pytest.raises(ProcessTimedOutError):
        _run(timing_out, "uv", "run", cwd=str(tmp_path))
