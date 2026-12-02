"""What a container sandbox writes into its tree for the producer (slice 429 D5).

The instruction file tells the producer that the project's environment lives in a container
reached through ``testbed``. It is written as ``CLAUDE.md`` and ``AGENTS.md`` and, with the
review directory, listed in ``.git/info/exclude``, so no commit and no stored diff takes them.
It names no test file and no test command: the producer finds those itself.
"""

from __future__ import annotations

from pathlib import Path

from squadron.review.persistence import REVIEWS_DIR

TESTBED_COMMAND = "testbed"
INSTRUCTION_FILE_NAMES = ("CLAUDE.md", "AGENTS.md")
EXCLUDE_FILE = Path(".git") / "info" / "exclude"

INSTRUCTION_TEXT = f"""\
# Working in this repository

The project's environment, its interpreter and installed packages, lives in a container.
Any command that imports the project or runs its tests goes through `{TESTBED_COMMAND}`:

    {TESTBED_COMMAND} <command> [arguments]

`{TESTBED_COMMAND}` runs that command in the container, in the same directory of the project
that you are in now. Editing files and running git work as normal here; do not run them
through `{TESTBED_COMMAND}`. The container has no network access.

The issue text you were given is complete. It is the whole task.

This project names no format, lint or type-check gate. The gate is the tests for the area you
touch: run them through `{TESTBED_COMMAND}` and leave them passing.
"""


def excluded_paths() -> tuple[str, ...]:
    """The paths kept out of every commit: the instruction files and the review directory."""
    return (*INSTRUCTION_FILE_NAMES, REVIEWS_DIR.as_posix())


def write_instruction_files(tree: Path) -> None:
    """Write the instruction files into *tree* and list them in its exclude file."""
    for name in INSTRUCTION_FILE_NAMES:
        (tree / name).write_text(INSTRUCTION_TEXT, encoding="utf-8")
    exclude = tree / EXCLUDE_FILE
    exclude.parent.mkdir(parents=True, exist_ok=True)
    existing = exclude.read_text(encoding="utf-8") if exclude.is_file() else ""
    lines = [path for path in excluded_paths() if path not in existing.splitlines()]
    separator = "" if not existing or existing.endswith("\n") else "\n"
    exclude.write_text(existing + separator + "".join(f"{line}\n" for line in lines), encoding="utf-8")
