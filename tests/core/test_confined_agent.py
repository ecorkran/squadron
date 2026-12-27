"""A confined agent stops what it started and nothing else, by any way of sending a signal."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Iterator

import pytest

from squadron.core import confined_agent

pytestmark = [
    pytest.mark.skipif(
        confined_agent.unsupported_reason() is not None, reason="this kernel cannot confine signals"
    ),
    # There the outsider would be in the agent's own sandbox, where a kill is allowed.
    pytest.mark.skipif(
        sys.platform == "darwin" and confined_agent.in_seatbelt(),
        reason="the tests themselves run in a macOS sandbox",
    ),
]

_AS_BASH = (
    "from squadron.core import confined_agent as c; c.find_claude = lambda: '/bin/bash'; c.main()"
)
_TIMEOUT_S = 60


def _confined(script: str) -> subprocess.CompletedProcess[str]:
    """Run *script* as the agent: ``squadron-agent`` with bash in the place of ``claude``."""
    return subprocess.run(
        [sys.executable, "-c", _AS_BASH, "-c", script],
        capture_output=True,
        text=True,
        timeout=_TIMEOUT_S,
        check=False,
    )


@pytest.fixture
def outsider() -> Iterator[subprocess.Popen[bytes]]:
    """A process that someone else runs."""
    process = subprocess.Popen(["sleep", "300"])
    yield process
    process.kill()
    process.wait()


def test_kill_of_an_outside_process_is_refused(outsider: subprocess.Popen[bytes]) -> None:
    done = _confined(f"kill -9 {outsider.pid}")

    assert done.returncode != 0
    assert "not permitted" in done.stderr
    assert outsider.poll() is None


def test_a_program_that_signals_by_itself_is_refused(outsider: subprocess.Popen[bytes]) -> None:
    done = _confined(f"'{sys.executable}' -c 'import os; os.kill({outsider.pid}, 9)'")

    assert "PermissionError" in done.stderr
    assert outsider.poll() is None


def test_the_agent_stops_its_own_child_and_its_detached_process() -> None:
    done = _confined(
        "sleep 300 & kill $! && echo child; "
        "pid=$(nohup sleep 300 >/dev/null 2>&1 & echo $!); kill $pid && echo detached"
    )

    assert done.stdout.split() == ["child", "detached"], done.stderr


def test_an_agent_started_by_a_confined_agent_starts_and_stays_confined(
    outsider: subprocess.Popen[bytes],
) -> None:
    done = _confined(f"'{sys.executable}' -c \"{_AS_BASH}\" -c 'echo started; kill {outsider.pid}'")

    assert done.stdout.split() == ["started"], done.stderr
    assert outsider.poll() is None


def test_ps_works() -> None:
    done = _confined("ps -A -o pid= | head -1")

    assert done.stdout.strip().isdigit(), done.stderr


def test_exit_code_and_arguments_pass_through() -> None:
    done = _confined('printf "%s" "two words"; exit 7')

    assert (done.stdout, done.returncode) == ("two words", 7)


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS sandboxes")
def test_another_macos_sandbox_is_not_taken_for_squadrons() -> None:
    ask = "from squadron.core.confined_agent import unsupported_reason; print(unsupported_reason())"
    other = [confined_agent.SANDBOX_EXEC, "-p", "(version 1)(allow default)", sys.executable, "-c", ask]

    done = subprocess.run(other, capture_output=True, text=True, timeout=_TIMEOUT_S, check=True)
    assert "another macOS sandbox" in done.stdout

    assert _confined(f"'{sys.executable}' -c '{ask}'").stdout.strip() == "None"
