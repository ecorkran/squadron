"""The reviser's answer format: the labels, the instruction and the parser (D2, D3).

The one place the format is defined. Pure.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass
from typing import cast

from squadron.review.models import SCORED_SEVERITIES, Severity
from squadron.review.outcomes.vocabulary import (
    ANSWERABLE_OUTCOMES,
    OUTCOME_MEANINGS,
    AuthorOutcome,
)
from squadron.review.task_gate import TASK_GATE_CATEGORY

#: A finding dict of a review result, paired with its number.
NumberedFinding = tuple[int, dict[str, object]]

_LABEL_WORD = "Finding"
#: Markdown a reply may wrap an answer line in.
_LIST_MARKER_RE = re.compile(r"^(?:\s*(?:[-*+>]|\d+[.)])(?=\s))+")
_EMPHASIS_RE = re.compile(r"\*|`|(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])")
_ANSWER_RE = re.compile(
    rf"^\s*{_LABEL_WORD}\s*#?\s*(?P<number>\d+)"
    # A reply may copy the label's severity tag, as "[concern]" or "(concern)".
    r"\s*(?:\[[^\]]*\]|\([^)]*\))?"
    r"\s*[:\-–—]\s*(?P<rest>.*?)\s*$",
    re.IGNORECASE,
)
#: Separators between the outcome and its reason.
_REASON_LEAD = " \t:-–—,;."


def _outcome_re(outcome: AuthorOutcome) -> re.Pattern[str]:
    """The outcome's name as a whole word, with space, hyphen and underscore read alike."""
    words = [re.escape(word) for word in outcome.value.split("-")]
    return re.compile(rf"^{'[ _-]'.join(words)}(?![A-Za-z])", re.IGNORECASE)


_OUTCOME_PATTERNS = tuple((outcome, _outcome_re(outcome)) for outcome in ANSWERABLE_OUTCOMES)


@dataclass(frozen=True)
class ParsedAnswer:
    """What a reply said about one finding."""

    outcome: AuthorOutcome = AuthorOutcome.UNANSWERED
    reason: str | None = None
    #: The line's text, kept only for ``unknown``.
    answer_text: str | None = None


def numbered(findings: Iterable[object]) -> list[NumberedFinding]:
    """Each dict entry with its 1-based position among the dict entries.

    A review's own ids cannot number findings: each part of a split review starts at F001.
    """
    # Widening only: a finding dict's keys are str by the review action's contract.
    dicts = [cast(dict[str, object], f) for f in findings if isinstance(f, dict)]
    return list(enumerate(dicts, start=1))


def _is_answerable(finding: dict[str, object]) -> bool:
    severity = Severity(str(finding.get("severity")).upper())
    # The task gate's findings come from a mechanical check, not a reviewer (slice 933).
    return severity.value in SCORED_SEVERITIES and finding.get("category") != TASK_GATE_CATEGORY


def answerable(findings: Sequence[NumberedFinding]) -> list[NumberedFinding]:
    """The CONCERN and FAIL findings a reviewer raised: the only ones answered and recorded."""
    return [(number, finding) for number, finding in findings if _is_answerable(finding)]


def finding_label(number: int) -> str:
    """The name a finding has in the prompt and in an answer line."""
    return f"{_LABEL_WORD} {number}"


def outcome_instruction() -> str:
    """What the revise prompt asks the reply to end with."""
    meanings = "\n".join(
        f"- {outcome.value}: {OUTCOME_MEANINGS[outcome]}" for outcome in ANSWERABLE_OUTCOMES
    )
    names = ", ".join(outcome.value for outcome in ANSWERABLE_OUTCOMES)
    return (
        "End your reply with one line for each CONCERN and FAIL finding above:\n"
        f"{_LABEL_WORD} <number>: <outcome> - <reason in one line>\n"
        f"<outcome> is one of: {names}.\n"
        f"{meanings}\n"
        f"Answer {AuthorOutcome.FIXED.value} only for a change that was made."
    )


def _answer_line(line: str) -> tuple[int, str] | None:
    """``(number, text after the separator)`` when *line* is an answer line."""
    plain = _EMPHASIS_RE.sub("", _LIST_MARKER_RE.sub("", line))
    match = _ANSWER_RE.match(plain)
    if match is None:
        return None
    return int(match.group("number")), match.group("rest")


def _read_answer(rest: str) -> ParsedAnswer | None:
    """The answer *rest* opens with, or ``None`` when it opens with no answerable outcome."""
    for outcome, pattern in _OUTCOME_PATTERNS:
        if (match := pattern.match(rest)) is not None:
            reason = rest[match.end() :].lstrip(_REASON_LEAD).strip()
            return ParsedAnswer(outcome=outcome, reason=reason or None)
    return None


def parse_answers(reply: str, numbers: Collection[int]) -> dict[int, ParsedAnswer]:
    """The reply's answer for each of *numbers*.

    The last line carrying an answerable outcome wins. With none, the last answer line
    makes the finding ``unknown``; with no answer line it stays ``unanswered``.
    """
    answers: dict[int, ParsedAnswer] = {}
    unknown: dict[int, ParsedAnswer] = {}
    for line in reply.splitlines():
        found = _answer_line(line)
        if found is None or found[0] not in numbers:
            continue
        number, rest = found
        if (answer := _read_answer(rest)) is not None:
            answers[number] = answer
        else:
            unknown[number] = ParsedAnswer(outcome=AuthorOutcome.UNKNOWN, answer_text=line.strip())
    return {n: answers.get(n) or unknown.get(n) or ParsedAnswer() for n in numbers}
