"""Tests for review persistence — shared formatting and file saving."""

from __future__ import annotations

import logging
import re
import subprocess
from datetime import datetime
from pathlib import Path
from typing import cast
from unittest.mock import MagicMock, patch

import pytest
import yaml

from squadron.core.finding_categories import ReviewCategory
from squadron.core.models import SystemPromptMode
from squadron.documents.frontmatter import read_frontmatter
from squadron.documents.schema import DocType, DocumentStatus
from squadron.integrations.context_forge import ARCHITECTURE_DIR, ProjectInfo, SliceEntry
from squadron.metrology.recall_run_models import RecallFinding
from squadron.providers.errors import ProviderError
from squadron.recipes.recipe_merge import merge_recipe
from squadron.recipes.recipe_outcome import RecipeOutcome, ReviewerOutcome
from squadron.review.models import (
    FindingScanCounts,
    RecipeReviewInfo,
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
    VerdictSource,
)
from squadron.review.parsers import parse_review_output
from squadron.review.persistence import (
    AI_RECIPE_KEY,
    NO_GATING_FINDINGS_LINE,
    RECIPE_COMPLETE_KEY,
    REVIEWS_DIR,
    SliceInfo,
    format_provider_failure_markdown,
    format_review_markdown,
    resolve_slice_info,
    save_provider_failure,
    save_review_file,
    save_review_result,
    yaml_escape,
)
from squadron.tools import SuppressionReason

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_result(
    verdict: Verdict = Verdict.CONCERNS,
    model: str | None = "claude-opus-4-5",
) -> ReviewResult:
    return ReviewResult(
        verdict=verdict,
        findings=[
            ReviewFinding(
                severity=Severity.CONCERN,
                title="Missing error handling",
                description="No try/except around I/O.",
                file_ref="src/foo.py:10",
                category="error-handling",
                location="src/foo.py:10",
            ),
            ReviewFinding(
                severity=Severity.NOTE,
                title="Variable name unclear",
                description="Variable x is vague.",
                category="naming",
            ),
        ],
        raw_output="raw review output",
        template_name="code",
        input_files={"input": "file.md"},
        timestamp=datetime(2026, 4, 1, 12, 0, 0),
        model=model,
    )


def _make_slice_info(project: str = "squadron") -> SliceInfo:
    return SliceInfo(
        index=146,
        name="review-and-checkpoint-actions",
        slice_name="review-and-checkpoint-actions",
        design_file="project-documents/user/slices/146-slice.md",
        task_files=["146-tasks.review-and-checkpoint-actions.md"],
        arch_file="project-documents/user/architecture/140-arch.md",
        project=project,
    )


# ---------------------------------------------------------------------------
# yaml_escape
# ---------------------------------------------------------------------------


class TestYamlEscape:
    def test_escapes_backslashes(self) -> None:
        assert yaml_escape("path\\to\\file") == "path\\\\to\\\\file"

    def test_escapes_double_quotes(self) -> None:
        assert yaml_escape('say "hello"') == 'say \\"hello\\"'

    def test_unchanged_when_no_special_chars(self) -> None:
        assert yaml_escape("plain text") == "plain text"

    def test_both_backslash_and_quotes(self) -> None:
        assert yaml_escape('a\\b "c"') == 'a\\\\b \\"c\\"'


# ---------------------------------------------------------------------------
# format_review_markdown
# ---------------------------------------------------------------------------


class TestFormatReviewMarkdown:
    def test_valid_yaml_frontmatter(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        parts = md.split("---")
        data = yaml.safe_load(parts[1])
        assert data["docType"] == "review"
        assert data["verdict"] == "CONCERNS"
        assert data["aiModel"] == "claude-opus-4-5"

    def test_structured_findings_in_frontmatter(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        parts = md.split("---")
        data = yaml.safe_load(parts[1])
        assert isinstance(data["findings"], list)
        assert len(data["findings"]) == 2
        f1 = data["findings"][0]
        assert f1["id"] == "F001"
        assert f1["severity"] == "concern"
        assert f1["category"] == "error-handling"
        assert f1["summary"] == "Missing error handling"
        assert f1["location"] == "src/foo.py:10"

    def test_normalized_result_writes_the_marker_and_raw_category_only_where_set(self) -> None:
        result = ReviewResult(
            verdict=Verdict.CONCERNS,
            findings=[
                ReviewFinding(
                    severity=Severity.CONCERN,
                    title="Out of vocabulary",
                    description="d",
                    category="other",
                    raw_category='error "handling"',
                    location="src/a.py:1",
                ),
                ReviewFinding(
                    severity=Severity.CONCERN,
                    title="Canonical",
                    description="d",
                    category="test-debt",
                    location="src/b.py:2",
                ),
            ],
            raw_output="",
            template_name="code",
            input_files={},
            categories_normalized=True,
        )

        md = format_review_markdown(result, "code", _make_slice_info())
        data = yaml.safe_load(md.split("---")[1])

        assert data["categoriesNormalized"] is True
        assert data["findings"][0]["rawCategory"] == 'error "handling"'
        assert "rawCategory" not in data["findings"][1]

    def test_non_normalized_result_writes_neither_key(self) -> None:
        md = format_review_markdown(_make_result(), "code", _make_slice_info())
        data = yaml.safe_load(md.split("---")[1])

        assert "categoriesNormalized" not in data
        assert all("rawCategory" not in finding for finding in data["findings"])

    def test_conflict_tag_is_written_only_where_set(self) -> None:
        """Slice 438: untagged frontmatter is exactly what it was before the key."""
        untagged = format_review_markdown(_make_result(), "code", _make_slice_info())
        tagged_result = _make_result()
        tagged_result.findings[0].conflicts_with = 'docs/the "parent".md'

        tagged = format_review_markdown(tagged_result, "code", _make_slice_info())

        findings = yaml.safe_load(tagged.split("---")[1])["findings"]
        assert findings[0]["conflictsWith"] == 'docs/the "parent".md'
        assert "conflictsWith" not in findings[1]
        assert "conflictsWith" not in untagged
        added = [line for line in tagged.splitlines() if line not in untagged.splitlines()]
        assert added == ['    conflictsWith: "docs/the \\"parent\\".md"']
        assert tagged.replace(added[0] + "\n", "") == untagged

    def test_conflict_tag_is_in_to_dict_and_the_finding_dict(self) -> None:
        result = _make_result()
        result.findings[0].conflicts_with = "docs/arch.md"

        payload = result.to_dict()

        for key in ("findings", "structured_findings"):
            entries = cast("list[dict[str, object]]", payload[key])
            assert [e["conflicts_with"] for e in entries] == ["docs/arch.md", None]
        # The review action builds its result's finding dicts from ``__dict__``.
        assert result.structured_findings[0].__dict__["conflicts_with"] == "docs/arch.md"

    def test_location_with_colon_space_round_trips(self, tmp_path: Path) -> None:
        """The corruption class this slice exists to close.

        A location like a document anchor (`Slice design: Implementation
        Details`) contains a colon-space, which makes unquoted YAML read it
        as a nested mapping and fail to parse. Quoting it must keep the
        original string intact end to end.
        """
        colon_space_location = "Slice design: Implementation Details"
        result = ReviewResult(
            verdict=Verdict.CONCERNS,
            findings=[
                ReviewFinding(
                    severity=Severity.CONCERN,
                    title="Stale reference",
                    description="Points at the wrong section.",
                    category="accuracy",
                    location=colon_space_location,
                )
            ],
            raw_output="raw",
            template_name="slice",
            input_files={"input": "file.md"},
            timestamp=datetime(2026, 4, 1, 12, 0, 0),
        )
        md = format_review_markdown(result, "slice", _make_slice_info())
        doc = tmp_path / "probe.md"
        doc.write_text(md, encoding="utf-8")

        data = read_frontmatter(doc)

        assert data is not None
        findings = cast("list[dict[str, object]]", data["findings"])
        assert findings[0]["location"] == colon_space_location

    def test_location_with_embedded_quote_round_trips(self, tmp_path: Path) -> None:
        quoted_location = 'anchor "with quotes" inside'
        result = ReviewResult(
            verdict=Verdict.CONCERNS,
            findings=[
                ReviewFinding(
                    severity=Severity.CONCERN,
                    title="Stale reference",
                    description="Points at the wrong section.",
                    category="accuracy",
                    location=quoted_location,
                )
            ],
            raw_output="raw",
            template_name="slice",
            input_files={"input": "file.md"},
            timestamp=datetime(2026, 4, 1, 12, 0, 0),
        )
        md = format_review_markdown(result, "slice", _make_slice_info())
        doc = tmp_path / "probe.md"
        doc.write_text(md, encoding="utf-8")

        data = read_frontmatter(doc)

        assert data is not None
        findings = cast("list[dict[str, object]]", data["findings"])
        assert findings[0]["location"] == quoted_location

    def test_handles_missing_slice_info(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code")
        assert "---" in md
        assert "slice: unknown" in md
        assert "project: unknown" in md
        parts = md.split("---")
        data = yaml.safe_load(parts[1])
        assert data["docType"] == "review"

    def test_project_field_reflects_slice_info(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info(project="context-forge"))
        assert "project: context-forge" in md
        assert "project: squadron" not in md

    def test_project_field_unknown_when_slice_info_none(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", None)
        assert "project: unknown" in md

    def test_prose_body_with_findings(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        assert "### [CONCERN] Missing error handling" in md
        assert "No try/except around I/O." in md
        assert "### [NOTE] Variable name unclear" in md

    def test_no_findings_shows_placeholder(self) -> None:
        result = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="all good",
            template_name="code",
            input_files={},
            model="opus",
        )
        md = format_review_markdown(result, "code", _make_slice_info())
        assert "No specific findings." in md
        assert "findings:" not in md

    def test_verdict_override_replaces_raw_verdict(self) -> None:
        """Judge templates leave result.verdict as UNKNOWN by design; the
        caller-supplied threshold-derived verdict must win in both the
        frontmatter and the prose body."""
        result = _make_result()
        result.verdict = Verdict.UNKNOWN
        md = format_review_markdown(result, "code", _make_slice_info(), verdict_override="PASS")
        data = yaml.safe_load(md.split("---")[1])
        assert data["verdict"] == "PASS"
        assert "**Verdict:** PASS" in md
        assert "UNKNOWN" not in md

    def test_no_verdict_override_keeps_raw_verdict(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        data = yaml.safe_load(md.split("---")[1])
        assert data["verdict"] == "CONCERNS"


class TestFormatReviewMarkdownRevisionNumber:
    """Slice 911 Part B — revision_number is emitted only when supplied."""

    def test_omitted_when_not_supplied(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        data = yaml.safe_load(md.split("---")[1])
        assert "revision_number" not in data

    def test_present_with_supplied_value(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info(), revision_number=2)
        data = yaml.safe_load(md.split("---")[1])
        assert data["revision_number"] == 2


class TestFormatReviewMarkdownToolTelemetry:
    """Slice 265: tool use must be visible in the artifact people actually read."""

    def test_tool_bearing_review_emits_telemetry(self) -> None:
        result = _make_result()
        result.tools_given = ["read_file", "grep"]
        result.tool_calls_made = 4
        md = format_review_markdown(result, "code", _make_slice_info())
        data = yaml.safe_load(md.split("---")[1])
        assert data["toolsGiven"] == ["read_file", "grep"]
        assert data["toolCallsMade"] == 4

    def test_offered_but_unused_is_distinct_from_never_offered(self) -> None:
        """tool_calls_made: 0 with a populated list is a real state, not an absent one."""
        result = _make_result()
        result.tools_given = ["read_file"]
        result.tool_calls_made = 0
        md = format_review_markdown(result, "code", _make_slice_info())
        data = yaml.safe_load(md.split("---")[1])
        assert data["toolsGiven"] == ["read_file"]
        assert data["toolCallsMade"] == 0

    def test_tool_less_review_omits_the_keys_entirely(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        assert re.search(r"^toolsGiven:", md, re.MULTILINE) is None
        assert re.search(r"^toolCallsMade:", md, re.MULTILINE) is None


class TestFormatReviewMarkdownScore:
    """Numeric scoring foundation (slice 300): frontmatter score/criteria."""

    def test_score_bearing_has_top_level_score_line(self) -> None:
        result = _make_result()
        result.score = 87.5
        md = format_review_markdown(result, "code", _make_slice_info())
        # Greppable top-level score line, per the slice's success criteria.
        assert re.search(r"^score: 87\.5$", md, re.MULTILINE)
        data = yaml.safe_load(md.split("---")[1])
        assert data["score"] == 87.5

    def test_score_less_result_has_no_score_line(self) -> None:
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        assert re.search(r"^score:", md, re.MULTILINE) is None
        assert re.search(r"^criteria:", md, re.MULTILINE) is None

    def test_criteria_present_emits_block(self) -> None:
        result = _make_result()
        result.score = 88.0
        result.criteria = {"alignment": 90.0, "clarity": 80.5}
        md = format_review_markdown(result, "code", _make_slice_info())
        data = yaml.safe_load(md.split("---")[1])
        assert data["criteria"] == {"alignment": 90.0, "clarity": 80.5}

    def test_criteria_absent_has_no_block(self) -> None:
        result = _make_result()
        result.score = 88.0  # score present, criteria absent
        md = format_review_markdown(result, "code", _make_slice_info())
        assert re.search(r"^criteria:", md, re.MULTILINE) is None


# ---------------------------------------------------------------------------
# save_review_file
# ---------------------------------------------------------------------------


class TestSaveReviewFile:
    def test_writes_to_correct_path(self, tmp_path: Path) -> None:
        content = "# Review content"
        result = save_review_file(content, "code", "my-slice", 146, cwd=str(tmp_path))
        assert result is not None
        assert result.name == "146-review.code.my-slice.md"
        assert result.read_text() == content

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        cwd = tmp_path / "deep" / "nested"
        content = "# Review"
        result = save_review_file(content, "slice", "test", 100, cwd=str(cwd))
        assert result is not None
        assert result.exists()

    def test_returns_none_on_write_failure(self, tmp_path: Path) -> None:
        content = "# Review"
        with patch.object(Path, "write_text", side_effect=OSError("disk full")):
            result = save_review_file(content, "code", "my-slice", 146, cwd=str(tmp_path))
        assert result is None

    def test_json_extension(self, tmp_path: Path) -> None:
        content = '{"verdict": "PASS"}'
        result = save_review_file(content, "code", "my-slice", 146, cwd=str(tmp_path), as_json=True)
        assert result is not None
        assert result.suffix == ".json"


# ---------------------------------------------------------------------------
# reviewedSha stamp (slice 306 Part A)
# ---------------------------------------------------------------------------


def _frontmatter(md: str) -> dict[str, object]:
    """Parse a rendered review's YAML frontmatter."""
    data = yaml.safe_load(md.split("---")[1])
    assert isinstance(data, dict)
    return cast("dict[str, object]", data)


class TestReviewedShaStamp:
    def test_stamped_when_supplied(self) -> None:
        md = format_review_markdown(_make_result(), "code", _make_slice_info(), reviewed_sha="abc123")
        assert "reviewedSha: abc123" in md
        assert _frontmatter(md)["reviewedSha"] == "abc123"

    def test_key_absent_when_not_supplied(self) -> None:
        """Absent, not ``null`` — a fabricated anchor is worse than none."""
        md = format_review_markdown(_make_result(), "code", _make_slice_info())
        assert "reviewedSha" not in md
        assert "reviewedSha" not in _frontmatter(md)

    def test_save_review_result_stamps_head(
        self, git_repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(git_repo)
        path = save_review_result(_make_result(), "code", _make_slice_info())

        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=git_repo,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        assert _frontmatter(path.read_text())["reviewedSha"] == head

    def test_git_unavailable_omits_key_and_warns(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """``run_git`` returning None means git could not be invoked at all."""
        monkeypatch.chdir(tmp_path)
        with (
            caplog.at_level(logging.WARNING, logger="squadron.review.persistence"),
            patch("squadron.review.persistence.run_git", return_value=None),
        ):
            path = save_review_result(_make_result(), "code", _make_slice_info())

        assert "reviewedSha" not in _frontmatter(path.read_text())
        assert any("reviewedSha will not be stamped" in r.message for r in caplog.records)

    def test_git_nonzero_omits_key_and_warns(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """git ran and refused — a different failure from git being absent."""
        monkeypatch.chdir(tmp_path)
        refused = subprocess.CompletedProcess(
            args=["git", "rev-parse", "HEAD"], returncode=128, stdout="", stderr="not a repository"
        )
        with (
            caplog.at_level(logging.WARNING, logger="squadron.review.persistence"),
            patch("squadron.review.persistence.run_git", return_value=refused),
        ):
            path = save_review_result(_make_result(), "code", _make_slice_info())

        assert "reviewedSha" not in _frontmatter(path.read_text())
        assert any("reviewedSha will not be stamped" in r.message for r in caplog.records)

    def test_findings_block_shape_is_unchanged_by_the_stamp(self) -> None:
        """Bind the shape of the findings block in a review file's frontmatter.

        Other tools read this block out of real review files. Nothing else
        pins its shape, so a change to ``format_review_markdown`` could alter
        it silently. Rendered through the real formatter, with the stamp set.
        """
        result = ReviewResult(
            verdict=Verdict.FAIL,
            findings=[
                ReviewFinding(
                    severity=Severity.FAIL,
                    title="Unhandled write failure",
                    description="write_text can raise.",
                    category="error-handling",
                    location="src/a.py:10",
                ),
                ReviewFinding(
                    severity=Severity.CONCERN,
                    title="Duplicated parse",
                    description="Two parsers.",
                    category="duplication",
                    location="src/b.py:42",
                ),
                ReviewFinding(
                    severity=Severity.NOTE,
                    title="Vague name",
                    description="x is vague.",
                    category="naming",
                ),
            ],
            raw_output="raw",
            template_name="code",
            input_files={"input": "file.md"},
            timestamp=datetime(2026, 4, 1, 12, 0, 0),
            model="claude-opus-4-5",
        )
        md = format_review_markdown(result, "code", _make_slice_info(), reviewed_sha="deadbeef")
        findings = _frontmatter(md)["findings"]

        assert isinstance(findings, list)
        assert len(findings) == 3
        assert [f["severity"] for f in findings] == ["fail", "concern", "note"]  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType]
        for entry in findings:  # pyright: ignore[reportUnknownVariableType]
            assert set(entry) >= {"id", "severity", "category", "summary"}  # pyright: ignore[reportUnknownArgumentType]
        # ``location`` is emitted only when the finding carries one.
        assert findings[0]["location"] == "src/a.py:10"  # pyright: ignore[reportUnknownVariableType]
        assert "location" not in findings[2]  # pyright: ignore[reportUnknownArgumentType]


# ---------------------------------------------------------------------------
# Overwrite guard (slice 306 Part D)
# ---------------------------------------------------------------------------


_MARKER = "\n## Hand note — added after the review was authored\n"


class TestArchiveOnOverwrite:
    """A re-review must never silently destroy hand-written content."""

    def test_prior_content_is_archived_byte_for_byte(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        path = save_review_result(_make_result(), "code", _make_slice_info())
        edited = path.read_text() + _MARKER
        path.write_text(edited)

        path = save_review_result(_make_result(verdict=Verdict.PASS), "code", _make_slice_info())

        archived = path.parent / "archive" / path.name
        assert archived.read_text() == edited
        assert _MARKER in archived.read_text()
        # The new save landed on the original path.
        assert _frontmatter(path.read_text())["verdict"] == "PASS"
        assert _MARKER not in path.read_text()

    def test_first_save_creates_no_archive_directory(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        path = save_review_result(_make_result(), "code", _make_slice_info())
        assert not (path.parent / "archive").exists()

    def test_unwritable_archive_dir_aborts_and_leaves_original_intact(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        """Copy cannot be created — a file sits where the directory must go."""
        reviews = tmp_path / "project-documents" / "user" / "reviews"
        reviews.mkdir(parents=True)
        path = reviews / "146-review.code.my-slice.md"
        path.write_text("original content")
        (reviews / "archive").write_text("not a directory")

        with caplog.at_level(logging.ERROR, logger="squadron.review.persistence"):
            result = save_review_file("replacement content", "code", "my-slice", 146, cwd=str(tmp_path))

        assert result is None
        assert path.read_text() == "original content"
        assert any("could not archive" in r.message for r in caplog.records)

    def test_unverifiable_copy_aborts_and_leaves_original_intact(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        """Copy succeeds but reads back wrong — a distinct path from no copy.

        The archive file really is written here; only the verification read
        disagrees, which is the corruption case the guard exists to catch.
        """
        reviews = tmp_path / "project-documents" / "user" / "reviews"
        reviews.mkdir(parents=True)
        path = reviews / "146-review.code.my-slice.md"
        path.write_text("original content")

        real_read_bytes = Path.read_bytes
        calls: list[Path] = []

        def _corrupt_read_back(self: Path) -> bytes:
            calls.append(self)
            data = real_read_bytes(self)
            # First call reads the original; the second is the verification
            # read of the freshly written archive copy.
            return data if len(calls) == 1 else data + b"corrupted"

        with (
            caplog.at_level(logging.ERROR, logger="squadron.review.persistence"),
            patch.object(Path, "read_bytes", _corrupt_read_back),
        ):
            result = save_review_file("replacement content", "code", "my-slice", 146, cwd=str(tmp_path))

        assert result is None
        assert path.read_text() == "original content"
        # The copy itself was made — this is verification failure, not a
        # failure to write.
        assert (reviews / "archive" / path.name).read_text() == "original content"
        assert any("does not match the original" in r.message for r in caplog.records)

    def test_save_review_result_raises_rather_than_overwriting(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The CLI path fails loudly; its signature has no None to return."""
        monkeypatch.chdir(tmp_path)
        path = save_review_result(_make_result(), "code", _make_slice_info())
        edited = path.read_text() + _MARKER
        path.write_text(edited)

        with (
            patch("squadron.review.persistence.archive_existing_review", return_value=False),
            pytest.raises(OSError, match="refusing to overwrite"),
        ):
            save_review_result(_make_result(), "code", _make_slice_info())

        assert path.read_text() == edited


class TestDegradedParseIsVisible:
    """A degraded parse must never render as a clean review (issue #72)."""

    @staticmethod
    def _degraded(verdict: Verdict = Verdict.CONCERNS) -> ReviewResult:
        """A verdict that parsed while every finding failed to."""
        return ReviewResult(
            verdict=verdict,
            findings=[],
            raw_output="1. The retry loop never terminates.\n2. The jail check is bypassable.",
            template_name="code",
            input_files={"input": "file.md"},
            timestamp=datetime(2026, 4, 1, 12, 0, 0),
            model="claude-sonnet-5",
            fallback_used=True,
        )

    def test_degraded_review_does_not_claim_no_findings(self) -> None:
        md = format_review_markdown(self._degraded(), "code", _make_slice_info())
        assert "No specific findings." not in md
        assert "degraded" in md.lower()

    def test_degraded_review_points_at_the_raw_response(self) -> None:
        md = format_review_markdown(self._degraded(), "code", _make_slice_info())
        assert "Raw Response" in md

    def test_genuinely_clean_review_is_unchanged(self) -> None:
        """A real no-findings review must not be mislabeled as degraded."""
        clean = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="Looks good.",
            template_name="code",
            input_files={"input": "file.md"},
            timestamp=datetime(2026, 4, 1, 12, 0, 0),
            model="claude-sonnet-5",
            fallback_used=False,
        )
        md = format_review_markdown(clean, "code", _make_slice_info())
        assert "No specific findings." in md
        assert "degraded" not in md.lower()

    def test_json_output_carries_the_degraded_flag(self) -> None:
        assert self._degraded().to_dict()["fallback_used"] is True

    def test_json_output_of_clean_review_is_not_degraded(self) -> None:
        assert _make_result().to_dict()["fallback_used"] is False


class TestVerdictSourceFrontmatterEmission:
    """Slice 919 Part 2 (#97): verdictSource end to end, from the rendered
    frontmatter block itself, not the internal ReviewResult — the whole
    defect was one surface (JSON to_dict()) knowing what another
    (frontmatter) did not.
    """

    def test_96_shaped_derivation_case_shows_derived_in_frontmatter(self) -> None:
        from squadron.review.models import VerdictSource
        from squadron.review.parsers import parse_review_output

        result = parse_review_output("### [PASS] Titlecategory: catlocation: a.py:1Body.", "slice", {})
        assert result.verdict_source is VerdictSource.DERIVED

        markdown = format_review_markdown(result, "slice", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "verdict: PASS" in frontmatter_block
        assert "verdictSource: derived" in frontmatter_block

    def test_real_parsed_summary_case_shows_stated_in_frontmatter(self) -> None:
        from squadron.review.models import VerdictSource
        from squadron.review.parsers import parse_review_output

        result = parse_review_output(
            "## Summary\nPASS\n\n## Findings\n\n### [PASS] Title\nBody.\n", "slice", {}
        )
        assert result.verdict_source is VerdictSource.STATED

        markdown = format_review_markdown(result, "slice", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "verdictSource: stated" in frontmatter_block

    def test_to_dict_and_frontmatter_report_the_same_verdict_source(self) -> None:
        """Design success criterion 6: no surface says stated while another
        says derived. Checked for both the derived and stated cases."""
        from squadron.review.parsers import parse_review_output

        derived_result = parse_review_output(
            "### [PASS] Titlecategory: catlocation: a.py:1Body.", "slice", {}
        )
        stated_result = parse_review_output(
            "## Summary\nPASS\n\n## Findings\n\n### [PASS] Title\nBody.\n", "slice", {}
        )

        for result in (derived_result, stated_result):
            json_value = result.to_dict()["verdictSource"]
            markdown = format_review_markdown(result, "slice", _make_slice_info())
            frontmatter_block = markdown.split("---", 2)[1]
            frontmatter_line = next(
                line for line in frontmatter_block.splitlines() if line.startswith("verdictSource:")
            )
            frontmatter_value = frontmatter_line.split(":", 1)[1].strip()

            assert json_value == frontmatter_value

    def test_raised_verdict_keeps_the_stated_one_in_frontmatter_and_json(self) -> None:
        """#408: the recorded verdict is the worst finding's; the stated one is kept beside it."""
        from squadron.review.parsers import parse_review_output

        result = parse_review_output(
            "## Summary\nCONCERNS\n\n## Findings\n\n### [FAIL] Title\nBody.\n", "slice", {}
        )

        markdown = format_review_markdown(result, "slice", _make_slice_info())
        frontmatter = yaml.safe_load(markdown.split("---", 2)[1])

        assert frontmatter["verdict"] == "FAIL"
        assert frontmatter["verdictSource"] == "derived"
        assert frontmatter["statedVerdict"] == "CONCERNS"
        assert result.to_dict()["statedVerdict"] == "CONCERNS"

    def test_stated_verdict_key_absent_when_the_verdict_was_not_raised(self) -> None:
        markdown = format_review_markdown(_make_result(), "slice", _make_slice_info())

        assert "statedVerdict" not in markdown.split("---", 2)[1]
        assert _make_result().to_dict()["statedVerdict"] is None

    def test_no_verdict_source_set_renders_frontmatter_with_the_key_absent(self) -> None:
        """Design success criterion 3: additive, absence is meaningful — a
        ReviewResult built the way one was before this slice (verdict_source
        defaults to None) must not render a placeholder key."""
        markdown = format_review_markdown(_make_result(), "slice", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "verdictSource" not in frontmatter_block


class TestToolCoverageRendering:
    """#279: the **Coverage:** header line appears only when tools were offered and unused."""

    def _render(self, **fields: object) -> str:
        result = _make_result(verdict=Verdict.PASS)
        for name, value in fields.items():
            setattr(result, name, value)
        return format_review_markdown(result, "code", _make_slice_info())

    def test_offered_and_unused_renders_the_line(self) -> None:
        markdown = self._render(tools_given=["read_file", "grep"], tool_calls_made=0)
        assert "**Coverage:** no successful tool calls (read_file, grep offered)" in markdown

    def test_only_failed_calls_renders_the_line(self) -> None:
        markdown = self._render(tools_given=["read_file"], tool_calls_made=2, failed_tool_calls=2)
        assert "**Coverage:**" in markdown

    def test_a_successful_call_omits_the_line(self) -> None:
        markdown = self._render(tools_given=["read_file"], tool_calls_made=3, failed_tool_calls=1)
        assert "**Coverage:**" not in markdown

    def test_no_tools_offered_omits_the_line(self) -> None:
        assert "**Coverage:**" not in self._render()


class TestEvidenceRendering:
    """#311: the **Evidence:** header line sits next to the verdict for tool-enabled diff reviews."""

    def _render(self, **fields: object) -> str:
        from squadron.review.models import DiffInjection

        result = _make_result(verdict=Verdict.PASS)
        result.diff_injection = DiffInjection(total_chars=5000, injected_chars=5000)
        for name, value in fields.items():
            setattr(result, name, value)
        return format_review_markdown(result, "code", _make_slice_info())

    def test_renders_calls_and_diff_size(self) -> None:
        markdown = self._render(tools_given=["read_file"], tool_calls_made=4, failed_tool_calls=1)
        assert (
            "**Evidence:** 3 successful tool call(s) of 4 made; "
            "5000 of 5000 diff characters reached the model"
        ) in markdown

    def test_no_tools_offered_omits_the_line(self) -> None:
        assert "**Evidence:**" not in self._render()


class TestDiffTruncationRendering:
    """Slice 927 Part A: diffTruncated frontmatter, the **Diff:** header line, and JSON."""

    def _result_with_diff(self, *, total: int, injected: int) -> ReviewResult:
        from squadron.review.models import DiffInjection

        result = _make_result(verdict=Verdict.PASS)
        result.diff_injection = DiffInjection(total_chars=total, injected_chars=injected)
        return result

    def test_truncated_renders_frontmatter_and_header_line(self) -> None:
        result = self._result_with_diff(total=275431, injected=256000)
        markdown = format_review_markdown(result, "code", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "diffTruncated: true" in frontmatter_block
        assert "**Diff:** truncated: 256000 of 275431 characters reached the model" in markdown

    def test_not_truncated_renders_false_and_no_header_line(self) -> None:
        result = self._result_with_diff(total=1000, injected=1000)
        markdown = format_review_markdown(result, "code", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "diffTruncated: false" in frontmatter_block
        assert "**Diff:**" not in markdown

    def test_no_diff_injection_omits_the_key_entirely(self) -> None:
        result = _make_result(verdict=Verdict.PASS)
        assert result.diff_injection is None
        markdown = format_review_markdown(result, "slice", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "diffTruncated" not in frontmatter_block
        assert "**Diff:**" not in markdown

    def test_diff_truncated_is_a_yaml_boolean_not_a_string(self, tmp_path: Path) -> None:
        result = self._result_with_diff(total=1000, injected=500)
        markdown = format_review_markdown(result, "code", _make_slice_info())
        artifact = tmp_path / "review.md"
        artifact.write_text(markdown)

        frontmatter = read_frontmatter(artifact)
        assert frontmatter is not None
        assert frontmatter["diffTruncated"] is True

    def test_json_agrees_with_frontmatter_on_truncated_diff(self, tmp_path: Path) -> None:
        result = self._result_with_diff(total=275431, injected=256000)
        markdown = format_review_markdown(result, "code", _make_slice_info())
        artifact = tmp_path / "review.md"
        artifact.write_text(markdown)
        frontmatter = read_frontmatter(artifact)
        assert frontmatter is not None
        json_payload = result.to_dict()

        assert frontmatter["diffTruncated"] is True
        assert json_payload["diff_truncated"] is True
        assert json_payload["diff_chars"] == 275431
        assert json_payload["diff_chars_injected"] == 256000

    def test_kept_pass_renders_the_diff_coverage_exemption_line(self) -> None:
        result = self._result_with_diff(total=1000, injected=400)
        result.tool_calls_made = 2
        result.failed_tool_calls = 0
        markdown = format_review_markdown(result, "code", _make_slice_info())

        assert (
            "Diff coverage: truncated; PASS kept because the model made 2 successful tool call(s)"
            in markdown
        )

    def test_untruncated_pass_does_not_render_the_exemption_line(self) -> None:
        result = self._result_with_diff(total=1000, injected=1000)
        result.tool_calls_made = 2
        result.failed_tool_calls = 0
        markdown = format_review_markdown(result, "code", _make_slice_info())

        assert "Diff coverage:" not in markdown


class TestAnsweringModelRendering:
    """Slice 927 Part C: requestedModel frontmatter, the (requested Y) header suffix,
    and the answering-model Run Digest lines."""

    def _substituted_result(self) -> ReviewResult:
        result = _make_result(verdict=Verdict.PASS, model="gpt-4.1")
        result.requested_model = "gpt-5"
        result.answering_models = ["gpt-4.1"]
        return result

    def test_substitution_renders_frontmatter_key_and_header_suffix(self) -> None:
        result = self._substituted_result()
        markdown = format_review_markdown(result, "code", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "requestedModel: gpt-5" in frontmatter_block
        assert "**Model:** gpt-4.1 (requested gpt-5)" in markdown

    def test_snapshot_answer_renders_dated_ai_model_no_requested_model(self) -> None:
        result = _make_result(verdict=Verdict.PASS, model="gpt-5-2025-08-07")
        result.requested_model = "gpt-5"
        result.answering_models = ["gpt-5-2025-08-07"]
        markdown = format_review_markdown(result, "code", _make_slice_info())
        frontmatter_block = markdown.split("---", 2)[1]

        assert "aiModel: gpt-5-2025-08-07" in frontmatter_block
        assert "requestedModel" not in frontmatter_block
        assert "(requested" not in markdown

    def test_empty_answering_models_renders_not_reported_digest_line(self) -> None:
        result = _make_result(verdict=Verdict.PASS, model="gpt-5.3-codex")
        result.requested_model = "gpt-5.3-codex"
        result.answering_models = []
        markdown = format_review_markdown(result, "code", _make_slice_info())

        assert "Answering model: not reported by provider (aiModel is the requested id)" in markdown

    def test_none_answering_models_renders_nothing_new(self) -> None:
        result = _make_result(verdict=Verdict.PASS)
        assert result.answering_models is None
        markdown = format_review_markdown(result, "code", _make_slice_info())

        assert "Answering model" not in markdown
        assert "requestedModel" not in markdown.split("---", 2)[1]

    def test_two_answering_models_renders_digest_line_with_both(self) -> None:
        result = _make_result(verdict=Verdict.PASS, model="gpt-5")
        result.requested_model = "gpt-5"
        result.answering_models = ["gpt-4.1", "gpt-5"]
        markdown = format_review_markdown(result, "code", _make_slice_info())

        assert "Answering models: gpt-4.1, gpt-5" in markdown

    def test_frontmatter_and_json_agree_on_model_substituted(self, tmp_path: Path) -> None:
        result = self._substituted_result()
        markdown = format_review_markdown(result, "code", _make_slice_info())
        artifact = tmp_path / "review.md"
        artifact.write_text(markdown)
        frontmatter = read_frontmatter(artifact)
        assert frontmatter is not None

        assert "requestedModel" in frontmatter
        assert result.to_dict()["model_substituted"] is True


class TestArchiveIsNonDestructive:
    """A run of bad reviews must not walk a good one out of existence (#73)."""

    def test_second_overwrite_preserves_the_first_archived_copy(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        path = save_review_result(_make_result(), "code", _make_slice_info())
        good = path.read_text() + "\n## the good review\n"
        path.write_text(good)

        # First overwrite: the good copy lands in the stable archive slot.
        save_review_result(_make_result(verdict=Verdict.PASS), "code", _make_slice_info())
        archived = path.parent / "archive" / path.name
        assert "the good review" in archived.read_text()

        # Second overwrite: the stable slot is reused, but the good copy must
        # survive under a timestamped generation rather than being destroyed.
        save_review_result(_make_result(verdict=Verdict.FAIL), "code", _make_slice_info())

        generations = list((path.parent / "archive").glob(f"{path.stem}.*{path.suffix}"))
        surviving = [p for p in generations if "the good review" in p.read_text()]
        assert surviving, "the good review was destroyed by a second overwrite"


class TestFormatReviewMarkdownSuppressionReason:
    """Slice 266: suppression is the third state slice 265's two fields cannot express."""

    def test_three_tool_states_are_distinguishable(self) -> None:
        """offered-and-used, offered-and-unused, and suppressed must not collapse."""
        used = _make_result()
        used.tools_given = ["read_file"]
        used.tool_calls_made = 3

        unused = _make_result()
        unused.tools_given = ["read_file"]
        unused.tool_calls_made = 0

        suppressed = _make_result()
        suppressed.tools_suppressed_reason = SuppressionReason.MODEL_CAPABILITY.value

        frames = [
            yaml.safe_load(format_review_markdown(r, "code", _make_slice_info()).split("---")[1])
            for r in (used, unused, suppressed)
        ]
        assert frames[0]["toolCallsMade"] == 3
        assert frames[1]["toolCallsMade"] == 0
        assert "toolsGiven" not in frames[2]
        assert frames[2]["toolsSuppressedReason"] == SuppressionReason.MODEL_CAPABILITY.value
        # And the suppressed frame is not mistakable for either of the others.
        assert "toolsSuppressedReason" not in frames[0]
        assert "toolsSuppressedReason" not in frames[1]

    def test_reasons_are_distinct_in_persisted_text(self) -> None:
        """SC4: capability denial and --no-tools must be told apart from the field alone."""
        capability = _make_result()
        capability.tools_suppressed_reason = SuppressionReason.MODEL_CAPABILITY.value
        run = _make_result()
        run.tools_suppressed_reason = SuppressionReason.RUN_SUPPRESSED.value

        rendered = [
            yaml.safe_load(format_review_markdown(r, "code", _make_slice_info()).split("---")[1])[
                "toolsSuppressedReason"
            ]
            for r in (capability, run)
        ]
        assert rendered[0] != rendered[1]

    def test_ungated_review_artifact_is_unchanged(self) -> None:
        """A run that never declared tools must not grow the field."""
        result = _make_result()
        md = format_review_markdown(result, "code", _make_slice_info())
        assert re.search(r"^toolsSuppressedReason:", md, re.MULTILINE) is None

    def test_to_dict_carries_the_reason_and_omits_it_otherwise(self) -> None:
        """Both persistence forms, not JSON only — issue #72's shape."""
        suppressed = _make_result()
        suppressed.tools_suppressed_reason = SuppressionReason.RUN_SUPPRESSED.value
        assert suppressed.to_dict()["tools_suppressed_reason"] == SuppressionReason.RUN_SUPPRESSED.value
        assert "tools_suppressed_reason" not in _make_result().to_dict()


# ---------------------------------------------------------------------------
# Degraded artifacts embed the raw response (#61, design D3)
# ---------------------------------------------------------------------------


class TestDegradedRawResponse:
    """A degraded review's artifact is often the only surviving record of the output.

    Before this, the raw response reached the artifact only inside the ``-vv`` prompt
    appendix, so a degraded review run at the default verbosity kept nothing.
    """

    _RAW = "The model rambled without a summary or findings."

    def _degraded_unknown(self) -> ReviewResult:
        return ReviewResult(
            verdict=Verdict.UNKNOWN,
            findings=[],
            raw_output=self._RAW,
            template_name="code",
            input_files={"input": "file.md"},
            timestamp=datetime(2026, 4, 1, 12, 0, 0),
            model="claude-opus-4-5",
        )

    def _fallback_used(self) -> ReviewResult:
        result = self._degraded_unknown()
        result.verdict = Verdict.CONCERNS
        result.fallback_used = True
        return result

    def test_unknown_verdict_embeds_raw_response_at_verbosity_zero(self) -> None:
        md = format_review_markdown(self._degraded_unknown(), "code", _make_slice_info())

        assert "### Raw Response" in md.splitlines()
        assert self._RAW in md

    def test_fallback_used_embeds_raw_response_at_verbosity_zero(self) -> None:
        md = format_review_markdown(self._fallback_used(), "code", _make_slice_info())

        assert "### Raw Response" in md.splitlines()
        assert self._RAW in md

    def test_degraded_artifact_renders_raw_response_exactly_once(self) -> None:
        """With the -vv appendix present, both sections must not each print it."""
        result = self._degraded_unknown()
        result.system_prompt = "Review the diff."
        result.user_prompt = "diff"

        md = format_review_markdown(result, "code", _make_slice_info())

        # Count real section headings, not the backticked reference in the body prose.
        headings = [line for line in md.splitlines() if line == "### Raw Response"]
        assert len(headings) == 1
        assert md.count(self._RAW) == 1

    def test_judge_with_score_does_not_embed_its_raw_response(self) -> None:
        """A judge's raw parse is always UNKNOWN; its verdict arrives as an override.

        Keying on the raw parse would embed every judge's response in every artifact.
        """
        result = self._degraded_unknown()
        result.score = 8.5

        md = format_review_markdown(result, "judge", _make_slice_info(), verdict_override="PASS")

        assert "### Raw Response" not in md.splitlines()
        assert self._RAW not in md

    def test_unknown_verdict_does_not_claim_no_specific_findings(self) -> None:
        md = format_review_markdown(self._degraded_unknown(), "code", _make_slice_info())

        assert "No specific findings." not in md
        assert "## Findings Not Parsed" in md

    def test_degraded_body_no_longer_promises_vv(self) -> None:
        """The old text pointed at a section only a -vv run produced — it was false."""
        md = format_review_markdown(self._fallback_used(), "code", _make_slice_info())

        assert "-vv" not in md

    def test_clean_pass_artifact_is_byte_identical_to_the_pre_change_snapshot(self) -> None:
        """SC4's other half: a non-degraded artifact must not shift by one byte.

        The fixture is regenerated only when a change to the clean path is *intended*;
        any other drift fails here. Last regenerated for slice 931, which added the Turns,
        Tokens, and Duration lines to the Run Digest.
        """
        result = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="The model said the code is clean.",
            template_name="code",
            input_files={"input": "file.md"},
            timestamp=datetime(2026, 4, 1, 12, 0, 0),
            model="claude-opus-4-5",
        )

        md = format_review_markdown(result, "code", _make_slice_info(), squadron_version="0.0.0-test")

        snapshot = Path(__file__).parent / "fixtures" / "clean_pass_artifact.md"
        assert md == snapshot.read_text()

    def test_the_reviewed_tree_follows_the_reviewed_commit(self) -> None:
        """Slice 204 D1: one more line, and nothing else moves."""
        result = self._fallback_used()
        plain = format_review_markdown(result, "code", _make_slice_info(), reviewed_sha="c0ffee")
        stamped = format_review_markdown(
            result, "code", _make_slice_info(), reviewed_sha="c0ffee", reviewed_tree="4f2a9c1"
        )

        assert "reviewedTree" not in plain
        assert "reviewedSha: c0ffee\nreviewedTree: 4f2a9c1\n" in stamped
        assert stamped.replace("reviewedTree: 4f2a9c1\n", "") == plain


# ---------------------------------------------------------------------------
# Slice 917 Part 4: a provider failure leaves an artifact (#84)
# ---------------------------------------------------------------------------

_FAILURE_MESSAGE = (
    "Model returned an empty final turn (finish_reason='length', "
    "reasoning_chars=1200); no response to deliver."
)


def _failure_slice_info() -> SliceInfo:
    return {
        "index": 917,
        "name": "Review Artifact Integrity",
        "slice_name": "review-artifact-integrity",
        "design_file": "project-documents/user/slices/917-slice.md",
        "task_files": [],
        "arch_file": "",
        "project": "squadron",
    }


class TestProviderFailureArtifact:
    def test_states_the_failure_and_claims_no_findings(self) -> None:
        """The artifact must not read as a review that found nothing."""
        exc = ProviderError(_FAILURE_MESSAGE, tool_calls_made=0)

        markdown = format_provider_failure_markdown(exc, "slice", _failure_slice_info(), model="glm53")

        assert f"docType: {DocType.REVIEW}" in markdown
        assert f"verdict: {Verdict.UNKNOWN.value}" in markdown
        assert f"status: {DocumentStatus.COMPLETE}" in markdown
        assert "## Provider Failure" in markdown
        assert "## Findings" not in markdown
        # The provider's own evidence survives to the artifact.
        assert "finish_reason='length'" in markdown
        assert "reasoning_chars=1200" in markdown

    def test_tool_telemetry_distinguishes_offered_from_never_offered(self) -> None:
        exc = ProviderError(_FAILURE_MESSAGE, tool_calls_made=2)

        offered = format_provider_failure_markdown(
            exc, "slice", _failure_slice_info(), tools_given=["read_file"]
        )
        never_offered = format_provider_failure_markdown(
            exc, "slice", _failure_slice_info(), tools_given=None
        )

        assert "toolsGiven: [read_file]" in offered
        assert "toolCallsMade: 2" in offered
        assert "toolsGiven" not in never_offered
        assert "toolCallsMade" not in never_offered

    def test_offered_but_unused_is_its_own_state(self) -> None:
        """'Given tools, said nothing' is the case slice 265 D5 exists for."""
        exc = ProviderError(_FAILURE_MESSAGE, tool_calls_made=0)

        markdown = format_provider_failure_markdown(
            exc, "slice", _failure_slice_info(), tools_given=["read_file", "grep"]
        )

        assert "toolsGiven: [read_file, grep]" in markdown
        assert "toolCallsMade: 0" in markdown

    def test_missing_count_renders_as_zero_not_absent(self) -> None:
        exc = ProviderError(_FAILURE_MESSAGE)

        markdown = format_provider_failure_markdown(
            exc, "slice", _failure_slice_info(), tools_given=["read_file"]
        )

        assert "toolCallsMade: 0" in markdown

    def test_no_slice_info_does_not_fabricate_a_slice_index(self) -> None:
        exc = ProviderError(_FAILURE_MESSAGE)

        markdown = format_provider_failure_markdown(exc, "code", None)

        assert "slice 0" not in markdown
        assert "# Review: code" in markdown
        assert "slice: unknown" in markdown

    def test_saved_failure_archives_the_prior_artifact(self, tmp_path: Path) -> None:
        """Fail-closed: the live slot holds the failure, not a stale verdict.

        Leaving the previous artifact in place would let the next gate read a
        passing verdict from a run that never happened.
        """
        reviews = tmp_path / REVIEWS_DIR
        reviews.mkdir(parents=True)
        live = reviews / "917-review.slice.review-artifact-integrity.md"
        live.write_text("---\nverdict: PASS\n---\n\nEarlier, happier run.\n")

        saved = save_provider_failure(
            ProviderError(_FAILURE_MESSAGE, tool_calls_made=0),
            "slice",
            _failure_slice_info(),
            model="glm53",
            cwd=str(tmp_path),
        )

        assert saved is not None
        assert "## Provider Failure" in saved.read_text()
        archived = list((reviews / "archive").glob("*.md"))
        assert len(archived) == 1
        assert "Earlier, happier run." in archived[0].read_text()

    def test_saved_failure_passes_the_verdict_gate(self, tmp_path: Path) -> None:
        """UNKNOWN is a real Verdict member, so Part 2's gate accepts it."""
        import asyncio

        from squadron.events import EventType
        from squadron.events.builtin.review_verdict_gate import ReviewVerdictGateAction
        from squadron.events.contexts import CommitContext

        (tmp_path / REVIEWS_DIR).mkdir(parents=True)
        saved = save_provider_failure(
            ProviderError(_FAILURE_MESSAGE),
            "slice",
            _failure_slice_info(),
            cwd=str(tmp_path),
        )
        assert saved is not None

        staged = str(saved.relative_to(tmp_path))
        result = asyncio.run(
            ReviewVerdictGateAction().execute(
                CommitContext(
                    event=EventType.COMMIT, cwd=str(tmp_path), params={}, staged_paths=(staged,)
                )
            )
        )

        assert result.success is True

    def test_part_suffix_lands_in_the_parts_own_slot(self, tmp_path: Path) -> None:
        """A split tasks review fails into the slot its success path writes.

        Without the suffix every failing part writes the unsuffixed slot — one
        no success path ever writes, and one where consecutive part failures
        overwrite each other.
        """
        (tmp_path / REVIEWS_DIR).mkdir(parents=True)

        first = save_provider_failure(
            ProviderError(_FAILURE_MESSAGE),
            "tasks",
            _failure_slice_info(),
            cwd=str(tmp_path),
            name_suffix="part-1",
        )
        second = save_provider_failure(
            ProviderError(_FAILURE_MESSAGE),
            "tasks",
            _failure_slice_info(),
            cwd=str(tmp_path),
            name_suffix="part-2",
        )

        assert first is not None and second is not None
        assert first.name == "917-review.tasks.review-artifact-integrity.part-1.md"
        assert second.name == "917-review.tasks.review-artifact-integrity.part-2.md"
        # Neither overwrote the other, so nothing was archived.
        assert not (tmp_path / REVIEWS_DIR / "archive").exists()

    def test_slice_less_save_names_the_file_from_the_fallback(self, tmp_path: Path) -> None:
        (tmp_path / REVIEWS_DIR).mkdir(parents=True)

        saved = save_provider_failure(
            ProviderError(_FAILURE_MESSAGE),
            "code",
            None,
            cwd=str(tmp_path),
            slice_name="nightly-audit",
            slice_index=3,
        )

        assert saved is not None
        assert saved.name == "3-review.code.nightly-audit.md"

    def test_slice_less_save_without_a_fallback_returns_none(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        """No silent no-op: an unnameable artifact says so at WARNING."""
        caplog.set_level(logging.WARNING)
        (tmp_path / REVIEWS_DIR).mkdir(parents=True)

        saved = save_provider_failure(ProviderError(_FAILURE_MESSAGE), "code", None, cwd=str(tmp_path))

        assert saved is None
        assert any("provider-failure artifact" in r.getMessage() for r in caplog.records)


# ---------------------------------------------------------------------------
# Slice 917 Part 6: every artifact carries a run digest (#93)
# ---------------------------------------------------------------------------


class TestRunDigest:
    """The artifacts least likely to be questioned were the least auditable.

    A confident PASS kept nothing; only a degraded review embedded its raw
    response. So the runs most likely to be wrong were the ones with no
    evidence on disk.
    """

    @staticmethod
    def _pass_result(**overrides: object) -> ReviewResult:
        defaults: dict[str, object] = {
            "verdict": Verdict.PASS,
            "findings": [],
            "raw_output": "## Summary\nPASS\n",
            "template_name": "code",
            "input_files": {},
            "model": "glm53",
        }
        defaults.update(overrides)
        return ReviewResult(**defaults)  # type: ignore[arg-type]

    def test_clean_pass_carries_the_digest(self) -> None:
        markdown = format_review_markdown(self._pass_result(), "code")

        assert "### Run Digest" in markdown

    def test_counts_are_rendered_from_the_result_not_a_reparse(self) -> None:
        """Proves the formatter reports the parse that happened.

        The raw_output here contains no findings at all, so a formatter that
        re-parsed would report zeros. A second parse would drift from the
        first and describe a document nobody acted on.
        """
        result = self._pass_result(
            finding_scan=FindingScanCounts(total=35, in_fences=30, in_section=5, surviving=5)
        )

        markdown = format_review_markdown(result, "code")

        assert "whole response: 35" in markdown
        assert "inside fences: 30" in markdown
        assert "in findings section: 5" in markdown
        assert "surviving validation: 5" in markdown

    def test_hand_built_result_says_not_computed(self) -> None:
        """A result the parser did not produce has no counts to report."""
        markdown = format_review_markdown(self._pass_result(), "code")

        assert "whole response: not computed" in markdown
        assert "`## Findings` located: not computed" in markdown

    def test_tool_calls_distinguish_unused_from_never_offered(self) -> None:
        offered = format_review_markdown(
            self._pass_result(tools_given=["read_file"], tool_calls_made=0), "code"
        )
        never = format_review_markdown(self._pass_result(), "code")

        assert "Tool calls made: 0" in offered
        assert "Tool calls made: not offered" in never

    @pytest.mark.parametrize("verbosity_prompt", [None, "SYSTEM PROMPT TEXT"])
    def test_digest_is_present_regardless_of_verbosity(self, verbosity_prompt: str | None) -> None:
        result = self._pass_result(system_prompt=verbosity_prompt)

        markdown = format_review_markdown(result, "code")

        assert "### Run Digest" in markdown

    def test_degraded_raw_response_behavior_is_unchanged(self) -> None:
        result = self._pass_result(verdict=Verdict.UNKNOWN, raw_output="Prose, no structure.")

        markdown = format_review_markdown(result, "code")

        assert "### Run Digest" in markdown
        assert re.search(r"^### Raw Response\s*$", markdown, re.MULTILINE)


class TestStopReasonEvidenceInDigest:
    """Slice 918 (#92): the artifact alone must say why output was lost.

    The reproduction needed ``-vv`` and a live terminal to see the stop reason. Everything
    asserted here is readable from the saved artifact with neither.
    """

    @staticmethod
    def _result(**overrides: object) -> ReviewResult:
        defaults: dict[str, object] = {
            "verdict": Verdict.PASS,
            "findings": [],
            "raw_output": "## Summary\nPASS\n",
            "template_name": "code",
            "input_files": {},
            "model": "glm53",
        }
        defaults.update(overrides)
        return ReviewResult(**defaults)  # type: ignore[arg-type]

    def test_nonempty_response_parsing_to_nothing_shows_length_and_stop_reason(self) -> None:
        """The #92 signature: the model spoke, nothing parsed, and the reason is on disk.

        Response length alone cannot distinguish this from a healthy run; paired with a
        stop reason it names the cause without a re-run.
        """
        result = self._result(
            verdict=Verdict.UNKNOWN,
            raw_output="Let me start by reading the slice design so I can evaluate it",
            stop_reason="length",
            reasoning_chars=8192,
        )

        markdown = format_review_markdown(result, "slice")

        assert "- Response length: 61 chars" in markdown
        assert "- Stop reason: length" in markdown
        assert "- Reasoning characters: 8192" in markdown

    def test_all_tools_failing_shows_made_equal_to_failed(self) -> None:
        """The kimi27 shape, named at a glance by the adjacent made/failed pair."""
        markdown = format_review_markdown(
            self._result(tools_given=["read_file"], tool_calls_made=2, failed_tool_calls=2),
            "slice",
        )

        assert "- Tool calls made: 2" in markdown
        assert "- Tool calls failed: 2" in markdown

    def test_failed_line_immediately_follows_made_line(self) -> None:
        """Adjacency is the point: the pair is only readable at a glance if it is a pair."""
        markdown = format_review_markdown(
            self._result(tools_given=["read_file"], tool_calls_made=2, failed_tool_calls=2),
            "slice",
        )
        lines = markdown.splitlines()
        made = next(i for i, line in enumerate(lines) if line.startswith("- Tool calls made:"))

        assert lines[made + 1].startswith("- Tool calls failed:")

    def test_zero_failures_renders_as_zero_not_not_computed(self) -> None:
        """The ``or 0`` trap, inverted: 0 is a real answer and must render as one."""
        markdown = format_review_markdown(
            self._result(tools_given=["read_file"], tool_calls_made=3, failed_tool_calls=0),
            "slice",
        )

        assert "- Tool calls failed: 0" in markdown
        assert "- Tool calls failed: not computed" not in markdown

    def test_zero_reasoning_chars_renders_as_zero(self) -> None:
        """A non-reasoning model reporting 0 is not the same as nothing reporting."""
        markdown = format_review_markdown(self._result(reasoning_chars=0), "slice")

        assert "- Reasoning characters: 0" in markdown

    def test_sdk_path_renders_not_computed_never_a_fabricated_value(self) -> None:
        """Design D12: the SDK path stamps none of the three, and the digest says so."""
        markdown = format_review_markdown(self._result(), "slice")

        assert "- Stop reason: not computed" in markdown
        assert "- Reasoning characters: not computed" in markdown
        assert "- Tool calls failed: not computed" in markdown

    def test_real_newline_free_specimen_is_reported_as_newline_free(self) -> None:
        """The #96 shape, from the response that actually produced it.

        ``918-review.slice.review-grounding.md`` recorded a 3076-character reply with no
        line breaks at all, which collapsed ``## Summary`` and ``PASS`` into one token and
        made every heading unparseable. Fixtured verbatim so the indicator is proved
        against real input rather than a synthetic string.
        """
        specimen = (Path(__file__).parent / "fixtures" / "918-newline-free-response.txt").read_text()
        assert "\n" not in specimen, "fixture must stay newline-free to be this specimen"

        markdown = format_review_markdown(
            self._result(verdict=Verdict.UNKNOWN, raw_output=specimen), "slice"
        )

        assert "- Response is newline-free: yes" in markdown
        assert f"- Response length: {len(specimen)} chars" in markdown

    def test_ordinary_multiline_response_is_not_reported_as_newline_free(self) -> None:
        markdown = format_review_markdown(self._result(), "slice")

        assert "- Response is newline-free: no" in markdown

    def test_empty_response_is_not_reported_as_newline_free(self) -> None:
        """An empty response is the #92 shape, not the #96 one; the indicator must not
        conflate them just because it found no line breaks."""
        markdown = format_review_markdown(self._result(verdict=Verdict.UNKNOWN, raw_output=""), "slice")

        assert "- Response is newline-free: no" in markdown
        assert "- Response length: 0 chars" in markdown

    def test_normalized_parse_discloses_the_break_count_in_the_digest(self) -> None:
        """Slice 919 Part 1 (#96), design D4: a normalized parse must not be
        indistinguishable from a clean one — that would fix #96 by
        introducing a quieter version of #97."""
        from squadron.review.parsers import parse_review_output

        specimen = (Path(__file__).parent / "fixtures" / "918-newline-free-response.txt").read_text()
        result = parse_review_output(specimen, "slice", {})
        assert result.normalized_break_count > 0

        markdown = format_review_markdown(result, "slice")

        assert (
            f"Response line structure was normalized before parsing "
            f"({result.normalized_break_count} break(s) inserted"
        ) in markdown

    def test_unnormalized_response_shows_no_normalization_digest_line_at_all(self) -> None:
        """D4's pinned emission rule: absent, not a zero-count line — an
        'always emit, count: 0 when it didn't run' design would add a line to
        every existing clean-pass artifact and break the byte-identical
        snapshot guard."""
        markdown = format_review_markdown(self._result(), "slice")

        assert "normalized before parsing" not in markdown


class TestRunDigestEndToEnd:
    """Parsed, then formatted — the counts a real run would show."""

    def test_echoed_specimen_shows_a_gap_between_seen_and_kept(self) -> None:
        from squadron.review.parsers import parse_review_output

        response = (
            "## Summary\nCONCERNS\n\n"
            "### [PASS] Finding title\n"
            "Description of the finding.\n"
            "location: src/module.py:12\n\n"
            "## Findings\n\n"
            "### [CONCERN] A real problem\n"
            "Body.\n"
        )

        result = parse_review_output(response, "slice", {})
        markdown = format_review_markdown(result, "slice")

        assert result.finding_scan is not None
        assert result.finding_scan.total > result.finding_scan.surviving
        # The #91 signature, visible in the artifact without any raw text.
        assert "whole response: 2" in markdown
        assert "surviving validation: 1" in markdown

    def test_issue_92_prose_only_digest_reports_no_findings_section(self) -> None:
        """Part 4's done-when, asserted once end to end."""
        from squadron.review.parsers import parse_review_output

        prose = (
            "The task file sequencing is sound and every success criterion "
            "traces to at least one task. "
        ) * 18

        result = parse_review_output(prose, "tasks", {})
        markdown = format_review_markdown(result, "tasks")

        assert "`## Findings` located: no" in markdown
        assert "`## Summary` located: no" in markdown
        assert "surviving validation: 0" in markdown


class TestRecoveryTurnRendering:
    """#92: a recovered review says so; an ordinary one is unchanged."""

    def test_recovered_review_carries_the_header_line(self) -> None:
        result = _make_result()
        result.recovery_turn_used = True

        md = format_review_markdown(result, "code", _make_slice_info())

        assert "**Recovery turn:** used" in md

    def test_ordinary_review_has_no_recovery_line(self) -> None:
        md = format_review_markdown(_make_result(), "code", _make_slice_info())

        assert "Recovery turn" not in md

    def test_recovered_review_flags_recovery_turn_right_after_verdict_source(self) -> None:
        """Slice 924 D1."""
        result = _make_result()
        result.verdict_source = VerdictSource.STATED
        result.recovery_turn_used = True

        keys = _frontmatter_keys(format_review_markdown(result, "code", _make_slice_info()))

        assert keys[keys.index("verdictSource") + 1] == "recoveryTurn"
        assert "recoveryTurn: true" in format_review_markdown(result, "code", _make_slice_info())

    def test_ordinary_review_has_no_recovery_turn_key(self) -> None:
        result = _make_result()
        result.verdict_source = VerdictSource.STATED

        keys = _frontmatter_keys(format_review_markdown(result, "code", _make_slice_info()))

        assert "recoveryTurn" not in keys

    @staticmethod
    def _skipped_result() -> ReviewResult:
        result = ReviewResult(
            verdict=Verdict.UNKNOWN,
            findings=[],
            raw_output="Let me read the next file.",
            template_name="code",
            input_files={},
        )
        result.stop_reason = "length"
        result.output_budget_exhausted = True
        return result

    def test_budget_skip_is_disclosed_in_the_digest(self) -> None:
        """Slice 924 D2."""
        md = format_review_markdown(self._skipped_result(), "code", _make_slice_info())

        assert (
            "- Recovery turn: skipped — output budget exhausted "
            "(stop reason: length; budget: backend default)"
        ) in md

    def test_budget_skip_line_names_the_sent_budget(self) -> None:
        result = self._skipped_result()
        result.max_output_tokens = 256

        md = format_review_markdown(result, "code", _make_slice_info())

        assert "budget: 256 tokens)" in md

    def test_parsed_review_on_a_spent_budget_has_no_skip_line(self) -> None:
        """Exhausted but the review parsed: nothing was skipped."""
        result = _make_result()
        result.stop_reason = "length"
        result.output_budget_exhausted = True

        md = format_review_markdown(result, "code", _make_slice_info())

        assert "skipped" not in md

    def test_normal_run_has_no_skip_line(self) -> None:
        md = format_review_markdown(_make_result(), "code", _make_slice_info())

        assert "skipped — output budget exhausted" not in md


class TestOutputBudgetDigestLine:
    """Slice 924 B3: always present, right after the stop reason."""

    def test_sent_budget_is_named(self) -> None:
        result = _make_result()
        result.max_output_tokens = 32000

        lines = format_review_markdown(result, "code", _make_slice_info()).splitlines()

        index = lines.index("- Output budget: 32000 tokens")
        assert lines[index - 1].startswith("- Stop reason:")

    def test_no_budget_reads_backend_default(self) -> None:
        md = format_review_markdown(_make_result(), "code", _make_slice_info())

        assert "- Output budget: backend default" in md


class TestPromptAndSettingsDigestLines:
    """Slice 932 D12: always present, right after the output budget."""

    @pytest.mark.parametrize("mode", list(SystemPromptMode))
    def test_each_mode_renders(self, mode: SystemPromptMode) -> None:
        result = _make_result()
        result.system_prompt_mode = mode
        result.setting_sources = "project"

        lines = format_review_markdown(result, "code", _make_slice_info()).splitlines()

        index = lines.index(f"- System prompt: {mode.value}")
        assert lines[index - 1].startswith("- Output budget:")
        assert lines[index + 1] == "- Settings sources: project"

    def test_unreported_values_render_the_shared_sentinel(self) -> None:
        md = format_review_markdown(_make_result(), "code", _make_slice_info())

        assert "- System prompt: not computed" in md
        assert "- Settings sources: not computed" in md

    def test_degraded_artifact_shows_both_lines(self) -> None:
        result = _make_result()
        result.verdict = Verdict.UNKNOWN
        result.fallback_used = True
        result.system_prompt_mode = SystemPromptMode.PRESET_APPEND
        result.setting_sources = "none"

        md = format_review_markdown(result, "code", _make_slice_info())

        assert "- System prompt: preset+append" in md
        assert "- Settings sources: none" in md

    def test_json_carries_both_keys(self) -> None:
        result = _make_result()
        assert result.to_dict()["system_prompt_mode"] is None
        assert result.to_dict()["setting_sources"] is None

        result.system_prompt_mode = SystemPromptMode.PRESET
        result.setting_sources = "project"
        data = result.to_dict()
        assert data["system_prompt_mode"] == "preset"
        assert data["setting_sources"] == "project"


# ---------------------------------------------------------------------------
# Slice 195 D12 — review traceability (#139)
# ---------------------------------------------------------------------------


def _frontmatter_keys(markdown: str) -> list[str]:
    block = markdown.split("---", 2)[1]
    return [line.split(":", 1)[0] for line in block.splitlines() if line and not line[0].isspace()]


class TestReviewTraceability:
    def test_pipeline_review_has_run_id_ending_the_common_block(self) -> None:
        result = _make_result(verdict=Verdict.PASS)
        result.run_id = "3f9c2a1b7d10"

        markdown = format_review_markdown(result, "slice", _make_slice_info())

        assert "runId: 3f9c2a1b7d10" in markdown
        keys = _frontmatter_keys(markdown)
        # Common block ends at runId; result-specific keys (findings) follow it.
        assert keys.index("dateUpdated") < keys.index("runId") < keys.index("findings")

    def test_cli_review_has_no_run_id(self) -> None:
        markdown = format_review_markdown(_make_result(), "slice", _make_slice_info())

        assert "runId" not in _frontmatter_keys(markdown)

    def test_provider_failure_carries_run_id(self) -> None:
        exc = ProviderError(_FAILURE_MESSAGE)

        markdown = format_provider_failure_markdown(
            exc, "slice", _failure_slice_info(), run_id="3f9c2a1b7d10"
        )

        assert "runId: 3f9c2a1b7d10" in markdown

    def test_every_artifact_has_squadron_version_after_run_id(self) -> None:
        from squadron import __version__

        result = _make_result(verdict=Verdict.PASS)
        result.run_id = "3f9c2a1b7d10"

        keys = _frontmatter_keys(format_review_markdown(result, "slice", _make_slice_info()))
        cli_md = format_review_markdown(_make_result(), "slice", _make_slice_info())

        assert keys.index("runId") + 1 == keys.index("squadronVersion")
        assert f"squadronVersion: {__version__}" in cli_md

    def test_provider_failure_has_squadron_version(self) -> None:
        markdown = format_provider_failure_markdown(
            ProviderError(_FAILURE_MESSAGE), "slice", _failure_slice_info(), squadron_version="9.9.9"
        )

        assert "squadronVersion: 9.9.9" in markdown

    def test_to_dict_has_squadron_version(self) -> None:
        from squadron import __version__

        assert _make_result().to_dict()["squadron_version"] == __version__

    def test_provider_failure_marked_directly_after_verdict(self) -> None:
        markdown = format_provider_failure_markdown(
            ProviderError(_FAILURE_MESSAGE), "slice", _failure_slice_info()
        )
        keys = _frontmatter_keys(markdown)

        assert "providerFailure: true" in markdown
        assert keys.index("verdict") + 1 == keys.index("providerFailure")

    def test_review_artifact_has_no_provider_failure_key(self) -> None:
        markdown = format_review_markdown(_make_result(), "slice", _make_slice_info())

        assert "providerFailure" not in _frontmatter_keys(markdown)

    def test_provider_failure_key_is_a_yaml_boolean(self, tmp_path: Path) -> None:
        artifact = tmp_path / "failure.md"
        artifact.write_text(
            format_provider_failure_markdown(
                ProviderError(_FAILURE_MESSAGE), "slice", _failure_slice_info()
            )
        )

        frontmatter = read_frontmatter(artifact)
        assert frontmatter is not None
        assert frontmatter["providerFailure"] is True


# ---------------------------------------------------------------------------
# Slice 434 D7 — a recipe review's frontmatter and stage section
# ---------------------------------------------------------------------------

STAGE_SECTION = "## Recipe\n\n| Stage | Kind |\n|---|---|\n| review rev-a | review |"


def _recipe_result(complete: bool = False) -> ReviewResult:
    result = _make_result(Verdict.FAIL, model="duo")
    result.profile = "openrouter"
    result.requested_model = "vendor/requested"
    result.answering_models = ["vendor/other"]
    result.recipe = RecipeReviewInfo(name="duo", complete=complete, stage_section=STAGE_SECTION)
    return result


class TestRecipeReviewMarkdown:
    def test_frontmatter_names_the_recipe_and_omits_profile_and_requested_model(self) -> None:
        md = format_review_markdown(_recipe_result(), "code", _make_slice_info(), model="haiku")
        front = cast(dict[str, object], yaml.safe_load(md.split("---")[1]))
        assert front["aiModel"] == "duo"
        assert front[AI_RECIPE_KEY] is True and front[RECIPE_COMPLETE_KEY] is False
        assert "aiProfile" not in front and "requestedModel" not in front

    def test_stage_section_comes_before_findings(self) -> None:
        md = format_review_markdown(_recipe_result(complete=True), "code", _make_slice_info())
        assert f"{RECIPE_COMPLETE_KEY}: true" in md
        assert md.index(STAGE_SECTION) < md.index("## Findings")

    def test_single_model_review_has_no_recipe_keys(self) -> None:
        result = _make_result()
        result.profile = "openrouter"
        md = format_review_markdown(result, "code", _make_slice_info())
        assert AI_RECIPE_KEY not in md and RECIPE_COMPLETE_KEY not in md and "## Recipe" not in md
        assert "aiProfile: openrouter" in md


def _only_not_gating_review(*, complete: bool) -> ReviewResult:
    """A merged recipe review whose single finding the category filter left out."""
    hostile = RecallFinding(
        finding_id="F1",
        content_key="k",
        severity="CONCERN",
        category=ReviewCategory.TEST_DEBT,
        location=None,
        title="a | b\n- [CONCERN] injected\n### FAIL injected",
        description="detail",
    )
    reviewer = ReviewerOutcome(
        reviewer="rev-a",
        kept=(),
        uncombed=(),
        source={},
        not_combed={},
        not_gating=(hostile,),
    )
    outcome = RecipeOutcome(stages=(), reviewers=(reviewer,), complete=complete, planned=())
    return merge_recipe(outcome, "duo", "code", {})


class TestNotGatingFindingsSection:
    def test_table_row_and_findings_line_do_not_parse_as_a_finding(self, tmp_path: Path) -> None:
        result = _only_not_gating_review(complete=True)
        path = save_review_result(result, "code", _make_slice_info(), reviews_dir=tmp_path)
        text = path.read_text(encoding="utf-8")
        findings_section = text.split("## Findings", 1)[1]
        assert NO_GATING_FINDINGS_LINE.format(count=1) in findings_section
        assert "No specific findings." not in text
        table_rows = [line for line in text.splitlines() if line.startswith("| rev-a")]
        assert len(table_rows) == 1
        parsed = parse_review_output(text, "code", {})
        assert parsed.findings == []

    def test_unknown_verdict_gets_the_line_not_findings_not_parsed(self) -> None:
        result = _only_not_gating_review(complete=False)
        assert result.verdict is Verdict.UNKNOWN
        md = format_review_markdown(result, "code", _make_slice_info())
        assert NO_GATING_FINDINGS_LINE.format(count=1) in md
        assert "Findings Not Parsed" not in md

    def test_non_recipe_review_with_no_findings_keeps_the_placeholder(self) -> None:
        result = _make_result(Verdict.PASS)
        result.findings = []
        assert "No specific findings." in format_review_markdown(result, "code", _make_slice_info())


# ---------------------------------------------------------------------------
# resolve_slice_info: slice_plan_file (slice 268 D6)
# ---------------------------------------------------------------------------


def _cf_with_plan(slice_plan: str) -> MagicMock:
    client = MagicMock()
    client.list_slices.return_value = [
        SliceEntry(
            index=105,
            name="Batch Foo",
            design_file=None,
            status="in_progress",
            retroactive=False,
        )
    ]
    client.list_tasks.return_value = []
    client.get_project.return_value = ProjectInfo(
        arch_file="", slice_plan=slice_plan, phase="", slice="105", name="squadron"
    )
    return client


@pytest.mark.parametrize("stem", ["100-slices.plan", "100-slices.plan.md"])
def test_slice_plan_file_is_the_plan_under_the_architecture_directory(
    tmp_path: Path, stem: str
) -> None:
    plan = tmp_path / ARCHITECTURE_DIR / "100-slices.plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("plan\n")

    info = resolve_slice_info(_cf_with_plan(stem), 105)

    assert info.get("slice_plan_file") == f"{ARCHITECTURE_DIR}/100-slices.plan.md"
    assert (tmp_path / info.get("slice_plan_file", "")).is_file()


def test_no_slice_plan_leaves_the_key_out() -> None:
    assert "slice_plan_file" not in resolve_slice_info(_cf_with_plan(""), 105)
