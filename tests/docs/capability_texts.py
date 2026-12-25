"""Compare the texts that carry capability sentences with the catalog (slice 480 D4).

Each checker takes the catalog and a repository root and returns every mismatch in one set
of texts, so a test can run them on a changed catalog or on made-up files.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from squadron.capabilities import Capability, CapabilityCatalog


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
