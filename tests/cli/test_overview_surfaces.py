"""The /sq:overview command file and the sq-overview Codex skill hold one instruction (slice 365 D8)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from squadron.skills.pack_layouts import read_skill_frontmatter

COMMANDS = Path(__file__).resolve().parents[2] / "commands"
CLAUDE_COMMAND = COMMANDS / "sq" / "overview.md"
CODEX_SKILL = COMMANDS / "agents" / "sq-overview" / "SKILL.md"
UNDERSTAND = COMMANDS / "analysis" / "understand.md"
SURFACE_FILES = [CLAUDE_COMMAND, CODEX_SKILL]

CLAUDE_FORM = "/sq:overview"
CODEX_FORM = "$sq-overview"
GAP_MARKER = "[GAP: {what is missing} — {which input would supply it}]"
HEADING_COLUMN = "Heading"
SECTION_HEADINGS = [
    "Purpose",
    "Problem",
    "Audience",
    "Approach",
    "Benefits",
    "Scope",
    "Status",
    "Roadmap",
    "Risks and Open Questions",
]


def _collapse(text: str) -> str:
    return " ".join(text.split())


def _claude_instruction() -> str:
    """The command file after its first line, which is the capability sentence."""
    return CLAUDE_COMMAND.read_text(encoding="utf-8").split("\n", 1)[1]


def _codex_instruction() -> str:
    """The skill after its title, which follows the frontmatter."""
    text = CODEX_SKILL.read_text(encoding="utf-8")
    title = re.search(r"^# .*$", text, re.MULTILINE)
    assert title, "the skill has no title"
    return text[title.end() :]


def _first_cell(row: str) -> str:
    return row.strip().strip("|").split("|", 1)[0].strip()


def _heading_column(text: str) -> list[str]:
    """The first column of the first table whose first header is ``Heading``."""
    lines = text.splitlines()
    header = next(
        i
        for i, line in enumerate(lines)
        if line.lstrip().startswith("|") and _first_cell(line) == HEADING_COLUMN
    )
    cells: list[str] = []
    for line in lines[header + 2 :]:
        if not line.lstrip().startswith("|"):
            break
        cells.append(_first_cell(line))
    return cells


def test_both_files_hold_the_same_instruction() -> None:
    codex = _collapse(_codex_instruction()).replace(CODEX_FORM, CLAUDE_FORM)
    assert codex == _collapse(_claude_instruction())


def test_each_file_names_only_its_own_form() -> None:
    assert CODEX_FORM not in CLAUDE_COMMAND.read_text(encoding="utf-8")
    assert CLAUDE_FORM not in CODEX_SKILL.read_text(encoding="utf-8")


def test_the_skill_is_used_only_when_the_user_asks() -> None:
    description = read_skill_frontmatter(CODEX_SKILL)["description"]
    assert isinstance(description, str)
    assert "when the user asks" in _collapse(description)


@pytest.mark.parametrize("surface", SURFACE_FILES, ids=lambda path: path.parent.name)
def test_the_nine_headings_are_in_order(surface: Path) -> None:
    assert _heading_column(surface.read_text(encoding="utf-8")) == SECTION_HEADINGS


@pytest.mark.parametrize("path", [*SURFACE_FILES, UNDERSTAND], ids=lambda path: path.parent.name)
def test_the_gap_marker_is_the_shared_one(path: Path) -> None:
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    assert GAP_MARKER in lines
