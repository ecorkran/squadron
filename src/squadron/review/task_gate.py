"""Deterministic task-file gate: flag merge steps before any model review (slice 933).

Merging is a Phase 7 action; a task file that schedules a merge or push of the slice
branch or the target fails its tasks review outright, with no model call. An item that
tests merging, or a heading that only names the topic, schedules nothing and passes
(audit 2026-12-22 F21). Pure functions only:
file reads live in ``task_gate_files`` so this module stays I/O-free.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from squadron.review.models import (
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
    VerdictSource,
)
from squadron.review.templates import BuiltinReviewTemplate

# The FAIL result's model field: no model ran, the gate did.
TASK_GATE_MODEL = "squadron-task-gate"
TASK_GATE_CATEGORY = "merge-step"
# The review inputs key holding the task file a part reviews.
INPUT_KEY = "input"

# How many words after the merge word a git object may appear and still count.
MERGE_OBJECT_WINDOW = 4

# Words that name what a merge step would merge or merge into. Bare "slice" and bare
# "branch" are not among them: a fixture or scratch branch is ordinary work.
GIT_OBJECTS: tuple[str, ...] = ("slice branch", "integration branch", "main", "target")

# Verbs that, joined to the merge word, make it a release step.
RELEASE_VERBS: tuple[str, ...] = ("tag", "release", "publish", "push")

# A hyphen or underscore is not a word boundary: merge-base, --no-merges and
# merge_gate never contain the word.
_EDGE_BEFORE = r"(?<![\w-])"
_EDGE_AFTER = r"(?![\w-])"
_MERGE = rf"{_EDGE_BEFORE}merge[sd]?{_EDGE_AFTER}"
_OBJECT = (
    rf"{_EDGE_BEFORE}(?:"
    + "|".join(re.escape(obj).replace(r"\ ", r"\s+") for obj in GIT_OBJECTS)
    + rf"){_EDGE_AFTER}"
)
_RELEASE = rf"(?:{'|'.join(RELEASE_VERBS)}){_EDGE_AFTER}"
_PUSH = rf"{_EDGE_BEFORE}push(?:es|ed)?{_EDGE_AFTER}"
_WORD = r"[\w'-]+"
_GAP = r"[^\w-]+"

# Item labels such as "T14 —", "4.1" or "Task 5 —" ahead of the first word.
_LABEL = re.compile(r"^(?:(?:task\s*|t)?\d+(?:\.\d+)*[.)]?\s*(?:[—–:-]+\s*)?)", re.IGNORECASE)
_CHECKLIST = re.compile(r"^\s*[-*+]\s+\[[ xX]\]\s+(?P<body>.*)$")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(?P<body>.*)$")
_FRONTMATTER_FENCE = "---"

# What marks an item as a test of merging, not a merge: it opens with "test", adds a
# test, names a test file or function, asserts, or works in a fixture or temp repo.
# "with tests green" is none of these, so a merge step that waits on tests still fails.
_TEST_ITEM = re.compile(
    r"^tests?\b|\btest\s+that\b|\badd(?:s|ing)?\s+(?:an?\s+|the\s+)?(?:\w+\s+)?tests?\b"
    r"|\btest_\w+|\bassert\w*|\bfixtures?\b|\bte?mp(?:orary)?\s+repo\b|\btmp_path\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class MergeStepLine:
    """One flagged line: its 1-based line number, stripped text and the rule that hit."""

    line_number: int
    text: str
    rule: str


@dataclass(frozen=True)
class MergePattern:
    """A named rule in the pattern table, matched against normalized item text."""

    name: str
    regex: re.Pattern[str]
    # True for a rule that reads only the verb: a heading with the verb names a topic.
    items_only: bool = False


def _compile(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


# The single place that defines what a merge step is. R1 is matched against the
# item with its label stripped; the rest search the whole item.
MERGE_PATTERNS: tuple[MergePattern, ...] = (
    MergePattern(
        "leading_merge_word",
        _compile(rf"^{_MERGE}(?:\s+(?:to|into){_EDGE_AFTER}|\s+{_OBJECT}|\s*:|\s*[.!]?\s*$)"),
        items_only=True,
    ),
    MergePattern(
        "joined_release_verb",
        _compile(
            rf"{_EDGE_BEFORE}(?:commit\s*,?\s+and|then)\s+{_MERGE}"
            rf"|{_MERGE}\s*,?\s+(?:and\s+)?{_RELEASE}"
        ),
        items_only=True,
    ),
    MergePattern(
        "git_object_window",
        _compile(rf"{_MERGE}(?:{_GAP}{_WORD}){{0,{MERGE_OBJECT_WINDOW - 1}}}?{_GAP}{_OBJECT}"),
    ),
    MergePattern(
        "merged_success_criterion",
        _compile(rf"{_EDGE_BEFORE}(?:branch|slice)\s+merged{_EDGE_AFTER}"),
        items_only=True,
    ),
    MergePattern(
        "push_slice_or_target",
        _compile(rf"{_PUSH}(?:{_GAP}{_WORD}){{0,{MERGE_OBJECT_WINDOW - 1}}}?{_GAP}{_OBJECT}"),
    ),
)


def _normalize(body: str) -> str:
    """Drop bold markers and turn backticks into spaces, so `main` reads as main."""
    return body.replace("**", "").replace("`", " ").strip()


def _matching_rule(body: str, *, is_heading: bool) -> str | None:
    """Name of the first pattern that flags ``body``, or None.

    A test item is never flagged; a heading is flagged only by a rule that names what
    is merged or pushed.
    """
    unlabeled = _LABEL.sub("", _normalize(body), count=1)
    if _TEST_ITEM.search(unlabeled):
        return None
    return next(
        (
            pattern.name
            for pattern in MERGE_PATTERNS
            if not (is_heading and pattern.items_only) and pattern.regex.search(unlabeled)
        ),
        None,
    )


def _line_rule(line: str) -> str | None:
    """The rule that flags ``line``; None for prose and for a clean item or heading."""
    if item := _CHECKLIST.match(line):
        return _matching_rule(item.group("body"), is_heading=False)
    if heading := _HEADING.match(line):
        return _matching_rule(heading.group("body"), is_heading=True)
    return None


def _frontmatter_end(lines: list[str]) -> int:
    """Index of the first line after leading YAML frontmatter (0 if none)."""
    if not lines or lines[0].strip() != _FRONTMATTER_FENCE:
        return 0
    for index in range(1, len(lines)):
        if lines[index].strip() == _FRONTMATTER_FENCE:
            return index + 1
    return len(lines)


def scan_merge_steps(text: str) -> list[MergeStepLine]:
    """Return every checklist item or heading in ``text`` that schedules a merge or
    push of the slice branch or the target.

    Frontmatter and prose are never flagged.
    """
    lines = text.splitlines()
    hits: list[MergeStepLine] = []
    for index in range(_frontmatter_end(lines), len(lines)):
        rule = _line_rule(lines[index])
        if rule is not None:
            hits.append(MergeStepLine(index + 1, lines[index].strip(), rule))
    return hits


def _hit_finding(path: str, hit: MergeStepLine) -> ReviewFinding:
    return ReviewFinding(
        severity=Severity.FAIL,
        title=f"Merge step at line {hit.line_number}: {hit.text}",
        description=(
            f"Line {hit.line_number} schedules a merge or push of the slice branch or the "
            f"target: `{hit.text}`. Merging happens in Phase 7 after code review passes; "
            f"a task file must not contain it. Remove the line. "
            f"Matched rule: {hit.rule}."
        ),
        file_ref=path,
        category=TASK_GATE_CATEGORY,
        location=f"{path}:{hit.line_number}",
    )


def _gate_result(inputs: Mapping[str, str], hits: list[MergeStepLine]) -> ReviewResult:
    path = inputs[INPUT_KEY]
    lines = ", ".join(str(hit.line_number) for hit in hits)
    return ReviewResult(
        verdict=Verdict.FAIL,
        findings=[_hit_finding(path, hit) for hit in hits],
        raw_output=(f"The task-file gate found merge steps in {path} (lines {lines}). No model ran."),
        template_name=BuiltinReviewTemplate.TASKS,
        input_files=dict(inputs),
        model=TASK_GATE_MODEL,
        verdict_source=VerdictSource.IMPOSED,
        tools_given=None,
        tool_calls_made=None,
    )


def merge_gate_results(
    scans: Sequence[tuple[Mapping[str, str], list[MergeStepLine]]],
) -> dict[str, ReviewResult]:
    """Build a FAIL result for each part with hits, keyed by its ``input`` path.

    Each scan pairs one part's review inputs dict with that part's hits. Empty
    when every part is clean.
    """
    return {inputs[INPUT_KEY]: _gate_result(inputs, hits) for inputs, hits in scans if hits}
