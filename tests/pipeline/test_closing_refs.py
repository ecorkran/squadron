"""Tests for the issue references a slice design closes (#411)."""

from __future__ import annotations

import pytest

from squadron.pipeline.closing_refs import closing_lines, closing_refs

# Line 33 of amoeba's 269-slice.readable-status-and-list.md, as written.
AMOEBA_269 = (
    "`amoeba status` and `amoeba list` in a member checkout each take about three seconds "
    "and print the same block of indented lines. This slice gives them tables, makes bare "
    "`list` a list of members, runs `status`'s `sq` and `cf` calls together, and gives "
    "every command `cf`'s help layout. Closes `ecorkran/amoeba#44` and `ecorkran/amoeba#40`."
)


def test_the_real_amoeba_design_line() -> None:
    assert closing_refs(AMOEBA_269) == ["ecorkran/amoeba#44", "ecorkran/amoeba#40"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Closes #12.", ["#12"]),
        ("closes owner/repo#7", ["owner/repo#7"]),
        ("Closes `#3`, `#4`, and #5.", ["#3", "#4", "#5"]),
        ("Fixes #9 & #10", ["#9", "#10"]),
        ("Resolves: my.repo/name-x#2", ["my.repo/name-x#2"]),
        ("**Closes** #1\n\nLater: closes #1 again", ["#1"]),
        ("Closes the gap between #2 and #3.", []),
        ("This slice fixes the parser.", []),
        ("No issues here.", []),
    ],
)
def test_lenient_forms(text: str, expected: list[str]) -> None:
    assert closing_refs(text) == expected


def test_a_closes_example_in_a_code_block_is_ignored() -> None:
    text = "Closes #8.\n\n```text\nmerge: slice 1\n\nCloses #99\n```\n"
    assert closing_refs(text) == ["#8"]


def test_closing_lines_one_per_ref() -> None:
    assert closing_lines(AMOEBA_269) == "Closes ecorkran/amoeba#44\nCloses ecorkran/amoeba#40"
    assert closing_lines("nothing") == ""
