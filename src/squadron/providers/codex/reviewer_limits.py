"""What a Codex reviewer may use: its working directory, read-only, and nothing else.

The text it reviews can come from a stranger, and the reply may be published. Codex's
read-only sandbox only stops the shell from writing. Under it a reviewer still read the whole
disk and had the operator's MCP servers, apps (mail among them) and web access. In a trusted
repository Codex also loaded the reviewed checkout's own ``.codex/config.toml``, so a pull
request could start a program on the operator's machine.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from openai_codex import AsyncCodex

_PROFILE: Final = "squadron-reviewer"
_READ: Final = "read"
_NONE: Final = "none"
_OFF: Final = {"enabled": False}

#: ``git`` stops when it cannot read the user's own config, which is outside the directory.
RUNTIME_ENV: Final = {"GIT_CONFIG_GLOBAL": "/dev/null"}


async def reviewer_thread_config(codex: AsyncCodex, cwd: str, *, limit_reads: bool) -> dict[str, Any]:
    """``thread_start``'s ``config`` for a reviewer in *cwd*.

    With *limit_reads* send no ``sandbox`` with it: the permission profile takes its place.

    Raises:
        CodexError: Codex did not report its MCP servers, so they cannot be turned off.
    """
    config = _isolation(cwd, await _mcp_servers(codex))
    return config | _read_limit() if limit_reads else config


def _read_limit() -> dict[str, Any]:
    return {
        "default_permissions": _PROFILE,
        "permissions": {_PROFILE: {"filesystem": _filesystem(), "network": _OFF}},
    }


def _isolation(cwd: str, mcp_servers: list[str]) -> dict[str, Any]:
    return {
        # Leaves out everything Codex loads from the checkout: servers, hooks, permission
        # profiles (one of this name could widen it) and AGENTS.md.
        "projects": {str(Path(cwd).resolve()): {"trust_level": "untrusted"}},
        "features": {"apps": False, "plugins": False, "hooks": False},
        "web_search": "disabled",
        # There is no switch for all of them.
        "mcp_servers": {name: _OFF for name in mcp_servers},
    }


def _filesystem() -> dict[str, str]:
    """``:minimal`` is what programs need to start. It includes the temporary directories,
    where other programs keep files, so those are taken out again. The working directory
    stays readable inside one: the longer path wins.
    """
    from codex_cli_bin import bundled_codex_path

    return {
        ":minimal": _READ,
        ":workspace_roots": _READ,
        # On Linux Codex starts itself again inside the sandbox.
        str(bundled_codex_path().resolve().parent.parent): _READ,
        ":tmpdir": _NONE,
        ":slash_tmp": _NONE,
        # macOS: /tmp is a link, and the rule for the link does not cover its target.
        str(Path("/tmp").resolve()): _NONE,
    }


async def _mcp_servers(codex: AsyncCodex) -> list[str]:
    """The names of the operator's MCP servers. The checkout's own are not loaded at all, and
    it is not asked about: a broken config there would then stop its review.
    """
    from openai_codex.generated.v2_all import ConfigReadResponse

    # The SDK has no public call for the config the runtime resolved.
    answer = await codex._client.request(  # pyright: ignore[reportPrivateUsage]
        "config/read", {}, response_model=ConfigReadResponse
    )
    servers = answer.config.model_dump().get("mcp_servers")
    return sorted(servers or {})
