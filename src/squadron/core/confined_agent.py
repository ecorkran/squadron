"""``squadron-agent``: start Claude Code so that it can only signal processes it started.

The Agent SDK runs this in place of the ``claude`` binary (``providers/sdk/confinement.py``
decides when). It puts itself under a kernel rule and then becomes ``claude``, so every
command the agent runs inherits the rule: ``kill``, ``pkill`` or any program's own call.
An agent once ran ``pkill -f cat -x``, which on macOS matched everything in /Applications.

- macOS: a Seatbelt profile whose one restriction is on signals.
- Linux: a Landlock domain with the signal scope, ABI 6 and later (kernel 6.12).

It prevents accidents and is not a security boundary: an agent can still ask another
program to stop something for it. It imports nothing heavy: it runs before every agent.
"""

from __future__ import annotations

import ctypes
import os
import shutil
import struct
import sys
from importlib.util import find_spec
from pathlib import Path
from typing import Final

#: The console script in ``pyproject.toml`` that runs :func:`main`.
LAUNCHER_NAME: Final = "squadron-agent"

#: Set for a confined agent and all it runs, to tell squadron's macOS sandbox from another.
CONFINED_ENV: Final = "SQUADRON_AGENT_CONFINED"

SANDBOX_EXEC: Final = "/usr/bin/sandbox-exec"
# ``ps`` is setuid root, which a sandboxed process may not run; it signals nothing.
SEATBELT_PROFILE: Final = (
    "(version 1)(allow default)"
    "(deny signal)(allow signal (target same-sandbox))"
    '(allow process-exec (literal "/bin/ps") (with no-sandbox))'
)

# linux/landlock.h; the syscall numbers are the same on every architecture but alpha.
_SYS_LANDLOCK_CREATE_RULESET: Final = 444
_SYS_LANDLOCK_RESTRICT_SELF: Final = 446
_LANDLOCK_CREATE_RULESET_VERSION: Final = 1
_LANDLOCK_SCOPE_SIGNAL: Final = 1 << 1
_LANDLOCK_SIGNAL_ABI: Final = 6
_PR_SET_NO_NEW_PRIVS: Final = 38

_CANNOT_START: Final = 126


def unsupported_reason() -> str | None:
    """Why this machine cannot confine an agent's signals, or ``None`` when it can."""
    if sys.platform == "darwin":
        if in_seatbelt() and CONFINED_ENV not in os.environ:
            return "squadron itself runs in another macOS sandbox, whose rules apply instead"
        return None if Path(SANDBOX_EXEC).exists() else f"{SANDBOX_EXEC} is missing"
    if sys.platform.startswith("linux"):
        if _landlock_abi() >= _LANDLOCK_SIGNAL_ABI:
            return None
        return (
            "the kernel has no Landlock signal scope (it needs Linux 6.12 or later, with Landlock on)"
        )
    return f"there is no support for it on {sys.platform}"


def confined_command(command: list[str]) -> list[str]:
    """Confine this process as the platform allows and return the command to become.

    Raises:
        OSError: the kernel refused the rule.
    """
    if sys.platform == "darwin":
        # A sandbox cannot start inside another. Squadron run by a confined agent keeps
        # that agent's rule, which its children inherit.
        if in_seatbelt():
            return command
        return [SANDBOX_EXEC, "-p", SEATBELT_PROFILE, *command]
    _enter_landlock_signal_scope()
    return command


def find_claude() -> str | None:
    """The CLI in the Agent SDK's package, else the one on PATH.

    The SDK looks in more places; an agent whose CLI is in one of those is not confined.
    """
    spec = find_spec("claude_agent_sdk")
    if spec is not None and spec.origin is not None:
        bundled = Path(spec.origin).parent / "_bundled" / "claude"
        if bundled.is_file():
            return str(bundled)
    return shutil.which("claude")


def main() -> None:
    """Become ``claude`` with this command's arguments, confined."""
    claude = find_claude()
    if claude is None:
        sys.exit(f"{LAUNCHER_NAME}: Claude Code was not found")
    try:
        command = confined_command([claude, *sys.argv[1:]])
        os.environ[CONFINED_ENV] = "1"
        os.execv(command[0], command)
    except OSError as exc:
        print(f"{LAUNCHER_NAME}: cannot start Claude Code confined: {exc}", file=sys.stderr)
        sys.exit(_CANNOT_START)


def in_seatbelt() -> bool:
    """Whether this process is in a macOS sandbox, squadron's or another."""
    libc = ctypes.CDLL(None)
    return bool(libc.sandbox_check(os.getpid(), None, 0))


def _landlock_abi() -> int:
    """The kernel's Landlock ABI version, or -1 without Landlock."""
    libc = ctypes.CDLL(None, use_errno=True)
    return libc.syscall(
        _SYS_LANDLOCK_CREATE_RULESET, None, ctypes.c_size_t(0), _LANDLOCK_CREATE_RULESET_VERSION
    )


def _enter_landlock_signal_scope() -> None:
    libc = ctypes.CDLL(None, use_errno=True)

    def checked(result: int) -> int:
        if result < 0:
            code = ctypes.get_errno()
            raise OSError(code, os.strerror(code))
        return result

    # struct landlock_ruleset_attr: handled_access_fs, handled_access_net, scoped.
    attributes = struct.pack("QQQ", 0, 0, _LANDLOCK_SCOPE_SIGNAL)
    ruleset = checked(
        libc.syscall(_SYS_LANDLOCK_CREATE_RULESET, attributes, ctypes.c_size_t(len(attributes)), 0)
    )
    try:
        # Required of a process without privileges; it also stops sudo from working.
        checked(libc.prctl(_PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0))
        checked(libc.syscall(_SYS_LANDLOCK_RESTRICT_SELF, ruleset, 0))
    finally:
        os.close(ruleset)
