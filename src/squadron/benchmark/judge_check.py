"""The PM's check of a sample of the judge's reasons (slice 428 D10).

``sample_pairs`` draws judged pairs whose outcome is a pick, in a seeded order. ``present``
shows the first call's pick and reasons in that call's A/B labelling, naming no writer, config or
shipped code. ``run_check`` asks per reason "true?" and "matters?", then "same pick?", and saves
one ``JudgeCheck`` per finished pair. Input, output and storage are injected, so tests script
the keys and no terminal is needed.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Collection, Iterable
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from squadron.metrology.replay_models import JudgePick, PairOutcome
from squadron.metrology.slice_case_models import (
    DiffJudgment,
    JudgeCheck,
    JudgeReason,
    ReasonMark,
    judge_check_id,
)

KEY_YES = "y"
KEY_NO = "n"
KEY_SKIP = "s"
KEY_QUIT = "q"
_KEYS = (KEY_YES, KEY_NO, KEY_SKIP, KEY_QUIT)
_PICK_OUTCOMES = (PairOutcome.A, PairOutcome.B)
_SIDE_LABEL = {JudgePick.A: "A", JudgePick.B: "B"}


class CheckStatus(StrEnum):
    DONE = "done"
    QUIT = "quit"
    #: Input closed or Ctrl-C during a pair; that pair was not recorded.
    INTERRUPTED = "interrupted"


@dataclass(frozen=True)
class CheckResult:
    checked: int
    skipped: int
    status: CheckStatus


class _Leave(StrEnum):
    """What the PM asked for instead of an answer."""

    SKIP = KEY_SKIP
    QUIT = KEY_QUIT


def check_id_of(judgment: DiffJudgment) -> str:
    """The id of the ``JudgeCheck`` that checks *judgment*'s pair."""
    return judge_check_id(
        judgment.benchmark_id, judgment.case_id, (judgment.a, judgment.b), judgment.judge
    )


def is_pick(judgment: DiffJudgment) -> bool:
    """Judged, and both orders chose the same result."""
    return not judgment.forfeit and judgment.outcome in _PICK_OUTCOMES


def sample_pairs(
    judgments: Iterable[DiffJudgment], count: int, seed: int, checked: Collection[str] = ()
) -> list[DiffJudgment]:
    """The first *count* pairs holding a pick, in the seed's order, without those in *checked*.

    *checked* holds ``JudgeCheck`` ids. The draw is made before the checked pairs are removed,
    so a rerun with the same seed and count continues the same sample.
    """
    picks = [judgment for judgment in judgments if is_pick(judgment)]
    picks.sort(key=lambda judgment: hashlib.sha256(f"{seed}:{judgment.record_id}".encode()).hexdigest())
    return [judgment for judgment in picks[:count] if check_id_of(judgment) not in checked]


def _quote_lines(label: str, quote: str | None, found: bool) -> list[str]:
    if quote is None:
        return [f"  {label}: (no quote)"]
    mark = "" if found else "  [NOT FOUND in this side's diff]"
    return [f"  {label}:{mark}", *(f"      {line}" for line in quote.splitlines())]


def _reason_lines(index: int, reason: JudgeReason) -> list[str]:
    return [
        f"Reason {index}: {reason.text}",
        *_quote_lines("A", reason.quote_a, reason.quote_a_found),
        *_quote_lines("B", reason.quote_b, reason.quote_b_found),
    ]


def present(judgment: DiffJudgment) -> list[str]:
    """The lines shown for one pair: the first call's pick and reasons, no contestant named."""
    call = judgment.first_call
    if call is None:
        raise ValueError("a pair without a judge call cannot be checked")
    lines = [f"The judge picked draft {_SIDE_LABEL[call.pick]}."]
    if not judgment.first_reasons:
        lines.append("The judge gave no reasons.")
    for index, reason in enumerate(judgment.first_reasons, start=1):
        lines.extend(_reason_lines(index, reason))
    return lines


def _ask_key(prompt: str, ask: Callable[[str], str], say: Callable[[str], None]) -> str:
    """Ask until the answer is one of the offered keys."""
    offered = "/".join(_KEYS)
    while True:
        key = ask(f"{prompt} [{offered}] ").strip().lower()
        if key in _KEYS:
            return key
        say(f"'{key}' is not one of {offered}.")


def _ask_bool(prompt: str, ask: Callable[[str], str], say: Callable[[str], None]) -> bool | _Leave:
    key = _ask_key(prompt, ask, say)
    if key in (KEY_SKIP, KEY_QUIT):
        return _Leave(key)
    return key == KEY_YES


def _ask_marks(
    judgment: DiffJudgment, ask: Callable[[str], str], say: Callable[[str], None]
) -> list[ReasonMark] | _Leave:
    marks: list[ReasonMark] = []
    for index in range(1, len(judgment.first_reasons) + 1):
        true = _ask_bool(f"Reason {index}: is it true?", ask, say)
        if isinstance(true, _Leave):
            return true
        matters = _ask_bool(f"Reason {index}: does it matter?", ask, say)
        if isinstance(matters, _Leave):
            return matters
        marks.append(ReasonMark(true=true, matters=matters))
    return marks


def _check_pair(
    judgment: DiffJudgment,
    ask: Callable[[str], str],
    say: Callable[[str], None],
    clock: Callable[[], datetime],
) -> JudgeCheck | _Leave:
    for line in present(judgment):
        say(line)
    marks = _ask_marks(judgment, ask, say)
    if isinstance(marks, _Leave):
        return marks
    same = _ask_bool("Would you make the same pick?", ask, say)
    if isinstance(same, _Leave):
        return same
    return JudgeCheck(
        benchmark_id=judgment.benchmark_id,
        case_id=judgment.case_id,
        a=judgment.a,
        b=judgment.b,
        judge=judgment.judge,
        reason_marks=tuple(marks),
        same_pick=same,
        checked_at=clock(),
    )


def run_check(
    pairs: list[DiffJudgment],
    *,
    ask: Callable[[str], str],
    say: Callable[[str], None],
    save: Callable[[JudgeCheck], object],
    clock: Callable[[], datetime],
) -> CheckResult:
    """Check *pairs* in order, saving each finished pair at once so a stop keeps earlier ones.

    A store failure from *save* propagates; the pairs saved before it stay.
    """
    checked = skipped = 0
    for position, judgment in enumerate(pairs, start=1):
        say(f"--- Pair {position} of {len(pairs)} ---")
        try:
            outcome = _check_pair(judgment, ask, say, clock)
        except (EOFError, KeyboardInterrupt):
            # Closed input or Ctrl-C ends the session; the pair in hand is not recorded.
            return CheckResult(checked, skipped, CheckStatus.INTERRUPTED)
        if outcome is _Leave.QUIT:
            return CheckResult(checked, skipped, CheckStatus.QUIT)
        if outcome is _Leave.SKIP:
            skipped += 1
            continue
        save(outcome)
        checked += 1
    return CheckResult(checked, skipped, CheckStatus.DONE)
