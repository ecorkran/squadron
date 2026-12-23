"""The thread marker, the reviewed marker and the finding id (387 D4, D5, D12)."""

from __future__ import annotations

from squadron.review.models import Verdict
from squadron.review.pr_comment import MARKER_PREFIX
from squadron.review.pr_markers import (
    REVIEWED_MARKER_PREFIX,
    THREAD_MARKER_PREFIX,
    finding_id,
    neutralize_marker,
    parse_reviewed_marker,
    parse_thread_marker,
    reviewed_marker,
    thread_marker,
    thread_marker_query,
)

KEY = "github.com/ecorkran/squadron#42"
SHA = "a" * 40


def test_thread_marker_round_trip() -> None:
    parsed = parse_thread_marker(thread_marker(KEY, SHA, "0123456789ab") + "\nbody text")
    assert parsed is not None
    assert (parsed.pr_key, parsed.sha, parsed.finding_id) == (KEY, SHA, "0123456789ab")


def test_reviewed_marker_round_trip() -> None:
    parsed = parse_reviewed_marker(reviewed_marker(KEY, SHA, Verdict.PASS))
    assert parsed is not None
    assert (parsed.pr_key, parsed.sha, parsed.verdict) == (KEY, SHA, Verdict.PASS)


def test_a_reviewed_marker_from_0_26_0_has_no_verdict() -> None:
    parsed = parse_reviewed_marker(f"{REVIEWED_MARKER_PREFIX} {KEY} sha={SHA} -->")
    assert parsed is not None
    assert parsed.verdict is None


def test_unknown_field_and_extra_spaces_parse_for_both_markers() -> None:
    thread = parse_thread_marker(f"<!-- squadron-finding:  {KEY}   sha={SHA}  future=x   id=abc  -->")
    assert thread is not None
    assert (thread.pr_key, thread.sha, thread.finding_id) == (KEY, SHA, "abc")
    reviewed = parse_reviewed_marker(f"<!-- squadron-reviewed:  {KEY}  extra=1   sha={SHA} -->")
    assert reviewed is not None
    assert (reviewed.pr_key, reviewed.sha) == (KEY, SHA)


def test_a_marker_quoted_after_the_first_line_is_not_a_thread_marker() -> None:
    body = "A person's reply\n" + thread_marker(KEY, SHA, "abc")
    assert parse_thread_marker(body) is None


def test_missing_sha_or_id_is_not_a_marker() -> None:
    assert parse_thread_marker(f"{THREAD_MARKER_PREFIX} {KEY} id=abc -->") is None
    assert parse_thread_marker(f"{THREAD_MARKER_PREFIX} {KEY} sha={SHA} -->") is None
    assert parse_reviewed_marker(f"{REVIEWED_MARKER_PREFIX} {KEY} -->") is None


def test_query_for_pr_4_does_not_match_pr_42() -> None:
    other = thread_marker("github.com/ecorkran/squadron#42", SHA, "abc")
    assert not other.startswith(thread_marker_query("github.com/ecorkran/squadron#4"))
    assert other.startswith(thread_marker_query("github.com/ecorkran/squadron#42"))


def test_prefixes_are_not_contained_in_the_summary_prefix() -> None:
    for prefix in (THREAD_MARKER_PREFIX, REVIEWED_MARKER_PREFIX):
        assert MARKER_PREFIX not in prefix
        assert prefix not in MARKER_PREFIX


def test_finding_id_ignores_case_and_spacing() -> None:
    assert finding_id("a.py", "Missing  check\n here") == finding_id("a.py", " missing check here ")


def test_finding_id_depends_on_the_path_and_the_join() -> None:
    assert finding_id("a.py", "x") != finding_id("b.py", "x")
    assert finding_id("a", "b c") != finding_id("a b", "c")
    assert len(finding_id("a.py", "x")) == 12


def test_neutralize_marker_breaks_the_opener() -> None:
    assert "<!--" not in neutralize_marker("x <!-- squadron-finding: y")
