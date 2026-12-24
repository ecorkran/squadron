"""The one builder of a command review's ``AgentConfig`` (slice 957 D7).

The review, the stream recorder and the live test of the limits all call it, so what is
tested is what runs.
"""

from __future__ import annotations

import json

from squadron.core.models import AgentConfig, Effort
from squadron.providers.profiles import ProviderProfile, profile_credentials
from squadron.providers.sdk.settings import REVIEW_SETTING_SOURCES
from squadron.review.command_review.answer import answer_schema
from squadron.review.command_review.request import CODE_REVIEW_COMMAND
from squadron.tools import resolve_effective_tools

#: Read, Grep and Glob run without asking; Bash is left to the permission mode.
APPROVED_TOOLS = ("read_file", "grep", "list_files")
UNAPPROVED_TOOLS = ("bash",)
#: Claude Code runs the Bash commands it classes as read-only and refuses the rest.
PERMISSION_MODE = "dontAsk"
CLAUDE_SETTINGS = {"permissions": {"blockReadsOutsideWorkingDirectories": True}}


def command_agent_config(
    *,
    cwd: str | None,
    profile: ProviderProfile,
    model: str | None,
    model_allows_tools: bool,
    effort: Effort | None,
    max_output_tokens: int | None = None,
) -> AgentConfig:
    """The config a command review runs on, in the checkout *cwd*.

    A model that may not use tools raises ``ValueError``: the command reads the diff with
    them. A recipe with such an alias is refused before it gets here (D2).
    """
    allowed_tools, suppressed_reason = resolve_effective_tools(
        list(APPROVED_TOOLS), model_allows_tools=model_allows_tools, suppressed=False
    )
    if not allowed_tools:
        raise ValueError(
            f"{CODE_REVIEW_COMMAND} reads the diff with tools, and model {model} has none "
            f"({suppressed_reason})"
        )
    return AgentConfig(
        name=f"review-{CODE_REVIEW_COMMAND}",
        agent_type=profile.provider,
        provider=profile.provider,
        model=model,
        use_default_system_prompt=True,
        base_url=profile.base_url,
        cwd=cwd,
        allowed_tools=allowed_tools,
        unapproved_tools=list(UNAPPROVED_TOOLS),
        command_output_schema=answer_schema(),
        max_output_tokens=max_output_tokens,
        effort=effort,
        permission_mode=PERMISSION_MODE,
        setting_sources=list(REVIEW_SETTING_SOURCES),
        claude_settings=json.dumps(CLAUDE_SETTINGS),
        auto_memory=False,
        # Client mode: a throttle goes on reading the same command's stream, so an answer
        # is never left over from another run of the command.
        credentials={**profile_credentials(profile), "mode": "client"},
    )
