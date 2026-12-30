"""Real ``sq`` processes without a real model (slices 482 and 484).

A background run is only itself in processes of its own, so its tests start them. What
the processes meet is made here: a model server on localhost whose answers can be held
back, a ``HOME`` that names it, a stand-in ``cf``, and a project with small pipelines.
``review_project.py`` adds what the reviews need, and ``code_host.py`` a pull request.
"""

from __future__ import annotations

import json
import os
import pty
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Generator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import StrEnum
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from squadron.pipeline.background_review import BackgroundReview, BackgroundReviewStore
from squadron.pipeline.owned_record import RUNNING_STATUS
from squadron.pipeline.run_liveness import process_alive
from squadron.pipeline.state import RunState, StateManager
from tests.conftest import run_test_git

SQ = Path(sys.executable).parent / "sq"
WORKER_MODULE = "squadron.cli.background.worker"
ALIAS = "stub"
OTHER_ALIAS = "other"
#: Long enough for a loaded machine; a test that reaches it has failed.
PATIENCE_S = 60.0
_POLL_S = 0.05

_DISPATCH = f"dispatch:\n      name: ask\n      model: {ALIAS}\n      prompt: hello\n"
_LOOP = "steps:\n  - loop:\n      name: rounds\n      max: 1\n"
_BODY = f"      steps:\n        - dispatch:\n            model: {ALIAS}\n            prompt: hello\n"

ONE_CALL = "one-call"
LOCKING = "locking"
PAUSING = "pausing"
NEEDS_CF = "needs-cf"
WITH_WORD = "with-word"
TWO_CALLS = "two-calls"
OWN_MODEL = "own-model"
NO_MODEL = "no-model"
PAUSING_ON_MODEL = "pausing-on-model"

PIPELINES = {
    # One model call.
    ONE_CALL: f"description: d\nparams: {{}}\nsteps:\n  - {_DISPATCH}",
    # Takes the run lock and holds it while the model answers. Then it fails, as it has no
    # review to commit for; only the lock matters.
    LOCKING: f"description: d\nparams: {{}}\n{_LOOP}      commit_each_iteration: true\n{_BODY}",
    # Pauses after one model call, as ``loop_exhausted``.
    PAUSING: "description: d\nparams:\n  word: hello\n"
    f"{_LOOP}      until: review.pass\n      on_exhaust: checkpoint\n{_BODY}",
    # Asks ``cf`` for the project before the run is recorded.
    NEEDS_CF: f"description: d\nparams: {{}}\nsteps:\n  - {_DISPATCH}"
    "  - commit:\n      message: m\n      paths: [README.md]\n",
    WITH_WORD: f"description: d\nparams:\n  word: required\nsteps:\n  - {_DISPATCH}",
    # Its second step is named ``again``.
    TWO_CALLS: f"description: d\nparams: {{}}\nsteps:\n  - {_DISPATCH}"
    f"  - {_DISPATCH.replace('name: ask', 'name: again')}",
    # Runs on the model of ``--model``.
    OWN_MODEL: f"description: d\nparams:\n  model: {ALIAS}\nsteps:\n"
    '  - dispatch:\n      name: ask\n      model: "{model}"\n      prompt: hello\n',
    # ``PAUSING``, on the model of ``--model``.
    PAUSING_ON_MODEL: f"description: d\nparams:\n  model: {ALIAS}\n"
    f"{_LOOP}      until: review.pass\n      on_exhaust: checkpoint\n"
    '      steps:\n        - dispatch:\n            model: "{model}"\n            prompt: hello\n',
    # Names no model, so only ``--model`` gives it one.
    NO_MODEL: "description: d\nparams: {}\nsteps:\n"
    "  - dispatch:\n      name: ask\n      prompt: hello\n",
}


#: Takes the terminal on its input as its own, runs a command and stays, as a shell would.
_CALLER = """
import fcntl, pathlib, subprocess, sys, termios, time
fcntl.ioctl(0, termios.TIOCSCTTY, 0)
done = subprocess.run(sys.argv[2:], stdout=subprocess.PIPE)
target = pathlib.Path(sys.argv[1])
target.with_suffix(".part").write_bytes(done.stdout)
target.with_suffix(".part").rename(target)
time.sleep(600)
"""


def wait_until[T](probe: Callable[[], T | None], what: str, timeout_s: float = PATIENCE_S) -> T:
    """The first result of *probe* that is true; an assertion error when none comes."""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if result := probe():
            return result
        time.sleep(_POLL_S)
    raise AssertionError(f"timed out waiting for {what}")


@dataclass(frozen=True)
class Asked:
    """One request to the stub model."""

    model: str  # the model id
    prompt: str  # the last message
    number: int  # 1 for the first request


@dataclass(frozen=True)
class HttpError:
    """An answer that is no answer. The client asks again after 429 and 5xx, not after 400."""

    status: int = 400
    message: str = "the stub model refuses"


type Reply = str | HttpError


class StubModel:
    """``chat/completions`` on localhost, as ``providers/openai/agent.py`` reads it.

    ``reply`` gives the answer to each request; a held request asks it when it is released.
    """

    def __init__(self) -> None:
        self.reply: Callable[[Asked], Reply] = lambda _: "hello"
        self.requests = 0
        self.asked: list[str] = []  # the model id of each request
        self.prompts: list[str] = []  # the last message of each request
        self._count_lock = threading.Lock()
        self._answer = threading.Event()
        self._answer.set()
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self._server.daemon_threads = True
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_address[1]}/v1"

    def hold(self) -> None:
        """Keep every answer back until ``release()``."""
        self._answer.clear()

    def release(self) -> None:
        self._answer.set()

    def wait_for_request(self, count: int = 1) -> None:
        wait_until(lambda: self.requests >= count, f"model request {count}")

    def close(self) -> None:
        self.release()
        self._server.shutdown()
        self._server.server_close()

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                with stub._count_lock:
                    stub.asked.append(body["model"])
                    stub.prompts.append(body["messages"][-1]["content"])
                    stub.requests += 1
                    asked = Asked(stub.asked[-1], stub.prompts[-1], stub.requests)
                stub._answer.wait()
                try:
                    self._send(stub.reply(asked), asked.model)
                except OSError:
                    pass  # a test killed the process that asked

            def _send(self, reply: Reply, model: str) -> None:
                refused = isinstance(reply, HttpError)
                self.send_response(reply.status if refused else 200)
                self.send_header("Content-Type", "application/json" if refused else "text/event-stream")
                self.end_headers()
                self.wfile.write(_error_body(reply) if refused else _answer_stream(reply, model))

            def log_message(self, format: str, *args: object) -> None:
                """Say nothing on the test's stderr."""

        return Handler


def _error_body(error: HttpError) -> bytes:
    return json.dumps({"error": {"message": error.message, "type": "stub"}}).encode()


def _answer_stream(text: str, model: str) -> bytes:
    common = {"id": "1", "object": "chat.completion.chunk", "created": 1, "model": model}
    choice = {"index": 0, "delta": {"role": "assistant", "content": text}, "finish_reason": None}
    stop = {"index": 0, "delta": {}, "finish_reason": "stop"}
    usage = {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}
    chunks = [
        {**common, "choices": [choice]},
        {**common, "choices": [stop]},
        {**common, "choices": [], "usage": usage},
    ]
    events = [json.dumps(chunk) for chunk in chunks] + ["[DONE]"]
    return "".join(f"data: {event}\n\n" for event in events).encode()


class CfMode(StrEnum):
    ANSWER = "answer"
    FAIL = "fail"
    HANG = "hang"


_CF_SCRIPT = """#!/bin/sh
here=$(dirname "$0")
case "$(cat "$here/mode")" in
  hang) echo $$ >> "$here/hanging"; exec sleep 600 ;;
  fail) echo "no project here" >&2; exit 1 ;;
esac
case "$*" in
  "get --json") cat "$here/project.json" ;;
  "list slices --json") cat "$here/slices.json" ;;
  "list tasks --json") cat "$here/tasks.json" ;;
  "config get "*) echo '{"value": ""}' ;;
  *) echo "stand-in cf: unexpected arguments: $*" >&2; exit 64 ;;
esac
"""


class StandInCf:
    """A ``cf`` for ``PATH`` that answers what ``ContextForgeClient`` asks, fails, or hangs."""

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        directory.mkdir()
        script = directory / "cf"
        script.write_text(_CF_SCRIPT)
        script.chmod(0o755)
        self.describe({"name": "scratch", "developmentPhase": "6"}, slices=[], tasks=[])
        self.set(CfMode.ANSWER)

    def set(self, mode: CfMode) -> None:
        (self.directory / "mode").write_text(mode.value)

    def describe(
        self,
        project: Mapping[str, object],
        slices: Sequence[Mapping[str, object]],
        tasks: Sequence[Mapping[str, object]],
    ) -> None:
        """Set what ``get``, ``list slices`` and ``list tasks`` answer with ``--json``."""
        answers = {"project": project, "slices": {"entries": slices}, "tasks": tasks}
        for name, answer in answers.items():
            (self.directory / f"{name}.json").write_text(json.dumps(answer))

    def wait_for_hanging(self) -> int:
        """The process id of the ``cf`` that hangs, once one does."""
        return wait_until(self._last_hanging, "cf to hang")

    def kill_hanging(self) -> None:
        for pid in self._hanging():
            _kill(pid)

    def _last_hanging(self) -> int | None:
        return next(reversed(self._hanging()), None)

    def _hanging(self) -> list[int]:
        path = self.directory / "hanging"
        return [int(line) for line in path.read_text().split()] if path.exists() else []


@dataclass(frozen=True)
class Finished:
    code: int
    stdout: str
    stderr: str

    @property
    def document(self) -> dict[str, object]:
        """Standard output, which must be one JSON object and nothing else."""
        return json.loads(self.stdout)


@dataclass
class Scratch:
    """A project, its model and its ``cf``, for ``sq`` processes."""

    project: Path
    model: StubModel
    cf: StandInCf
    _started: list[subprocess.Popen[str]] = field(default_factory=list)

    @property
    def manager(self) -> StateManager:
        return StateManager()

    @property
    def runs_dir(self) -> Path:
        return self.manager.runs_dir

    @property
    def reviews(self) -> BackgroundReviewStore:
        return BackgroundReviewStore()

    def files(self) -> set[str]:
        """The records and logs in the runs directory."""
        return {path.name for path in self.runs_dir.iterdir() if path.suffix in (".json", ".log")}

    def start_sq(self, *arguments: str, cwd: Path | None = None) -> subprocess.Popen[str]:
        """Start ``sq`` in a session of its own; it is killed when the test ends."""
        process = subprocess.Popen(
            [str(SQ), *arguments],
            cwd=cwd or self.project,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        self._started.append(process)
        return process

    def run_sq(
        self, *arguments: str, cwd: Path | None = None, timeout_s: float = PATIENCE_S
    ) -> Finished:
        """Run ``sq`` to its end."""
        return finish(self.start_sq(*arguments, cwd=cwd), timeout_s)

    def run_sq_from_a_lost_terminal(self, *arguments: str) -> dict[str, object]:
        """Start work in the background from a terminal. Then the caller's process group is
        killed and the terminal closed. Returns the receipt."""
        written = self.cf.directory / "receipt.json"
        ours, theirs = pty.openpty()
        caller = subprocess.Popen(
            [sys.executable, "-c", _CALLER, str(written), str(SQ), *arguments],
            cwd=self.project,
            stdin=theirs,
            stdout=theirs,
            stderr=theirs,
            start_new_session=True,
        )
        os.close(theirs)
        try:
            wait_until(written.exists, "the receipt")
            receipt = json.loads(written.read_text())
            assert receipt["started"] is True
        finally:
            os.killpg(caller.pid, signal.SIGKILL)
            caller.wait()
            os.close(ours)
        return receipt

    def workers(self) -> list[int]:
        """The background workers of this test, by the ``HOME`` of the log in their arguments."""
        # Runs and reviews keep their logs in two directories, both below this one.
        home = str(Path.home() / ".config" / "squadron")
        listing = subprocess.run(
            ["ps", "-axww", "-o", "pid=,command="], capture_output=True, text=True, check=True
        )
        mine = [
            line.split(None, 1)[0]
            for line in listing.stdout.splitlines()
            if WORKER_MODULE in line and home in line
        ]
        return [int(pid) for pid in mine]

    def wait_for_status(self, run_id: str, status: str) -> RunState:
        def reached() -> RunState | None:
            if not self.manager.has_record(run_id):
                return None
            state = self.manager.load(run_id)
            return state if state.status == status else None

        return wait_until(reached, f"{run_id} to be {status}")

    def wait_for_review(self, receipt: Mapping[str, object]) -> BackgroundReview:
        """The record of the background review of *receipt*, once it has ended."""
        review_id = str(receipt["run_id"])

        def ended() -> BackgroundReview | None:
            review = self.reviews.load(review_id)
            return None if review.status == RUNNING_STATUS else review

        return wait_until(ended, f"{review_id} to end")

    def clean_up(self) -> None:
        """End every process the test started, so a failing test leaves none."""
        for process in self._started:
            if process.poll() is None:
                _kill_group(process.pid)
            process.communicate()
        for pid in self.workers():
            _kill_group(pid)
        self.cf.kill_hanging()
        self.model.close()


@contextmanager
def scratch_project(
    repository: Path, cf_directory: Path, monkeypatch: pytest.MonkeyPatch
) -> Generator[Scratch]:
    """Make *repository* a project whose ``sq`` processes meet a stub model and a stand-in ``cf``.

    ``HOME`` is the one ``hermetic_environment`` made; the processes inherit it.
    """
    model = StubModel()
    write_home(Path.home(), model)
    write_pipelines(repository)
    run_test_git(repository, "add", "-A")
    run_test_git(repository, "commit", "-q", "-m", "pipelines")
    cf = StandInCf(cf_directory)
    monkeypatch.setenv("PATH", f"{cf.directory}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.chdir(repository)
    made = Scratch(repository, model, cf)
    try:
        yield made
    finally:
        made.clean_up()


def finish(process: subprocess.Popen[str], timeout_s: float = PATIENCE_S) -> Finished:
    stdout, stderr = process.communicate(timeout=timeout_s)
    return Finished(process.returncode, stdout, stderr)


def wait_for_end(pid: int) -> None:
    """Wait until *pid* is gone; it is no child of the test, so nobody has to reap it."""
    wait_until(lambda: process_alive(pid) is False, f"process {pid} to end")


def write_home(home: Path, model: StubModel) -> None:
    """Name the stub server as a profile and give it an alias. Localhost needs no key."""
    config = home / ".config" / "squadron"
    config.mkdir(parents=True, exist_ok=True)
    (config / "providers.toml").write_text(
        f'[profiles.{ALIAS}]\nprovider = "openai"\nbase_url = "{model.url}"\n'
    )
    (config / "models.toml").write_text(
        f'[aliases.{ALIAS}]\nprofile = "{ALIAS}"\nmodel = "stub-model"\n'
        f'[aliases.{OTHER_ALIAS}]\nprofile = "{ALIAS}"\nmodel = "other-model"\n'
    )


def write_pipelines(project: Path) -> None:
    directory = project / "project-documents" / "user" / "pipelines"
    directory.mkdir(parents=True)
    for name, text in PIPELINES.items():
        (directory / f"{name}.yaml").write_text(text)


def _kill(pid: int) -> None:
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass  # it ended by itself


def _kill_group(leader: int) -> None:
    try:
        os.killpg(leader, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass  # nothing is left; macOS says so with PermissionError
