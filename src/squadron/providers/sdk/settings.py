"""Declared settings policy for automated SDK paths (slice 932 D9–D11).

With no ``--setting-sources`` flag the CLI loads the operator's user CLAUDE.md
and user settings (output style included), so no automated path may leave
``setting_sources`` unset. Auto-memory loads even under ``project`` and is
controlled separately through ``AUTO_MEMORY_DISABLE_ENV``.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any, Final, TypedDict

__all__ = [
    "AUTO_MEMORY_DISABLE_ENV",
    "PIPELINE_BLOCKED_TOOLS",
    "PIPELINE_SETTING_SOURCES",
    "REVIEW_SETTING_SOURCES",
    "SDK_MAX_BUFFER_BYTES",
    "USER_SETTING_SOURCE",
    "cli_settings",
    "pipeline_setting_sources",
    "SdkSettings",
    "sdk_settings_options",
]

# Pipeline SDK sessions and one-shot SDK dispatch: project conventions only.
PIPELINE_SETTING_SOURCES: Final[tuple[str, ...]] = ("project",)
# Timer tools, blocked in the pipeline's persistent session. A timer outlives the step
# that set it, and the CLI gives the turn it starts no origin, so the next dispatch read
# that turn as its own reply and the pipeline went on while the real work still ran.
PIPELINE_BLOCKED_TOOLS: Final[tuple[str, ...]] = ("ScheduleWakeup", "CronCreate")
# Reviews and judges (every built-in template, and custom ones that omit the
# key): none. Squadron puts the project's conventions file and the rules that
# match the review into the prompt itself, the same for every provider. With
# "project" a Claude reviewer got that conventions file a second time from the
# CLI, plus every rules file whose glob matched a file it happened to open.
REVIEW_SETTING_SOURCES: Final[tuple[str, ...]] = ()

AUTO_MEMORY_DISABLE_ENV: Final = "CLAUDE_CODE_DISABLE_AUTO_MEMORY"

# Largest single stdout message the SDK accepts from the CLI. The SDK default
# (1 MiB) fails a dispatch whenever the agent edits a file over that size, since
# the Edit tool result carries the whole original file.
SDK_MAX_BUFFER_BYTES: Final = 64 * 1024 * 1024

# The operator's user CLAUDE.md and user settings (output style included).
USER_SETTING_SOURCE: Final = "user"


def pipeline_setting_sources(*, include_user: bool) -> tuple[str, ...]:
    """Pipeline policy, optionally widened with user settings (pipeline.user_settings)."""
    if include_user:
        return (USER_SETTING_SOURCE, *PIPELINE_SETTING_SOURCES)
    return PIPELINE_SETTING_SOURCES


def cli_settings(claude_settings: str | None, *, reads_only_cwd: bool) -> str | None:
    """The ``--settings`` JSON: *claude_settings*, with reads outside ``cwd`` blocked if asked.

    ``bypassPermissions`` does not lift the block, and it follows symlinks.
    """
    if not reads_only_cwd:
        return claude_settings or None
    settings: dict[str, Any] = json.loads(claude_settings) if claude_settings else {}
    permissions: dict[str, Any] = settings.get("permissions", {})
    blocked = permissions | {"blockReadsOutsideWorkingDirectories": True}
    return json.dumps(settings | {"permissions": blocked})


class SdkSettings(TypedDict):
    """``ClaudeAgentOptions`` kwargs this module decides."""

    setting_sources: list[str]
    env: dict[str, str]


def sdk_settings_options(
    setting_sources: Sequence[str],
    *,
    auto_memory: bool,
    base_env: Mapping[str, str] | None = None,
) -> SdkSettings:
    """Return ``ClaudeAgentOptions`` kwargs for settings sources and auto-memory.

    ``env`` is ``base_env`` merged with the auto-memory disable variable when
    ``auto_memory`` is false. ``base_env`` is never mutated.
    """
    env = dict(base_env or {})
    if not auto_memory:
        env[AUTO_MEMORY_DISABLE_ENV] = "1"
    return {"setting_sources": list(setting_sources), "env": env}
