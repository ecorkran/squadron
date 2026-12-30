"""Documentation-example parse test for the PR surface (D5).

Every ``sq review pr`` / ``sq pr`` example inside a ``bash``-fenced code block in
README.md, docs/COMMANDS.md, and docs/QUICKSTART.md is parsed against the real
Click command it names, without invoking it. An unknown flag, or a flag missing
its required value, fails the suite — "examples run as written" is held
mechanically here, and by the live run's use of the same invocations (Task 9).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.docs.doc_examples import extract_examples, parse_example

_REPO_ROOT = Path(__file__).parents[2]
_DOCS = [
    _REPO_ROOT / "README.md",
    _REPO_ROOT / "docs" / "COMMANDS.md",
    _REPO_ROOT / "docs" / "QUICKSTART.md",
]

_EXAMPLE_PREFIXES = ("sq review pr", "sq pr")


def _collect_all_examples() -> list[str]:
    examples: list[str] = []
    for doc in _DOCS:
        examples.extend(extract_examples(doc.read_text(), _EXAMPLE_PREFIXES))
    return examples


def test_at_least_one_example_collected() -> None:
    """An extractor that silently finds nothing must fail, not pass vacuously."""
    examples = _collect_all_examples()
    assert examples, "no `sq review pr` / `sq pr` examples found in README/COMMANDS/QUICKSTART"


def test_every_example_parses_against_the_real_command() -> None:
    for example in _collect_all_examples():
        parse_example(example)


@pytest.mark.parametrize(
    "example", ["sq bogus", "sq onboard bogus", "sq review", "sq run --bogus", "sq stats --bogus"]
)
def test_a_wrong_example_fails_naming_it(example: str) -> None:
    with pytest.raises(AssertionError, match=example):
        parse_example(example)


@pytest.mark.parametrize("example", ["sq onboard", "sq runs wait r1 --timeout 0 --json"])
def test_a_right_example_passes(example: str) -> None:
    parse_example(example)
