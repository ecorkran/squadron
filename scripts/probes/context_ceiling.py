"""Live probe: the SDK facts the dispatch context ceiling rests on (slice 951 D3, D4).

Opens a client with the pipeline session's options plus a ``PostToolUse`` hook that
stops the agent loop once armed, and prints what the stream carries. Answers come
from the log, not from reasoning:

  1. whether ``get_context_usage()`` answers before any query, and what window it reports
  2. the usage keys and ``message_id`` on each main-agent ``AssistantMessage``
  3. the result a hook stop produces (``continue_: False`` from ``PostToolUse``)
  4. what happens to the rest of a parallel tool batch at the stop
  5. whether the session answers the next query after a stop

Not collected by pytest. Spends real tokens; run it by hand:

    .venv/bin/python scripts/probes/context_ceiling.py serial --model <model-id>
"""

from __future__ import annotations

import argparse
import asyncio
import json
import tempfile
from typing import Any

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    HookContext,
    HookMatcher,
    ResultMessage,
    UserMessage,
)

from squadron.pipeline.sdk_turns import SESSION_STATE_ENV

# Each experiment is one shape of tool use for the stop to land in.
EXPERIMENTS: dict[str, str] = {
    "serial": (
        "Run `echo one`, then `echo two`, then `echo three`, each as a separate Bash "
        "call, one at a time, then say done."
    ),
    "parallel": (
        "In ONE message, make three parallel Bash tool calls: `echo one`, `echo two`, "
        "`echo three`. Then say done."
    ),
}
FOLLOW_UP = "Without running anything: which echo outputs did you receive? One line."
WINDOW_KEYS = ("totalTokens", "rawMaxTokens", "model", "isAutoCompactEnabled")


class Stop:
    """Armed after the first tool-use message; counts the hook calls that stopped the loop."""

    armed = False
    fired = 0


def _log(**fields: Any) -> None:
    print(json.dumps(fields, default=str), flush=True)


async def stop_when_armed(hook_input: Any, tool_use_id: str | None, context: HookContext) -> Any:
    """PostToolUse hook: end the agent loop once the probe has armed the stop."""
    _log(hook="PostToolUse", tool=hook_input.get("tool_name"), agent_id=hook_input.get("agent_id"))
    if not Stop.armed:
        return {}
    Stop.fired += 1
    return {"continue_": False, "stopReason": "context ceiling reached"}


async def _read_turn(client: ClaudeSDKClient, label: str, *, arm: bool) -> None:
    async for msg in client.receive_response():
        if isinstance(msg, AssistantMessage):
            blocks = [type(block).__name__ for block in msg.content]
            _log(
                turn=label,
                message_id=msg.message_id,
                parent=msg.parent_tool_use_id,
                blocks=blocks,
                usage=msg.usage,
            )
            if arm and "ToolUseBlock" in blocks:
                Stop.armed = True
        elif isinstance(msg, UserMessage) and isinstance(msg.content, list):
            _log(turn=label, user_blocks=[type(block).__name__ for block in msg.content])
        elif isinstance(msg, ResultMessage):
            _log(
                turn=label,
                is_error=msg.is_error,
                subtype=msg.subtype,
                stop_reason=msg.stop_reason,
                num_turns=msg.num_turns,
                result=msg.result,
            )


async def _window(client: ClaudeSDKClient, label: str) -> None:
    usage = await client.get_context_usage()
    _log(window=label, **{key: usage.get(key) for key in WINDOW_KEYS})


async def _run(experiment: str, model: str) -> None:
    with tempfile.TemporaryDirectory() as cwd:
        options = ClaudeAgentOptions(
            cwd=cwd,
            permission_mode="bypassPermissions",
            system_prompt={"type": "preset", "preset": "claude_code"},
            setting_sources=["project"],
            env={SESSION_STATE_ENV: "1"},
            hooks={"PostToolUse": [HookMatcher(hooks=[stop_when_armed])]},
        )
        client = ClaudeSDKClient(options=options)
        await client.connect()
        try:
            await _window(client, "before set_model")
            await client.set_model(model)
            await _window(client, "after set_model")
            await client.query(EXPERIMENTS[experiment])
            await _read_turn(client, "stopped", arm=True)
            _log(hook_stops=Stop.fired)
            Stop.armed = False
            await _window(client, "after stop")
            await client.query(FOLLOW_UP)
            await _read_turn(client, "follow-up", arm=False)
        finally:
            await client.disconnect()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=sorted(EXPERIMENTS))
    parser.add_argument("--model", required=True)
    args = parser.parse_args()
    asyncio.run(_run(args.experiment, args.model))


if __name__ == "__main__":
    main()
