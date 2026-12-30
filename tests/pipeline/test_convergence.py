"""The convergence rule, the document size, and the pause record (slice 952)."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.config.keys import DOCUMENT_MAX_LINES_KEY
from squadron.pipeline.convergence import (
    ComparedReview,
    NotConvergingPause,
    compare_reviews,
    document_line_count,
    read_document_max_lines,
    severity_counts,
)
from squadron.pipeline.loop_config import LoopCondition
from squadron.pipeline.models import ActionResult
from squadron.review.models import Verdict
from tests.pipeline.convergence_support import counted_review

ACCEPT = LoopCondition.REVIEW_CONCERNS_OR_BETTER


def _counts(fail: int = 0, concern: int = 0, note: int = 0, passed: int = 0) -> dict[str, int]:
    return {"fail": fail, "concern": concern, "note": note, "pass": passed}


def _compare(
    earlier: ActionResult | None,
    later: ActionResult | None,
    accept: LoopCondition = ACCEPT,
) -> tuple[ComparedReview, ComparedReview] | None:
    return compare_reviews(earlier, later, accept)


def _warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING]


def test_severity_counts_orders_keys() -> None:
    counts = severity_counts(counted_review(1, 2, 0, 3).findings)

    assert list(counts) == ["fail", "concern", "note", "pass"]
    assert counts == _counts(1, 2, 0, 3)


_UNCOUNTABLE = ["not a finding", {"severity": "blocker"}]


@pytest.mark.parametrize("finding", _UNCOUNTABLE)
def test_severity_counts_rejects_what_it_cannot_count(finding: object) -> None:
    with pytest.raises(ValueError):
        severity_counts([finding])


@pytest.mark.parametrize("finding", _UNCOUNTABLE)
def test_a_review_with_an_uncountable_finding_cannot_be_compared(
    finding: object, caplog: pytest.LogCaptureFixture
) -> None:
    later = counted_review(2, 8)
    later.findings.append(finding)

    assert _compare(counted_review(2, 8), later) is None

    [warning] = _warnings(caplog)
    assert "cannot be compared" in warning


def test_more_concerns_and_the_same_fails_is_not_converging() -> None:
    pair = _compare(counted_review(2, 8, 15, 2), counted_review(2, 10, 11, 1))

    assert pair == (
        ComparedReview("FAIL", _counts(2, 8, 15, 2)),
        ComparedReview("FAIL", _counts(2, 10, 11, 1)),
    )


def test_equal_counts_are_not_converging() -> None:
    assert _compare(counted_review(2, 8), counted_review(2, 8)) is not None


@pytest.mark.parametrize(
    ("earlier", "later"),
    [
        pytest.param((3, 1), (2, 6), id="fail drops, total rises"),
        pytest.param((1, 8), (2, 3), id="fail rises, total drops"),
        pytest.param((2, 8, 1), (1, 5, 9), id="note rises, fail and concern drop"),
    ],
)
def test_a_round_that_lowers_either_number_is_converging(
    earlier: tuple[int, ...], later: tuple[int, ...]
) -> None:
    assert _compare(counted_review(*earlier), counted_review(*later)) is None


def test_one_review_is_not_compared() -> None:
    assert _compare(None, counted_review(2, 8)) is None
    assert _compare(counted_review(2, 8), None) is None


def test_reviews_of_different_files_are_not_compared() -> None:
    earlier = counted_review(2, 8, input_file="docs/design.md")
    later = counted_review(2, 10, input_file="docs/tasks.md")

    assert _compare(earlier, later) is None


def test_an_accepted_later_review_is_not_a_pause(caplog: pytest.LogCaptureFixture) -> None:
    later = counted_review(0, 10, verdict=Verdict.CONCERNS)

    assert _compare(counted_review(0, 8), later) is None
    assert _warnings(caplog) == []


@pytest.mark.parametrize(
    ("earlier", "later", "reason"),
    [
        pytest.param(counted_review(2, 8), counted_review(0, 0, 3), "no FAIL or CONCERN", id="later"),
        pytest.param(counted_review(), counted_review(2, 8), "no FAIL or CONCERN", id="earlier"),
    ],
)
def test_a_short_review_with_no_blocking_finding_cannot_be_compared(
    earlier: ActionResult,
    later: ActionResult,
    reason: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    assert _compare(earlier, later) is None

    [warning] = _warnings(caplog)
    assert reason in warning


def test_a_review_with_no_verdict_cannot_be_compared(caplog: pytest.LogCaptureFixture) -> None:
    later = counted_review(2, 8)
    later.verdict = None

    assert _compare(counted_review(2, 8), later) is None

    [warning] = _warnings(caplog)
    assert "no verdict" in warning


def test_a_document_with_frontmatter_counts_its_body_only(tmp_path: Path) -> None:
    (tmp_path / "d.md").write_text("---\na: 1\nb: 2\n---\n" + "line\n" * 300, encoding="utf-8")

    assert document_line_count("d.md", str(tmp_path)) == 300


def test_a_document_without_frontmatter_counts_every_line(tmp_path: Path) -> None:
    (tmp_path / "d.md").write_text("# Title\n\nbody\n", encoding="utf-8")

    assert document_line_count("d.md", str(tmp_path)) == 3


@pytest.mark.parametrize("path", ["missing.md", "a-directory", "latin.md"])
def test_an_unreadable_document_has_no_line_count(
    path: str, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    (tmp_path / "a-directory").mkdir()
    (tmp_path / "latin.md").write_bytes(b"caf\xe9\n")

    assert document_line_count(path, str(tmp_path)) is None

    [warning] = _warnings(caplog)
    assert path in warning


@pytest.mark.parametrize(
    ("document_lines", "max_lines", "advised"),
    [(301, 300, True), (300, 300, False), (None, 300, False), (301, None, False)],
)
def test_split_is_advised_only_over_a_set_limit(
    document_lines: int | None, max_lines: int | None, advised: bool
) -> None:
    review = ComparedReview("FAIL", _counts(2, 8))
    pause = NotConvergingPause(
        review_file=None,
        resume_round=2,
        verdict="FAIL",
        compared_reviews=(review, review),
        document_path="d.md",
        document_lines=document_lines,
        max_lines=max_lines,
    )

    assert pause.split_advised is advised


def test_an_unset_limit_reads_as_none(patch_config_paths: dict[str, Path], project_dir: Path) -> None:
    assert read_document_max_lines(str(project_dir)) is None


@pytest.mark.parametrize("value", [0, -5])
def test_a_limit_that_is_not_positive_is_rejected_naming_the_key(
    value: int, patch_config_paths: dict[str, Path], project_dir: Path
) -> None:
    patch_config_paths["project"].write_text(
        f'"{DOCUMENT_MAX_LINES_KEY}" = {value}\n', encoding="utf-8"
    )

    with pytest.raises(ValueError, match=DOCUMENT_MAX_LINES_KEY):
        read_document_max_lines(str(project_dir))


def test_the_limit_is_read_from_the_runs_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_dir, process_dir = tmp_path / "run", tmp_path / "process"
    run_dir.mkdir()
    process_dir.mkdir()
    (run_dir / ".squadron.toml").write_text(f'"{DOCUMENT_MAX_LINES_KEY}" = 12\n', encoding="utf-8")
    monkeypatch.chdir(process_dir)

    with patch("squadron.config.manager.user_config_path", return_value=tmp_path / "none.toml"):
        assert read_document_max_lines(str(run_dir)) == 12
