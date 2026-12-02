"""Pure rules for defect attribution (slice 427 D1, D2, D3). No git, no I/O."""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import PurePosixPath

#: The window a fixed line must fall inside to count toward the rate (D5).
DEFAULT_WINDOW_DAYS = 30

#: The writer label for a commit with no ``Co-Authored-By`` trailer (D1).
NO_TRAILER = "(no trailer)"
#: Joins the labels of a commit with more than one trailer (D1).
WRITER_JOIN = " + "

# D2: a fix word as a whole word at the start, then a conventional tail, space, or end.
_FIX_SUBJECT = re.compile(
    r"^(?:fix|fixes|fixed|bugfix|hotfix)(?:(?:\([^)]*\))?!?:|\s|$)", re.IGNORECASE
)

# D3: counted source extensions and the markers of a test path.
COUNTED_EXTENSIONS = frozenset(
    ".py .pyi .js .jsx .mjs .cjs .ts .tsx .vue .svelte .go .rs .java .kt .swift "
    ".c .h .cc .cpp .hpp .cs .rb .php .sh .sql".split()
)
TEST_DIRECTORIES = frozenset({"test", "tests", "__tests__", "spec", "e2e"})
_TEST_FILE = re.compile(r"^(?:test_.*|.*_test\.[^.]+|.*\.test\.[^.]+|.*\.spec\.[^.]+|conftest\.py)$")

# D1: the address and a trailing parenthetical are dropped before slugging.
_ADDRESS = re.compile(r"\s*<[^>]*>\s*$")
_TRAILING_PAREN = re.compile(r"\s*\([^)]*\)\s*$")
_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def is_fix_subject(subject: str) -> bool:
    """Whether a commit subject names a fix (D2)."""
    return _FIX_SUBJECT.match(subject.strip()) is not None


def is_counted_path(path: str) -> bool:
    """Whether a repository path is source code outside tests (D3)."""
    pure = PurePosixPath(path)
    if pure.suffix.lower() not in COUNTED_EXTENSIONS:
        return False
    if any(part.lower() in TEST_DIRECTORIES for part in pure.parts[:-1]):
        return False
    return _TEST_FILE.match(pure.name.lower()) is None


def writer_label(trailer_values: Iterable[str]) -> str:
    """One writer label for a commit's ``Co-Authored-By`` values (D1)."""
    labels = {_slug(value) for value in trailer_values if value.strip()}
    labels.discard("")
    return WRITER_JOIN.join(sorted(labels)) if labels else NO_TRAILER


def _slug(value: str) -> str:
    name = _TRAILING_PAREN.sub("", _ADDRESS.sub("", value.strip()))
    return _NON_ALNUM.sub("-", name.lower()).strip("-")
