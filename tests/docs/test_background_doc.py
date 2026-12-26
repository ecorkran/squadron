"""The section on background runs in docs/COMMANDS.md against the code (slice 482)."""

from __future__ import annotations

import re
from pathlib import Path

from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.cli.background.failure_cases import REVIEW_KINDS
from tests.docs.doc_examples import extract_examples, parse_example

_COMMANDS = Path(__file__).resolve().parents[2] / "docs" / "COMMANDS.md"


def _section() -> str:
    text = _COMMANDS.read_text(encoding="utf-8")
    found = re.search(r"^## run --background\s*$(.*?)(?=^## )", text, re.MULTILINE | re.DOTALL)
    assert found is not None
    return found.group(1)


def test_the_section_lists_every_failure_kind_once() -> None:
    _, table = _section().split("| `failure.kind` | Cause |")
    kinds = re.findall(r"^\|\s*`([a-z_]+)`\s*\|", table, re.MULTILINE)
    assert sorted(kinds) == sorted(set(StartFailureKind) - REVIEW_KINDS)


def test_the_examples_of_the_section_parse() -> None:
    examples = extract_examples(_section(), ("sq ",))
    assert examples
    for example in examples:
        parse_example(example)
