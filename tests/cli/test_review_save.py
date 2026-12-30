"""Tests for review file auto-save functionality."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.review.models import (
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
)
from squadron.review.persistence import (
    SliceInfo,
    format_review_markdown,
    save_review_result,
)
from squadron.review.saved_review import read_saved_review
from squadron.review.templates import ReviewTemplate
from tests.conftest import run_test_git


def _make_result(
    verdict: Verdict = Verdict.CONCERNS,
) -> ReviewResult:
    """Create a sample ReviewResult for testing."""
    return ReviewResult(
        verdict=verdict,
        findings=[
            ReviewFinding(
                severity=Severity.CONCERN,
                title="Test concern",
                description="A test finding.",
                file_ref="src/foo.py:10",
            ),
            ReviewFinding(
                severity=Severity.PASS,
                title="Looks good",
                description=None,
                file_ref=None,
            ),
        ],
        raw_output="raw review text",
        template_name="arch",
        input_files={"input": "slice.md", "against": "arch.md"},
        timestamp=datetime(2026, 3, 21, 12, 0, 0),
        model="opus",
    )


SLICE_INFO: SliceInfo = {
    "index": 118,
    "name": "Composed Workflows",
    "slice_name": "composed-workflows",
    "design_file": ("project-documents/user/slices/118-slice.composed-workflows.md"),
    "task_files": ["118-tasks.composed-workflows.md"],
    "arch_file": ("project-documents/user/architecture/100-arch.orchestration-v2.md"),
    "project": "squadron",
}


def testformat_review_markdown_has_frontmatter() -> None:
    """Markdown output includes YAML frontmatter with correct fields."""
    result = _make_result()
    md = format_review_markdown(result, "arch", SLICE_INFO)
    assert "---" in md
    assert "docType: review" in md
    assert "reviewType: arch" in md
    assert "slice: composed-workflows" in md
    assert "project: squadron" in md
    assert "verdict: CONCERNS" in md
    assert "dateCreated: 20260321" in md


def testformat_review_markdown_has_findings() -> None:
    """Markdown output includes findings with severity badges."""
    result = _make_result()
    md = format_review_markdown(result, "arch", SLICE_INFO)
    assert "### [CONCERN] Test concern" in md
    assert "A test finding." in md
    assert "### [PASS] Looks good" in md


def testsave_review_result_writes_markdown(tmp_path: Path) -> None:
    """Saves a markdown review file with correct name."""
    result = _make_result()
    path = save_review_result(result, "arch", SLICE_INFO, reviews_dir=tmp_path)
    assert path.exists()
    assert path.name == "118-review.arch.composed-workflows.md"
    content = path.read_text()
    assert "docType: review" in content
    assert "verdict: CONCERNS" in content


def testsave_review_result_writes_json(tmp_path: Path) -> None:
    """Saves a JSON review file when as_json=True."""
    result = _make_result()
    path = save_review_result(result, "arch", SLICE_INFO, as_json=True, reviews_dir=tmp_path)
    assert path.exists()
    assert path.name == "118-review.arch.composed-workflows.json"
    data = json.loads(path.read_text())
    assert data["verdict"] == "CONCERNS"
    assert len(data["findings"]) == 2


def testsave_review_result_json_honors_verdict_override(tmp_path: Path) -> None:
    """Slice 303 F004: a judge review persisted as JSON must show the
    threshold-derived verdict_override, not the raw (always-UNKNOWN for
    judge templates) ReviewResult.verdict."""
    result = _make_result(verdict=Verdict.UNKNOWN)
    path = save_review_result(
        result, "arch", SLICE_INFO, as_json=True, reviews_dir=tmp_path, verdict_override="PASS"
    )
    data = json.loads(path.read_text())
    assert data["verdict"] == "PASS"


def testsave_review_result_overwrites_existing(tmp_path: Path) -> None:
    """Re-saving overwrites the existing file."""
    existing = tmp_path / "118-review.arch.composed-workflows.md"
    existing.write_text("old content")

    result = _make_result(verdict=Verdict.PASS)
    save_review_result(result, "arch", SLICE_INFO, reviews_dir=tmp_path)

    content = existing.read_text()
    assert "old content" not in content
    assert "verdict: PASS" in content


def testsave_review_result_creates_directory(tmp_path: Path) -> None:
    """Creates the reviews directory if it doesn't exist."""
    reviews_dir = tmp_path / "nested" / "reviews"
    assert not reviews_dir.exists()

    result = _make_result()
    path = save_review_result(result, "arch", SLICE_INFO, reviews_dir=reviews_dir)

    assert reviews_dir.exists()
    assert path.exists()


# ---------------------------------------------------------------------------
# Slice 195 D12 (#139): stdout stays pure JSON under --output json
# ---------------------------------------------------------------------------


def test_saved_line_goes_to_stderr_under_json_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from squadron.cli.commands.review import _display_json, _save_and_report
    from squadron.review.save_target import SliceTarget

    monkeypatch.chdir(tmp_path)
    result = _make_result()

    _display_json(result)
    saved = _save_and_report(
        result, "slice", SliceTarget(SLICE_INFO, cwd=str(tmp_path)), json_stdout=True
    )

    captured = capsys.readouterr()
    assert saved is True
    assert json.loads(captured.out)["verdict"] == "CONCERNS"
    assert "Saved review to" in captured.err


def test_saved_line_stays_on_stdout_otherwise(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from squadron.cli.commands.review import _save_and_report
    from squadron.review.save_target import SliceTarget

    monkeypatch.chdir(tmp_path)

    _save_and_report(_make_result(), "slice", SliceTarget(SLICE_INFO, cwd=str(tmp_path)))

    assert "Saved review to" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Slice 204 D1: a review of the whole slice records the tree the reviewer was sent
# ---------------------------------------------------------------------------


@pytest.fixture
def slice_repo(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Slice 118's branch, checked out, with a reviewer that edits a file while it runs."""
    run_test_git(temp_git_repo, "checkout", "-q", "-b", "118-slice.composed-workflows")
    for name in ("first.py", "second.py"):
        (temp_git_repo / name).write_text("value = 1\n")
        run_test_git(temp_git_repo, "add", "-A")
        run_test_git(temp_git_repo, "commit", "-q", "-m", f"add {name}")

    async def reviewer(*_args: object, **_kwargs: object) -> ReviewResult:
        (temp_git_repo / "second.py").write_text("value = 'changed during the review'\n")
        return _make_result()

    module = "squadron.cli.commands.review"
    monkeypatch.setattr(f"{module}.run_review_with_profile", reviewer)
    monkeypatch.setattr(f"{module}._resolve_slice_number", lambda _number: SLICE_INFO)
    monkeypatch.setattr("squadron.review.git_utils.resolve_diff_base", lambda *_a, **_k: "main")
    monkeypatch.chdir(temp_git_repo)
    return temp_git_repo


def _review_code(cli_runner: CliRunner, tmp_path: Path, *options: str) -> str | None:
    """Run ``sq review code 118`` and return the saved file's reviewed tree."""
    done = cli_runner.invoke(
        app, ["review", "code", "118", "--no-rules", "--model", "sonnet", *options]
    )
    saved = tmp_path / "cli-reviews" / "118-review.code.composed-workflows.md"
    assert saved.exists(), done.output
    return read_saved_review(saved)["reviewed_tree"]


def test_a_slice_review_records_the_tree_its_range_ended_at(
    cli_runner: CliRunner, tmp_path: Path, slice_repo: Path
) -> None:
    before = run_test_git(slice_repo, "rev-parse", "HEAD^{tree}").strip()

    assert _review_code(cli_runner, tmp_path) == before


def test_a_slice_review_of_uncommitted_work_records_that_work(
    cli_runner: CliRunner, tmp_path: Path, slice_repo: Path
) -> None:
    (slice_repo / "first.py").write_text("value = 2\n")

    tree = _review_code(cli_runner, tmp_path)

    assert run_test_git(slice_repo, "show", f"{tree}:first.py") == "value = 2\n"
    assert run_test_git(slice_repo, "show", f"{tree}:second.py") == "value = 1\n"


@pytest.mark.parametrize("options", [("--diff", "HEAD~1"), ("--commit", "HEAD"), ("--files", "*.py")])
def test_a_review_of_part_of_a_slice_records_no_tree(
    cli_runner: CliRunner, tmp_path: Path, slice_repo: Path, options: tuple[str, str]
) -> None:
    assert _review_code(cli_runner, tmp_path, *options) is None


@pytest.mark.parametrize("changed", [True, False])
def test_a_repeated_slice_review_shows_a_hidden_file_that_changed(
    cli_runner: CliRunner,
    tmp_path: Path,
    slice_repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    changed: bool,
) -> None:
    config = slice_repo / "settings.toml"
    config.write_text("a = 1\n")
    run_test_git(slice_repo, "add", "-A")
    run_test_git(slice_repo, "commit", "-q", "-m", "add settings")
    tree = run_test_git(slice_repo, "rev-parse", "HEAD^{tree}").strip()
    reviews = slice_repo / "project-documents" / "user" / "reviews"
    save_review_result(_make_result(), "code", SLICE_INFO, reviews_dir=reviews, reviewed_tree=tree)
    if changed:
        config.write_text("a = 2\n")
    excluded: list[object] = []

    async def reviewer(template: ReviewTemplate, *_args: object, **_kwargs: object) -> ReviewResult:
        excluded.append(template.diff_exclude_patterns)
        return _make_result()

    monkeypatch.setattr("squadron.cli.commands.review.run_review_with_profile", reviewer)
    _review_code(cli_runner, tmp_path)

    [patterns] = excluded
    assert isinstance(patterns, list)
    assert ("*.toml" in patterns) is not changed


def test_a_tree_git_cannot_give_is_left_out_with_a_warning(
    cli_runner: CliRunner,
    tmp_path: Path,
    slice_repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.setattr("squadron.cli.commands.review.range_end_tree", lambda *_args: None)

    with caplog.at_level(logging.WARNING, logger="squadron.cli.commands.review"):
        assert _review_code(cli_runner, tmp_path) is None

    warnings = [r for r in caplog.records if "the review is saved without reviewedTree" in r.message]
    assert [(r.levelname, r.name) for r in warnings] == [("WARNING", "squadron.cli.commands.review")]
