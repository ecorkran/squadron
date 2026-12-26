"""What squadron can do, read from the shipped ``capabilities.toml``.

The file is the one source of the sentences that the README, the overview page, the Claude
Code commands, the Codex skills and the MCP server's tools carry (slices 480 D1, 483 D8).
"""

from __future__ import annotations

import tomllib
from collections import Counter
from pathlib import Path
from typing import Annotated, Self, cast

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    ValidationError,
    model_validator,
)

from squadron.data import data_dir

CAPABILITIES_FILE = "capabilities.toml"

#: Claude Code cuts a command description that is longer than this.
MAX_SENTENCE_LENGTH = 100


def _not_blank(value: str) -> str:
    if not value.strip():
        raise ValueError("must not be empty")
    return value


def _within_limit(value: str) -> str:
    if len(value) > MAX_SENTENCE_LENGTH:
        raise ValueError(f"is {len(value)} characters; the limit is {MAX_SENTENCE_LENGTH}")
    return value


_Text = Annotated[str, AfterValidator(_not_blank)]
_Sentence = Annotated[_Text, AfterValidator(_within_limit)]


class CapabilityTool(BaseModel):
    """A tool of the MCP server, and the first line of its description."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: _Text
    sentence: _Sentence


def _tool_entries(value: object) -> object:
    """The entries of a ``tools`` table, which maps a tool's name to its sentence."""
    if not isinstance(value, dict):
        return value
    entries: list[CapabilityTool] = []
    for name, sentence in cast("dict[str, object]", value).items():
        try:
            entries.append(CapabilityTool.model_validate({"name": name, "sentence": sentence}))
        except ValidationError as exc:
            raise ValueError(f"tool {name!r}: {exc.errors()[0]['msg']}") from exc
    return tuple(entries)


class Capability(BaseModel):
    """One thing squadron does, and the ``sq`` and Claude Code commands that do it."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: _Text
    does: _Sentence
    use_when: _Sentence
    commands: tuple[_Text, ...] = Field(min_length=1)
    tools: Annotated[tuple[CapabilityTool, ...], BeforeValidator(_tool_entries)] = ()


class ExemptCommand(BaseModel):
    """A shipped Claude Code command that belongs to no capability, and why."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    command: _Text
    reason: _Text


class CapabilityCatalog(BaseModel):
    """The whole file. The aliases are its table names."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    capabilities: tuple[Capability, ...] = Field(alias="capability", min_length=1)
    exempt: tuple[ExemptCommand, ...] = ()

    @model_validator(mode="after")
    def _refuse_repeats(self) -> Self:
        names = [capability.name for capability in self.capabilities]
        commands = [command for capability in self.capabilities for command in capability.commands]
        commands += [entry.command for entry in self.exempt]
        tools = [tool.name for capability in self.capabilities for tool in capability.tools]
        problems = [f"capability {name!r} appears more than once" for name in _repeated(names)]
        problems += [f"command {command!r} is listed more than once" for command in _repeated(commands)]
        problems += [f"tool {tool!r} is listed more than once" for tool in _repeated(tools)]
        if problems:
            raise ValueError("; ".join(problems))
        return self


def _repeated(values: list[str]) -> list[str]:
    return [value for value, count in Counter(values).items() if count > 1]


def load_capabilities(path: Path | None = None) -> CapabilityCatalog:
    """Read the capability file, by default the shipped one.

    Raises ``ValueError`` naming the file, and the entry where there is one, when the file
    is not valid.
    """
    source = data_dir() / CAPABILITIES_FILE if path is None else path
    try:
        data = tomllib.loads(source.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"Could not parse {source}: {exc}") from exc
    try:
        return CapabilityCatalog.model_validate(data)
    except ValidationError as exc:
        problems = "\n".join(
            f"  - {_entry_label(error['loc'], data)}{error['msg']}" for error in exc.errors()
        )
        raise ValueError(f"Invalid capability file {source}:\n{problems}") from exc


def _entry_label(loc: tuple[int | str, ...], data: dict[str, object]) -> str:
    """Say where an error is, by the entry's own name when it has one."""
    if len(loc) < 2 or not isinstance(loc[1], int):
        return "".join(f"{key}: " for key in loc)
    table, index = str(loc[0]), loc[1]
    entry = cast("list[object]", data[table])[index]
    label = f"entry {index + 1}"
    if isinstance(entry, dict):
        fields = cast("dict[str, object]", entry)
        own_name = fields.get("name") or fields.get("command")
        label = repr(own_name) if own_name else label
    return f"[[{table}]] {label}: " + "".join(f"{key}: " for key in loc[2:])
