"""Lenient parser for comb decision lines (slice 430, Patterns: decisions parser).

A comb answers one ``<finding-id>: KEEP|DROP — reason`` line per finding, but real outputs
vary: ``F3 - KEEP: reason``, ``**F3**: keep``, ``### [FAIL] F3: KEEP. reason``, or the
verdict trailing the line (``### [NOTE] F3: title — DROP``). A line counts only when it
starts (after markdown) with a finding id and carries a word from ``VERDICT_WORDS``; prose
that merely mentions ids is ignored. The first verdict per id wins; repeats and unknown ids
are counted, never dropped silently. Missing ids become ``UNDECIDED`` (never DROP).

``read_answer_lines`` is that grammar over any word table; the PR judge's four answers are
read with it too (slice 390, D10).
"""

from __future__ import annotations

import re
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field

from squadron.metrology.recall_run_models import CombDecision, CombVerdict

#: The one word -> verdict table; keys are lower case.
VERDICT_WORDS: dict[str, CombVerdict] = {
    "keep": CombVerdict.KEEP,
    "drop": CombVerdict.DROP,
}

_MARKUP = r"[*_`]*"
_DASH = r"[-–—]"
#: Leading markdown: whitespace, heading/quote/list marks, emphasis, ``[TAG]`` labels.
_LEAD = r"^(?:[\s#>*_`|]|[-+]\s|\d+[.)]\s|\[[^\]]*\])*"
_ID = r"(?P<id>[A-Za-z]{1,3}\d+)\b" + _MARKUP
_VERDICT_FIRST = re.compile(
    _LEAD + _ID + rf"\s*(?:[:.]|{_DASH})?\s*{_MARKUP}(?P<word>[A-Za-z]+)\b(?P<rest>.*)$"
)
_VERDICT_LAST = re.compile(
    _LEAD
    + _ID
    + rf"\s*:?\s*(?P<rest>.*?)\s*(?:{_DASH}|:)\s*{_MARKUP}(?P<word>[A-Za-z]+){_MARKUP}[.!]?\s*$"
)
#: Leading: separators, and markup or punctuation standing alone before one (a closing
#: ``**``, a ``--``). What is attached to the reason's first word (a backtick, a hyphen, a
#: dot) is the reason's own and stays. Trailing: blanks and emphasis.
_REASON_TRIM = re.compile(r"^(?:[\s:–—]|[.*_`-]+(?=[\s:–—]|$))*|[\s*_]+$")


#: What makes a word that is not in capitals an answer and not a word of the title: the end of
#: the line, a dash, or punctuation with a blank or the end of the line after it ("Block-size"
#: is no answer). Emphasis marks around it are ignored.
_SEPARATOR = re.compile(r"[\s*_`]*(?:$|[–—]|[:.!-][*_`]*(?:\s|$))")


@dataclass(frozen=True)
class AnswerLines[A]:
    """What the answer lines of one output say: ``(answer, reason)`` per known id."""

    answers: dict[str, tuple[A, str | None]]
    duplicates: int
    unknown_ids: int
    #: Whether any line was an answer, one that names an unknown id included.
    any_line: bool


def read_answer_lines[A](
    raw: str, ids: Collection[str], words: Mapping[str, A], *, needs_separator: bool
) -> AnswerLines[A]:
    """Read one answer per id from *raw*; the first one for an id counts.

    *words* maps a lower-case word to its answer. With *needs_separator* a word that is not
    in capitals counts only before a separator, for words that also begin ordinary titles.
    """
    known = set(ids)
    answers: dict[str, tuple[A, str | None]] = {}
    duplicates = 0
    unknown = 0
    any_line = False
    for line in raw.splitlines():
        parsed = _parse_line(line, words, needs_separator)
        if parsed is None:
            continue
        any_line = True
        finding_id, answer, reason = parsed
        if finding_id not in known:
            unknown += 1
        elif finding_id in answers:
            duplicates += 1
        else:
            answers[finding_id] = (answer, reason)
    return AnswerLines(answers, duplicates, unknown, any_line)


def _parse_line[A](
    line: str, words: Mapping[str, A], needs_separator: bool
) -> tuple[str, A, str | None] | None:
    for pattern in (_VERDICT_FIRST, _VERDICT_LAST):
        match = pattern.match(line)
        if match is None:
            continue
        word = match["word"]
        answer = words.get(word.lower())
        if answer is None:
            continue
        if needs_separator and not word.isupper() and not _SEPARATOR.match(line, match.end("word")):
            continue
        return match["id"].upper(), answer, _REASON_TRIM.sub("", match["rest"]) or None
    return None


@dataclass(frozen=True)
class DecisionParse:
    """Decisions per finding id, plus the counts the run record keeps."""

    decisions: dict[str, CombDecision] = field(default_factory=dict[str, CombDecision])
    duplicate_decisions: int = 0
    unknown_ids: int = 0

    @property
    def is_empty(self) -> bool:
        """No decision line at all; the caller records ``config_failure``."""
        return not self.decisions


def parse_decisions(raw: str, finding_ids: Collection[str]) -> DecisionParse:
    """Parse a comb's raw output against the ids it was given."""
    lines = read_answer_lines(raw, finding_ids, VERDICT_WORDS, needs_separator=False)
    if not lines.any_line:
        return DecisionParse()
    found = {
        finding_id: CombDecision(verdict=verdict, reason=reason)
        for finding_id, (verdict, reason) in lines.answers.items()
    }
    for finding_id in finding_ids:
        found.setdefault(finding_id, CombDecision(verdict=CombVerdict.UNDECIDED))
    return DecisionParse(
        decisions=found,
        duplicate_decisions=lines.duplicates,
        unknown_ids=lines.unknown_ids,
    )
