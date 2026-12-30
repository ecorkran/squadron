"""The host-side relay that runs ``testbed`` commands in one container (slice 429 D11).

The producer never holds the Docker socket. It runs ``testbed <command>``, a small script
that sends its arguments and current directory over a Unix socket to this relay, which
runs the command with ``docker exec`` in the one container it was bound to and sends the
output and exit code back. A request names no container.

Each request is one JSON line, ``{"argv": [...], "cwd": "..."}``; the wrapper keeps the
connection open, with no half-close, until the reply, one JSON line,
``{"code": int, "stdout": str, "stderr": str}``.

Every failure is logged at WARNING and reaches the wrapper as a non-zero code and a message
on stderr: a ``cwd`` outside the tree (refused), a command past its timeout or a wrapper that
went away (the command's process group is killed in the container), a connection that never
completes a request (closed).
"""

from __future__ import annotations

import json
import logging
import select
import shlex
import socket
import sys
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import TracebackType
from typing import Self, cast

from squadron.core.process_runner import ProcessResult, ProcessRunner, ProcessTimedOutError
from squadron.replay.history_free_sandbox import PROCESS_FAILURES

_logger = logging.getLogger(__name__)

#: A connection must send a complete request within this many seconds, or it is closed.
RELAY_REQUEST_TIMEOUT_S = 10.0
#: How often a running command's client socket is checked for a disconnect.
RELAY_POLL_INTERVAL_S = 0.5
#: How long the relay waits for a command to end after killing its process group.
RELAY_KILL_WAIT_S = 10.0
#: Largest request line accepted; an argv longer than this is refused.
RELAY_MAX_REQUEST_BYTES = 1 << 20
#: ``sun_path`` size including its terminating NUL on the platform (macOS 104, Linux 108).
SOCKET_PATH_LIMIT = 104 if sys.platform == "darwin" else 108

DOCKER_PROGRAM = "docker"
#: Where each request's process-group id is written, inside the container.
PID_FILE_DIR = "/tmp"
#: Exit codes the relay itself replies with (the shell's conventions).
EXIT_REFUSED = 126
EXIT_STOPPED = 124
EXIT_RELAY_FAILURE = 125
EXIT_ACTIVATION_FAILED = 97


def new_pid_file() -> str:
    """A per-request path, in the container, for the command's process-group id."""
    return f"{PID_FILE_DIR}/testbed-{uuid.uuid4().hex}.pid"


def exec_argv(
    container: str,
    workdir: str,
    activation: str,
    command_text: str,
    pid_file: str | None = None,
) -> list[str]:
    """The ``docker exec`` argv that runs *command_text* in *workdir* with the environment active.

    With ``pid_file`` the command is a background job of a job-control shell, so it leads its
    own process group (its pid is the group id), and the pid is written to ``pid_file`` for
    ``kill_argv``. Job control is switched off again at once, or the shell prints a status
    line into stderr for every failing command. The shell waits for the command and exits with
    its status. Without a ``pid_file`` the command simply runs after the activation.
    """
    guard = f"{activation} || exit {EXIT_ACTIVATION_FAILED}"
    if pid_file is None:
        script = f"{guard}; {command_text}"
    else:
        quoted = shlex.quote(pid_file)
        script = (
            f"{guard}; set -m; {command_text} & set +m; echo $! > {quoted}; "
            f"wait $!; code=$?; rm -f {quoted}; exit $code"
        )
    return [DOCKER_PROGRAM, "exec", "-w", workdir, container, "bash", "-c", script]


def kill_argv(container: str, pid_file: str) -> list[str]:
    """The ``docker exec`` argv that kills the process group whose id is in *pid_file*.

    Killing the ``docker exec`` client alone would leave the command running in the container.
    """
    script = f'kill -KILL -- "-$(cat {shlex.quote(pid_file)})"'
    return [DOCKER_PROGRAM, "exec", container, "bash", "-c", script]


_WRAPPER_TEMPLATE = """#!{interpreter}
import json, os, socket, sys

SOCKET_PATH = {socket_path!r}
EXIT_RELAY_FAILURE = {failure}

request = json.dumps({{"argv": sys.argv[1:], "cwd": os.getcwd()}}) + "\\n"
try:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.connect(SOCKET_PATH)
        connection.sendall(request.encode())
        reply = b""
        while not reply.endswith(b"\\n"):
            chunk = connection.recv(65536)
            if not chunk:
                break
            reply += chunk
except OSError as error:
    sys.stderr.write("testbed: cannot reach the relay: %s\\n" % error)
    sys.exit(EXIT_RELAY_FAILURE)
if not reply.endswith(b"\\n"):
    sys.stderr.write("testbed: the relay closed the connection without a reply\\n")
    sys.exit(EXIT_RELAY_FAILURE)
answer = json.loads(reply)
sys.stdout.write(answer["stdout"])
sys.stderr.write(answer["stderr"])
sys.exit(answer["code"])
"""


def wrapper_script(socket_path: Path, interpreter: str) -> str:
    """The ``testbed`` script text: send argv and the cwd, print the reply, exit with its code."""
    return _WRAPPER_TEMPLATE.format(
        interpreter=interpreter, socket_path=str(socket_path), failure=EXIT_RELAY_FAILURE
    )


@dataclass
class _Run:
    """What a command's worker thread produced."""

    result: ProcessResult | None = None
    error: Exception | None = None


class TestbedRelay:
    """Context manager: listen on *socket_path* and run each accepted request in *container*."""

    __test__ = False  # not a pytest class, whatever imports it

    def __init__(
        self,
        runner: ProcessRunner,
        container: str,
        tree: Path,
        workdir: str,
        activation: str,
        socket_path: Path,
        command_timeout_s: float,
    ) -> None:
        self._runner = runner
        self._container = container
        self._tree = tree.resolve()
        self._workdir = workdir
        self._activation = activation
        self._socket_path = socket_path
        self._command_timeout_s = command_timeout_s
        self._stopping = threading.Event()
        self._server: socket.socket | None = None
        self._acceptor: threading.Thread | None = None
        self._handlers: list[threading.Thread] = []

    def __enter__(self) -> Self:
        encoded = str(self._socket_path).encode()
        if len(encoded) >= SOCKET_PATH_LIMIT:
            raise OSError(
                f"the relay socket path is {len(encoded)} bytes; the limit is "
                f"{SOCKET_PATH_LIMIT - 1}: {self._socket_path}"
            )
        self._socket_path.unlink(missing_ok=True)  # left by a killed run in a reused home
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            server.bind(str(self._socket_path))
            server.listen()
        except OSError:
            server.close()
            raise
        server.settimeout(RELAY_POLL_INTERVAL_S)
        self._server = server
        self._acceptor = threading.Thread(target=self._accept_loop, name="testbed-relay", daemon=True)
        self._acceptor.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._stopping.set()
        if self._acceptor is not None:
            self._acceptor.join(RELAY_KILL_WAIT_S)
        if self._server is not None:
            self._server.close()
        self._socket_path.unlink(missing_ok=True)
        for handler in list(self._handlers):
            handler.join(RELAY_KILL_WAIT_S * 2)

    def _accept_loop(self) -> None:
        assert self._server is not None
        while not self._stopping.is_set():
            try:
                connection, _ = self._server.accept()
            except TimeoutError:
                continue
            except OSError:
                return  # the listening socket was closed: the relay is stopping
            handler = threading.Thread(target=self._serve, args=(connection,), daemon=True)
            self._handlers = [h for h in self._handlers if h.is_alive()] + [handler]
            handler.start()

    def _serve(self, connection: socket.socket) -> None:
        with connection:
            request = self._read_request(connection)
            if request is None:
                return
            argv, cwd = request
            container_dir = self._container_dir(cwd)
            if container_dir is None:
                self._refuse(connection, f"cwd {cwd} is not inside the tree {self._tree}")
                return
            self._run_command(connection, argv, container_dir)

    def _read_request(self, connection: socket.socket) -> tuple[list[str], str] | None:
        """One request line, or ``None`` after replying a refusal or closing the connection."""
        deadline = time.monotonic() + RELAY_REQUEST_TIMEOUT_S
        data = b""
        while b"\n" not in data:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                _logger.warning(
                    "testbed relay: no complete request within %ss; closing", RELAY_REQUEST_TIMEOUT_S
                )
                return None
            connection.settimeout(remaining)
            try:
                chunk = connection.recv(65536)
            except TimeoutError:
                continue  # the loop's deadline check logs and closes
            except OSError as exc:
                _logger.warning("testbed relay: connection failed before a complete request: %s", exc)
                return None
            if not chunk:
                _logger.warning("testbed relay: connection closed before a complete request")
                return None
            data += chunk
            if len(data) > RELAY_MAX_REQUEST_BYTES:
                self._refuse(connection, f"request longer than {RELAY_MAX_REQUEST_BYTES} bytes")
                return None
        parsed = _parse_request(data.split(b"\n", 1)[0])
        if isinstance(parsed, str):
            self._refuse(connection, parsed)
            return None
        return parsed

    def _container_dir(self, cwd: str) -> str | None:
        """The container directory matching *cwd*, or ``None`` when it is outside the tree."""
        path = Path(cwd)
        if not path.is_absolute():
            return None
        try:
            relative = path.resolve().relative_to(self._tree)
        except ValueError:
            return None
        return str(PurePosixPath(self._workdir) / relative.as_posix())

    def _refuse(self, connection: socket.socket, message: str) -> None:
        _logger.warning("testbed relay: refused: %s", message)
        _reply(connection, EXIT_REFUSED, "", f"testbed: refused: {message}\n")

    def _run_command(self, connection: socket.socket, argv: list[str], container_dir: str) -> None:
        pid_file = new_pid_file()
        command = exec_argv(
            self._container, container_dir, self._activation, shlex.join(argv), pid_file
        )
        run, done = _Run(), threading.Event()
        threading.Thread(target=self._exec, args=(command, run, done), daemon=True).start()
        deadline = time.monotonic() + self._command_timeout_s
        while not done.wait(RELAY_POLL_INTERVAL_S):
            if self._stopping.is_set():
                reason = "the relay is stopping"
            elif _client_gone(connection):
                self._stop_command(pid_file, done, "the wrapper disconnected")
                return
            elif time.monotonic() >= deadline:
                reason = f"it ran past {self._command_timeout_s}s"
            else:
                continue
            self._stop_command(pid_file, done, reason)
            _reply(connection, EXIT_STOPPED, "", f"testbed: stopped: {reason}\n")
            return
        self._reply_result(connection, run, pid_file, done)

    def _exec(self, command: list[str], run: _Run, done: threading.Event) -> None:
        """Worker thread: run the exec; its outcome is read by the handler once *done* is set."""
        try:
            run.result = self._runner.run(
                command, cwd=None, timeout=self._command_timeout_s + RELAY_KILL_WAIT_S
            )
        except PROCESS_FAILURES as exc:
            run.error = exc
        except Exception as exc:  # noqa: BLE001 - thread boundary: reported to the client, not lost
            _logger.exception("testbed relay: the exec raised")
            run.error = exc
        finally:
            done.set()

    def _reply_result(
        self, connection: socket.socket, run: _Run, pid_file: str, done: threading.Event
    ) -> None:
        if run.result is not None:
            _reply(connection, run.result.returncode, run.result.stdout, run.result.stderr)
            return
        if isinstance(run.error, ProcessTimedOutError):
            self._stop_command(pid_file, done, f"the exec passed its {run.error.timeout}s bound")
            _reply(connection, EXIT_STOPPED, "", f"testbed: stopped: {run.error}\n")
            return
        _logger.warning("testbed relay: cannot run the command: %s", run.error)
        _reply(connection, EXIT_RELAY_FAILURE, "", f"testbed: cannot run the command: {run.error}\n")

    def _stop_command(self, pid_file: str, done: threading.Event, reason: str) -> None:
        """Kill the command's process group in the container and wait for its exec to end."""
        _logger.warning("testbed relay: stopping the command in %s: %s", self._container, reason)
        try:
            killed = self._runner.run(
                kill_argv(self._container, pid_file), cwd=None, timeout=RELAY_KILL_WAIT_S
            )
        except PROCESS_FAILURES as exc:
            _logger.warning("testbed relay: the kill exec failed: %s", exc)
        else:
            if killed.returncode != 0:
                _logger.warning(
                    "testbed relay: the kill exec exited %s: %s",
                    killed.returncode,
                    killed.stderr.strip(),
                )
        if not done.wait(RELAY_KILL_WAIT_S):
            _logger.warning(
                "testbed relay: the command still runs %ss after the kill", RELAY_KILL_WAIT_S
            )


def _parse_request(line: bytes) -> tuple[list[str], str] | str:
    """The ``(argv, cwd)`` of a request line, or the reason it is malformed."""
    try:
        request: object = json.loads(line)
    except ValueError as exc:
        return f"malformed request: {exc}"
    if not isinstance(request, dict):
        return "malformed request: not a JSON object"
    fields = cast(dict[str, object], request)
    argv, cwd = fields.get("argv"), fields.get("cwd")
    if not isinstance(argv, list) or not argv:
        return "malformed request: argv must be a non-empty list of strings"
    words = [word for word in cast(list[object], argv) if isinstance(word, str)]
    if len(words) != len(cast(list[object], argv)):
        return "malformed request: argv must be a non-empty list of strings"
    if not isinstance(cwd, str):
        return "malformed request: cwd must be a string"
    return words, cwd


def _client_gone(connection: socket.socket) -> bool:
    """Whether the wrapper has closed its end; any bytes it sends meanwhile are dropped."""
    readable, _, _ = select.select([connection], [], [], 0)
    if not readable:
        return False
    try:
        if connection.recv(1, socket.MSG_PEEK) == b"":
            return True
        connection.recv(65536)
    except ConnectionError:
        return True
    return False


def _reply(connection: socket.socket, code: int, stdout: str, stderr: str) -> None:
    payload = json.dumps({"code": code, "stdout": stdout, "stderr": stderr}) + "\n"
    try:
        connection.settimeout(RELAY_REQUEST_TIMEOUT_S)
        connection.sendall(payload.encode())
    except OSError as exc:
        _logger.warning("testbed relay: cannot send the reply (exit %s): %s", code, exc)
