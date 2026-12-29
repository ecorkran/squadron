"""Read a saved Markdown review into the document ``sq review show --json`` prints (483 D7).

Only a file whose frontmatter says that it is a review is read, so a caller that hands
over any path cannot use this to read other files. No error holds content of the file.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import TypedDict, cast

from squadron.documents.frontmatter import parse_frontmatter, split_document
from squadron.documents.schema import DocType
from squadron.review.frontmatter_usage import frontmatter_text
from squadron.review.models import Verdict
from squadron.review.persistence import REVIEWED_TREE_FIELD, REVIEWS_DIR, SliceInfo
from squadron.review.template_inputs import review_artifact_stems
from squadron.review.templates import BuiltinReviewTemplate

#: The Project Manager accepted this review with the verdict it has; the value is the date.
#: Context Forge reads the key too.
PM_ACCEPTED_KEY = "pmAccepted"

#: The document's keys that hold text written by a model.
UNTRUSTED_TEXT_KEYS = ("findings", "text")


class SavedFinding(TypedDict):
    id: str | None
    severity: str | None
    category: str | None
    summary: str | None
    location: str | None
    #: The finding's entry in the file's newest outcome record.
    outcome: dict[str, object] | None


class SavedReview(TypedDict):
    review_file: str
    review_type: str | None
    verdict: str | None
    model: str | None
    source_document: str | None
    reviewed_sha: str | None
    #: The git tree a whole-slice code review read.
    reviewed_tree: str | None
    pm_accepted: str | None
    run_id: str | None
    date: str | None
    #: The file records a failed provider call and not a review.
    provider_failure: bool
    findings: list[SavedFinding]
    text: str
    text_truncated: bool
    outcomes_error: str | None
    untrusted_text: list[str]


class SavedReviewError(Exception):
    """The file is missing, cannot be read, or is not a saved Markdown review."""


def code_review_path(info: SliceInfo, cwd: str) -> Path:
    """Where a slice's code review is saved, whether or not the file exists."""
    [stem] = review_artifact_stems(BuiltinReviewTemplate.CODE, info, cwd)  # a code review has one part
    return Path(cwd) / REVIEWS_DIR / f"{stem}.md"


def read_saved_review(path: Path) -> SavedReview:
    """The review in *path*, without outcomes: ``outcome`` and ``outcomes_error`` are ``None``.

    Raises:
        SavedReviewError: as its docstring says. The message names *path*.
    """
    text = _file_text(path)
    split = split_document(text)
    front = parse_frontmatter(text)
    if split is None or front is None or front.get("docType") != DocType.REVIEW:
        raise SavedReviewError(f"{path} is not a saved Markdown review")
    return SavedReview(
        review_file=os.path.abspath(path),
        review_type=frontmatter_text(front, "reviewType"),
        verdict=frontmatter_text(front, "verdict"),
        model=frontmatter_text(front, "aiModel"),
        source_document=frontmatter_text(front, "sourceDocument"),
        reviewed_sha=frontmatter_text(front, "reviewedSha"),
        reviewed_tree=frontmatter_text(front, REVIEWED_TREE_FIELD),
        pm_accepted=frontmatter_text(front, PM_ACCEPTED_KEY),
        run_id=frontmatter_text(front, "runId"),
        date=frontmatter_text(front, "dateCreated"),
        provider_failure=front.get("providerFailure") is True,
        findings=_findings(path, front.get("findings")),
        text=split[2].lstrip("\r\n"),
        text_truncated=False,
        outcomes_error=None,
        untrusted_text=list(UNTRUSTED_TEXT_KEYS),
    )


def vouched_tree(review: SavedReview) -> str | None:
    """The tree ``review`` vouches for, or ``None``.

    A review with no usable verdict read nothing anyone can rely on, unless the Project
    Manager accepted it.
    """
    if review["verdict"] == Verdict.UNKNOWN and review["pm_accepted"] is None:
        return None
    return review["reviewed_tree"]


def _file_text(path: Path) -> str:
    # Reading a pipe or a device could hang, so only a regular file is opened.
    if not path.is_file():
        raise SavedReviewError(f"{path} is not an existing file")
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SavedReviewError(f"{path} cannot be read: {exc.strerror}") from exc
    except UnicodeDecodeError:
        # The error's text holds bytes of the file.
        raise SavedReviewError(f"{path} is not UTF-8 text") from None


def _findings(path: Path, value: object) -> list[SavedFinding]:
    if value is None:
        return []
    entries = cast("list[object]", value) if isinstance(value, list) else [value]
    if not all(isinstance(entry, dict) for entry in entries):
        raise SavedReviewError(f"{path} has a 'findings' entry that is not a mapping")
    return [_finding(cast("dict[str, object]", entry)) for entry in entries]


def _finding(entry: dict[str, object]) -> SavedFinding:
    return SavedFinding(
        id=frontmatter_text(entry, "id"),
        severity=frontmatter_text(entry, "severity"),
        category=frontmatter_text(entry, "category"),
        summary=frontmatter_text(entry, "summary"),
        location=frontmatter_text(entry, "location"),
        outcome=None,
    )
