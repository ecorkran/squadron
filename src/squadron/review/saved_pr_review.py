"""Load a saved PR review and leave findings out of it (387 D14).

``sq review pr --json`` saves the review; ``--from`` posts it later, after an operator or a
judge has had a look. The file is only read here, so it stays the record of what the
reviewer found. No ``codehost`` import: the PR's fields are returned as read, and the
caller formats the PR key.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from pydantic import BaseModel, ValidationError, field_validator

from squadron.review.finding_sort import FindingSort, SortAnswer
from squadron.review.models import Severity, StructuredFinding, Verdict
from squadron.review.parsers import merged_verdict_from_severities
from squadron.review.postable_review import PostableReview, coverage_as_structured

#: Appended to every load failure: the one remedy for a file that lacks what is read.
SAVE_HINT = "Save the review with `sq review pr --json` from this version on."


class SavedReviewError(ValueError):
    """A saved review that cannot be read as one. The message says what and how to fix it."""


class _SavedPr(BaseModel):
    host: str
    owner: str
    repository: str
    number: int
    url: str


class _SavedFinding(BaseModel):
    id: str
    severity: str
    category: str
    summary: str
    description: str = ""
    location: str | None = None
    location_verified: bool | None = None
    raw_category: str | None = None
    conflicts_with: str | None = None

    @field_validator("severity")
    @classmethod
    def _known_severity(cls, value: str) -> str:
        """A severity the post step cannot rank would break ``--drop``'s verdict later."""
        Severity(value.upper())
        return value


class _SavedCoverage(BaseModel):
    summary: str
    description: str


class _SavedFile(BaseModel):
    pr: _SavedPr
    reviewed_sha: str
    model: str | None = None
    verdict: Verdict
    structured_findings: list[_SavedFinding]
    #: Absent in a file saved before 389: whether that review was whole is not known.
    complete: bool | None = None
    #: Absent in a file saved before #478.
    coverage_findings: list[_SavedCoverage] = []

    @field_validator("reviewed_sha")
    @classmethod
    def _non_empty_sha(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("reviewed_sha is empty")
        return value


@dataclass(frozen=True)
class SavedPrReview:
    """A loaded file: the pull request it names (as read) and the review to post."""

    host: str
    owner: str
    repository: str
    number: int
    url: str
    review: PostableReview


def _invalid_keys(error: ValidationError) -> str:
    """The dotted key of each problem, once each, in the order Pydantic found them."""
    keys: list[str] = []
    for entry in error.errors():
        key = ".".join(str(part) for part in entry["loc"])
        if key not in keys:
            keys.append(key)
    return ", ".join(keys)


def _read_json(path: Path) -> object:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SavedReviewError(f"cannot read {path}: {exc.strerror or exc}") from exc
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise SavedReviewError(f"{path} is not JSON ({exc.msg}). {SAVE_HINT}") from exc


def load(path: Path) -> SavedPrReview:
    """Read ``path`` as a saved PR review, or raise ``SavedReviewError`` naming what is wrong."""
    raw = _read_json(path)
    try:
        saved = _SavedFile.model_validate(raw)
    except ValidationError as exc:
        raise SavedReviewError(
            f"{path} has missing or invalid keys: {_invalid_keys(exc)}. {SAVE_HINT}"
        ) from exc
    findings = [
        StructuredFinding(
            id=item.id,
            severity=item.severity,
            category=item.category,
            summary=item.summary,
            description=item.description,
            location=item.location,
            location_verified=item.location_verified,
            raw_category=item.raw_category,
            conflicts_with=item.conflicts_with,
        )
        for item in saved.structured_findings
    ]
    review = PostableReview(
        reviewed_sha=saved.reviewed_sha,
        model=saved.model,
        verdict=saved.verdict,
        findings=findings,
        total_findings=len(findings),
        complete=saved.complete,
        coverage=coverage_as_structured(
            ((item.summary, item.description) for item in saved.coverage_findings),
            after=len(findings),
        ),
    )
    pr = saved.pr
    return SavedPrReview(pr.host, pr.owner, pr.repository, pr.number, pr.url, review)


def drop_findings(review: PostableReview, ids: Iterable[str]) -> PostableReview:
    """``review`` without the findings whose ids are ``ids``.

    An id the review does not have raises ``SavedReviewError`` naming it. Kept findings keep
    their ids. With at least one dropped, the verdict is the most-severe-wins rule over what
    is left, and neither an incomplete review (#424) nor one that read too little (#478) is
    PASS; with none, the saved verdict stands. ``total_findings`` still counts the dropped
    ones, so the summary can say how many of how many it posts.
    """
    wanted: Sequence[str] = list(ids)
    known = {finding.id for finding in review.findings}
    unknown = [finding_id for finding_id in wanted if finding_id not in known]
    if unknown:
        raise SavedReviewError(f"--drop names no such finding: {', '.join(unknown)}")
    if not wanted:
        return review
    kept = [finding for finding in review.findings if finding.id not in set(wanted)]
    return _settled(review, kept, (finding.level for finding in kept))


def apply_sort(review: PostableReview, sort: FindingSort) -> PostableReview:
    """``review`` with *sort* attached, its ``DROP`` findings left out and its verdict set (390 D5).

    A Block is ``FAIL`` whatever severity the reviewer gave; no other sorted finding counts.
    A finding that was not sent (a note, squadron's coverage finding) counts as the reviewer
    left it. A sort with no decisions returns ``review`` itself.
    """
    if not sort.decisions:
        return review
    kept: list[StructuredFinding] = []
    counted: list[Severity] = []
    for finding in review.findings:
        decision = sort.decisions.get(finding.id)
        if decision is None:
            counted.append(finding.level)
        elif decision.answer is SortAnswer.DROP:
            continue
        elif decision.answer is SortAnswer.BLOCK:
            counted.append(Severity.FAIL)
        kept.append(finding)
    return replace(_settled(review, kept, counted), sort=sort)


def _settled(
    review: PostableReview, kept: list[StructuredFinding], severities: Iterable[Severity]
) -> PostableReview:
    """``review`` with the findings *kept* and the verdict of *severities*: most severe wins.

    An incomplete review is never PASS (#424). One that read too little is not either: its
    coverage findings, held back until now, are then what is left to say (#478).
    """
    # ``None`` is a file saved before 389, which does not say; it keeps the plain rule.
    complete = review.complete is not False
    verdict = merged_verdict_from_severities(severities, complete=complete)
    if verdict is not Verdict.PASS or not review.coverage:
        return replace(review, verdict=verdict, findings=kept)
    return replace(
        review,
        verdict=merged_verdict_from_severities((f.level for f in review.coverage), complete=complete),
        findings=[*review.coverage, *kept],
        total_findings=review.total_findings + len(review.coverage),
        coverage=(),
    )
