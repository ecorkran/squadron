"""Tests for review result parser."""

from __future__ import annotations

import itertools
import logging
import os
import re
from pathlib import Path

import pytest

from squadron.review import parsers as _parsers_module
from squadron.review.cited_paths import UNVERIFIED_LOCATION, location_line, location_path, location_span
from squadron.review.models import Severity, Verdict, VerdictSource
from squadron.review.parsers import parse_review_output

WELL_FORMED_PASS = """\
## Summary
PASS

## Findings

### [PASS] Clean module structure
Package layout follows project conventions and separation of concerns.

### [PASS] Good test coverage
All critical paths have unit tests.
"""

WELL_FORMED_CONCERNS = """\
## Summary
CONCERNS

## Findings

### [CONCERN] Missing error handling
The runner does not handle SDK timeout errors gracefully.

### [PASS] Clean module structure
Package layout follows project conventions.

### [FAIL] Security issue
User input is not sanitized at the API boundary.
File: src/api/handler.py:42
"""

WELL_FORMED_FAIL = """\
## Summary
FAIL

## Findings

### [FAIL] Critical bug in auth
Token validation is bypassed when header is empty.

### [FAIL] SQL injection risk
Query parameters are interpolated directly.
"""


class TestVerdictExtraction:
    """Test verdict parsing across all verdict strings."""

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("## Summary\nPASS\n", Verdict.PASS),
            ("## Summary\nCONCERNS\n", Verdict.CONCERNS),
            ("## Summary\nFAIL\n", Verdict.FAIL),
            ("## Summary\n\nPASS\n", Verdict.PASS),
            ("##  Summary \nFAIL\n", Verdict.FAIL),
            ("## Summary\n**PASS**\n", Verdict.PASS),
            ("## Summary\n**CONCERNS**\n", Verdict.CONCERNS),
            ("## Summary\n**FAIL**\n", Verdict.FAIL),
        ],
    )
    def test_verdict_values(self, text: str, expected: Verdict) -> None:
        result = parse_review_output(text, "test", {})
        assert result.verdict == expected


class TestWellFormedOutput:
    """Test parsing well-formed agent output."""

    def test_pass_verdict_with_findings(self) -> None:
        result = parse_review_output(WELL_FORMED_PASS, "arch", {"input": "a.md"})
        assert result.verdict == Verdict.PASS
        assert len(result.findings) == 2
        assert all(f.severity == Severity.PASS for f in result.findings)

    def test_concerns_verdict_mixed_findings(self) -> None:
        result = parse_review_output(WELL_FORMED_CONCERNS, "code", {"cwd": "."})
        # Stated CONCERNS, but one finding is a FAIL: the worst finding wins (#408).
        assert result.verdict == Verdict.FAIL
        assert result.stated_verdict == Verdict.CONCERNS
        assert len(result.findings) == 3
        severities = [f.severity for f in result.findings]
        assert Severity.CONCERN in severities
        assert Severity.PASS in severities
        assert Severity.FAIL in severities

    def test_fail_verdict(self) -> None:
        result = parse_review_output(WELL_FORMED_FAIL, "code", {})
        assert result.verdict == Verdict.FAIL
        assert len(result.findings) == 2
        assert all(f.severity == Severity.FAIL for f in result.findings)

    def test_finding_titles(self) -> None:
        result = parse_review_output(WELL_FORMED_CONCERNS, "code", {})
        titles = [f.title for f in result.findings]
        assert "Missing error handling" in titles
        assert "Security issue" in titles

    def test_finding_descriptions(self) -> None:
        result = parse_review_output(WELL_FORMED_CONCERNS, "code", {})
        concern = next(f for f in result.findings if f.severity == Severity.CONCERN)
        assert "timeout" in concern.description.lower()


class TestBracketOptionalFindings:
    """Test parsing findings without brackets (real agent output format)."""

    def test_no_brackets(self) -> None:
        text = """\
## Summary
**PASS**

## Findings

### PASS Good structure
Clean layout.

### CONCERN Missing tests
No tests for edge cases.

### FAIL Security hole
SQL injection possible.
"""
        result = parse_review_output(text, "code", {})
        assert result.verdict == Verdict.FAIL  # stated PASS, raised by the FAIL finding (#408)
        assert len(result.findings) == 3
        severities = [f.severity for f in result.findings]
        assert Severity.PASS in severities
        assert Severity.CONCERN in severities
        assert Severity.FAIL in severities

    def test_mixed_brackets_and_no_brackets(self) -> None:
        text = """\
## Summary
CONCERNS

## Findings

### [PASS] With brackets
Description.

### CONCERN Without brackets
Description.
"""
        result = parse_review_output(text, "arch", {})
        assert len(result.findings) == 2


class TestMalformedOutput:
    """Test parsing malformed agent output."""

    def test_missing_summary(self) -> None:
        result = parse_review_output("Some text without a summary section.", "arch", {})
        assert result.verdict == Verdict.UNKNOWN

    def test_empty_output(self) -> None:
        result = parse_review_output("", "arch", {})
        assert result.verdict == Verdict.UNKNOWN
        assert result.findings == []

    def test_partial_output_findings_only_bracketed(self) -> None:
        """A lost summary is recovered from the findings, never left UNKNOWN (#28)."""
        text = "### [FAIL] Something wrong\nDescription here.\n"
        result = parse_review_output(text, "code", {})
        assert result.verdict == Verdict.FAIL
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.FAIL

    def test_partial_output_findings_only_unbracketed(self) -> None:
        text = "### FAIL Something wrong\nDescription here.\n"
        result = parse_review_output(text, "code", {})
        assert result.verdict == Verdict.FAIL
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.FAIL

    def test_summary_without_findings(self) -> None:
        text = "## Summary\nPASS\n\nNo specific findings.\n"
        result = parse_review_output(text, "arch", {})
        assert result.verdict == Verdict.PASS
        assert result.findings == []


class TestUnknownFallback:
    """Test UNKNOWN fallback preserves raw output."""

    def test_raw_output_preserved(self) -> None:
        raw = "This is completely unstructured agent output."
        result = parse_review_output(raw, "tasks", {"input": "x"})
        assert result.verdict == Verdict.UNKNOWN
        assert result.raw_output == raw
        assert result.template_name == "tasks"
        assert result.input_files == {"input": "x"}

    def test_metadata_preserved_on_success(self) -> None:
        result = parse_review_output(WELL_FORMED_PASS, "arch", {"input": "a.md", "against": "b.md"})
        assert result.template_name == "arch"
        assert result.input_files == {"input": "a.md", "against": "b.md"}
        assert result.raw_output == WELL_FORMED_PASS


# ---------------------------------------------------------------------------
# T2: Expanded _FINDING_RE format variants
# ---------------------------------------------------------------------------


class TestExpandedFindingFormats:
    """Test the five finding format variants supported by _FINDING_RE."""

    def test_finding_colon_separator(self) -> None:
        """### CONCERN: My title parses to CONCERN finding."""
        text = "## Summary\nCONCERNS\n\n### CONCERN: My title\nSome detail.\n"
        result = parse_review_output(text, "slice", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.CONCERN
        assert result.findings[0].title == "My title"

    def test_finding_bold_brackets(self) -> None:
        """**[FAIL]** My title parses to FAIL finding."""
        text = "## Summary\nFAIL\n\n**[FAIL]** My title\nSome detail.\n"
        result = parse_review_output(text, "code", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.FAIL
        assert result.findings[0].title == "My title"

    def test_finding_bullet_point(self) -> None:
        """- [CONCERN] My title parses to CONCERN finding."""
        text = "## Summary\nCONCERNS\n\n- [CONCERN] My title\nSome detail.\n"
        result = parse_review_output(text, "tasks", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.CONCERN
        assert result.findings[0].title == "My title"

    def test_finding_standard_brackets(self) -> None:
        """### [CONCERN] Title — existing format still parses correctly."""
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Standard brackets\nDetail.\n"
        result = parse_review_output(text, "slice", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.CONCERN

    def test_finding_standard_no_brackets(self) -> None:
        """### CONCERN Title — existing no-brackets format still parses correctly."""
        text = "## Summary\nCONCERNS\n\n### CONCERN No brackets\nDetail.\n"
        result = parse_review_output(text, "slice", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.CONCERN


# ---------------------------------------------------------------------------
# T4: Fallback parsing
# ---------------------------------------------------------------------------


class TestFallbackParsing:
    """Test mismatch handling when a verdict has zero structured findings.

    Issue #20: earlier versions fabricated findings from unstructured prose
    (lenient keyword matching, then a synthesized single finding) when a
    model didn't follow the required ``### [SEVERITY] Title`` format. A
    fabricated finding that looks structurally valid but carries no real
    information is worse than an empty list, so the parser now leaves
    findings empty and only logs a WARNING; the raw model output remains on
    ``ReviewResult.raw_output``.
    """

    def test_mismatch_leaves_findings_empty(self) -> None:
        """CONCERNS verdict + no parseable findings → empty findings list."""
        text = "## Summary\nCONCERNS\n\nThis review has some issues but unclear format.\n"
        result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.CONCERNS
        assert result.findings == []

    def test_mismatch_preserves_raw_output(self) -> None:
        """Raw model text is never discarded, even when findings are empty."""
        text = "## Summary\nCONCERNS\n\nThis review has some issues but unclear format.\n"
        result = parse_review_output(text, "slice", {})
        assert result.raw_output == text

    def test_fallback_not_triggered_on_pass(self) -> None:
        """PASS with no findings → no mismatch, findings list stays empty."""
        text = "## Summary\nPASS\n\nLooks good overall.\n"
        result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.PASS
        assert result.findings == []
        assert result.fallback_used is False

    def test_fallback_used_flag_true_when_triggered(self) -> None:
        """result.fallback_used is True when a verdict/findings mismatch is detected."""
        text = "## Summary\nFAIL\n\nCritical issues found.\n"
        result = parse_review_output(text, "code", {})
        assert result.fallback_used is True
        assert result.findings == []

    def test_fallback_used_flag_false_on_clean_parse(self) -> None:
        """result.fallback_used is False when standard parsing succeeds."""
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Missing tests\nNo tests.\n"
        result = parse_review_output(text, "slice", {})
        assert result.fallback_used is False

    def test_mismatch_logs_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        """A verdict/findings mismatch logs a WARNING naming the template and verdict."""
        text = "## Summary\nCONCERNS\n\nCONCERN: Input validation is missing\n"
        with caplog.at_level("WARNING"):
            result = parse_review_output(text, "slice", {})
        assert result.findings == []
        assert any("slice" in rec.message and "CONCERNS" in rec.message for rec in caplog.records)


# ---------------------------------------------------------------------------
# T6: Diagnostic logging
# ---------------------------------------------------------------------------


class TestDiagnosticLogging:
    """Test debug log written on verdict/findings mismatches."""

    def test_debug_log_written_on_mismatch(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """CONCERNS + empty findings → log file written."""
        log_file = tmp_path / "review-debug.jsonl"
        monkeypatch.setattr("squadron.review.parsers._debug_log_path", lambda: log_file)
        text = "## Summary\nCONCERNS\n\nSome unstructured content.\n"
        parse_review_output(text, "slice", {}, model="minimax31-flash")
        assert log_file.exists()
        import json

        entries = [json.loads(line) for line in log_file.read_text().splitlines()]
        assert len(entries) >= 1
        assert entries[0]["verdict"] == "CONCERNS"
        assert entries[0]["template"] == "slice"
        assert entries[0]["model"] == "minimax31-flash"

    def test_debug_log_written_on_unknown_verdict(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """UNKNOWN + no findings → log file written (#61).

        This branch kept no evidence while both its siblings did, so the one parse
        failure with nothing else to reconstruct from was the least recoverable.
        """
        log_file = tmp_path / "review-debug.jsonl"
        monkeypatch.setattr("squadron.review.parsers._debug_log_path", lambda: log_file)
        raw = "The model rambled without a summary section or any findings.\n"

        parse_review_output(raw, "slice", {}, model="minimax31-flash")

        assert log_file.exists()
        import json

        entries = [json.loads(line) for line in log_file.read_text().splitlines()]
        assert len(entries) == 1
        assert entries[0]["verdict"] == "UNKNOWN"
        assert entries[0]["findings_parsed"] == 0
        # The point of the entry: the model's actual words survive the failed parse.
        assert raw.strip() in entries[0]["raw_output"]

    def test_unknown_verdict_result_does_not_claim_fallback(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Nothing was derived or fabricated, so the result's own flag stays False."""
        log_file = tmp_path / "review-debug.jsonl"
        monkeypatch.setattr("squadron.review.parsers._debug_log_path", lambda: log_file)

        result = parse_review_output("no summary, no findings\n", "slice", {})

        assert result.verdict is Verdict.UNKNOWN
        assert result.fallback_used is False

    def test_debug_log_key_is_degraded_not_fallback_used(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The log field is named for what it records (#87).

        ``ReviewResult.fallback_used`` means "findings were derived from a known
        verdict". The log field meant "some degraded parse happened" — a
        different fact under the same name. It is now ``degraded``; the result
        field is a serialized public contract and is unchanged.
        """
        log_file = tmp_path / "review-debug.jsonl"
        monkeypatch.setattr("squadron.review.parsers._debug_log_path", lambda: log_file)

        result = parse_review_output("no summary, no findings\n", "slice", {})

        import json

        entry = json.loads(log_file.read_text().splitlines()[-1])
        assert entry["degraded"] is True
        assert "fallback_used" not in entry
        # Same parse, different fact: nothing was derived, so the result's own
        # flag stays False and its serialized key keeps its name.
        assert result.fallback_used is False
        assert result.to_dict()["fallback_used"] is False

    def test_debug_log_not_written_on_clean_pass(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """PASS with findings → no log write."""
        log_file = tmp_path / "review-debug.jsonl"
        monkeypatch.setattr("squadron.review.parsers._debug_log_path", lambda: log_file)
        text = "## Summary\nPASS\n\n### [PASS] Clean code\nLooks good.\n"
        parse_review_output(text, "code", {})
        assert not log_file.exists()


# ---------------------------------------------------------------------------
# T6: ReviewResult prompt capture fields
# ---------------------------------------------------------------------------

from squadron.review.models import ReviewResult  # noqa: E402


class TestReviewResultPromptFields:
    """Tests for prompt capture fields on ReviewResult."""

    def test_prompt_fields_default_none(self) -> None:
        result = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="ok",
            template_name="test",
            input_files={},
        )
        assert result.system_prompt is None
        assert result.user_prompt is None
        assert result.rules_content_used is None

    def test_prompt_fields_populated(self) -> None:
        result = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="ok",
            template_name="test",
            input_files={},
            system_prompt="sys",
            user_prompt="usr",
            rules_content_used="rules",
        )
        assert result.system_prompt == "sys"
        assert result.user_prompt == "usr"
        assert result.rules_content_used == "rules"

    def test_to_dict_excludes_prompt_fields(self) -> None:
        result = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="ok",
            template_name="test",
            input_files={},
            system_prompt="sys",
            user_prompt="usr",
            rules_content_used="rules",
        )
        d = result.to_dict()
        assert "system_prompt" not in d
        assert "user_prompt" not in d
        assert "rules_content_used" not in d


# ---------------------------------------------------------------------------
# T4: NOTE severity and category/location extraction
# ---------------------------------------------------------------------------


class TestNoteSeverityParsing:
    """Test NOTE severity parsed from all finding formats."""

    def test_note_bracketed_heading(self) -> None:
        text = "## Summary\nPASS\n\n### [NOTE] Informational\nJust a note.\n"
        result = parse_review_output(text, "code", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.NOTE

    def test_note_unbracketed_heading(self) -> None:
        text = "## Summary\nPASS\n\n### NOTE Informational\nJust a note.\n"
        result = parse_review_output(text, "code", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.NOTE

    def test_note_bold_brackets(self) -> None:
        text = "## Summary\nPASS\n\n**[NOTE]** Informational\nJust a note.\n"
        result = parse_review_output(text, "code", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.NOTE

    def test_note_bullet(self) -> None:
        text = "## Summary\nPASS\n\n- [NOTE] Informational\nJust a note.\n"
        result = parse_review_output(text, "code", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.NOTE


class TestCategoryExtraction:
    """Test category: tag extraction from finding bodies."""

    def test_category_extracted(self) -> None:
        text = (
            "## Summary\nCONCERNS\n\n"
            "### [CONCERN] Missing error handling\n"
            "category: error-handling\n"
            "No try/except around file read.\n"
        )
        result = parse_review_output(text, "code", {})
        assert result.findings[0].category == "error-handling"

    def test_category_different_value(self) -> None:
        text = (
            "## Summary\nCONCERNS\n\n"
            "### [CONCERN] Unclear naming\n"
            "category: naming\n"
            "Variable x is unclear.\n"
        )
        result = parse_review_output(text, "code", {})
        assert result.findings[0].category == "naming"

    def test_no_category_returns_none(self) -> None:
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Something\nJust description.\n"
        result = parse_review_output(text, "code", {})
        assert result.findings[0].category is None

    def test_category_stripped_from_description(self) -> None:
        text = (
            "## Summary\nCONCERNS\n\n"
            "### [CONCERN] Missing validation\n"
            "category: validation\n"
            "Input not checked.\n"
        )
        result = parse_review_output(text, "code", {})
        assert "category:" not in result.findings[0].description
        assert "Input not checked" in result.findings[0].description

    def test_category_case_insensitive(self) -> None:
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Title\nCategory: error-handling\nDetail.\n"
        result = parse_review_output(text, "code", {})
        assert result.findings[0].category == "error-handling"

    def test_category_uppercase(self) -> None:
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Title\nCATEGORY: naming\nDetail.\n"
        result = parse_review_output(text, "code", {})
        assert result.findings[0].category == "naming"


class TestLocationExtraction:
    """Test location: tag extraction from finding bodies."""

    def test_location_extracted(self) -> None:
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: src/foo.py:45\nSome detail.\n"
        result = parse_review_output(text, "code", {})
        assert result.findings[0].location == "src/foo.py:45"

    def test_location_stripped_from_description(self) -> None:
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: src/foo.py:45\nSome detail.\n"
        result = parse_review_output(text, "code", {})
        assert "location:" not in result.findings[0].description

    def test_no_location_normalized_to_unverified(self) -> None:
        # Slice 904: missing location: tag is soft-failed to "unverified"
        # rather than left as None, so downstream tooling sees one
        # consistent sentinel.
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nSome detail.\n"
        result = parse_review_output(text, "code", {})
        assert result.findings[0].location == "unverified"

    def test_both_category_and_location(self) -> None:
        text = (
            "## Summary\nCONCERNS\n\n"
            "### [CONCERN] Bug\n"
            "category: error-handling\n"
            "location: src/foo.py:45\n"
            "Detail here.\n"
        )
        result = parse_review_output(text, "code", {})
        f = result.findings[0]
        assert f.category == "error-handling"
        assert f.location == "src/foo.py:45"

    def test_file_ref_populates_location(self) -> None:
        """-> path/to/file.py:123 also populates location when no location: tag."""
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nSome detail.\n-> src/handler.py:42\n"
        result = parse_review_output(text, "code", {})
        f = result.findings[0]
        assert f.file_ref == "src/handler.py:42"
        assert f.location == "src/handler.py:42"


#: The diff-membership check logs from the parser, the cited-path check from its own module.
_LOCATION_LOGGERS = {"squadron.review.parsers", "squadron.review.cited_paths"}


class TestLocationSoftFail:
    """Slice 904: missing/placeholder location: values are normalized to
    "unverified" with a WARNING."""

    def test_missing_location_normalized_and_warned(self, caplog: pytest.LogCaptureFixture) -> None:
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Title here\nSome detail.\n"
        with caplog.at_level("WARNING", logger="squadron.review.parsers"):
            result = parse_review_output(text, "code", {})
        assert result.findings[0].location == "unverified"
        # WARNING names the finding ID, title, template, and verdict.
        records = [r for r in caplog.records if r.name == "squadron.review.parsers"]
        assert len(records) == 1
        message = records[0].getMessage()
        assert "F001" in message
        assert "Title here" in message
        assert "code" in message
        assert "CONCERNS" in message
        assert "unverified" in message

    def test_warning_cites_persisted_id_after_skipped_match(
        self, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # #141: a skipped match must not advance the id the warning names.
        monkeypatch.delitem(_parsers_module._SEVERITY_MAP, "NOTE")  # pyright: ignore[reportPrivateUsage]
        text = (
            "## Summary\nCONCERNS\n\n### [NOTE] Skipped\nlocation: src/a.py:1\n\n"
            "### [CONCERN] Kept\nSome detail.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review.parsers"):
            result = parse_review_output(text, "code", {})
        assert [f.title for f in result.findings] == ["Kept"]
        records = [r for r in caplog.records if r.name == "squadron.review.parsers"]
        assert len(records) == 1
        assert "F001" in records[0].getMessage()

    def test_cited_location_produces_no_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        # Regression: a fully-cited finding must not trigger the soft-fail warning.
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: src/foo.py:45\nSome detail.\n"
        with caplog.at_level("WARNING", logger="squadron.review.parsers"):
            result = parse_review_output(text, "code", {})
        assert result.findings[0].location == "src/foo.py:45"
        assert not [r for r in caplog.records if r.name == "squadron.review.parsers"]

    def test_arch_style_doc_path_parses_unchanged(self, caplog: pytest.LogCaptureFixture) -> None:
        # Non-code safety: arch/slice/tasks reviews cite documents, not code.
        # Any non-empty, non-placeholder location must be accepted as-is.
        text = (
            "## Summary\nCONCERNS\n\n"
            "### [CONCERN] Missing failure-mode coverage\n"
            "category: completeness\n"
            "location: docs/foo.md#bar\n"
            "Detail here.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review.parsers"):
            result = parse_review_output(text, "arch", {})
        assert result.findings[0].location == "docs/foo.md#bar"
        assert not [r for r in caplog.records if r.name == "squadron.review.parsers"]

    @pytest.mark.parametrize(
        "raw",
        ["-", "global", "GLOBAL", " ", "", "n/a", "None"],
    )
    def test_placeholder_values_normalized_to_unverified(
        self, raw: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        text = f"## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: {raw}\nSome detail.\n"
        with caplog.at_level("WARNING", logger="squadron.review.parsers"):
            result = parse_review_output(text, "code", {})
        assert result.findings[0].location == "unverified"
        assert any(
            "unverified" in r.getMessage()
            for r in caplog.records
            if r.name == "squadron.review.parsers"
        )

    def test_unverified_passed_through_without_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        # Model emitted the explicit "I don't know" token — no warning.
        text = (
            "## Summary\nPASS\n\n"
            "### [PASS] Cross-cutting check passes\n"
            "category: completeness\n"
            "location: unverified\n"
            "Cannot pin to a single document.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review.parsers"):
            result = parse_review_output(text, "arch", {})
        assert result.findings[0].location == "unverified"
        assert not [r for r in caplog.records if r.name == "squadron.review.parsers"]


class TestLocationDiffMembershipAndPathExistence:
    """Slice 904: diff-membership and path-existence WARNINGs.

    Both checks are WARNING-only — findings are never modified, only flagged.
    UNVERIFIED_LOCATION is exempt from both checks.
    """

    def test_diff_member_and_existing_passes_silently(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # File exists in tmp_path AND is in the diff set: no warnings.
        # The file is long enough to contain the cited line — since slice 917
        # a citation past the end of its file warns, which is the point.
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "foo.py").write_text("# foo\n" * 50)
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: src/foo.py:42\nDetail.\n"
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(text, "code", {}, diff_files={"src/foo.py"}, cwd=tmp_path)
        assert not [r for r in caplog.records if r.name in _LOCATION_LOGGERS]

    def test_nonexistent_path_warns_for_both_checks(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # Cited path is neither in the diff nor on disk — both checks warn.
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: src/nonexistent.py:42\nDetail.\n"
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(
                text,
                "code",
                {},
                diff_files={"src/squadron/foo.py"},
                cwd=tmp_path,
            )
        messages = [r.getMessage() for r in caplog.records if r.name in _LOCATION_LOGGERS]
        # One warning from diff-membership, one from path-existence.
        assert sum("not among the files in the diff" in m for m in messages) == 1
        assert sum("does not exist on disk" in m for m in messages) == 1

    def test_existing_file_not_in_diff_warns_membership_only(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # File exists on disk but is NOT in the diff: T8 warns, T9 silent.
        (tmp_path / "src" / "squadron").mkdir(parents=True)
        (tmp_path / "src" / "squadron" / "bar.py").write_text("# bar\n")
        text = "## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: src/squadron/bar.py:10\nDetail.\n"
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(
                text,
                "code",
                {},
                diff_files={"src/squadron/foo.py"},
                cwd=tmp_path,
            )
        messages = [r.getMessage() for r in caplog.records if r.name in _LOCATION_LOGGERS]
        assert any("not among the files in the diff" in m for m in messages)
        assert not any("does not exist on disk" in m for m in messages)

    def test_bare_filename_in_subdirectory_does_not_warn(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # Issue #55: models cite documents by bare filename because the review
        # prompt supplies content, not repo paths. The file lives in a document
        # subdirectory, so an exact cwd/path join misses it and every finding
        # of a clean review warned.
        (tmp_path / "tasks").mkdir()
        (tmp_path / "tasks" / "913-tasks.least-privilege.md").write_text("# tasks\n")
        text = (
            "## Summary\nPASS\n\n"
            "### [PASS] All criteria covered\n"
            "location: 913-tasks.least-privilege.md\n"
            "Detail.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(text, "tasks", {}, cwd=tmp_path)
        messages = [r.getMessage() for r in caplog.records if r.name in _LOCATION_LOGGERS]
        assert not any("does not exist on disk" in m for m in messages)

    def test_bare_filename_that_exists_nowhere_still_warns(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # The hallucination defense must survive the fix above: a filename that
        # is nowhere under the root still warns, or the check stops earning its
        # keep.
        (tmp_path / "tasks").mkdir()
        (tmp_path / "tasks" / "913-tasks.least-privilege.md").write_text("# tasks\n")
        text = (
            "## Summary\nCONCERNS\n\n"
            "### [CONCERN] Invented citation\n"
            "location: 913-tasks.invented-by-the-model.md\n"
            "Detail.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(text, "tasks", {}, cwd=tmp_path)
        messages = [r.getMessage() for r in caplog.records if r.name in _LOCATION_LOGGERS]
        assert any("does not exist on disk" in m for m in messages)

    def test_arch_review_nonexistent_doc_warns_path_existence(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # Arch reviews have no diff, so only path-existence (T9) fires.
        text = (
            "## Summary\nCONCERNS\n\n"
            "### [CONCERN] Missing coverage\n"
            "category: completeness\n"
            "location: project-documents/nonexistent.md\n"
            "Detail.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(text, "arch", {}, cwd=tmp_path)
        messages = [r.getMessage() for r in caplog.records if r.name in _LOCATION_LOGGERS]
        assert any("does not exist on disk" in m for m in messages)

    def test_arch_review_existing_doc_passes_silently(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "arch.md").write_text("# Arch\n")
        text = (
            "## Summary\nPASS\n\n"
            "### [PASS] Layered cleanly\n"
            "category: abstraction\n"
            "location: docs/arch.md#layers\n"
            "Detail.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(text, "arch", {}, cwd=tmp_path)
        assert not [r for r in caplog.records if r.name in _LOCATION_LOGGERS]

    def test_trailing_annotation_after_path_is_not_part_of_path(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # Real model output sometimes appends prose after a bare filename
        # citation, e.g. "foo.py (and related)" with no ':line' suffix.
        # The trailing annotation must not be treated as part of the path,
        # or a genuinely-valid citation triggers false-positive warnings.
        (tmp_path / "tests" / "cli" / "commands").mkdir(parents=True)
        (tmp_path / "tests" / "cli" / "commands" / "test_run_pipeline_sdk.py").write_text("# t\n")
        text = (
            "## Summary\nPASS\n\n"
            "### [PASS] Load test assertions present\n"
            "location: tests/cli/commands/test_run_pipeline_sdk.py (and related)\n"
            "Detail.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(
                text,
                "code",
                {},
                diff_files={"tests/cli/commands/test_run_pipeline_sdk.py"},
                cwd=tmp_path,
            )
        assert not [r for r in caplog.records if r.name in _LOCATION_LOGGERS]

    def test_unverified_skips_both_checks(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        # An explicitly-`unverified` location must not trigger either check.
        text = (
            "## Summary\nPASS\n\n"
            "### [PASS] Cross-cutting\n"
            "category: completeness\n"
            "location: unverified\n"
            "Detail.\n"
        )
        with caplog.at_level("WARNING", logger="squadron.review"):
            parse_review_output(text, "code", {}, diff_files={"src/foo.py"}, cwd=tmp_path)
        assert not [r for r in caplog.records if r.name in _LOCATION_LOGGERS]


class TestExistingFormatsRegression:
    """Ensure existing PASS, CONCERN, FAIL formats still work after NOTE addition."""

    @pytest.mark.parametrize(
        ("sev_str", "expected"),
        [
            ("PASS", Severity.PASS),
            ("CONCERN", Severity.CONCERN),
            ("FAIL", Severity.FAIL),
        ],
    )
    def test_bracketed_heading(self, sev_str: str, expected: Severity) -> None:
        text = f"## Summary\nPASS\n\n### [{sev_str}] Title\nDetail.\n"
        result = parse_review_output(text, "code", {})
        assert len(result.findings) == 1
        assert result.findings[0].severity == expected


# Score-bearing fixture: the minimal shape slice 300 pins — a top-level
# ``score:`` line. NOT the structured-output/JSON shape (that is slice 302).
SCORE_BEARING = """\
## Summary
PASS

score: 87.5

## Findings

### [PASS] Looks good
No issues found.
"""

# Criteria-bearing fixture: a ``criteria:`` YAML-map block of indented
# ``key: <number>`` lines — the same shape ``format_review_markdown`` emits.
CRITERIA_BEARING = """\
## Summary
PASS

score: 88
criteria:
  alignment: 90
  clarity: 80.5
"""


class TestScoreExtraction:
    """Numeric scoring foundation (slice 300): optional score/criteria parse."""

    def test_score_less_real_fixture_is_none(self) -> None:
        """A real existing-template output carries no score (regression guard)."""
        result = parse_review_output(WELL_FORMED_CONCERNS, "code", {})
        assert result.score is None
        assert result.criteria is None
        # Verdict + findings parse exactly as before.
        assert result.verdict == Verdict.FAIL
        assert len(result.findings) == 3

    def test_score_bearing_fixture_extracts_float(self) -> None:
        result = parse_review_output(SCORE_BEARING, "code", {})
        assert result.score == 87.5
        # Existing extraction is unaffected.
        assert result.verdict == Verdict.PASS
        assert len(result.findings) == 1

    def test_criteria_bearing_fixture_extracts_map(self) -> None:
        result = parse_review_output(CRITERIA_BEARING, "code", {})
        assert result.criteria == {"alignment": 90.0, "clarity": 80.5}
        assert result.score == 88.0

    def test_parser_never_sets_provenance(self) -> None:
        assert parse_review_output(SCORE_BEARING, "code", {}).provenance is None

    # --- Failure-mode table (each its own assertion) ---

    def test_non_numeric_score_is_none(self) -> None:
        result = parse_review_output("## Summary\nPASS\nscore: high\n", "code", {})
        assert result.score is None

    @pytest.mark.parametrize("token", ["inf", "Inf", "INF", "nan", "NaN", "-inf"])
    def test_non_finite_score_is_none(self, token: str) -> None:
        result = parse_review_output(f"## Summary\nPASS\nscore: {token}\n", "code", {})
        assert result.score is None

    def test_multiple_score_lines_first_wins(self) -> None:
        text = "## Summary\nPASS\nscore: 10\nscore: 20\n"
        assert parse_review_output(text, "code", {}).score == 10.0

    def test_malformed_criteria_is_none_as_whole(self) -> None:
        text = "## Summary\nPASS\ncriteria:\n  alignment: high\n  clarity: 80\n"
        assert parse_review_output(text, "code", {}).criteria is None

    def test_out_of_range_score_is_not_clamped(self) -> None:
        """Range-checking is NOT done here (slice 301's job)."""
        assert parse_review_output("## Summary\nPASS\nscore: 150\n", "code", {}).score == 150.0


class TestVerdictDerivedFromFindings:
    """Verdict recovery when the summary parse loses it (issue #28).

    Finding extraction accepts five heading formats; verdict extraction
    requires one '## Summary' shape. A model that renders recognizable
    findings but reshapes its summary previously wrote a self-contradictory
    document — UNKNOWN alongside a [CONCERN].
    """

    def test_concern_finding_derives_concerns(self) -> None:
        text = "### [CONCERN] GraduatedConfig omits judge-configuration identity\nDetail.\n"
        result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.CONCERNS

    def test_fail_dominates_concern(self) -> None:
        text = "### [CONCERN] Lesser problem\nDetail.\n\n### [FAIL] Worse problem\nDetail.\n"
        result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.FAIL

    def test_note_only_derives_pass(self) -> None:
        """A NOTE is an observation — deriving CONCERNS would invent severity."""
        text = "### [NOTE] Minor observation\nDetail.\n"
        result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.PASS

    def test_stated_verdict_is_never_lowered(self) -> None:
        """Findings can raise a stated verdict (#408); they never soften one."""
        text = "## Summary\nCONCERNS\n\n### [NOTE] Something\nDetail.\n"
        result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.CONCERNS
        assert result.verdict_source is VerdictSource.STATED

    def test_no_findings_stays_unknown(self) -> None:
        """Nothing to derive from — UNKNOWN is the honest answer."""
        result = parse_review_output("Unstructured prose with no findings.", "slice", {})
        assert result.verdict == Verdict.UNKNOWN

    def test_judge_template_does_not_derive(self, caplog: pytest.LogCaptureFixture) -> None:
        """A judge's verdict comes from its score; findings must not set one."""
        text = "score: 84\n\n### [CONCERN] Something\nDetail.\n"
        with caplog.at_level(logging.WARNING):
            result = parse_review_output(text, "judge.slice-vs-arch", {}, score_decides_verdict=True)
        assert result.verdict == Verdict.UNKNOWN
        assert result.verdict_source is None
        assert result.score == 84.0
        assert "deriving" not in caplog.text

    def test_derivation_is_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        text = "### [CONCERN] Something actionable\nDetail.\n"
        with caplog.at_level(logging.WARNING):
            result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.CONCERNS
        assert "deriving CONCERNS" in caplog.text

    def test_genuine_unknown_is_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        """Previously silent — a failed parse looked like a quiet success."""
        with caplog.at_level(logging.WARNING):
            parse_review_output("Nothing parseable here.", "slice", {})
        assert "no parseable findings" in caplog.text

    def test_issue_28_artifact_shape(self) -> None:
        """The real 322 slice review: findings render, summary reshaped."""
        text = (
            "# Review: slice 322\n\n"
            "**Verdict:** CONCERNS\n\n"  # not under a '## Summary' heading
            "## Findings\n\n"
            "### [CONCERN] GraduatedConfig omits judge-configuration identity\n"
            "location: src/squadron/metrology/models.py:120\n"
            "The record cannot be matched back to the config it graduated.\n"
        )
        result = parse_review_output(text, "slice", {})
        assert result.verdict == Verdict.CONCERNS
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.CONCERN


# ---------------------------------------------------------------------------
# Slice 917 Part 3: the finding scan is bounded to real findings (#91, #25)
# ---------------------------------------------------------------------------

_FIXTURES = Path(__file__).parent / "fixtures"

# The template's specimen as a model actually echoes it: the severity
# placeholder resolved to one real value, the placeholder title kept verbatim.
# The literal "[PASS|CONCERN|FAIL]" form matches nothing — a pipe alternation
# is not a severity — so only this substituted shape can produce the #91
# phantom, and only this shape is worth defending against.
_SPECIMEN = """## Summary
PASS

## Findings

### [PASS] Finding title
Description of the finding.
location: src/module.py:12
"""


class TestHeadinglessRealReviews:
    """Two real reviews whose responses carried no '## Findings' heading.

    These parsed to six good findings each before this slice, and a
    heading-required rule would have thrown all twelve away. They are the
    reason the bounded scan falls back to the whole response.
    """

    @pytest.mark.parametrize(
        "fixture_name",
        ["267-headingless-code-response.md", "267-headingless-tasks-response.md"],
    )
    def test_six_findings_survive_without_a_heading(self, fixture_name: str) -> None:
        response = (_FIXTURES / fixture_name).read_text(encoding="utf-8")

        result = parse_review_output(response, "code", {})

        assert len(result.findings) == 6
        assert result.findings_section_located is False
        assert result.finding_scan is not None
        # Every match is a real finding: nothing echoed, nothing fenced.
        assert result.finding_scan.surviving == result.finding_scan.total == 6
        assert result.finding_scan.in_fences == 0

    @pytest.mark.parametrize(
        "fixture_name",
        ["267-headingless-code-response.md", "267-headingless-tasks-response.md"],
    )
    def test_missing_heading_alone_does_not_degrade_the_artifact(self, fixture_name: str) -> None:
        """A missing findings heading must not be what degrades a review.

        These two responses *do* render degraded, but for a reason that
        predates this slice and is unrelated to it: neither carries a
        '## Summary', so the verdict is derived from finding severities
        (#28) and ``fallback_used`` is set. Adding the same summary makes the
        artifact clean while the heading is still absent — which is the fact
        this slice is responsible for.
        """
        from squadron.review.persistence import format_review_markdown

        response = (_FIXTURES / fixture_name).read_text(encoding="utf-8")
        with_summary = f"## Summary\nCONCERNS\n\n{response}"

        result = parse_review_output(with_summary, "code", {})

        assert result.findings_section_located is False
        assert len(result.findings) == 6
        assert result.fallback_used is False
        markdown = format_review_markdown(result, "code")
        # Anchored to line start: these reviews discuss "### Raw Response" in
        # their own finding text, so a bare substring check matches the prose.
        assert not re.search(r"^### Raw Response\s*$", markdown, re.MULTILINE)


class TestFenceMasking:
    def test_specimen_alone_inside_a_fence_yields_nothing(self) -> None:
        response = f"## Summary\nPASS\n\nFormat reminder:\n\n```\n{_SPECIMEN}```\n"

        result = parse_review_output(response, "slice", {})

        assert result.findings == []
        assert result.finding_scan is not None
        assert result.finding_scan.total > 0
        assert result.finding_scan.in_fences == result.finding_scan.total

    def test_tilde_fences_are_masked(self) -> None:
        response = f"## Summary\nPASS\n\n~~~markdown\n{_SPECIMEN}~~~\n"

        result = parse_review_output(response, "slice", {})

        assert result.findings == []

    def test_unclosed_fence_masks_to_end_of_document(self) -> None:
        response = f"## Summary\nPASS\n\n```\n{_SPECIMEN}"

        result = parse_review_output(response, "slice", {})

        assert result.findings == []

    def test_longer_closing_fence_still_closes_the_block(self) -> None:
        """CommonMark allows a closing fence longer than the opener.

        Requiring exact equality treated such a block as unclosed, masked to
        end of document, and silently dropped every finding after it — the
        exact failure this part exists to prevent, on valid input.

        The other direction is pinned by the test below: the rule is one rule,
        and testing only the side that drops findings leaves the side that
        leaks them free to regress.
        """
        response = (
            "## Summary\nCONCERNS\n\n"
            "```\nechoed format\n````\n\n"
            "## Findings\n\n"
            "### [CONCERN] Real finding\n"
            "Body.\n"
        )

        result = parse_review_output(response, "slice", {})

        assert [f.title for f in result.findings] == ["Real finding"]

    def test_shorter_inner_fence_does_not_close_a_longer_block(self) -> None:
        """The inverse of the case above, and the same single rule.

        A four-backtick fence is how a model safely quotes a bare three-tick
        fence. A closer of any 3+ run ends the block at that inner fence and
        unmasks the rest of the echo, so the specimen's own finding heading
        parses as a real finding. The inner fence is bare: an info string
        (```markdown) can only open a block, never close one, so a fixture
        that quotes one exercises neither direction of the rule.
        """
        response = (
            "## Summary\nCONCERNS\n\n"
            "I will use this structure:\n\n"
            f"````\n{_SPECIMEN}```\nstill the echo\n````\n\n"
            "## Findings\n\n"
            "### [CONCERN] Real finding\n"
            "Body.\n"
        )

        result = parse_review_output(response, "slice", {})

        assert [f.title for f in result.findings] == ["Real finding"]

    def test_specimen_stays_masked_when_quoted_in_a_longer_fence(self) -> None:
        """The leak the case above guards, asserted on the scan counters."""
        response = f"## Summary\nPASS\n\n````\n{_SPECIMEN}```\nstill the echo\n````\n"

        result = parse_review_output(response, "slice", {})

        assert result.findings == []
        assert result.finding_scan is not None
        assert result.finding_scan.total > 0
        assert result.finding_scan.in_fences == result.finding_scan.total

    def test_fenced_echo_then_real_findings_yields_only_the_real_ones(self) -> None:
        """The #91 shape: restate the format, then do the work."""
        response = (
            "## Summary\nCONCERNS\n\n"
            f"I will use this structure:\n\n```\n{_SPECIMEN}```\n\n"
            "## Findings\n\n"
            "### [CONCERN] Real problem in the loop\n"
            "The counter is off by one.\n"
            "location: src/squadron/review/parsers.py:10\n\n"
            "### [PASS] Tests cover the change\n"
            "Every branch is exercised.\n"
            "location: tests/review/test_parsers.py:1\n"
        )

        result = parse_review_output(response, "slice", {})

        titles = [f.title for f in result.findings]
        assert titles == ["Real problem in the loop", "Tests cover the change"]
        assert "Finding title" not in titles


class TestSectionBounding:
    def test_unfenced_echo_before_the_heading_is_excluded(self) -> None:
        """An echo the model did not fence is still excluded by the heading."""
        response = (
            "## Summary\nCONCERNS\n\n"
            "### [PASS] Finding title\n"
            "Description of the finding.\n"
            "location: src/module.py:12\n\n"
            "## Findings\n\n"
            "### [CONCERN] Actual first finding\n"
            "Real body.\n\n"
            "### [PASS] Actual second finding\n"
            "Real body.\n"
        )

        result = parse_review_output(response, "slice", {})

        assert [f.title for f in result.findings] == [
            "Actual first finding",
            "Actual second finding",
        ]
        assert result.finding_scan is not None
        assert result.finding_scan.total == 3
        assert result.finding_scan.in_section == 2
        assert result.finding_scan.surviving == 2

    def test_a_following_section_terminates_the_scan(self) -> None:
        response = (
            "## Summary\nCONCERNS\n\n"
            "## Findings\n\n"
            "### [CONCERN] Inside the section\n"
            "Body.\n\n"
            "## Next Steps\n\n"
            "### [PASS] Not a finding at all\n"
            "This is advice, not a finding.\n"
        )

        result = parse_review_output(response, "slice", {})

        assert [f.title for f in result.findings] == ["Inside the section"]

    def test_deeper_heading_does_not_terminate_the_section(self) -> None:
        response = (
            "## Summary\nCONCERNS\n\n"
            "## Findings\n\n"
            "### [CONCERN] First\n"
            "Body.\n\n"
            "#### Sub-detail\n"
            "More body.\n\n"
            "### [PASS] Second\n"
            "Body.\n"
        )

        result = parse_review_output(response, "slice", {})

        assert [f.title for f in result.findings] == ["First", "Second"]

    @pytest.mark.parametrize(
        "heading",
        ["## Findings", "## **Findings**", "## findings:", "## Findings.", "##   Findings   "],
    )
    def test_heading_variants_are_located(self, heading: str) -> None:
        response = (
            f"## Summary\nCONCERNS\n\n"
            "### [PASS] Finding title\n"
            "Echoed specimen.\n\n"
            f"{heading}\n\n"
            "### [CONCERN] The only real finding\n"
            "Body.\n"
        )

        result = parse_review_output(response, "slice", {})

        assert result.findings_section_located is True
        assert [f.title for f in result.findings] == ["The only real finding"]

    def test_heading_at_finding_level_does_not_bound_its_own_findings(self) -> None:
        """A '### Findings' heading cannot contain '### [SEV]' findings.

        The section ends at the next heading of the same or higher level, so a
        same-level findings heading closes before its first finding. Falling
        back to the whole response is the safe outcome — findings are kept,
        not silently dropped — and the digest reports the heading as located.
        """
        response = "## Summary\nCONCERNS\n\n### Findings\n\n### [CONCERN] A real finding\nBody.\n"

        result = parse_review_output(response, "slice", {})

        assert [f.title for f in result.findings] == ["A real finding"]

    def test_summary_section_located_is_recorded(self) -> None:
        with_summary = parse_review_output("## Summary\nPASS\n", "slice", {})
        without_summary = parse_review_output("PASS, all good.\n", "slice", {})

        assert with_summary.summary_section_located is True
        assert without_summary.summary_section_located is False

    def test_summary_section_located_true_alongside_findings_elsewhere(self) -> None:
        """#101: the findings-heading self-closing guard must not leak into
        "summary" — a Summary section legitimately holds no finding-shaped
        text even when the document has findings elsewhere.
        """
        response = "## Summary\nPASS\n\n## Findings\n\n### [PASS] Clean module structure\nBody.\n"

        result = parse_review_output(response, "slice", {})

        assert result.summary_section_located is True
        assert result.verdict is Verdict.PASS


class TestIssue92ProseOnlyResponse:
    """#92: a full turn of prose review that never emits the required block.

    Not the same failure as #84. The model answered — correct telemetry, a few
    thousand characters of real review — it just answered in prose. Nothing
    raises, so no failure artifact is involved; this is a parse outcome, and
    the existing degraded path already keeps the model's words.

    This slice makes that artifact honest, not recovered: the prose is still
    not turned into findings, because inventing structure from unstructured
    text is how a wrong-but-plausible finding gets manufactured.
    """

    @staticmethod
    def _prose_response() -> str:
        paragraph = (
            "Looking at the task file, the sequencing is sound and every "
            "success criterion traces to at least one task. I would note that "
            "the third part carries more risk than its effort rating suggests. "
        )
        return paragraph * 18

    def test_prose_only_response_parses_to_unknown_with_no_findings(self) -> None:
        response = self._prose_response()
        assert len(response) > 3000

        result = parse_review_output(response, "tasks", {})

        assert result.verdict is Verdict.UNKNOWN
        assert result.findings == []
        assert result.findings_section_located is False
        assert result.summary_section_located is False
        assert result.finding_scan is not None
        assert result.finding_scan.total == 0

    def test_prose_only_artifact_keeps_the_raw_response(self) -> None:
        """The existing degraded path, unchanged — no ProviderError involved."""
        from squadron.review.persistence import format_review_markdown

        result = parse_review_output(self._prose_response(), "tasks", {})

        markdown = format_review_markdown(result, "tasks")

        assert re.search(r"^### Raw Response\s*$", markdown, re.MULTILINE)
        assert "the sequencing is sound" in markdown
        # The artifact says UNKNOWN rather than claiming a clean review.
        assert f"verdict: {Verdict.UNKNOWN.value}" in markdown


# ---------------------------------------------------------------------------
# Slice 917 Part 5: cited line numbers are bounds-checked (#26)
# ---------------------------------------------------------------------------


def _finding_with(location: str) -> str:
    return f"## Summary\nCONCERNS\n\n### [CONCERN] Bug\nlocation: {location}\nDetail.\n"


class TestLocationLineExtraction:
    @pytest.mark.parametrize(
        ("location", "expected"),
        [
            ("src/foo.py:42", 42),
            # The last line of a range is the one that must exist.
            ("src/foo.py:42-50", 50),
            ("src/foo.py#symbol", None),
            ("src/foo.py", None),
            (UNVERIFIED_LOCATION, None),
        ],
    )
    def test_line_extraction(self, location: str, expected: int | None) -> None:
        assert location_line(location) == expected

    @pytest.mark.parametrize(
        ("location", "expected"),
        [
            ("src/foo.py:42", (42, 42)),
            ("src/foo.py:42-50", (42, 50)),
            ("src/foo.py#symbol", None),
            ("src/foo.py", None),
            (UNVERIFIED_LOCATION, None),
        ],
    )
    def test_span_extraction(self, location: str, expected: tuple[int, int] | None) -> None:
        assert location_span(location) == expected

    def test_location_path_is_unchanged_by_line_extraction(self) -> None:
        """location_path keeps its contract — the findings gate depends on it."""
        assert location_path("src/foo.py:42-50") == "src/foo.py"
        assert location_path("src/foo.py#symbol") == "src/foo.py"


class TestLineBoundsVerification:
    """The tri-state, end to end through parse_review_output."""

    @staticmethod
    def _ten_line_file(tmp_path: Path) -> None:
        (tmp_path / "file.py").write_text("line\n" * 10)

    def test_without_cwd_nothing_is_checked(self, tmp_path: Path) -> None:
        self._ten_line_file(tmp_path)

        result = parse_review_output(_finding_with("file.py:3"), "code", {})

        assert result.findings[0].location_verified is None

    @pytest.mark.parametrize(
        ("location", "expected"),
        [
            ("file.py:7", True),
            ("file.py:10", True),
            ("file.py:3-10", True),
            ("file.py:999999", False),
            ("file.py:11", False),
            # A range one line past the end is "to end of file" counted as newlines + 1:
            # sloppy, not a phantom (#196). Any further past, or starting past, still is.
            ("file.py:3-11", True),
            ("file.py:10-11", True),
            ("file.py:3-12", False),
            ("file.py:11-12", False),
            # Whole-file citations name no line to check.
            ("file.py", None),
            ("file.py#symbol", None),
            (UNVERIFIED_LOCATION, None),
        ],
    )
    def test_tri_state(self, tmp_path: Path, location: str, expected: bool | None) -> None:
        self._ten_line_file(tmp_path)

        result = parse_review_output(_finding_with(location), "code", {}, cwd=tmp_path)

        assert result.findings[0].location_verified is expected

    def test_nonexistent_file_is_false(self, tmp_path: Path) -> None:
        """Verifiably absent — the signature this check exists for."""
        result = parse_review_output(_finding_with("ghost.py:3"), "code", {}, cwd=tmp_path)

        assert result.findings[0].location_verified is False

    def test_issue_91_phantom_citation_is_false(self, tmp_path: Path) -> None:
        """The specimen's own citation, as the #91 phantoms carried it."""
        result = parse_review_output(_finding_with("src/module.py:12"), "code", {}, cwd=tmp_path)

        assert result.findings[0].location_verified is False

    def test_final_line_without_trailing_newline_counts(self, tmp_path: Path) -> None:
        (tmp_path / "file.py").write_text("one\ntwo\nthree")

        result = parse_review_output(_finding_with("file.py:3"), "code", {}, cwd=tmp_path)

        assert result.findings[0].location_verified is True


class TestLineBoundsUncheckableCases:
    """Every case the check cannot run yields None *and* says why.

    A silently unverified citation would be indistinguishable from one that
    was never checked, so each of these must leave an observable signal.
    """

    def test_directory_citation(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        (tmp_path / "pkg").mkdir()

        with caplog.at_level(logging.WARNING, logger="squadron.review"):
            result = parse_review_output(_finding_with("pkg:1"), "code", {}, cwd=tmp_path)

        assert result.findings[0].location_verified is None
        assert any("Bug" in r.getMessage() for r in caplog.records)

    def test_file_over_the_size_cap(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "file.py").write_text("line\n" * 10)
        monkeypatch.setattr("squadron.review.cited_paths._MAX_LINE_CHECK_BYTES", 10)

        with caplog.at_level(logging.WARNING, logger="squadron.review"):
            result = parse_review_output(_finding_with("file.py:3"), "code", {}, cwd=tmp_path)

        assert result.findings[0].location_verified is None
        assert any("Bug" in r.getMessage() for r in caplog.records)

    def test_unreadable_file(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        if os.geteuid() == 0:
            pytest.skip("root reads regardless of mode bits")
        target = tmp_path / "file.py"
        target.write_text("line\n" * 10)
        target.chmod(0o000)
        try:
            with caplog.at_level(logging.WARNING, logger="squadron.review"):
                result = parse_review_output(_finding_with("file.py:3"), "code", {}, cwd=tmp_path)
        finally:
            target.chmod(0o644)

        assert result.findings[0].location_verified is None
        assert any("Bug" in r.getMessage() for r in caplog.records)

    def test_escaping_citation_is_never_opened(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        """Containment is checked before any open, not after.

        A model-supplied path drives this read. A '../' citation must not
        make the parser read outside the review root even once.
        """
        outside = tmp_path / "outside.py"
        outside.write_text("line\n" * 10)
        root = tmp_path / "root"
        root.mkdir()

        # Patched only after the fixture files exist, so this catches reads by
        # the parser and nothing else.
        def _refuse(*args: object, **kwargs: object) -> None:
            raise AssertionError("the parser opened a file outside the review root")

        monkeypatch.setattr(Path, "open", _refuse)
        with caplog.at_level(logging.WARNING, logger="squadron.review"):
            result = parse_review_output(_finding_with("../outside.py:1"), "code", {}, cwd=root)

        assert result.findings[0].location_verified is None
        assert any("Bug" in r.getMessage() for r in caplog.records)


class TestNewlineFreeBaseline:
    """The real newline-free specimen (#96) parses correctly (design SC1).

    The fixture is the specimen already committed for 918
    (``918-newline-free-response.txt``, 3076 chars, zero newlines) — no
    second copy is created here. Before Part 1, the raw functions on this
    text returned ``Verdict.UNKNOWN`` and collapsed 4 findings into 1
    (design-recorded 20260913 measurement) — that was the pre-fix baseline
    this class asserted until T1.7 flipped it to the fixed target state,
    per the design's success criterion 1 being the target, not the
    regression marker.
    """

    def test_specimen_is_still_3076_chars_zero_newlines(self) -> None:
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        assert len(specimen) == 3076
        assert specimen.count("\n") == 0

    def test_real_specimen_parses_to_pass_with_four_findings(self) -> None:
        """Design success criterion 1, through the real parse entry point."""
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        result = parse_review_output(specimen, "slice", {})

        assert result.verdict is Verdict.PASS
        assert len(result.findings) == 4
        for finding in result.findings:
            assert finding.category
            assert finding.location != UNVERIFIED_LOCATION
            assert finding.description

    def test_verdict_is_stated_not_merely_derived_to_the_same_value(self) -> None:
        """Pins that PASS is what the model actually said, not a coincidence.

        A literal-minded implementation wiring normalization only into the
        findings path (leaving _extract_verdict fed raw text) would also
        produce PASS here: verdict_from_findings' most-severe-wins
        derivation over 4 non-FAIL/CONCERN findings yields PASS too, with
        fallback_used=True. That would pass every other Part 1 criterion
        while silently missing D3's fix to _extract_verdict itself.
        fallback_used is False is what tells the two apart — it is set only
        in the derivation/mismatch branches (parsers.py), neither of which
        this run reaches once _extract_verdict itself parses PASS directly.

        (summary_section_located is not used here: _locate_section's
        self-closing guard — the same one documented for a '### Findings'
        heading — also misfires for 'summary' whenever the document holds
        findings elsewhere, independent of this slice and pre-existing on
        main. Out of Part 1's scope; fallback_used is the accurate signal.)
        """
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        result = parse_review_output(specimen, "slice", {})

        assert result.fallback_used is False

    def test_newline_free_and_verdict_fusion_tests_pass_together(self) -> None:
        """Every test added across T1.1-T1.6 passes as one shared run, not
        merely in isolation — design SC1-4 held simultaneously (T1.7)."""
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        result = parse_review_output(specimen, "slice", {})
        normalized, _inserted = _parsers_module._normalize_line_structure(specimen)

        assert result.verdict is Verdict.PASS
        assert _parsers_module._extract_verdict(normalized) is Verdict.PASS
        assert len(result.findings) == 4


class TestNormalizeLineStructure:
    """``_normalize_line_structure`` against the real specimen (D1/D2, T1.2/T1.3).

    Each trap has its own guard test in ``TestNormalizeGuardsAgainstNaiveApproach``
    below; these tests confirm the guarded normalizer's actual measured output.
    """

    def test_total_finding_matches_reaches_four(self) -> None:
        """T1.2 success: normalizing yields total=4 finding-shaped matches."""
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        normalized, _inserted = _parsers_module._normalize_line_structure(specimen)
        _findings, counts, _located = _parsers_module._extract_findings(normalized)

        assert counts.total == 4

    def test_findings_section_spans_all_four_findings(self) -> None:
        """T1.3 success: with Trap 3 guarded, in_section also reaches 4."""
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        normalized, _inserted = _parsers_module._normalize_line_structure(specimen)
        _findings, counts, _located = _parsers_module._extract_findings(normalized)

        assert counts.total == 4
        assert counts.in_section == 4

    def test_trap3_location_anchor_hash_is_not_treated_as_heading(self) -> None:
        """T1.3: a synthetic string isolating the location-anchor trap.

        A dedicated regression separate from the full fixture, so a future
        change to the fixture cannot silently stop exercising this trap.
        """
        text = (
            "## SummaryPASS\n\n"
            "## Findings\n"
            "### [PASS] Titlecategory: cat"
            "location: docs/foo.md#Some-Anchor-TextThe rest of the body follows."
        )

        normalized, _inserted = _parsers_module._normalize_line_structure(text)

        # No break inserted at the anchor's '#' — it must not read as a new
        # level-1 heading that would truncate the findings section.
        assert "\n#Some-Anchor" not in normalized
        _findings, counts, located = _parsers_module._extract_findings(normalized)
        assert located is True
        assert counts.in_section == counts.total == 1


class TestNormalizeGuardsAgainstNaiveApproach:
    """T1.4: each trap's guard, constructed to fail on the naive first cut.

    A naive normalizer inserts an unconditional break before every '#' /
    '##' / '###' and before every tag. Each test here is built so that naive
    approach produces the wrong answer, and the guarded implementation
    (D2's three traps) produces the right one.
    """

    def test_trap1_mid_run_hash_is_not_split(self) -> None:
        """D2 Trap 1: a naive lookahead like (?=#{2,6}\\s*\\S) fires on the
        *second* '#' of '###', splitting it into a bogus level-1 heading plus
        a demoted '##'. The guarded normalizer must anchor on the start of a
        complete hash run only.
        """
        text = "intro text### [FAIL] Title\nbody text"

        normalized, _inserted = _parsers_module._normalize_line_structure(text)

        # A naive mid-run split would produce "...text#\n## [FAIL]..." (break
        # before the *second* '#'). The guarded version breaks before the
        # whole run instead.
        assert "text#\n##" not in normalized
        assert "text\n### [FAIL]" in normalized

    def test_trap2_fused_heading_word_is_separated(self) -> None:
        """D2 Trap 2: '## SummaryPASSThe rest...' must not let _HEADING_RE's
        [^\\n]*? capture swallow the whole following paragraph as heading
        text — a break must land right after the recognized heading word.
        """
        text = "## SummaryPASSThe rest of the sentence follows here."

        normalized, _inserted = _parsers_module._normalize_line_structure(text)
        heading_match = _parsers_module._HEADING_RE.search(normalized)

        assert heading_match is not None
        assert heading_match.group("text").strip() == "Summary"

    def test_trap3_location_anchor_not_truncating_findings_section(self) -> None:
        """D2 Trap 3, promoted to its own regression test for visibility
        alongside the other two (T1.4's explicit instruction) — same case as
        ``TestNormalizeLineStructure.test_trap3_location_anchor_hash_is_not_treated_as_heading``.
        """
        text = (
            "## SummaryPASS\n\n"
            "## Findings\n"
            "### [PASS] Onecategory: c1location: a.md#Anchor-OneBody one text.\n"
            "### [PASS] Twocategory: c2location: a.md#Anchor-TwoBody two text."
        )

        normalized, _inserted = _parsers_module._normalize_line_structure(text)
        _findings, counts, located = _parsers_module._extract_findings(normalized)

        # A naive rule treating every '#' as a heading start would truncate
        # the findings section at the first anchor, losing the second finding.
        assert located is True
        assert counts.in_section == counts.total == 2


class TestVerdictFusionBoundedSearch:
    """D3: a verdict keyword fused to the following word must not let the
    search scan forward into a later finding's severity word.

    The regression is real and reproducible with only a break inserted
    after 'Summary' (no other change) — the exact case the design measured
    against the real specimen. A test asserting merely "not UNKNOWN" would
    pass on the CONCERNS bug and is explicitly rejected by the design.
    """

    def test_fused_keyword_does_not_scan_into_a_later_finding(self) -> None:
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")
        # Only a break after "Summary" — the verdict keyword itself ("PASSThe
        # slice design...") stays fused, and the summary prose contains the
        # word "concerns" (lowercase, in "no architectural concerns rise").
        only_summary_break = specimen.replace("## SummaryPASS", "## Summary\nPASS", 1)

        verdict = _parsers_module._extract_verdict(only_summary_break)

        assert verdict is Verdict.PASS

    def test_full_pipeline_end_to_end_returns_pass(self) -> None:
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        normalized, _inserted = _parsers_module._normalize_line_structure(specimen)
        verdict = _parsers_module._extract_verdict(normalized)

        assert verdict is Verdict.PASS


class TestNormalizationWiredIntoParseEntryPoint:
    """T1.6 (D5/D6): normalization runs only on a newline-free response, from
    the real ``parse_review_output`` entry point, not the normalizer alone.
    """

    def test_real_specimen_parses_correctly_end_to_end(self) -> None:
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        result = parse_review_output(specimen, "slice", {})

        assert result.verdict is Verdict.PASS
        assert len(result.findings) == 4
        for finding in result.findings:
            assert finding.category
            assert finding.location != UNVERIFIED_LOCATION
            assert finding.description

    def test_raw_output_persists_the_original_unnormalized_text(self) -> None:
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        result = parse_review_output(specimen, "slice", {})

        assert result.raw_output == specimen

    def test_a_response_containing_newlines_is_not_normalized(self) -> None:
        """D5: the trigger is exactly the bug's signature. Any response that
        parses correctly today (contains at least one newline) must take a
        byte-identical path — normalized_break_count stays 0 and the parse
        result is identical to what today's unmodified code produces.
        """
        result = parse_review_output(WELL_FORMED_PASS, "arch", {"input": "a.md"})

        assert result.normalized_break_count == 0
        assert result.verdict is Verdict.PASS
        assert len(result.findings) == 2

    def test_newline_free_response_sets_a_nonzero_break_count(self) -> None:
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        result = parse_review_output(specimen, "slice", {})

        assert result.normalized_break_count > 0


class TestNewlineFreeDoesNotReopenFenceMasking:
    """T1.8: design SC5 — #91 does not reopen.

    A newline-free response structurally cannot contain a real fence before
    normalization runs (_FENCE_OPEN_RE requires a trailing '\\n' the raw text
    never has), so normalization must isolate fence markers onto their own
    line first — otherwise quoted finding-format text inside what was meant
    to be a fence leaks through as fabricated findings.
    """

    def test_quoted_finding_format_inside_a_fence_yields_no_findings_from_it(self) -> None:
        text = (
            "## SummaryPASS"
            "## FindingsFormat reminder: "
            "```"
            "### [FAIL] Title"
            "```"
            "### [PASS] Real findingcategory: good"
            "location: src/x.py:1This is real body text here."
        )

        result = parse_review_output(text, "slice", {})

        assert result.verdict is Verdict.PASS
        assert [f.title for f in result.findings] == ["Real finding"]


class TestVerdictSourceResolution:
    """Slice 919 Part 2 (#97): each branch resolves verdict_source correctly,
    independently of fallback_used (T2.3).
    """

    def test_96_shaped_derivation_resolves_to_derived(self) -> None:
        """The end-to-end regression for the defect #97 describes: a parse
        that fails the summary but yields one benign finding, most-severe-
        wins deriving PASS, must be marked derived."""
        text = "### [PASS] Titlecategory: catlocation: a.py:1Body."

        result = parse_review_output(text, "slice", {})

        assert result.verdict is Verdict.PASS
        assert result.verdict_source is VerdictSource.DERIVED
        assert result.fallback_used is True

    @pytest.mark.parametrize(
        ("stated", "worst_tag", "recorded"),
        [
            ("CONCERNS", "FAIL", Verdict.FAIL),
            ("PASS", "FAIL", Verdict.FAIL),
            ("PASS", "CONCERN", Verdict.CONCERNS),
        ],
    )
    def test_stated_verdict_milder_than_worst_finding_is_raised(
        self, stated: str, worst_tag: str, recorded: Verdict, caplog: pytest.LogCaptureFixture
    ) -> None:
        """#408: a reviewer tags a finding FAIL, then writes a milder summary line."""
        text = (
            f"## Summary\n{stated}\n\n## Findings\n\n"
            f"### [{worst_tag}] Worst\nBody.\n\n### [NOTE] Other\nBody.\n"
        )

        with caplog.at_level("WARNING"):
            result = parse_review_output(text, "slice", {})

        assert result.verdict is recorded
        assert result.verdict_source is VerdictSource.DERIVED
        assert result.stated_verdict is Verdict(stated)
        assert "milder" in caplog.text

    def test_stated_verdict_harsher_than_findings_is_kept(self) -> None:
        """Only a milder verdict is raised; a reviewer may fail a review on CONCERN findings."""
        text = "## Summary\nFAIL\n\n## Findings\n\n### [CONCERN] Title\nBody.\n"

        result = parse_review_output(text, "slice", {})

        assert result.verdict is Verdict.FAIL
        assert result.verdict_source is VerdictSource.STATED
        assert result.stated_verdict is None

    def test_normal_parse_with_summary_found_directly_resolves_to_stated(self) -> None:
        text = "## Summary\nPASS\n\n## Findings\n\n### [PASS] Title\nBody.\n"

        result = parse_review_output(text, "slice", {})

        assert result.verdict is Verdict.PASS
        assert result.verdict_source is VerdictSource.STATED

    def test_normalized_newline_free_parse_resolves_to_stated_not_derived(self) -> None:
        """D7's orthogonality: verdictSource answers 'did the model say this',
        not 'how much work did squadron do to read it'. A normalized parse
        whose Summary is then found directly is still STATED."""
        specimen = (_FIXTURES / "918-newline-free-response.txt").read_text(encoding="utf-8")

        result = parse_review_output(specimen, "slice", {})

        assert result.verdict is Verdict.PASS
        assert result.verdict_source is VerdictSource.STATED
        assert result.normalized_break_count > 0

    def test_stated_verdict_with_unparseable_findings_stays_stated_not_derived(self) -> None:
        """The one branch where fallback_used and verdict_source diverge
        (parsers.py mismatch branch): verdict=CONCERNS/FAIL came from
        _extract_verdict directly — the model stated it — only the findings
        failed to parse. fallback_used is True here too, but verdict_source
        must not be computed from it, or this branch mislabels a stated
        verdict as derived.
        """
        text = "## Summary\nCONCERNS\n\nUnstructured content with no finding headings.\n"

        result = parse_review_output(text, "slice", {})

        assert result.verdict is Verdict.CONCERNS
        assert result.fallback_used is True
        assert result.verdict_source is VerdictSource.STATED

    def test_nothing_parsed_branch_omits_verdict_source(self) -> None:
        """D8: UNKNOWN is not a resolved verdict to attribute provenance to;
        the key is omitted (None) rather than defaulted to STATED."""
        text = "Just some prose with no structure at all."

        result = parse_review_output(text, "slice", {})

        assert result.verdict is Verdict.UNKNOWN
        assert result.verdict_source is None


class TestAnchorEndRegex:
    """Code review F004: ``_ANCHOR_END_RE``'s load-bearing claim — an anchor
    ``#`` is followed directly by its slug's first letter, not a space —
    pinned in isolation, independent of the fixture.
    """

    def test_anchor_fused_directly_to_prose_is_matched(self) -> None:
        text = "location: doc.md#Anchor-TextMoreProseHere"

        match = _parsers_module._ANCHOR_END_RE.search(text)

        assert match is not None
        assert match.group() == "#Anchor-TextMoreProse"

    def test_anchor_already_followed_by_a_space_is_not_matched(self) -> None:
        """If a space already separates the anchor from following prose,
        there is nothing to fix — the regex must not fire and risk
        corrupting already-well-formed text. Uses an all-lowercase anchor
        slug so no capital-letter word boundary exists inside the slug
        itself for the lookahead to (mis)fire on — a slug containing an
        internal capitalized word (e.g. 'Anchor-Text more prose') is a
        different, real edge case pinned separately below.
        """
        text = "location: doc.md#anchor-text more prose"

        match = _parsers_module._ANCHOR_END_RE.search(text)

        assert match is None

    def test_anchor_slug_with_internal_capital_word_before_a_space_is_partially_matched(
        self,
    ) -> None:
        """A real, if unusual, edge case: an anchor slug containing an
        internal capitalized word (kebab-case anchors commonly do, e.g. the
        real fixture's '#Part-1--Jail-exclusions...') followed by a space
        lets the lookahead fire on that internal word boundary rather than
        at the space. Harmless in practice — a fully newline-free response
        can never have a space here to begin with, since the specimen has
        none anywhere — but documented so a future reader does not mistake
        it for the space-terminated no-op case above.
        """
        text = "location: doc.md#Anchor-Text more prose"

        match = _parsers_module._ANCHOR_END_RE.search(text)

        assert match is not None
        assert match.group() == "#Anchor-"

    def test_anchor_end_break_terminates_the_location_value_at_the_slug(self) -> None:
        """End-to-end through _normalize_line_structure: the inserted break
        must land exactly at the slug boundary, not mid-slug or past it."""
        text = (
            "## SummaryPASS\n\n## Findings\n"
            "### [PASS] Titlecategory: clocation: a.md#Some-AnchorMore prose follows."
        )

        normalized, _inserted = _parsers_module._normalize_line_structure(text)

        assert "a.md#Some-Anchor\nMore prose follows." in normalized


class TestFenceMarkerIsolation:
    """Code review F004: ``_insert_around``'s two-pass fence-marker isolation
    (the ``#91`` guard), pinned in isolation rather than only indirectly
    through the fence-masking test.
    """

    def test_already_isolated_fence_markers_are_a_no_op(self) -> None:
        text = "prose\n```\ncode\n```\nmore prose"

        result, inserted = _parsers_module._insert_around(text, _parsers_module._FENCE_MARK_RE)

        assert result == text
        assert inserted == 0

    def test_fused_opener_and_closer_are_both_isolated(self) -> None:
        text = "prose```code```more prose"

        result, inserted = _parsers_module._insert_around(text, _parsers_module._FENCE_MARK_RE)

        assert result == "prose\n```\ncode\n```\nmore prose"
        assert inserted == 4

    def test_tilde_fence_markers_are_isolated_too(self) -> None:
        text = "prose~~~code~~~more prose"

        result, inserted = _parsers_module._insert_around(text, _parsers_module._FENCE_MARK_RE)

        assert result == "prose\n~~~\ncode\n~~~\nmore prose"
        assert inserted == 4


class TestFencedCodeInFindingBody:
    """A code block inside a real finding keeps its text (129 review: fences came out blank).

    Fences are masked only to *locate* findings; the body is sliced from the original.
    """

    RESPONSE = """\
## Summary
CONCERNS

## Findings

### [CONCERN] Setup renders the Codex prose setup hint as a runnable command
`build_steps` maps `command=result.fix_hint`, which is prose:

```
Run 'sq auth login openai-oauth' or set OPENAI_API_KEY
```

`sq setup` will therefore print:

```
  $ Run 'sq auth login openai-oauth' or set OPENAI_API_KEY
```

### [PASS] Other hints are commands
Fine.
"""

    def test_fence_contents_survive_in_description(self) -> None:
        result = parse_review_output(self.RESPONSE, "code", {})
        assert len(result.findings) == 2
        body = result.findings[0].description
        assert "```\nRun 'sq auth login openai-oauth' or set OPENAI_API_KEY\n```" in body
        assert "  $ Run 'sq auth login openai-oauth' or set OPENAI_API_KEY" in body


class TestConflictsWithTag:
    """The ``conflicts-with:`` finding tag (slice 438 D1)."""

    _ARCH = "project-documents/user/architecture/420-arch.model-benchmark.md"
    _DESIGN = "project-documents/user/slices/434-slice.recipe-reviews-in-pipelines.md"

    def _response(self, *tag_lines: str) -> str:
        """A review of one finding in the format the slice template asks for."""
        return "\n".join(
            [
                "## Summary",
                "FAIL",
                "",
                "## Findings",
                "",
                "### [FAIL] D9 checks the cost cap between steps",
                *tag_lines,
                "",
                "The parent bounds cost differently.",
                "",
            ]
        )

    def test_tag_under_the_heading_is_parsed_and_stripped(self) -> None:
        text = self._response(f"location: {self._DESIGN}:212", f"conflicts-with: {self._ARCH}")

        finding = parse_review_output(text, "slice", {}).findings[0]

        assert finding.conflicts_with == self._ARCH
        assert finding.location == f"{self._DESIGN}:212"
        assert finding.description == "The parent bounds cost differently."

    @pytest.mark.parametrize(
        "text",
        [
            pytest.param(
                "## SummaryFAIL## Findings### [FAIL] Cost capconflicts-with: docs/arch.md",
                id="fused-to-title",
            ),
            pytest.param(
                "## SummaryFAIL## Findings### [FAIL] Cost capcategory: scope"
                "location: a.md#Costs"
                "The parent bounds cost differently.conflicts-with: docs/arch.md",
                id="fused-to-prose",
            ),
        ],
    )
    def test_fused_tag_is_split_and_parsed(self, text: str) -> None:
        finding = parse_review_output(text, "slice", {}).findings[0]

        assert finding.conflicts_with == "docs/arch.md"
        assert finding.title == "Cost cap"
        assert "conflicts-with" not in finding.description

    def test_tag_name_is_case_insensitive(self) -> None:
        text = self._response(f"CONFLICTS-WITH: {self._ARCH}")

        finding = parse_review_output(text, "slice", {}).findings[0]

        assert finding.conflicts_with == self._ARCH
        assert "CONFLICTS-WITH" not in finding.description

    @pytest.mark.parametrize("suffix", [":212", "#Some-Heading", ":212#Some-Heading"])
    def test_line_and_anchor_are_dropped(self, suffix: str) -> None:
        text = self._response(f"conflicts-with: {self._ARCH}{suffix}")

        finding = parse_review_output(text, "slice", {}).findings[0]

        assert finding.conflicts_with == self._ARCH

    @pytest.mark.parametrize("value", ["", "-", "none", "None"])
    def test_no_file_value_is_absent_without_a_warning(
        self, value: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        text = self._response("location: docs/design.md:3", f"conflicts-with: {value}")

        with caplog.at_level(logging.WARNING):
            finding = parse_review_output(text, "slice", {}).findings[0]

        assert finding.conflicts_with is None
        assert "conflicts-with" not in finding.description
        assert "conflicts-with" not in caplog.text

    def test_unreadable_value_is_absent_and_warns_with_the_value(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        text = self._response("conflicts-with: <path>")

        with caplog.at_level(logging.WARNING):
            finding = parse_review_output(text, "slice", {}).findings[0]

        assert finding.conflicts_with is None
        assert "'<path>'" in caplog.text
        assert "D9 checks the cost cap between steps" in caplog.text

    @pytest.mark.parametrize(
        "order",
        list(itertools.permutations(["category", "location", "conflicts-with"])),
    )
    def test_all_three_tags_parse_in_any_order(self, order: tuple[str, ...]) -> None:
        values = {
            "category": "consistency",
            "location": f"{self._DESIGN}:212",
            "conflicts-with": self._ARCH,
        }
        text = self._response(*(f"{tag}: {values[tag]}" for tag in order))

        finding = parse_review_output(text, "slice", {}).findings[0]

        assert finding.category == "consistency"
        assert finding.location == values["location"]
        assert finding.conflicts_with == self._ARCH
        assert finding.description == "The parent bounds cost differently."

    def test_untagged_finding_has_no_conflict(self) -> None:
        text = self._response(f"location: {self._DESIGN}:212")

        assert parse_review_output(text, "slice", {}).findings[0].conflicts_with is None
