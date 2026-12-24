"""The answer squadron asks ``/code-review`` for, and what it becomes (slice 957 D3, D8).

Pydantic models validate the answer; the JSON schema sent with the command is generated
from them. ``to_review_findings`` maps each finding onto squadron's vocabulary.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from squadron.core.finding_categories import ReviewCategory
from squadron.review.cited_paths import UNVERIFIED_LOCATION
from squadron.review.command_review.request import (
    COMMAND_FLAGS,
    EARLIER_FINDINGS_INSTRUCTION,
    LAST_SENTENCE,
    LATER_ROUND_INSTRUCTION,
    REVIEWED_CONFIG_PATTERNS,
    RULING_INSTRUCTION,
)
from squadron.review.models import ReviewFinding, Severity


class CommandSeverity(StrEnum):
    """The severities the command itself defines."""

    IMPORTANT = "important"
    NIT = "nit"
    PRE_EXISTING = "pre_existing"


#: The one severity table (D3). ``pre_existing`` gates as a CONCERN, so 954's line ranges
#: place it and the reviewer's word is not used.
SEVERITIES: dict[CommandSeverity, Severity] = {
    CommandSeverity.IMPORTANT: Severity.CONCERN,
    CommandSeverity.PRE_EXISTING: Severity.CONCERN,
    CommandSeverity.NIT: Severity.NOTE,
}


class CommandFinding(BaseModel):
    """One finding of the command's answer."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    file: str
    line: int | None
    summary: str = Field(min_length=1)
    failure_scenario: str
    severity: CommandSeverity
    category: ReviewCategory


class CommandAnswer(BaseModel):
    """The command's whole answer."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    diff_read: bool = Field(description="true only when the diff of the review target was read")
    findings: list[CommandFinding]


def answer_schema() -> dict[str, Any]:
    """The JSON schema sent as the command's output format.

    Class docstrings are left out: they are notes for this repository, and an edit to one
    would change what the reviewer is sent and ``additions_hash``.
    """
    schema = CommandAnswer.model_json_schema()
    for model in (schema, *schema["$defs"].values()):
        model.pop("description", None)
    return schema


def additions_hash() -> str:
    """sha256 over what squadron adds to the command: schema, flags, fixed sentences (D8).

    It stands in a command stage's identity where another stage has its template's hash.
    """
    content = {
        "schema": answer_schema(),
        "flags": list(COMMAND_FLAGS),
        "reviewed_config_patterns": sorted(REVIEWED_CONFIG_PATTERNS),
        "sentences": [
            LATER_ROUND_INSTRUCTION,
            EARLIER_FINDINGS_INSTRUCTION,
            RULING_INSTRUCTION,
            LAST_SENTENCE,
        ],
    }
    canonical = json.dumps(content, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


# "[important] Text", "[nit]: Text": a tag the command often writes before the summary.
_SEVERITY_TAG_RE = re.compile(
    rf"^\s*\[(?:{'|'.join(s.value.replace('_', '[-_ ]?') for s in CommandSeverity)})\]\s*:?\s*",
    re.IGNORECASE,
)
#: Abbreviations that stand before more of the same sentence, so their period does not end it.
_ABBREVIATIONS = ("e.g.", "i.e.", "vs.", "cf.")
# A sentence ends at punctuation followed by space, so "a.py" and "v1.2" do not end one.
_SENTENCE_END_RE = re.compile(
    rf"(?<=[.!?]){''.join(rf'(?<!\b{re.escape(a)})' for a in _ABBREVIATIONS)}\s+",
    re.IGNORECASE,
)


def _title(summary: str) -> str:
    """The summary's first sentence, on one line, without a leading severity tag."""
    untagged = _SEVERITY_TAG_RE.sub("", summary).strip() or summary.strip()
    return " ".join(_SENTENCE_END_RE.split(untagged, maxsplit=1)[0].split())


def _location(finding: CommandFinding, root: Path) -> str:
    """``file:line``, or ``file`` when no line is given; relative to *root* when inside it."""
    cited = finding.file.strip()
    if not cited:
        return UNVERIFIED_LOCATION
    path = Path(cited)
    if path.is_absolute():
        # Both resolved: on macOS a checkout under /tmp is reported as /private/tmp.
        resolved, real_root = path.resolve(), root.resolve()
        if resolved.is_relative_to(real_root):
            path = resolved.relative_to(real_root)
    location = path.as_posix()  # drops a leading "./"
    if finding.line is None or finding.line < 1:
        return location
    return f"{location}:{finding.line}"


def to_review_findings(findings: Sequence[CommandFinding], root: Path) -> list[ReviewFinding]:
    """The command's findings as squadron's, in the order given; *root* is the checkout."""
    return [
        ReviewFinding(
            severity=SEVERITIES[finding.severity],
            title=_title(finding.summary),
            description=f"{finding.summary}\n\n{finding.failure_scenario}".strip(),
            category=finding.category.value,
            location=_location(finding, root),
        )
        for finding in findings
    ]
