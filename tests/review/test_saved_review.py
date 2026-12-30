"""Reading a saved review file (slice 483 D7)."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest

from squadron.documents.frontmatter import read_frontmatter, update_frontmatter
from squadron.documents.schema import DocType
from squadron.providers.errors import ProviderError
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict
from squadron.review.persistence import (
    REVIEWS_DIR,
    SliceInfo,
    save_provider_failure,
    save_review_result,
)
from squadron.review.saved_review import PM_ACCEPTED_KEY, SavedReviewError, read_saved_review

_ROOT = Path(__file__).parents[2]
_SECRET = "hunter2"


def _slice_info() -> SliceInfo:
    return SliceInfo(
        index=1,
        name="demo",
        slice_name="demo",
        design_file="project-documents/user/slices/1-slice.demo.md",
        task_files=[],
        arch_file="",
        project="demo",
    )


def _saved(directory: Path, *findings: ReviewFinding, reviewed_tree: str | None = None) -> Path:
    result = ReviewResult(
        verdict=Verdict.CONCERNS if findings else Verdict.PASS,
        findings=list(findings),
        raw_output="the raw review",
        template_name="code",
        input_files={},
        timestamp=datetime(2026, 1, 2),
        model="some-model",
    )
    return save_review_result(
        result, "code", _slice_info(), reviews_dir=directory, reviewed_tree=reviewed_tree
    )


def test_a_saved_review(tmp_path: Path) -> None:
    path = _saved(
        tmp_path,
        ReviewFinding(
            Severity.CONCERN, 'A "quoted": title', "why", location="app.py:3", category="bug"
        ),
        ReviewFinding(Severity.NOTE, "No place", "why", category="style"),
    )

    review = read_saved_review(path)

    front = read_frontmatter(path)
    assert front is not None
    assert (review["review_file"], review["review_type"]) == (str(path), "code")
    assert (review["verdict"], review["model"]) == ("CONCERNS", "some-model")
    assert review["source_document"] == "project-documents/user/slices/1-slice.demo.md"
    assert review["date"] == str(front["dateCreated"])
    assert (review["run_id"], review["outcomes_error"]) == (None, None)
    assert (review["provider_failure"], review["text_truncated"]) == (False, False)
    first, second = review["findings"]
    assert (first["id"], first["severity"], first["category"]) == ("F001", "concern", "bug")
    assert (first["summary"], first["location"]) == ('A "quoted": title', "app.py:3")
    assert (second["location"], second["outcome"]) == (None, None)
    assert review["text"].startswith("# Review")
    assert path.read_text(encoding="utf-8").endswith(review["text"])
    json.dumps(review)


def test_a_review_without_findings(tmp_path: Path) -> None:
    review = read_saved_review(_saved(tmp_path))
    assert (review["verdict"], review["findings"]) == ("PASS", [])
    assert (review["reviewed_tree"], review["pm_accepted"]) == (None, None)


def test_the_reviewed_tree_and_the_acceptance(tmp_path: Path) -> None:
    tree = "4f2a9c1" + "0" * 33
    path = _saved(tmp_path, reviewed_tree=tree)
    # The stamp is written as a bare number, which YAML reads as an int.
    update_frontmatter(path, {PM_ACCEPTED_KEY: 20261201}, today="20261201")
    assert f"{PM_ACCEPTED_KEY}: 20261201\n" in path.read_text(encoding="utf-8")

    review = read_saved_review(path)

    assert (review["reviewed_tree"], review["pm_accepted"]) == (tree, "20261201")


def test_a_provider_failure(tmp_path: Path) -> None:
    path = save_provider_failure(
        ProviderError("the model stopped"), "code", _slice_info(), run_id="run-1", cwd=str(tmp_path)
    )
    assert path is not None
    review = read_saved_review(path)
    assert (review["provider_failure"], review["verdict"]) == (True, "UNKNOWN")
    assert (review["findings"], review["run_id"]) == ([], "run-1")
    assert "the model stopped" in review["text"]


@pytest.mark.parametrize(
    "content",
    [
        f"API_KEY={_SECRET}\n".encode(),
        f"---\ndocType: slice-design\nnote: {_SECRET}\n---\n{_SECRET}\n".encode(),
        f"---\ndocType: review\nfindings: [{_SECRET}]\n---\n".encode(),
        f"---\ndocType: [review\n{_SECRET}\n---\n".encode(),
        b"---\ndocType: review\n---\n\xff" + _SECRET.encode(),
    ],
    ids=["env", "design", "findings", "yaml", "bytes"],
)
def test_another_file_is_refused_without_its_content(tmp_path: Path, content: bytes) -> None:
    path = tmp_path / ".env"
    path.write_bytes(content)
    with pytest.raises(SavedReviewError) as caught:
        read_saved_review(path)
    assert str(path) in str(caught.value)
    assert _SECRET not in str(caught.value)


@pytest.mark.parametrize("name", ["", "missing.md"], ids=["directory", "missing"])
def test_no_file_is_refused(tmp_path: Path, name: str) -> None:
    with pytest.raises(SavedReviewError, match="not an existing file"):
        read_saved_review(tmp_path / name)


def test_every_review_of_this_project_reads() -> None:
    paths = [
        path
        for path in (_ROOT / REVIEWS_DIR).glob("*.md")
        if (read_frontmatter(path) or {}).get("docType") == DocType.REVIEW
    ]
    assert paths
    for path in paths:
        assert read_saved_review(path)["review_file"] == str(path)
