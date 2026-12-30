"""Every example in ``docs/PR-MARKERS.md`` parses with the code that reads it (387 D4, D5, D12, D15)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from squadron.codehost.models import PullRequestRecord
from squadron.review.pr_comment import marker_for
from squadron.review.pr_markers import parse_reviewed_marker, parse_thread_marker
from squadron.review.pr_unthreaded import UNTHREADED_MARKER_PREFIX

DOC = Path(__file__).parents[2] / "docs" / "PR-MARKERS.md"
KEY = "github.com/acme/widgets#83"
SHA = "b67cf55495f01bc2da843d8f96c767a11770e330"
_FENCE = re.compile(r"^```(marker-[a-z]+)\n(.*?)^```", re.DOTALL | re.MULTILINE)


@pytest.fixture(scope="module")
def examples() -> dict[str, str]:
    found = {name: body.rstrip("\n") for name, body in _FENCE.findall(DOC.read_text(encoding="utf-8"))}
    assert set(found) == {
        "marker-summary",
        "marker-thread",
        "marker-unthreaded",
        "marker-reviewed",
    }, "the doc must give one example of each marker"
    return found


def test_the_summary_example_is_what_marker_for_builds(examples: dict[str, str]) -> None:
    record = PullRequestRecord(
        host="github.com",
        owner="acme",
        repository="widgets",
        number=83,
        base_ref="main",
        head_ref="feature",
        head_sha=SHA,
        url="https://github.com/acme/widgets/pull/83",
    )
    assert examples["marker-summary"] == marker_for(record)


def test_the_thread_example_parses(examples: dict[str, str]) -> None:
    parsed = parse_thread_marker(examples["marker-thread"])
    assert parsed is not None
    assert (parsed.pr_key, parsed.sha) == (KEY, SHA)
    assert re.fullmatch(r"[0-9a-f]{12}", parsed.finding_id)


def test_the_reviewed_example_parses(examples: dict[str, str]) -> None:
    parsed = parse_reviewed_marker(examples["marker-reviewed"])
    assert parsed is not None
    assert (parsed.pr_key, parsed.sha, parsed.verdict) == (KEY, SHA, "CONCERNS")


def test_the_unthreaded_example_is_a_prefix_line_a_json_array_and_a_close(
    examples: dict[str, str],
) -> None:
    first, array, close = examples["marker-unthreaded"].split("\n")
    assert first.startswith(f"{UNTHREADED_MARKER_PREFIX} {KEY} sha={SHA}")
    assert close == "-->"
    entries = json.loads(array)
    assert entries[0]["summary"] == "Unchecked <input> reaches the parser"
    assert "<" not in array and ">" not in array
    assert set(entries[0]) == {
        "id",
        "severity",
        "category",
        "summary",
        "location",
        "reason",
        "description",
        "description_truncated",
    }
