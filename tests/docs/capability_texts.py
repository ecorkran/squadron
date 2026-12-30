"""Compare the texts that carry capability sentences with the catalog (slice 480 D4).

Each checker takes the catalog and a repository root and returns every mismatch in one set
of texts, so a test can run them on a changed catalog or on made-up files.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from squadron.capabilities import Capability, CapabilityCatalog
from squadron.cli.commands.overview import OVERVIEW_PAGE
from squadron.skills.pack_layouts import SKILL_FILE, SkillFrontmatterError, read_skill_frontmatter
from squadron.skills.targets import DELIVERIES, CommandTarget, agents_twin_name


@dataclass(frozen=True)
class Mismatch:
    """A text that does not carry the sentence it should."""

    file: str
    capability: str
    expected: str
    problem: str = "does not contain the sentence"

    def __str__(self) -> str:
        return f"{self.file}: [{self.capability}] {self.problem}; expected: {self.expected}"


TextChecker = Callable[[CapabilityCatalog, Path], list[Mismatch]]


def find_mismatches(
    catalog: CapabilityCatalog, checkers: Iterable[TextChecker], repo_root: Path
) -> list[Mismatch]:
    """Every mismatch in the given sets of texts, not just the first."""
    return [mismatch for checker in checkers for mismatch in checker(catalog, repo_root)]


def _claude_commands(capability: Capability) -> list[tuple[str, str]]:
    """The capability's Claude Code commands as ``(subdir, name)``."""
    slash = [c.removeprefix("/") for c in capability.commands if c.startswith("/")]
    return [(subdir, name) for subdir, _, name in (c.partition(":") for c in slash)]


def check_claude_commands(catalog: CapabilityCatalog, repo_root: Path) -> list[Mismatch]:
    """Claude Code shows only the first non-blank line, so the whole sentence must be on it."""
    mismatches: list[Mismatch] = []
    for capability in catalog.capabilities:
        for subdir, name in _claude_commands(capability):
            relative = f"commands/{subdir}/{name}.md"
            path = repo_root / relative
            if not path.is_file():
                missing = Mismatch(relative, capability.name, capability.does, "is missing")
                mismatches.append(missing)
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            first = next((line for line in lines if line.strip()), "")
            if capability.does not in first:
                mismatches.append(Mismatch(relative, capability.name, capability.does))
    return mismatches


def _collapse(text: str) -> str:
    """Runs of whitespace become one space, so wrapping and YAML folding do not matter."""
    return " ".join(text.split())


def _description_problem(skill_md: Path, sentence: str) -> str | None:
    """What is wrong with the skill's description, or ``None`` when it has the sentence."""
    if not skill_md.is_file():
        return "is missing"
    try:
        description = read_skill_frontmatter(skill_md).get("description")
    except SkillFrontmatterError as exc:
        return str(exc)
    if not isinstance(description, str) or not description.strip():
        return "has no usable description"
    if _collapse(sentence) not in _collapse(description):
        return "does not contain the sentence"
    return None


def check_codex_skills(catalog: CapabilityCatalog, repo_root: Path) -> list[Mismatch]:
    """Each command's Codex twin has the sentence in its parsed ``description``."""
    roots = [f"commands/{sub}" for sub in DELIVERIES[CommandTarget.AGENTS].bundle_subdirs]
    mismatches: list[Mismatch] = []
    for capability in catalog.capabilities:
        for subdir, name in _claude_commands(capability):
            twin = f"{agents_twin_name(subdir, name)}/{SKILL_FILE}"
            candidates = [f"{root}/{twin}" for root in roots]
            relative = next((c for c in candidates if (repo_root / c).is_file()), candidates[0])
            problem = _description_problem(repo_root / relative, capability.does)
            if problem is not None:
                mismatches.append(Mismatch(relative, capability.name, capability.does, problem))
    return mismatches


README = "README.md"
README_HEADING = "## What Squadron does"


def _section(text: str, heading: str) -> str | None:
    """The text between ``heading`` and the next ``## `` heading, or ``None`` without it."""
    lines = [line.rstrip() for line in text.splitlines()]
    if heading not in lines:
        return None
    body = lines[lines.index(heading) + 1 :]
    end = next((i for i, line in enumerate(body) if line.startswith("## ")), len(body))
    return "\n".join(body[:end])


def check_readme(catalog: CapabilityCatalog, repo_root: Path) -> list[Mismatch]:
    """The README's section on what squadron does has every ``does`` sentence."""
    path = repo_root / README
    section = _section(path.read_text(encoding="utf-8"), README_HEADING) if path.is_file() else None
    problem = (
        f"has no section '{README_HEADING}'" if section is None else "does not contain the sentence"
    )
    text = _collapse(section or "")
    return [
        Mismatch(README, capability.name, capability.does, problem)
        for capability in catalog.capabilities
        if _collapse(capability.does) not in text
    ]


def check_overview_page(catalog: CapabilityCatalog, repo_root: Path) -> list[Mismatch]:
    """The page has every ``does`` and every ``use_when`` sentence."""
    path = repo_root / OVERVIEW_PAGE
    problem = "does not contain the sentence" if path.is_file() else "is missing"
    text = _collapse(path.read_text(encoding="utf-8")) if path.is_file() else ""
    return [
        Mismatch(OVERVIEW_PAGE, capability.name, sentence, problem)
        for capability in catalog.capabilities
        for sentence in (capability.does, capability.use_when)
        if _collapse(sentence) not in text
    ]
