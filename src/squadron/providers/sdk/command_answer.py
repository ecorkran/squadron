"""What the SDK agent reads from a command run's messages (slice 957 D3).

A command such as ``/code-review`` works in a subagent. Its structured answer is a tool call
in that subagent's messages, not ``ResultMessage.structured_output``, and the subagent is
the agent that answered.
"""

from __future__ import annotations

from typing import Any

from claude_agent_sdk import (
    AssistantMessage,
    SystemMessage,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
)

#: The tool Claude Code gives an agent that must answer in a schema.
STRUCTURED_OUTPUT_TOOL = "StructuredOutput"
#: The model id of the CLI's own placeholder messages (slice 927 D8).
SYNTHETIC_MODEL = "<synthetic>"

_INIT_SUBTYPE = "init"
_VERSION_FIELD = "claude_code_version"


class CommandAnswerReader:
    """Reads one connection's messages; ``reset`` before each command on it."""

    def __init__(self) -> None:
        # Kept over ``reset``: only the connection's first init message may carry it.
        self.cli_version: str | None = None
        self.reset()

    def reset(self) -> None:
        """Forget the last command's answer, models and turns."""
        self.models: list[str] = []
        self._message_ids: set[str] = set()
        # Subagent answers by tool call id, in call order; a refused one is taken out.
        self._answers: dict[str, dict[str, Any]] = {}
        self._answer_calls: set[str] = set()

    @property
    def answer(self) -> dict[str, Any] | None:
        """The last answer of a subagent that was not refused; ``None`` when none gave one."""
        return next(reversed(self._answers.values()), None)

    @property
    def turns(self) -> int:
        """The subagent's distinct messages; the result's own ``num_turns`` is 0."""
        return len(self._message_ids)

    def is_answer(self, block: ToolUseBlock | ToolResultBlock) -> bool:
        """Is *block* an answering call, or the result of one already read? It is no tool use."""
        if isinstance(block, ToolUseBlock):
            return block.name == STRUCTURED_OUTPUT_TOOL
        return block.tool_use_id in self._answer_calls

    def read(self, message: object) -> None:
        """Take what *message* says about the run; messages of other kinds say nothing."""
        if isinstance(message, SystemMessage):
            version = message.data.get(_VERSION_FIELD)
            if message.subtype == _INIT_SUBTYPE and isinstance(version, str):
                self.cli_version = version
        elif isinstance(message, AssistantMessage):
            self._answer_calls.update(
                block.id
                for block in message.content
                if isinstance(block, ToolUseBlock) and self.is_answer(block)
            )
            # At top level the session's own model answers for a command that does not exist.
            if message.parent_tool_use_id is not None:
                self._read_subagent(message)
        elif isinstance(message, UserMessage) and isinstance(message.content, list):
            for block in message.content:
                if isinstance(block, ToolResultBlock) and block.is_error:
                    self._answers.pop(block.tool_use_id, None)

    def _read_subagent(self, message: AssistantMessage) -> None:
        for block in message.content:
            if isinstance(block, ToolUseBlock) and self.is_answer(block):
                self._answers[block.id] = block.input
        if message.model == SYNTHETIC_MODEL:
            return
        if message.model not in self.models:
            self.models.append(message.model)
        if message.message_id is not None:
            self._message_ids.add(message.message_id)
