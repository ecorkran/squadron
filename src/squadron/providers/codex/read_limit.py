"""The Codex permission profile that lets a reviewer read its working directory only.

Codex's read-only sandbox stops writes and still reads the whole disk. A permission profile
replaces it for the thread. ``:minimal`` is what programs need to start; it includes the
temporary directories, where other programs keep files, so those are taken out again. The
working directory stays readable when it is inside one: the longer path wins.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

_PROFILE: Final = "squadron-cwd-only"
_READ: Final = "read"
_NONE: Final = "none"

#: ``git`` stops when it cannot read the user's own config, which is outside the directory.
RUNTIME_ENV: Final = {"GIT_CONFIG_GLOBAL": "/dev/null"}


def thread_config() -> dict[str, Any]:
    """``thread_start``'s ``config`` that selects the profile. Send no ``sandbox`` with it."""
    filesystem = {
        ":minimal": _READ,
        ":workspace_roots": _READ,
        ":tmpdir": _NONE,
        ":slash_tmp": _NONE,
        # macOS: /tmp is a link, and the rule for the link does not cover its target.
        str(Path("/tmp").resolve()): _NONE,
    }
    return {
        "default_permissions": _PROFILE,
        "permissions": {_PROFILE: {"filesystem": filesystem, "network": {"enabled": False}}},
    }
