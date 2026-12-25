"""``capabilities.toml`` accounts for every shipped command, and the texts carry its sentences.

Slice 480 D1, D3 and D4.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import click
import pytest
from typer.main import get_command

from squadron.capabilities import CapabilityCatalog, ExemptCommand, load_capabilities
from squadron.cli.app import app
from squadron.cli.commands.install import get_commands_source
from squadron.skills.pack_layouts import SKILL_FILE
from squadron.skills.targets import DELIVERIES, CommandTarget, agents_twin_name
from tests.docs.capability_texts import (
    TextChecker,
    check_claude_commands,
    check_codex_skills,
    check_overview_page,
    find_mismatches,
)

_CATALOG = load_capabilities()
_COMMANDS_DIR = get_commands_source()
_REPO_ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# The checks: each returns one line per problem
# ---------------------------------------------------------------------------


def _slash_commands(catalog: CapabilityCatalog) -> list[str]:
    """Every Claude Code command the catalog names, listed or exempt."""
    listed = [c for capability in catalog.capabilities for c in capability.commands]
    return [c for c in listed if c.startswith("/")] + [entry.command for entry in catalog.exempt]


def unaccounted_commands(catalog: CapabilityCatalog, commands_dir: Path) -> list[str]:
    """Shipped Claude Code commands that are neither listed nor exempt."""
    shipped = [
        f"/{subdir}:{path.stem}"
        for subdir in DELIVERIES[CommandTarget.CLAUDE].bundle_subdirs
        for path in sorted((commands_dir / subdir).glob("*.md"))
    ]
    known = set(_slash_commands(catalog))
    return [
        f"{command} is in no capability and not exempt" for command in shipped if command not in known
    ]


def missing_command_files(catalog: CapabilityCatalog, commands_dir: Path) -> list[str]:
    """Listed or exempt Claude Code commands without a file, or without a Codex twin."""
    agents_roots = [commands_dir / sub for sub in DELIVERIES[CommandTarget.AGENTS].bundle_subdirs]
    claude_subdirs = DELIVERIES[CommandTarget.CLAUDE].bundle_subdirs
    problems: list[str] = []
    for command in _slash_commands(catalog):
        subdir, _, name = command.removeprefix("/").partition(":")
        if subdir not in claude_subdirs or not (commands_dir / subdir / f"{name}.md").is_file():
            problems.append(f"{command} has no command file")
        twin = agents_twin_name(subdir, name)
        if not any((root / twin / SKILL_FILE).is_file() for root in agents_roots):
            problems.append(f"{command} has no Codex skill {twin}")
    return problems


def unusable_cli_commands(catalog: CapabilityCatalog) -> list[str]:
    """``sq`` entries that do not exist, or are groups that only print help."""
    problems: list[str] = []
    for capability in catalog.capabilities:
        for entry in capability.commands:
            if entry.startswith("/"):
                continue
            program, *path = entry.split()
            command: click.Command | None = get_command(app) if program == "sq" and path else None
            for word in path:
                command = command.commands.get(word) if isinstance(command, click.Group) else None
            if command is None:
                problems.append(f"{entry} is not an sq command")
            elif isinstance(command, click.Group) and not command.invoke_without_command:
                problems.append(f"{entry} only prints help")
    return problems


# ---------------------------------------------------------------------------
# The shipped commands pass
# ---------------------------------------------------------------------------


def test_every_shipped_command_is_accounted_for() -> None:
    assert unaccounted_commands(_CATALOG, _COMMANDS_DIR) == []


def test_every_listed_command_is_shipped_with_its_twin() -> None:
    assert missing_command_files(_CATALOG, _COMMANDS_DIR) == []


def test_every_sq_command_exists_and_does_something() -> None:
    assert unusable_cli_commands(_CATALOG) == []


# ---------------------------------------------------------------------------
# The checks can fail
# ---------------------------------------------------------------------------


def _with_commands(*commands: str) -> CapabilityCatalog:
    """The shipped catalog, with ``commands`` added to its first capability."""
    first, *rest = _CATALOG.capabilities
    changed = first.model_copy(update={"commands": (*first.commands, *commands)})
    return _CATALOG.model_copy(update={"capabilities": (changed, *rest)})


@pytest.mark.parametrize("subdir", ["sq", "analysis"])
def test_a_command_in_neither_list_is_named(tmp_path: Path, subdir: str) -> None:
    bundle = tmp_path / "commands"
    shutil.copytree(_COMMANDS_DIR, bundle)
    (bundle / subdir / "newcommand.md").write_text("Does something new.\n")
    assert unaccounted_commands(_CATALOG, bundle) == [
        f"/{subdir}:newcommand is in no capability and not exempt"
    ]


def test_a_listed_command_with_no_file_is_named() -> None:
    problems = missing_command_files(_with_commands("/sq:gone"), _COMMANDS_DIR)
    assert problems == ["/sq:gone has no command file", "/sq:gone has no Codex skill sq-gone"]


def test_an_exempt_command_with_no_file_is_named() -> None:
    gone = ExemptCommand(command="/analysis:gone", reason="Made up.")
    catalog = _CATALOG.model_copy(update={"exempt": (*_CATALOG.exempt, gone)})
    assert "/analysis:gone has no command file" in missing_command_files(catalog, _COMMANDS_DIR)


@pytest.mark.parametrize(
    ("entry", "problem"),
    [
        ("sq bogus", "sq bogus is not an sq command"),
        ("sq run bogus", "sq run bogus is not an sq command"),
        ("sq review", "sq review only prints help"),
    ],
)
def test_an_unusable_sq_command_is_named(entry: str, problem: str) -> None:
    assert unusable_cli_commands(_with_commands(entry)) == [problem]


def test_a_group_that_works_without_a_subcommand_passes() -> None:
    onboard = next(c for c in _CATALOG.capabilities if "sq onboard" in c.commands)
    assert unusable_cli_commands(_CATALOG.model_copy(update={"capabilities": (onboard,)})) == []


# ---------------------------------------------------------------------------
# The texts carry the sentences
# ---------------------------------------------------------------------------

_CHECKERS: tuple[TextChecker, ...] = (
    check_claude_commands,
    check_codex_skills,
    check_overview_page,
)


def test_every_text_carries_its_sentences() -> None:
    mismatches = find_mismatches(_CATALOG, _CHECKERS, _REPO_ROOT)
    assert not mismatches, "\n" + "\n".join(str(mismatch) for mismatch in mismatches)


def _only(name: str) -> CapabilityCatalog:
    """The shipped catalog cut down to one capability, for made-up texts."""
    kept = tuple(c for c in _CATALOG.capabilities if c.name == name)
    assert kept, f"no capability named {name}"
    return _CATALOG.model_copy(update={"capabilities": kept})


def _write_text(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_a_sentence_wrapped_in_a_command_file_is_a_mismatch(tmp_path: Path) -> None:
    catalog = _only("watch-run")
    wrapped = catalog.capabilities[0].does.replace(" then ", "\nthen ")
    _write_text(tmp_path, "commands/sq/monitor.md", f"{wrapped}\n\nThe body.\n")
    [mismatch] = find_mismatches(catalog, [check_claude_commands], tmp_path)
    assert mismatch.file == "commands/sq/monitor.md"
    assert mismatch.capability == "watch-run"
    assert mismatch.expected == catalog.capabilities[0].does


def test_blank_lines_before_the_sentence_are_fine(tmp_path: Path) -> None:
    catalog = _only("watch-run")
    text = f"\n  \n{catalog.capabilities[0].does}\n\nThe body.\n"
    _write_text(tmp_path, "commands/sq/monitor.md", text)
    assert find_mismatches(catalog, [check_claude_commands], tmp_path) == []


def test_a_missing_command_file_is_a_mismatch(tmp_path: Path) -> None:
    [mismatch] = find_mismatches(_only("watch-run"), [check_claude_commands], tmp_path)
    assert mismatch.file == "commands/sq/monitor.md"
    assert mismatch.problem == "is missing"


_MONITOR_SKILL = "commands/agents/sq-monitor/SKILL.md"


def test_a_folded_skill_description_matches(tmp_path: Path) -> None:
    catalog = _only("watch-run")
    folded = catalog.capabilities[0].does.replace(" then ", "\n  then ")
    text = f"---\nname: sq-monitor\ndescription: >\n  {folded}\n  Use when asked.\n---\nBody.\n"
    _write_text(tmp_path, _MONITOR_SKILL, text)
    assert find_mismatches(catalog, [check_codex_skills], tmp_path) == []


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("---\nname: sq-monitor\n---\nBody.\n", "has no usable description"),
        ("---\nname: sq-monitor\ndescription: 3\n---\nBody.\n", "has no usable description"),
        ("---\nname: [unclosed\n---\nBody.\n", "has invalid YAML frontmatter"),
        ("Body only.\n", "has no YAML frontmatter"),
        (None, "is missing"),
    ],
)
def test_a_skill_without_a_usable_description_is_a_mismatch(
    tmp_path: Path, text: str | None, problem: str
) -> None:
    if text is not None:
        _write_text(tmp_path, _MONITOR_SKILL, text)
    [mismatch] = find_mismatches(_only("watch-run"), [check_codex_skills], tmp_path)
    assert mismatch.file == _MONITOR_SKILL
    assert mismatch.problem.startswith(problem)
