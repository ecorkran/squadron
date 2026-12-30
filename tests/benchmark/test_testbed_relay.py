"""The testbed relay and its wrapper: real sockets, a ``docker exec`` that runs on the host.

The scripted ``docker exec`` runs the relay's shell script with the host's ``bash``, so the
process-group and pid-file logic is the real one; only the container is a plain directory.
Sockets live under ``/tmp`` because pytest's ``tmp_path`` on macOS can pass the 104-byte limit.
"""

from __future__ import annotations

import json
import logging
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest

from squadron.benchmark import testbed_relay
from squadron.benchmark.testbed_relay import (
    EXIT_REFUSED,
    EXIT_RELAY_FAILURE,
    EXIT_STOPPED,
    SOCKET_PATH_LIMIT,
    TestbedRelay,
    exec_argv,
    kill_argv,
    wrapper_script,
)
from squadron.core.process_runner import ProcessResult
from tests.benchmark.public_support import Call, DockerScript, docker_missing

CONTAINER = "case-container"
PID_FILE = re.compile(r"/tmp/testbed-[0-9a-f]+\.pid")
# A length only this process uses: pgrep searches the whole machine, other test workers included.
LONG_SLEEP = f"29.{os.getpid()}"


@pytest.fixture
def box() -> Iterator[Path]:
    path = Path(tempfile.mkdtemp(dir="/tmp", prefix="tb-")).resolve()
    yield path
    shutil.rmtree(path, ignore_errors=True)


def wait_until(condition: Callable[[], bool], seconds: float = 10.0) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.02)
    return condition()


def local_exec(call: Call) -> ProcessResult:
    """Run the script of a ``docker exec`` argv on the host, in its ``-w`` directory."""
    argv = list(call.argv)
    cwd = argv[argv.index("-w") + 1] if "-w" in argv else None
    done = subprocess.run(["bash", "-c", argv[-1]], cwd=cwd, capture_output=True, text=True)
    return ProcessResult(call.argv, done.returncode, done.stdout, done.stderr)


@dataclass
class World:
    box: Path
    tree: Path
    workdir: Path
    socket_path: Path
    docker: DockerScript

    def relay(self, timeout_s: float = 30.0, activation: str = "true") -> TestbedRelay:
        return TestbedRelay(
            self.docker,
            CONTAINER,
            self.tree,
            str(self.workdir),
            activation,
            self.socket_path,
            timeout_s,
        )

    def commands(self) -> list[Call]:
        """The command execs (the ones with a working directory), not the kills."""
        return [c for c in self.docker.calls_to("exec") if "-w" in c.argv]

    def kills(self) -> list[Call]:
        return [c for c in self.docker.calls_to("exec") if "-w" not in c.argv]


@pytest.fixture
def world(box: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    monkeypatch.setattr(testbed_relay, "RELAY_POLL_INTERVAL_S", 0.05)
    tree, workdir = box / "tree", box / "testbed"
    for sub in (tree / "sub", workdir / "sub", box / "elsewhere"):
        sub.mkdir(parents=True)
    docker = DockerScript().script("exec", local_exec)
    return World(box, tree, workdir, box / "r.sock", docker)


def ask(socket_path: Path, argv: list[str], cwd: Path) -> dict[str, object]:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.connect(str(socket_path))
        client.sendall((json.dumps({"argv": argv, "cwd": str(cwd)}) + "\n").encode())
        reply = b""
        while not reply.endswith(b"\n"):
            chunk = client.recv(65536)
            if not chunk:
                break
            reply += chunk
    return json.loads(reply)


def test_a_subdirectory_request_runs_in_the_matching_container_directory(world: World) -> None:
    with world.relay():
        reply = ask(world.socket_path, ["pwd"], world.tree / "sub")
        failing = ask(world.socket_path, ["sh", "-c", "exit 3"], world.tree)
    assert reply["code"] == 0
    assert reply["stdout"] == f"{world.workdir / 'sub'}\n"
    assert failing["code"] == 3
    (first, _) = world.commands()
    assert first.argv[:5] == ("docker", "exec", "-w", str(world.workdir / "sub"), CONTAINER)


def test_arguments_with_spaces_and_quotes_reach_the_exec_as_one_word(world: World) -> None:
    argv = ["printf", "[%s]\n", "-k", "a or b", "it's"]
    with world.relay():
        reply = ask(world.socket_path, argv, world.tree)
    assert reply["stdout"] == "[-k]\n[a or b]\n[it's]\n"
    assert shlex.join(argv) in world.commands()[0].argv[-1]


@pytest.mark.parametrize("where", ["elsewhere", "relative"])
def test_a_cwd_outside_the_tree_is_refused_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture, where: str
) -> None:
    cwd = world.box / "elsewhere" if where == "elsewhere" else Path("sub")
    with caplog.at_level(logging.WARNING), world.relay():
        reply = ask(world.socket_path, ["pwd"], cwd)
    assert reply["code"] == EXIT_REFUSED
    assert "refused" in str(reply["stderr"])
    assert world.commands() == []
    assert any(r.levelno == logging.WARNING and "refused" in r.message for r in caplog.records)


@pytest.mark.parametrize(
    "request_line", [b"not json\n", b'{"argv": [], "cwd": "/"}\n', b'{"argv": ["x"]}\n']
)
def test_a_malformed_request_is_refused_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture, request_line: bytes
) -> None:
    with caplog.at_level(logging.WARNING), world.relay():
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.connect(str(world.socket_path))
            client.sendall(request_line)
            reply = json.loads(client.recv(65536))
    assert reply["code"] == EXIT_REFUSED
    assert world.commands() == []
    assert any("malformed request" in r.message for r in caplog.records)


def test_a_command_past_its_timeout_is_stopped_with_a_warning_and_a_kill_exec(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING), world.relay(timeout_s=0.5):
        reply = ask(world.socket_path, ["sleep", LONG_SLEEP], world.tree)
    assert reply["code"] == EXIT_STOPPED
    assert "stopped" in str(reply["stderr"])
    pid_file = PID_FILE.search(world.commands()[0].argv[-1])
    assert pid_file is not None
    (kill,) = world.kills()
    assert pid_file.group() in kill.argv[-1]
    assert any(
        r.levelno == logging.WARNING and "stopping the command" in r.message for r in caplog.records
    )
    assert subprocess.run(["pgrep", "-f", f"sleep {LONG_SLEEP}"], capture_output=True).returncode == 1


def test_a_disconnect_mid_command_runs_the_kill_exec_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING), world.relay():
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.connect(str(world.socket_path))
        client.sendall(
            (json.dumps({"argv": ["sleep", LONG_SLEEP], "cwd": str(world.tree)}) + "\n").encode()
        )
        assert wait_until(lambda: len(world.commands()) == 1)
        client.close()
        assert wait_until(lambda: len(world.kills()) == 1)
        assert wait_until(
            lambda: (
                subprocess.run(["pgrep", "-f", f"sleep {LONG_SLEEP}"], capture_output=True).returncode
                == 1
            )
        )
    assert any("wrapper disconnected" in r.message for r in caplog.records)


def test_a_silent_connection_is_closed_after_the_request_timeout_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(testbed_relay, "RELAY_REQUEST_TIMEOUT_S", 0.3)
    with caplog.at_level(logging.WARNING), world.relay():
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(5)
            client.connect(str(world.socket_path))
            assert client.recv(10) == b""
    assert any("no complete request" in r.message for r in caplog.records)
    assert world.commands() == []


def test_a_connection_closed_before_a_request_completes_is_logged(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING), world.relay():
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.connect(str(world.socket_path))
            client.sendall(b'{"argv": ["x"')
        assert wait_until(lambda: any("closed before" in r.message for r in caplog.records))


def test_an_over_long_socket_path_raises_before_binding(world: World) -> None:
    long_path = world.box / ("s" * SOCKET_PATH_LIMIT)
    with pytest.raises(OSError, match="limit"):
        with TestbedRelay(world.docker, CONTAINER, world.tree, "/testbed", "true", long_path, 5):
            pytest.fail("must not enter")
    assert not long_path.exists()


def test_a_docker_that_cannot_run_is_a_relay_failure_with_a_warning(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    world.docker.script("exec", docker_missing())
    with caplog.at_level(logging.WARNING), world.relay():
        reply = ask(world.socket_path, ["pwd"], world.tree)
    assert reply["code"] == EXIT_RELAY_FAILURE
    assert "cannot run the command" in str(reply["stderr"])
    assert any(
        r.levelno == logging.WARNING and "cannot run the command" in r.message for r in caplog.records
    )


def test_leaving_the_relay_removes_the_socket_and_stops_a_running_command(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    with caplog.at_level(logging.WARNING), world.relay():
        client.connect(str(world.socket_path))
        client.sendall(
            (json.dumps({"argv": ["sleep", LONG_SLEEP], "cwd": str(world.tree)}) + "\n").encode()
        )
        assert wait_until(lambda: len(world.commands()) == 1)
    client.close()
    assert not world.socket_path.exists()
    assert len(world.kills()) == 1
    assert any("the relay is stopping" in r.message for r in caplog.records)


def test_the_generated_wrapper_returns_output_and_the_exit_code(world: World) -> None:
    script = world.box / "testbed-wrapper"
    script.write_text(wrapper_script(world.socket_path, sys.executable))
    script.chmod(0o755)
    with world.relay():
        ok = subprocess.run(
            [str(script), "sh", "-c", "pwd; echo err >&2; exit 4"],
            cwd=world.tree / "sub",
            capture_output=True,
            text=True,
        )
    assert (ok.returncode, ok.stdout, ok.stderr) == (4, f"{world.workdir / 'sub'}\n", "err\n")


def test_the_wrapper_reports_an_unreachable_relay_and_exits_non_zero(world: World) -> None:
    script = world.box / "testbed-wrapper"
    script.write_text(wrapper_script(world.socket_path, sys.executable))
    script.chmod(0o755)
    done = subprocess.run([str(script), "pwd"], cwd=world.tree, capture_output=True, text=True)
    assert done.returncode == EXIT_RELAY_FAILURE
    assert "cannot reach the relay" in done.stderr


def test_exec_argv_without_a_pid_file_just_activates_then_runs() -> None:
    argv = exec_argv(CONTAINER, "/testbed/sub", "source act", "pytest -q")
    assert argv[:6] == ["docker", "exec", "-w", "/testbed/sub", CONTAINER, "bash"]
    assert argv[-1].startswith("source act || exit ")
    assert argv[-1].endswith("; pytest -q")


def test_kill_argv_names_the_pid_file_and_the_container() -> None:
    argv = kill_argv(CONTAINER, "/tmp/testbed-ab.pid")
    assert argv[:3] == ["docker", "exec", CONTAINER]
    assert "/tmp/testbed-ab.pid" in argv[-1]


def test_two_requests_at_once_each_get_their_own_reply(world: World) -> None:
    replies: list[dict[str, object]] = []

    def one(word: str) -> None:
        replies.append(ask(world.socket_path, ["sh", "-c", f"sleep 0.3; echo {word}"], world.tree))

    with world.relay():
        threads = [threading.Thread(target=one, args=(w,)) for w in ("a", "b")]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(10)
    assert sorted(str(r["stdout"]) for r in replies) == ["a\n", "b\n"]
