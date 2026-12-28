"""Start a configured command when a run ends paused (#302).

Called by ``sq run`` after the run's state is saved and the run lock is released, so the
command can take the lock at once. The command is detached in its own session: it
outlives the terminal, ``sq run`` never waits for it, and a failure to start it is one
logged warning that leaves the run's status and exit code alone.
"""

from __future__ import annotations

import logging
import shlex
import subprocess
from dataclasses import dataclass

from squadron.config.keys import ON_PAUSE_COMMAND_KEY, ON_PAUSE_KINDS_KEY
from squadron.config.manager import get_config
from squadron.pipeline.pause_kind import CheckpointKind, checkpoint_kind
from squadron.pipeline.state import RunState

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PauseCommand:
    """The configured command and the kinds of pause that are left to it (#451)."""

    command: str
    kinds: frozenset[CheckpointKind]


def parse_pause_kinds(value: object) -> frozenset[CheckpointKind]:
    """The kinds that a ``pipeline.on_pause_kinds`` value lists; none for an empty one.

    Raises:
        ValueError: *value* is not a string, or names an unknown kind.
    """
    if not isinstance(value, str):
        raise ValueError(f"{ON_PAUSE_KINDS_KEY} must be a comma-separated string, got {value!r}")
    names = {name.strip().lower() for name in value.split(",")} - {""}
    if unknown := sorted(names - set(CheckpointKind)):
        raise ValueError(
            f"{ON_PAUSE_KINDS_KEY}: unknown kind {', '.join(unknown)} "
            f"(known: {', '.join(CheckpointKind)})"
        )
    return frozenset(CheckpointKind(name) for name in names)


def _configured(cwd: str) -> PauseCommand | None:
    """The command configured for *cwd*; ``None`` when there is none or it cannot be read."""
    try:
        command = get_config(ON_PAUSE_COMMAND_KEY, cwd=cwd)
        if command is None or not str(command).strip():
            return None
        return PauseCommand(str(command), parse_pause_kinds(get_config(ON_PAUSE_KINDS_KEY, cwd=cwd)))
    except (OSError, ValueError) as exc:
        # A malformed file is a ValueError too. A pause must be saved whatever the config file
        # holds. Without the kinds nobody could tell which pauses are the command's, so it
        # does not start either.
        _logger.warning(
            "cannot read %s and %s, so no command starts: %s",
            ON_PAUSE_COMMAND_KEY,
            ON_PAUSE_KINDS_KEY,
            exc,
        )
        return None


def command_takes_pause(cwd: str, state: RunState) -> bool:
    """Whether the pause that *state* records is left to the command configured for *cwd*."""
    configured = _configured(cwd)
    return configured is not None and checkpoint_kind(state) in configured.kinds


def start_pause_command(run_id: str, cwd: str) -> bool:
    """Start ``pipeline.on_pause_command`` with *run_id* as its last argument.

    It starts for a pause of any kind: ``checkpoint.has_pause_command`` tells it whether
    the pause is its own. The command runs in *cwd*. Returns ``True`` when it started;
    ``False`` when the key is unset or the command could not be started (logged at WARNING).
    """
    configured = _configured(cwd)
    if configured is None:
        return False
    try:
        argv = [*shlex.split(configured.command), run_id]
        subprocess.Popen(
            argv,
            cwd=cwd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError) as exc:
        # The run already paused cleanly; a hook that cannot start must not change that.
        _logger.warning(
            "%s %r did not start for run %s: %s",
            ON_PAUSE_COMMAND_KEY,
            configured.command,
            run_id,
            exc,
        )
        return False
    return True
