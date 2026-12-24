"""Which stored records the head-to-head report may compare (slice 428 D11, Comparability).

The report uses replays of the benchmark's case set version whose config identity is the same
for every replay of that writer, whose review-loop reviewer is the benchmark's, and whose
prompt identity (without the hash of its text) is the same for every replay of a case; grades
of one grader identity; and judgments of one judge model and prompt hash. A record that
differs is left out and listed with what differed, never repaired. "The same" is the most
common identity (ties: the one that sorts first), so a single odd record is the one left out.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from pydantic import BaseModel

from squadron.benchmark.grade_plan import latest_grader
from squadron.benchmark.h2h_report_models import NotComparable, NotComparableKind
from squadron.metrology.benchmark_replay_models import (
    BenchmarkRun,
    ImplementationReplay,
    ReviewLoopOutcome,
)
from squadron.metrology.grade_records import ImplementationGrade, ReferenceGrade
from squadron.metrology.replay_models import ProducerConfigRef, PromptIdentity
from squadron.metrology.slice_case_models import DiffJudgment, JudgeCheck, OverSizePair

#: A reviewer's identity as the replays record it: the model, the effort sent, the loop bound.
ReviewerIdentity = tuple[str, str | None, int] | None


@dataclass(frozen=True)
class Comparable:
    """The records the report is built from, and what was left out."""

    replays: list[tuple[str, ImplementationReplay]]
    grades: dict[str, ImplementationGrade]  # by replay id
    reference_grades: dict[str, ReferenceGrade]  # by case id
    judgments: list[DiffJudgment]
    over_size: list[OverSizePair]
    checks: list[JudgeCheck]
    left_out: list[NotComparable]


def _modal[ModelT: BaseModel](items: Sequence[ModelT]) -> ModelT:
    """The most common item; the first by JSON text among equals."""
    counts = Counter(item.model_dump_json() for item in items)
    best = min(counts, key=lambda text: (-counts[text], text))
    return next(item for item in items if item.model_dump_json() == best)


def _differences(kept: BaseModel, other: BaseModel) -> str:
    fields = [
        f"{name} {getattr(other, name)!r} (others {getattr(kept, name)!r})"
        for name in type(kept).model_fields
        if getattr(kept, name) != getattr(other, name)
    ]
    return ", ".join(fields)


def reviewer_of(replay: ImplementationReplay) -> ReviewerIdentity:
    loop: ReviewLoopOutcome | None = replay.review_loop
    return None if loop is None else (loop.reviewer_model, loop.effort_sent, loop.max_revisions)


def _left_out(kind: NotComparableKind, record_id: str, detail: str) -> NotComparable:
    return NotComparable(kind=kind, record_id=record_id, detail=detail)


def _by_set(
    run: BenchmarkRun, replays: Sequence[tuple[str, ImplementationReplay]], out: list[NotComparable]
) -> list[tuple[str, ImplementationReplay]]:
    kept: list[tuple[str, ImplementationReplay]] = []
    for record_id, replay in replays:
        if (replay.case_set, replay.case_set_version) == (run.case_set, run.case_set_version):
            kept.append((record_id, replay))
        else:
            found = f"{replay.case_set} v{replay.case_set_version}"
            detail = f"case set {found}, not {run.case_set} v{run.case_set_version}"
            out.append(_left_out(NotComparableKind.REPLAY_SET, record_id, detail))
    return kept


def _by_config(
    replays: Sequence[tuple[str, ImplementationReplay]], out: list[NotComparable]
) -> list[tuple[str, ImplementationReplay]]:
    """Per writer (alias), keep the replays of its most common config identity."""
    by_alias: dict[str, list[ProducerConfigRef]] = defaultdict(list)
    for _, replay in replays:
        by_alias[replay.config.alias].append(replay.config)
    modal = {alias: _modal(configs) for alias, configs in by_alias.items()}
    kept: list[tuple[str, ImplementationReplay]] = []
    for record_id, replay in replays:
        expected = modal[replay.config.alias]
        if replay.config == expected:
            kept.append((record_id, replay))
        else:
            detail = f"config of '{replay.config.alias}': {_differences(expected, replay.config)}"
            out.append(_left_out(NotComparableKind.REPLAY_CONFIG, record_id, detail))
    return kept


def _by_reviewer(
    replays: Sequence[tuple[str, ImplementationReplay]], out: list[NotComparable]
) -> list[tuple[str, ImplementationReplay]]:
    """Keep the replays run with the benchmark's reviewer.

    An absent replay that never reached its review loop names no reviewer and stays; a
    replay that produced a result without one does not match a benchmark that has one.
    """
    judged = [(rid, replay) for rid, replay in replays if _names_reviewer(replay)]
    identities = Counter(reviewer_of(replay) for _, replay in judged)
    if not identities:
        return list(replays)
    expected = min(identities, key=lambda item: (-identities[item], repr(item)))
    kept: list[tuple[str, ImplementationReplay]] = []
    for record_id, replay in replays:
        if not _names_reviewer(replay) or reviewer_of(replay) == expected:
            kept.append((record_id, replay))
        else:
            detail = f"reviewer {reviewer_of(replay)}, the benchmark's is {expected}"
            out.append(_left_out(NotComparableKind.REPLAY_REVIEWER, record_id, detail))
    return kept


def _names_reviewer(replay: ImplementationReplay) -> bool:
    return replay.review_loop is not None or replay.absence is None


def _without_hash(prompt: PromptIdentity) -> PromptIdentity:
    return prompt.model_copy(update={"sha256": ""})


def _by_prompt(
    replays: Sequence[tuple[str, ImplementationReplay]], out: list[NotComparable]
) -> list[tuple[str, ImplementationReplay]]:
    """Per case, keep the replays of its most common prompt identity (a replay with none stays).

    The hash of the text is not compared: the prompt names the sandbox's base branch and the
    date, so it differs between any two replays. The case fixes the tree the prompt was built
    from; the rest of the identity fixes the tools that built it.
    """
    prompts: dict[str, list[PromptIdentity]] = defaultdict(list)
    for _, replay in replays:
        if replay.prompt is not None:
            prompts[replay.case_id].append(_without_hash(replay.prompt))
    kept: list[tuple[str, ImplementationReplay]] = []
    for record_id, replay in replays:
        if replay.prompt is None:
            kept.append((record_id, replay))
            continue
        expected = _modal(prompts[replay.case_id])
        prompt = _without_hash(replay.prompt)
        if prompt == expected:
            kept.append((record_id, replay))
        else:
            detail = f"prompt of case {replay.case_id}: {_differences(expected, prompt)}"
            out.append(_left_out(NotComparableKind.REPLAY_PROMPT, record_id, detail))
    return kept


def comparable_replays(
    run: BenchmarkRun, replays: Sequence[tuple[str, ImplementationReplay]], out: list[NotComparable]
) -> list[tuple[str, ImplementationReplay]]:
    """The replays the report may compare, in the order given; the rest are appended to *out*."""
    step = _by_set(run, replays, out)
    step = _by_config(step, out)
    step = _by_reviewer(step, out)
    return _by_prompt(step, out)


def _grader_detail(grade_digest: str, version: int, expected_digest: str) -> str:
    return f"grader {grade_digest[:12]} (version {version}), the report uses {expected_digest[:12]}"


def comparable_grades(
    replays: Sequence[tuple[str, ImplementationReplay]],
    grades: Sequence[ImplementationGrade],
    reference_grades: Sequence[ReferenceGrade],
    out: list[NotComparable],
) -> tuple[dict[str, ImplementationGrade], dict[str, ReferenceGrade]]:
    """The grades of the newest grader's identity, for the kept replays and the shipped code."""
    kept_ids = {record_id for record_id, _ in replays}
    mine = [grade for grade in grades if grade.replay_id in kept_ids]
    grader = latest_grader(mine)
    if grader is None:
        # No implementation grade sets the grader's identity, so no reference grade can match it.
        for reference in reference_grades:
            detail = f"no implementation grade to match grader {reference.grader.digest[:12]}"
            out.append(_left_out(NotComparableKind.GRADE, f"reference:{reference.case_id}", detail))
        return {}, {}
    kept: dict[str, ImplementationGrade] = {}
    for grade in mine:
        if grade.grader.digest == grader.digest:
            kept[grade.replay_id] = grade
        else:
            detail = _grader_detail(grade.grader.digest, grade.grader.grader_version, grader.digest)
            out.append(_left_out(NotComparableKind.GRADE, grade.replay_id, detail))
    shipped: dict[str, ReferenceGrade] = {}
    for reference in reference_grades:
        if reference.grader.digest == grader.digest:
            shipped[reference.case_id] = reference
        else:
            detail = _grader_detail(
                reference.grader.digest, reference.grader.grader_version, grader.digest
            )
            out.append(_left_out(NotComparableKind.GRADE, f"reference:{reference.case_id}", detail))
    return kept, shipped


def _judge_key(item: DiffJudgment | OverSizePair | JudgeCheck) -> tuple[str, str]:
    return item.judge.model, item.judge.prompt_hash


def _keep_judge(
    items: Sequence[DiffJudgment] | Sequence[OverSizePair] | Sequence[JudgeCheck],
    expected: tuple[str, str],
    out: list[NotComparable],
) -> list[object]:
    kept: list[object] = []
    for item in items:
        if _judge_key(item) == expected:
            kept.append(item)
        else:
            judge = item.judge
            detail = f"judge {judge.alias}: model {judge.model}, prompt {judge.prompt_hash[:12]}"
            out.append(_left_out(NotComparableKind.JUDGE, item.record_id, detail))
    return kept


def _newest_judge(
    judgments: Sequence[DiffJudgment], over_size: Sequence[OverSizePair]
) -> tuple[str, str] | None:
    records: list[DiffJudgment | OverSizePair] = [*judgments, *over_size]
    if not records:
        return None
    return _judge_key(max(records, key=lambda item: (item.created_at, item.record_id)))


def comparable_judging(
    judgments: Sequence[DiffJudgment],
    over_size: Sequence[OverSizePair],
    checks: Sequence[JudgeCheck],
    out: list[NotComparable],
) -> tuple[list[DiffJudgment], list[OverSizePair], list[JudgeCheck]]:
    """Judgments, over-size pairs and checks of the newest judgment's model and prompt hash."""
    expected = _newest_judge(judgments, over_size)
    if expected is None:
        return [], [], []
    kept_judgments = [
        item for item in _keep_judge(judgments, expected, out) if isinstance(item, DiffJudgment)
    ]
    kept_over = [
        item for item in _keep_judge(over_size, expected, out) if isinstance(item, OverSizePair)
    ]
    kept_checks = [item for item in _keep_judge(checks, expected, out) if isinstance(item, JudgeCheck)]
    return kept_judgments, kept_over, kept_checks
