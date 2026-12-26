"""Running ``sq`` for a start (slice 483 D5, D6, D9), with scripts in its place."""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import anyio
import pytest

from squadron.mcp_server import sq_command
from squadron.mcp_server.server import build_server
from squadron.mcp_server.sq_command import run_start, sq_path
from squadron.mcp_server.tool_spec import (
    STARTS_A_RUN,
    Directory,
    Document,
    ToolArguments,
    ToolErrorKind,
    ToolFailure,
    ToolSpec,
)
from squadron.pipeline.run_liveness import process_alive
from tests.cli.background.support import wait_until
from tests.mcp_server.support import catalog_with, connected, text_of

_RECEIPT = {"kind": "run", "started": True, "run_id": "run-1", "failure": None}

type StandIn = Callable[[str], None]


@pytest.fixture
def stand_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StandIn:
    """Puts a shell script in the place of ``sq``, beside the server's interpreter."""
    directory = tmp_path / "bin"
    directory.mkdir()
    monkeypatch.setattr(sys, "executable", str(directory / "python"))

    def write(script: str) -> None:
        path = directory / "sq"
        path.write_text(f"#!/bin/sh\n{script}\n")
        path.chmod(0o755)

    return write


def _printing(document: object, code: int = 0) -> str:
    return f"cat <<'EOF'\n{json.dumps(document)}\nEOF\nexit {code}"


def _refusal(kind: str, **more: object) -> Document:
    failure = {"kind": kind, "message": "not now", **more}
    return {**_RECEIPT, "started": False, "failure": failure}


async def _failure(directory: Path) -> ToolFailure:
    with pytest.raises(ToolFailure) as caught:
        await run_start(["run"], directory)
    return caught.value


async def test_a_receipt(tmp_path: Path, stand_in: StandIn) -> None:
    stand_in('printf \'{"started": true, "in": "%s", "arguments": "%s"}\' "$PWD" "$*"')
    document = await run_start(["run", "--background", "a b"], tmp_path)
    assert document == {
        "started": True,
        "in": str(tmp_path),
        "arguments": "run --background a b",
    }


@pytest.mark.parametrize("kind", ["checkout_locked", "a_kind_of_a_later_version"])
async def test_a_failure_keeps_its_document(tmp_path: Path, stand_in: StandIn, kind: str) -> None:
    refusal = _refusal(kind, holder={"pid": 42, "run_id": "run-2"})
    stand_in(_printing(refusal, code=1))
    failure = await _failure(tmp_path)
    assert (failure.kind, str(failure), failure.document) == (kind, "not now", refusal)


@pytest.mark.parametrize(
    "script",
    [
        "seq 1 30 >&2; echo 'No such option' >&2; exit 2",
        "seq 1 30 >&2; echo 'No such option' >&2",
        "seq 1 30 >&2; echo 'No such option' >&2; echo '[1]'",
        "seq 1 30 >&2; echo 'No such option' >&2; echo '{\"started\": true'",
    ],
)
async def test_no_document_shows_the_last_lines(tmp_path: Path, stand_in: StandIn, script: str) -> None:
    stand_in(script)
    failure = await _failure(tmp_path)
    assert failure.kind == ToolErrorKind.INTERNAL_ERROR
    assert str(failure).splitlines()[1:] == [*map(str, range(12, 31)), "No such option"]


class _Arguments(ToolArguments):
    directory: Directory


async def _start(arguments: _Arguments) -> Document:
    return await run_start(["run"], arguments.directory)


_START = ToolSpec("start", "", _Arguments, tuple(_RECEIPT), STARTS_A_RUN, _start, False)
_CATALOG = catalog_with({"start": "Starts it."})


async def test_a_script_that_reads_its_input_gets_its_end(tmp_path: Path, stand_in: StandIn) -> None:
    stand_in(f"cat > {tmp_path}/input\n{_printing(_RECEIPT)}")
    async with connected(build_server([_START], _CATALOG)) as caller:
        for _ in range(2):
            assert await caller.call("start", directory=str(tmp_path)) == _RECEIPT
    assert (tmp_path / "input").read_text() == ""


@pytest.mark.parametrize("cancelled", [False, True])
@pytest.mark.parametrize("ignores_sigterm", [False, True])
async def test_a_script_that_never_returns_is_stopped(
    tmp_path: Path,
    stand_in: StandIn,
    monkeypatch: pytest.MonkeyPatch,
    cancelled: bool,
    ignores_sigterm: bool,
) -> None:
    monkeypatch.setattr(sq_command, "START_LIMIT_S", 60.0 if cancelled else 1.0)
    monkeypatch.setattr(sq_command, "STOP_GRACE_S", 0.3)
    trap = "trap '' TERM\n" if ignores_sigterm else ""
    # The loop is the shell itself, so nothing else is left when it is gone.
    stand_in(f"{trap}echo $$ > {tmp_path}/pid\nwhile :; do sleep 0.1; done")
    async with connected(build_server([_START], _CATALOG)) as caller:
        with anyio.move_on_after(1.0 if cancelled else 30) as call:
            result = await caller.result("start", directory=str(tmp_path))
            assert text_of(result).startswith(f"{ToolErrorKind.NO_ANSWER}: ")
            assert "list_runs" in text_of(result)
        assert call.cancelled_caught is cancelled
        pid = int((tmp_path / "pid").read_text())
        await anyio.to_thread.run_sync(
            lambda: wait_until(lambda: process_alive(pid) is False, "sq to end", timeout_s=5)
        )
        stand_in(_printing(_RECEIPT))
        assert await caller.call("start", directory=str(tmp_path)) == _RECEIPT


@pytest.mark.parametrize(("platform", "name"), [("win32", "sq.exe"), ("darwin", "sq"), ("linux", "sq")])
def test_sq_has_the_name_its_platform_installs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str, name: str
) -> None:
    monkeypatch.setattr(sys, "executable", str(tmp_path / "python"))
    monkeypatch.setattr(sys, "platform", platform)
    assert sq_path() == tmp_path / name


def test_without_sq_the_server_does_not_start(tmp_path: Path) -> None:
    code = (
        "import sys; from squadron.mcp_server.server import main\n"
        f"sys.executable = {str(tmp_path / 'python')!r}; main()"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, stdin=subprocess.DEVNULL
    )
    assert (done.returncode, done.stdout) == (1, "")
    (line,) = done.stderr.splitlines()
    assert str(tmp_path / "sq") in line
