"""The shape of the page ``sq overview`` prints (slice 480 D6)."""

from __future__ import annotations

import re
from pathlib import Path

from squadron.capabilities import load_capabilities
from squadron.cli.commands.overview import OVERVIEW_PAGE
from tests.docs.doc_examples import extract_examples, parse_example

_TEXT = (Path(__file__).resolve().parents[2] / OVERVIEW_PAGE).read_text(encoding="utf-8")

_MAX_WORDS = 1200
_SECTIONS = [
    "What squadron is",
    "When to use it",
    "When not to",
    "What you can build",
    "Following a run",
    "Limits",
    "Where to read more",
]


def test_the_page_has_no_frontmatter() -> None:
    assert _TEXT.startswith("# ")


def test_the_sections_are_in_order() -> None:
    assert re.findall(r"^## (.+?)\s*$", _TEXT, re.MULTILINE) == _SECTIONS


def test_the_page_fits_its_word_limit() -> None:
    assert len(_TEXT.split()) <= _MAX_WORDS


def test_every_link_is_absolute() -> None:
    """A reader of the printed page has no checkout to resolve a relative link in."""
    targets = re.findall(r"\]\(([^)]*)\)", _TEXT)
    assert targets
    assert [target for target in targets if not target.startswith("https://")] == []


def test_every_capability_command_is_on_the_page() -> None:
    commands = [c for capability in load_capabilities().capabilities for c in capability.commands]
    # Followed by neither a letter nor a hyphen: `sq stats runs` does not stand for `sq stats run`.
    missing = [c for c in commands if not re.search(rf"{re.escape(c)}(?![\w-])", _TEXT)]
    assert missing == []


def test_every_example_parses_against_the_real_command() -> None:
    examples = extract_examples(_TEXT, ("sq ",))
    assert examples
    for example in examples:
        parse_example(example)
