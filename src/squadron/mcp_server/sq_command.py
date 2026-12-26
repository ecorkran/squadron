"""Runs ``sq`` for the tools that start a run or a review (slice 483 D5, D6, D9)."""

from __future__ import annotations

import json
import logging
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from contextlib import ExitStack
from pathlib import Path
from typing import cast

import anyio

from squadron.mcp_server.tool_spec import Document, ToolErrorKind, ToolFailure, in_thread

_logger = logging.getLogger(__name__)

#: A start with ``--background`` answers within 35 seconds by itself.
START_LIMIT_S = 45.0
#: How long ``sq`` has to end after SIGTERM, before SIGKILL.
STOP_GRACE_S = 5.0
#: How much of its stderr an error shows when ``sq`` printed no start document.
STDERR_LINES = 20

#: ``sq`` exits with these when it prints a start document.
_DOCUMENT_CODES = (0, 1)


def sq_path() -> Path:
    """The ``sq`` that was installed with this server.

    ``sys.executable`` is not resolved: in a virtual environment it is a link to an
    interpreter outside, which has no ``sq`` beside it. ``shutil.which()`` is not used: on
    Windows it looks in the current directory first.
    """
    name = "sq.exe" if sys.platform == "win32" else "sq"
    return Path(sys.executable).parent / name


async def run_start(arguments: Sequence[str], directory: Path) -> Document:
    """Run ``sq`` with *arguments* in *directory*; the start document of a run that started.

    Raises:
        ToolFailure: the document says why nothing started, there is no document, or ``sq``
            did not end in time and was stopped.
    """
    with _SqProcess(arguments, directory) as process:
        try:
            with anyio.move_on_after(START_LIMIT_S):
                # A thread left behind by the limit or a cancelled call ends with the process.
                await in_thread(process.wait, finish_if_cancelled=False)
                return _started(process)
        finally:
            with anyio.CancelScope(shield=True):
                await in_thread(process.stop, finish_if_cancelled=True)
    raise ToolFailure(
        ToolErrorKind.NO_ANSWER,
        f"sq gave no answer within {START_LIMIT_S:g} seconds and was stopped. The run or review may "
        "have started: list_runs shows it",
    )


class _SqProcess:
    """One ``sq``, which reads nothing and whose output goes to files.

    With pipes, something that ``sq`` started and that outlives it could keep them open and
    so keep this call waiting.
    """

    def __init__(self, arguments: Sequence[str], directory: Path) -> None:
        with ExitStack() as files:
            self._stdout = files.enter_context(tempfile.TemporaryFile())
            self._stderr = files.enter_context(tempfile.TemporaryFile())
            self._process = subprocess.Popen(
                [str(sq_path()), *arguments],
                cwd=directory,
                stdin=subprocess.DEVNULL,
                stdout=self._stdout,
                stderr=self._stderr,
            )
            self._files = files.pop_all()

    def __enter__(self) -> _SqProcess:
        return self

    def __exit__(self, *_: object) -> None:
        self._files.close()

    def wait(self) -> None:
        self._process.wait()

    def stop(self) -> None:
        """End ``sq`` when it still runs. The worker it may have started notices by itself."""
        if self._process.poll() is not None:
            return
        self._process.terminate()
        try:
            self._process.wait(STOP_GRACE_S)
        except subprocess.TimeoutExpired:
            self._process.kill()
            self._process.wait()

    @property
    def code(self) -> int:
        return self._process.returncode

    @property
    def stdout(self) -> str:
        self._stdout.seek(0)
        return self._stdout.read().decode("utf-8", "replace")

    @property
    def stderr(self) -> str:
        self._stderr.seek(0)
        return self._stderr.read().decode("utf-8", "replace")


def _started(process: _SqProcess) -> Document:
    document = _start_document(process.stdout) if process.code in _DOCUMENT_CODES else None
    if document is None:
        _logger.error("sq printed no start document and exited with code %s", process.code)
        last_lines = "\n".join(process.stderr.splitlines()[-STDERR_LINES:])
        raise ToolFailure(
            ToolErrorKind.INTERNAL_ERROR,
            f"sq exited with code {process.code} and no start document. Its last lines:\n{last_lines}",
        )
    if document["started"] is not True:
        failure = cast("dict[str, object]", document["failure"])
        raise ToolFailure(str(failure["kind"]), str(failure["message"]), document)
    return document


def _start_document(text: str) -> Document | None:
    """The document of a start with ``--background``; ``None`` when *text* is something else."""
    try:
        parsed: object = json.loads(text)
    except ValueError:
        return None
    if not isinstance(parsed, dict) or "started" not in parsed:
        return None
    return cast("Document", parsed)
