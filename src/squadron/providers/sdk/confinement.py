"""Whether a Claude agent starts through ``squadron-agent``, which limits whom it may signal."""

from __future__ import annotations

import json
import shutil
import sys
from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Final, cast

from squadron.config.manager import get_typed_config
from squadron.core.confined_agent import LAUNCHER_NAME, unsupported_reason
from squadron.logging import get_logger
from squadron.providers.sdk.settings import USER_SETTING_SOURCE

_log = get_logger("squadron.providers.sdk.confinement")

CONFINE_SIGNALS_KEY: Final = "agent.confine_signals"


def confined_cli_options(
    *, cwd: str, setting_sources: Sequence[str] | None, claude_settings: str | None
) -> dict[str, str]:
    """``ClaudeAgentOptions`` entries that start the agent confined, or none.

    None when the operator turned it off, and when Claude Code's own sandbox is on for the
    agent: on macOS that sandbox cannot start inside another. Where it cannot be enforced
    the agent still runs, and a WARNING says so once per process.
    """
    if not get_typed_config(CONFINE_SIGNALS_KEY, bool, cwd=cwd):
        return {}
    if _claude_sandbox_is_on(cwd, setting_sources, claude_settings):
        _log.info("Claude Code's own sandbox is on for this agent; squadron adds no signal limit")
        return {}
    launcher = _launcher()
    reason = unsupported_reason() if launcher else f"{LAUNCHER_NAME} is missing; reinstall squadron"
    if launcher is None or reason is not None:
        _warn_unconfined(str(reason))
        return {}
    return {"cli_path": launcher}


def _launcher() -> str | None:
    beside_python = Path(sys.executable).parent / LAUNCHER_NAME
    return str(beside_python) if beside_python.is_file() else shutil.which(LAUNCHER_NAME)


@cache
def _warn_unconfined(reason: str) -> None:
    _log.warning("Claude agents can stop processes they did not start: %s", reason)


def _claude_sandbox_is_on(
    cwd: str, setting_sources: Sequence[str] | None, claude_settings: str | None
) -> bool:
    """Whether the settings the agent will load turn on Claude Code's sandbox.

    The strongest source that says anything decides, as in Claude Code: ``--settings``,
    then local, project and user settings. ``None`` as *setting_sources* loads all three.
    """
    project = Path(cwd) / ".claude"
    files = {
        "local": project / "settings.local.json",
        "project": project / "settings.json",
        USER_SETTING_SOURCE: Path.home() / ".claude" / "settings.json",
    }
    texts = [claude_settings] if claude_settings else []
    texts += [
        path.read_text(encoding="utf-8")
        for source, path in files.items()
        if (setting_sources is None or source in setting_sources) and path.is_file()
    ]
    for text in texts:
        enabled = _sandbox_enabled(text)
        if enabled is not None:
            return enabled
    return False


def _sandbox_enabled(text: str) -> bool | None:
    try:
        settings: object = json.loads(text)
    except ValueError:
        # Claude Code reports its own broken settings; here they turn nothing on.
        return None
    if not isinstance(settings, dict):
        return None
    sandbox = cast("dict[str, object]", settings).get("sandbox")
    if not isinstance(sandbox, dict):
        return None
    enabled = cast("dict[str, object]", sandbox).get("enabled")
    return enabled if isinstance(enabled, bool) else None
