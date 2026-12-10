"""``sq tools`` (slice 268 D3)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from typer.testing import CliRunner

from squadron import tools
from squadron.cli.app import app
from squadron.tools import registry
from squadron.tools.builtin import TOOL_GROUPS
from squadron.tools.models import JailSpec, ToolDescriptor, ToolExecutor, ToolResult


@pytest.fixture
def probe_tool() -> Iterator[str]:
    """Register a tool with a multi-line description; restore the registry after."""

    def factory(spec: JailSpec) -> ToolExecutor:
        async def _execute(args: dict[str, object]) -> ToolResult:
            return ToolResult("")

        return _execute

    snapshot = dict(registry._REGISTRY)
    try:
        registry.register(
            ToolDescriptor(
                name="probe",
                description="first line of probe\nsecond line of probe",
                parameters={},
                factory=factory,
            )
        )
        yield "probe"
    finally:
        registry._REGISTRY.clear()
        registry._REGISTRY.update(snapshot)


def test_lists_groups_with_members_and_every_registered_tool() -> None:
    result = CliRunner().invoke(app, ["tools"])

    assert result.exit_code == 0
    groups_section, tools_section = result.output.split("\nTools\n")
    for group, members in TOOL_GROUPS.items():
        assert f"{group:<5}  {', '.join(members)}" in groups_section
    listed = [line.split()[0] for line in tools_section.splitlines() if line.strip()]
    assert listed == tools.list_tools()


def test_shows_only_the_first_line_of_a_description(probe_tool: str) -> None:
    result = CliRunner().invoke(app, ["tools"])

    assert result.exit_code == 0
    assert "first line of probe" in result.output
    assert "second line of probe" not in result.output
