"""Typed interface to Context Forge CLI operations.

Centralizes all CF subprocess calls behind a single client class
with typed return values, replacing scattered subprocess.run() calls.
"""

from __future__ import annotations

import json
import logging
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

from squadron.core.executables import resolve_argv
from squadron.core.subprocess_text import TEXT_DECODING

#: cf's document root, relative to the project. Paths inside cf documents
#: (frontmatter ``lld:``/``parent:``, body references) are relative to it.
DOCS_ROOT = "project-documents"
#: Where cf keeps architecture documents and slice plans, relative to the project.
ARCHITECTURE_DIR = f"{DOCS_ROOT}/user/architecture"
#: The installed ai-project-guide's version marker, relative to the project.
GUIDE_VERSION_FILE = f"{DOCS_ROOT}/ai-project-guide/.context-forge-guide-version"
#: The installed guide's rule files, relative to the project.
GUIDE_RULES_DIR = f"{DOCS_ROOT}/ai-project-guide/project-guides/rules"


def architecture_doc_path(value: str) -> str:
    """The project-relative path of an architecture document or slice plan cf named.

    cf reports a bare stem, which lives in ``ARCHITECTURE_DIR``. A value containing ``/``
    is already a project-relative path and is returned unchanged, as is an empty value.
    """
    if not value or "/" in value:
        return value
    name = value if value.endswith(".md") else f"{value}.md"
    return f"{ARCHITECTURE_DIR}/{name}"


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class ContextForgeNotAvailable(Exception):
    """Raised when the ``cf`` CLI is not installed or not on PATH."""


class ContextForgeError(Exception):
    """Raised when a ``cf`` command fails (non-zero exit or bad output).

    ``code`` is cf's own error code when the failure came as its ``--json`` error
    envelope (``REVIEW_GATE_BLOCKED``, for one), else ``None``. Match on it, not on
    the message text.
    """

    def __init__(self, message: str, *, code: str | None = None) -> None:
        super().__init__(message)
        self.code = code


def _command_error(args: list[str], stderr: str) -> ContextForgeError:
    """The error for a failed ``cf`` command, reading cf's JSON error envelope if that is
    what ``stderr`` holds: ``{"error": true, "code": ..., "message": ..., "suggestion": ...}``."""
    prefix = f"cf {' '.join(args)}: "
    try:
        envelope: object = json.loads(stderr)
    except json.JSONDecodeError:
        # Plain-text stderr, which is what cf prints without --json.
        return ContextForgeError(prefix + stderr)
    if not isinstance(envelope, dict):
        return ContextForgeError(prefix + stderr)
    fields = cast("dict[str, object]", envelope)
    message, code = fields.get("message"), fields.get("code")
    if not isinstance(message, str) or not isinstance(code, str):
        return ContextForgeError(prefix + stderr)
    suggestion = fields.get("suggestion")
    hint = f" {suggestion}" if isinstance(suggestion, str) and suggestion else ""
    return ContextForgeError(f"{prefix}{message}{hint} [{code}]", code=code)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class SliceEntry:
    """A single slice from ``cf list slices --json``."""

    index: int
    name: str
    design_file: str | None
    status: str
    retroactive: bool


@dataclass
class TaskEntry:
    """A single task group from ``cf list tasks --json``."""

    index: int
    files: list[str] = field(default_factory=lambda: [])
    completed: int = 0  # checked task items
    total: int = 0  # all task items


@dataclass
class WorktreeEntry:
    """A registered worktree from ``cf worktree list --json``."""

    name: str
    worktree_path: str


@dataclass
class ProjectInfo:
    """Project metadata from ``cf get --json``."""

    arch_file: str
    slice_plan: str
    phase: str
    slice: str
    name: str


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


_logger = logging.getLogger(__name__)


def cf_project_name() -> str:
    """The ``project:`` frontmatter value, from Context Forge.

    Lives beside the client rather than in the review CLI, where it was a
    private helper that a second command then had to reach across a module
    boundary to import (383 review, F007). It is a Context-Forge integration
    concern, and both review commands are its callers rather than its owner.

    The degradation is deliberate and pre-existing: a review authored where cf
    cannot answer writes ``project: unknown`` rather than guessing a name from
    the directory, which is the behaviour issue fixed in ``ac01838c`` (the value
    used to be hardcoded ``squadron``).
    """
    try:
        return ContextForgeClient().get_project().name
    except (ContextForgeNotAvailable, ContextForgeError) as exc:
        _logger.warning("Could not resolve project name from ContextForge: %s", exc)
        return "unknown"


class ContextForgeClient:
    """Typed interface to Context Forge CLI operations."""

    def __init__(self, cwd: Path | None = None, timeout_s: int | None = None) -> None:
        """*cwd* is the directory cf runs in (cf resolves the project from it);
        *timeout_s* bounds each call. ``None`` keeps the process cwd / no bound."""
        self._cf_version: str | None = None
        self._cwd = cwd
        self._timeout_s = timeout_s

    def _exec(self, args: list[str], *, check: bool) -> subprocess.CompletedProcess[str]:
        """Run ``cf`` with this client's cwd and timeout.

        Raises:
            ContextForgeNotAvailable: if ``cf`` is not on PATH.
            ContextForgeError: on timeout, or on non-zero exit when *check*.
        """
        try:
            return subprocess.run(
                resolve_argv(["cf", *args]),
                capture_output=True,
                text=True,
                **TEXT_DECODING,
                check=check,
                cwd=self._cwd,
                timeout=self._timeout_s,
            )
        except FileNotFoundError as exc:
            raise ContextForgeNotAvailable(
                "'cf' (Context-Forge CLI) is not installed or not on PATH."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise ContextForgeError(f"cf {' '.join(args)}: timed out after {self._timeout_s}s") from exc
        except subprocess.CalledProcessError as exc:
            stderr = exc.stderr.strip() if exc.stderr else str(exc)
            raise _command_error(args, stderr) from exc

    def _run(self, args: list[str]) -> str:
        """Run a ``cf`` CLI command and return stdout.

        Raises:
            ContextForgeNotAvailable: if ``cf`` is not on PATH.
            ContextForgeError: if the command exits non-zero or times out.
        """
        return self._exec(args, check=True).stdout

    def run(self, args: list[str]) -> str:
        """Public form of ``_run`` for callers outside this module."""
        return self._run(args)

    def run_json(self, args: list[str]) -> Any:
        """Public form of ``_run_json`` for callers outside this module."""
        return self._run_json(args)

    def run_report(self, args: list[str]) -> dict[str, Any]:
        """Run a ``cf`` command that reports as JSON and return the object.

        Unlike ``_run_json``, exit code 1 is not an error here: cf's report
        commands print their error envelope to stdout and exit 1, so both
        exit 0 and exit 1 are parsed. Interpreting the object (version,
        envelope) is the caller's job.

        Raises:
            ContextForgeNotAvailable: if ``cf`` is not on PATH.
            ContextForgeError: on any other exit code, stdout that is not a
                JSON object, or a timeout; includes stderr.
        """
        result = self._exec(args, check=False)
        command = f"cf {' '.join(args)}"
        stderr = result.stderr.strip()
        if result.returncode not in (0, 1):
            raise ContextForgeError(f"{command}: exit {result.returncode}: {stderr}")
        try:
            data: object = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise ContextForgeError(f"{command}: invalid JSON output: {exc}: {stderr}") from exc
        if not isinstance(data, dict):
            raise ContextForgeError(f"{command}: output is not a JSON object: {stderr}")
        return cast("dict[str, Any]", data)

    def _run_json(self, args: list[str]) -> Any:
        """Run a ``cf`` CLI command and parse stdout as JSON.

        Raises:
            ContextForgeError: if stdout is not valid JSON.
        """
        stdout = self._run(args)
        try:
            return json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise ContextForgeError(f"cf {' '.join(args)}: invalid JSON output: {exc}") from exc

    def cf_version(self) -> str:
        """``cf --version``, read once per client instance and cached.

        Raises:
            ContextForgeNotAvailable: if ``cf`` is not on PATH.
            ContextForgeError: if the command fails or prints nothing.
        """
        if self._cf_version is None:
            version = self._run(["--version"]).strip()
            if not version:
                raise ContextForgeError("cf --version: empty output")
            self._cf_version = version
        return self._cf_version

    def is_available(self) -> bool:
        """Return True if ``cf`` is installed and responsive."""
        try:
            self._run(["--version"])
        except ContextForgeNotAvailable:
            return False
        return True

    @staticmethod
    def _list_args(kind: str, plan: str | None) -> list[str]:
        """``cf list {kind} [archIndex] --json`` — *plan* reads that plan
        instead of the active one, without changing cf state."""
        return ["list", kind, *([plan] if plan is not None else []), "--json"]

    def list_slices(self, plan: str | None = None) -> list[SliceEntry]:
        """Return all slices from ``cf list slices [plan] --json``."""
        data: dict[str, Any] = self._run_json(self._list_args("slices", plan))
        raw_entries: list[dict[str, Any]] = data.get("entries", [])
        return [self._slice_entry(e) for e in raw_entries]

    @staticmethod
    def _slice_entry(raw: dict[str, Any]) -> SliceEntry:
        """Build a ``SliceEntry``; ``retroactive`` has no default (440 D11)."""
        if "retroactive" not in raw:
            raise ContextForgeError(
                f"cf list slices: entry {raw.get('index')} has no 'retroactive' field; "
                "sq requires a cf with slice 263 (0.19.18 or later)"
            )
        return SliceEntry(
            index=int(raw["index"]),
            name=str(raw["name"]),
            design_file=raw.get("designFile"),
            status=str(raw.get("status", "")),
            retroactive=bool(raw["retroactive"]),
        )

    def list_tasks(self, plan: str | None = None) -> list[TaskEntry]:
        """Return all task groups from ``cf list tasks [plan] --json``."""
        raw_entries: list[dict[str, Any]] = self._run_json(self._list_args("tasks", plan))
        return [
            TaskEntry(
                index=int(e["index"]),
                files=e.get("files", []),
                completed=int(e["completed"]),
                total=int(e["total"]),
            )
            for e in raw_entries
        ]

    def set_slice(self, slice_id: str) -> str:
        """Make *slice_id* cf's current slice; returns cf's stdout."""
        return self._run(["set", "slice", slice_id])

    def get_project(self) -> ProjectInfo:
        """Return project metadata from ``cf get --json``.

        CF's JSON shape uses ``fileArch``, ``fileSlicePlan``, ``fileSlice``,
        and ``developmentPhase`` — these are the file-discovery fields CF
        populates by scanning the slice plan. The legacy ``slice`` /
        ``taskFile`` "tag" fields were removed from CF's output and are not
        read.

        ``fileSlice`` is the slice filename stem (e.g.
        ``"157-slice.precompact-hook-for-interactive-claude-code"``). We
        extract the leading numeric index for ``ProjectInfo.slice`` so
        consumers (and template placeholders like ``{slice}``) see ``"157"``
        — matching what ``cf status`` displays. If the stem doesn't start
        with digits, the full stem is returned as a graceful fallback.
        """
        data: dict[str, Any] = self._run_json(["get", "--json"])
        arch_file = architecture_doc_path(str(data.get("fileArch", "")))

        file_slice = str(data.get("fileSlice", ""))
        slice_match = re.match(r"^(\d+)", file_slice)
        slice_index = slice_match.group(1) if slice_match else file_slice

        return ProjectInfo(
            arch_file=arch_file,
            slice_plan=str(data.get("fileSlicePlan", "")),
            phase=str(data.get("developmentPhase", "")),
            slice=slice_index,
            name=str(data.get("name") or "unknown"),
        )

    def list_worktrees(self) -> list[WorktreeEntry]:
        """Return the worktrees registered with cf, from ``cf worktree list --json``.

        Raises:
            ContextForgeNotAvailable: if ``cf`` is not on PATH.
            ContextForgeError: if the command fails or the output has no ``worktrees`` list.
        """
        data: dict[str, Any] = self._run_json(["worktree", "list", "--json"])
        raw_entries = data.get("worktrees")
        if not isinstance(raw_entries, list):
            raise ContextForgeError("cf worktree list --json: output has no 'worktrees' list")
        entries: list[WorktreeEntry] = []
        for raw in cast("list[object]", raw_entries):
            if not isinstance(raw, dict) or "worktreePath" not in raw:
                raise ContextForgeError(
                    f"cf worktree list --json: entry has no 'worktreePath': {raw!r}"
                )
            entry = cast("dict[str, Any]", raw)
            entries.append(
                WorktreeEntry(name=str(entry.get("name", "")), worktree_path=str(entry["worktreePath"]))
            )
        return entries

    def get_config(self, key: str) -> str:
        """Return a CF config value from ``cf config get <key> --json``.

        Returns the raw string value, or ``""`` when the key is unset (CF
        reports ``source: "default"`` with an empty value for optional keys).
        Non-string values are stringified; callers wanting another type
        should convert and validate themselves.

        Raises:
            ContextForgeNotAvailable: if ``cf`` is not on PATH.
            ContextForgeError: if the key is unknown or output is not JSON.
        """
        data: dict[str, Any] = self._run_json(["config", "get", key, "--json"])
        value = data.get("value")
        return "" if value is None else str(value)
