"""The /sq:onboard command file and the sq-onboard Codex skill carry every step (slice 440 D10)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from squadron.onboard.steps import OnboardStep

COMMANDS = Path(__file__).resolve().parents[2] / "commands"
CLAUDE_COMMAND = COMMANDS / "sq" / "onboard.md"
CODEX_SKILL = COMMANDS / "agents" / "sq-onboard" / "SKILL.md"
SURFACE_FILES = [CLAUDE_COMMAND, CODEX_SKILL]

STEP_HEADING = re.compile(r"^### Step: (\S+)\s*$", re.MULTILINE)
NO_PROGRESS_HEADING = "## No-progress stop"


@pytest.mark.parametrize("surface", SURFACE_FILES, ids=lambda path: path.parent.name)
def test_step_headings_are_exactly_the_onboard_steps(surface: Path) -> None:
    headings = STEP_HEADING.findall(surface.read_text(encoding="utf-8"))
    assert sorted(headings) == sorted(step.value for step in OnboardStep)


@pytest.mark.parametrize("surface", SURFACE_FILES, ids=lambda path: path.parent.name)
def test_no_progress_stop_section_is_not_empty(surface: Path) -> None:
    text = surface.read_text(encoding="utf-8")
    assert text.count(NO_PROGRESS_HEADING) == 1
    body = text.split(NO_PROGRESS_HEADING, 1)[1]
    next_heading = re.search(r"^#{1,6} ", body, re.MULTILINE)
    section = body[: next_heading.start()] if next_heading else body
    assert section.strip()


def test_codex_skill_registers_with_the_agents_ide() -> None:
    assert "--ide agents" in CODEX_SKILL.read_text(encoding="utf-8")


@pytest.mark.parametrize("surface", SURFACE_FILES, ids=lambda p: p.parent.name)
def test_build_graph_step_excludes_cf_installed_tooling(surface: Path) -> None:
    """#275: the graph must not be dominated by the guide, agent config and cf state."""
    text = surface.read_text(encoding="utf-8")
    for needle in (
        ".understand-anything/.understandignore",
        "project-documents/ai-project-guide/",
        ".claude/",
        ".context-forge/",
    ):
        assert needle in text


@pytest.mark.parametrize(
    ("surface", "overview"),
    [(CLAUDE_COMMAND, "`/sq:overview`"), (CODEX_SKILL, "`$sq-overview`")],
    ids=["claude", "codex"],
)
def test_handoff_mentions_the_overview_after_an_adoption(surface: Path, overview: str) -> None:
    """Slice 365 D11: onboarding names the overview command and does not run it."""
    text = surface.read_text(encoding="utf-8")
    heading = f"### Step: {OnboardStep.HANDOFF.value}\n"
    section = " ".join(text.split(heading, 1)[1].split("\n### ", 1)[0].split())
    mention = section.split("Print the `notices`", 1)[0]
    assert overview in mention
    assert "`adopt` step in this run" in mention
    assert "Do not start it." in mention
