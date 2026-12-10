"""Tool groups: definitions and expansion (slice 268 D1, D2)."""

from __future__ import annotations

import pytest

from squadron import tools
from squadron.tools import compose_system_prompt
from squadron.tools.builtin import DEFAULT_WRITE_STEP_TOOLS, TOOL_GROUPS, ToolGroup
from squadron.tools.groups import expand_tool_names, group_of


@pytest.mark.parametrize(
    ("declared", "expected"),
    [
        (["read", "read_file"], ["read_file", "list_files", "grep"]),
        (["shell", "read"], ["bash", "read_file", "list_files", "grep"]),
        ([], []),
        (["reed", "write"], ["reed", "write_file"]),
    ],
)
def test_expand_tool_names(declared: list[str], expected: list[str]) -> None:
    assert expand_tool_names(declared) == expected


def test_group_names_and_tool_names_are_disjoint() -> None:
    assert not {group.value for group in ToolGroup} & set(tools.list_tools())


def test_default_write_step_tools_members_and_order() -> None:
    assert list(DEFAULT_WRITE_STEP_TOOLS) == [
        "read_file",
        "list_files",
        "grep",
        "write_file",
        "bash",
    ]


def test_write_step_prompt_lists_tools_in_default_order() -> None:
    prompt = compose_system_prompt(None, list(DEFAULT_WRITE_STEP_TOOLS))

    assert prompt is not None
    assert "read_file, list_files, grep, write_file, bash." in prompt


def test_group_of_returns_the_group_of_each_member() -> None:
    for group, members in TOOL_GROUPS.items():
        for name in members:
            assert group_of(name) is group


def test_group_of_is_none_for_a_cf_tool() -> None:
    cf_names = [name for name in tools.list_tools() if name.startswith("cf_")]
    assert cf_names
    assert all(group_of(name) is None for name in cf_names)
