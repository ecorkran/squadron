"""The sections on background runs and reviews in docs/COMMANDS.md against the code (482, 484)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from squadron.pipeline.review_job import ReviewFailureKind
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.cli.background.review_failure_cases import REVIEW_CASES
from tests.docs.doc_examples import extract_examples, parse_example

_COMMANDS = Path(__file__).resolve().parents[2] / "docs" / "COMMANDS.md"

_RUN = "run --background"
_REVIEW = "review --background"
_START_TABLE = "`failure.kind`"
_END_TABLE = "`failure.kind` of a failed review"


def _section(title: str) -> str:
    text = _COMMANDS.read_text(encoding="utf-8")
    found = re.search(rf"^## {title}\s*$(.*?)(?=^## )", text, re.MULTILINE | re.DOTALL)
    assert found is not None
    return found.group(1)


def _kinds(title: str, table: str) -> list[str]:
    """The kinds in the first column of the table whose first heading is *table*."""
    _, rest = _section(title).split(f"| {table} | Cause |")
    rows = rest.split("\n\n", 1)[0]
    return re.findall(r"^\|\s*`([a-z_]+)`\s*\|", rows, re.MULTILINE)


def test_the_sections_list_every_failure_kind() -> None:
    run, review = _kinds(_RUN, _START_TABLE), _kinds(_REVIEW, _START_TABLE)
    assert len(run) == len(set(run))
    assert len(review) == len(set(review))
    assert set(run) | set(review) == set(StartFailureKind)


def test_the_section_on_reviews_lists_the_kinds_a_review_can_have() -> None:
    assert set(_kinds(_REVIEW, _START_TABLE)) == {case.kind for case in REVIEW_CASES.values()}


def test_the_section_on_reviews_lists_the_ends_of_a_review() -> None:
    ends = _kinds(_REVIEW, _END_TABLE)
    assert sorted(ends) == sorted([*ReviewFailureKind, StartFailureKind.GIT_FAILED, "null"])


@pytest.mark.parametrize("title", [_RUN, _REVIEW])
def test_the_examples_of_the_section_parse(title: str) -> None:
    examples = extract_examples(_section(title), ("sq ",))
    assert examples
    for example in examples:
        parse_example(example)
