"""Review-thread reads and the review post over ``gh`` (387 D7, D9)."""

from __future__ import annotations

import json
from pathlib import Path

from squadron.codehost.errors import ReviewPostRejectedError
from squadron.codehost.github_parse import error_entry_text

FIXTURES = Path(__file__).parent / "fixtures" / "gh"


def test_rejection_message_holds_the_host_message_and_every_entry() -> None:
    error = ReviewPostRejectedError("Validation Failed", ["one", "two"])
    assert "Validation Failed" in str(error)
    assert "one" in str(error) and "two" in str(error)
    assert error.errors == ("one", "two")


def test_entry_helper_over_the_captured_422_gives_sorted_json() -> None:
    payload = json.loads((FIXTURES / "rest-422.json").read_text())
    entries = [error_entry_text(entry) for entry in payload["errors"]]
    assert entries == ['{"code": "invalid", "field": "head", "resource": "PullRequest"}']


def test_entry_helper_for_a_string_and_an_object_with_a_message() -> None:
    assert error_entry_text("plain") == "plain"
    assert error_entry_text({"message": "Line must be part of the diff"}) == (
        "Line must be part of the diff"
    )
