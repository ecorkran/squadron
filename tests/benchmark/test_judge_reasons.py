"""The judge's reasons and quotes: parsing, lookup and storage (slice 428 D8, Task 29)."""

from __future__ import annotations

import asyncio
import hashlib
from datetime import UTC, datetime
from pathlib import Path

from squadron.benchmark.diff_judge import JudgeContext, JudgeSummary, judge_case
from squadron.benchmark.diff_normalize import normalize
from squadron.benchmark.diff_pairs import contestants_for, pairs_for
from squadron.benchmark.judge_reasons import find_quote, parse_reasons, reasons_of_call
from squadron.metrology.replay_models import JudgePick
from squadron.metrology.slice_case_models import (
    MAX_JUDGE_REASONS,
    MAX_REASON_QUOTE_CHARS,
    MAX_REASON_TEXT_CHARS,
    DiffJudgment,
)
from squadron.replay.judge import parse_verdict
from squadron.replay.judging import JudgeReply
from tests.benchmark.diff_judge_support import diff_text, replay_input
from tests.benchmark.slice_case_support import judge_ref, usage
from tests.benchmark.slice_runner_support import slice_case

REPLIES = Path(__file__).parent / "fixtures" / "judge_replies"
CASE = slice_case()
NOW = datetime(2026, 11, 15, tzinfo=UTC)


def _diff(name: str) -> str:
    return normalize((REPLIES / name).read_bytes()).text


def _reason(number: int, a: str = "a line", b: str = "b line", text: str = "A differs") -> str:
    return f"REASON {number}: {text}\nA:\n{a}\nB:\n{b}\n"


def test_the_recorded_sol_reply_parses_and_its_quotes_are_in_the_fixture_diffs() -> None:
    reply = (REPLIES / "sol_reasons.txt").read_text(encoding="utf-8")

    result = reasons_of_call(reply, _diff("diff_a.diff"), _diff("diff_b.diff"))

    assert len(result.reasons) >= 1 and result.dropped == 0
    for reason in result.reasons:
        assert reason.text
        assert reason.quote_a is not None and reason.quote_b is not None
        assert reason.quote_a_found and reason.quote_b_found


def test_the_recorded_reply_still_gives_its_pick_the_way_it_always_did() -> None:
    reply = (REPLIES / "sol_reasons.txt").read_text(encoding="utf-8")

    assert parse_verdict(reply).pick is JudgePick.A


def test_six_reasons_keep_the_first_five_and_count_the_sixth_as_dropped() -> None:
    reply = "".join(_reason(n, text=f"difference {n}") for n in range(1, 7)) + "\nWINNER: A\n"

    reasons, dropped = parse_reasons(reply)

    assert [r.text for r in reasons] == [f"difference {n}" for n in range(1, MAX_JUDGE_REASONS + 1)]
    assert dropped == 1


def test_a_pick_and_no_reasons_parse_to_nothing() -> None:
    assert parse_reasons("Both are fine.\nWINNER: TIE\n") == ([], 0)


def test_a_quote_for_one_side_only_leaves_the_other_empty() -> None:
    reply = "REASON 1: B has no guard\nA:\nif x is None:\nB:\n\nWINNER: A\n"

    ((reason, *_), dropped) = parse_reasons(reply)

    assert (reason.quote_a, reason.quote_b, dropped) == ("if x is None:", None, 0)
    stored = reasons_of_call(reply, "+    if x is None:\n", "+    return 1\n").reasons[0]
    assert (stored.quote_a_found, stored.quote_b_found) == (True, False)


def test_a_missing_side_marker_is_allowed() -> None:
    reasons, _ = parse_reasons("REASON 1: only A is shown\nA:\nvalue = 1\nWINNER: A\n")

    assert (reasons[0].quote_a, reasons[0].quote_b) == ("value = 1", None)


def test_a_quote_differing_only_in_whitespace_is_found_and_an_absent_one_is_not() -> None:
    diff = "+def f(x):\n+    return   x  +  1\n"

    assert find_quote("def f(x):\n return x + 1", diff)
    assert find_quote("    return x + 1", diff)
    assert not find_quote("return x + 2", diff)
    assert not find_quote("def f(x):\nreturn x + 2", diff)  # every line must be found
    assert not find_quote(None, diff)
    assert not find_quote("...", diff)


def test_a_quote_without_the_diffs_plus_or_minus_is_still_found() -> None:
    assert find_quote("return None", "-    return 0\n+    return None\n")


def test_lenient_casing_emphasis_fences_and_indented_quotes() -> None:
    reply = (
        "**Reason 1:** shorter\n"
        "**A:**\n"
        "```python\n"
        "A: int = 3\n"
        "REASON 9: not a header, it is inside a fence\n"
        "```\n"
        "b:\n"
        "    indented_quote()\n"
        "    WINNER: not the verdict line\n"
        "reason 2 - second\n"
        "a: one line\n"
        "WINNER: B\n"
    )

    reasons, dropped = parse_reasons(reply)

    assert dropped == 0 and len(reasons) == 2
    assert reasons[0].text == "shorter"
    assert reasons[0].quote_a == "A: int = 3\nREASON 9: not a header, it is inside a fence"
    assert reasons[0].quote_b == "indented_quote()\nWINNER: not the verdict line"
    assert (reasons[1].text, reasons[1].quote_a) == ("second", "one line")


def test_a_reply_wrapped_in_one_fence_is_still_parsed() -> None:
    reply = "```\n" + _reason(1) + "```\nWINNER: A\n"

    reasons, _ = parse_reasons(reply)

    assert len(reasons) == 1
    assert reasons[0].quote_b == "b line"  # the wrapper's closing fence is not part of it


def test_a_reason_or_quote_over_its_bound_is_dropped_and_counted_not_shortened() -> None:
    long_text = "t" * (MAX_REASON_TEXT_CHARS + 1)
    long_quote = "q" * (MAX_REASON_QUOTE_CHARS + 1)
    reply = (
        _reason(1, text="fine")
        + _reason(2, text=long_text)
        + _reason(3, a=long_quote)
        + _reason(4, b=long_quote)
        + "WINNER: A\n"
    )

    reasons, dropped = parse_reasons(reply)

    assert [r.text for r in reasons] == ["fine"]
    assert dropped == 3


class _Replying:
    """A judge dispatcher that answers every call with one fixed reply."""

    def __init__(self, reply: str) -> None:
        self.prompts: list[str] = []
        self._reply = reply

    async def __call__(self, prompt: str) -> JudgeReply:
        self.prompts.append(prompt)
        return JudgeReply(text=self._reply, usage=usage(0.04))


class _Sidecars:
    def put(self, data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()


class _Store:
    def __init__(self) -> None:
        self.judgments: list[DiffJudgment] = []

    def write_diff_judgment(self, judgment: DiffJudgment) -> str:
        self.judgments.append(judgment)
        return judgment.record_id


def _judge_one_pair(reply: str, *, a_diff: bytes, b_diff: bytes) -> DiffJudgment:
    inputs = [replay_input(CASE, "opus", 1), replay_input(CASE, "sol", 1)]
    inputs = [inputs[0]._replace(diff=a_diff), inputs[1]._replace(diff=b_diff)]
    pairs = [
        pair
        for pair in pairs_for(contestants_for(CASE, inputs, diff_text("reference")))
        if pair.between_writers
    ]
    store = _Store()
    context = JudgeContext(
        benchmark_id="bench-3f9c0a1b2c3d4e5f",
        judge=judge_ref(),
        dispatcher=_Replying(reply),
        timeout_s=5.0,
        sidecars=_Sidecars(),
        store=store,
        limit=400000,
        before_call=lambda: None,
        clock=lambda: NOW,
    )
    asyncio.run(
        judge_case(CASE, pairs, context, JudgeSummary(), on_judgment=lambda pair, judgment: None)
    )
    (judgment,) = store.judgments
    return judgment


def test_each_call_stores_its_reasons_with_quotes_looked_up_as_that_call_saw_them() -> None:
    only_in_a, only_in_b = diff_text("alpha"), diff_text("beta")
    reply = _reason(1, a="+new alpha", b="+new beta", text="they differ") + "WINNER: A\n"

    judgment = _judge_one_pair(reply, a_diff=only_in_a, b_diff=only_in_b)

    (first,) = judgment.first_reasons
    (second,) = judgment.second_reasons
    # First call: A is the first contestant (alpha), B the second (beta).
    assert (first.quote_a_found, first.quote_b_found) == (True, True)
    # Second call has the sides swapped: the same quotes now sit on the wrong sides.
    assert (second.quote_a_found, second.quote_b_found) == (False, False)
    assert judgment.first_reasons_dropped == judgment.second_reasons_dropped == 0


def test_a_pick_with_no_reasons_is_a_valid_judgment_with_zero_reasons() -> None:
    judgment = _judge_one_pair(
        "No reasons given.\nWINNER: A\n", a_diff=diff_text("alpha"), b_diff=diff_text("beta")
    )

    assert judgment.first_reasons == judgment.second_reasons == ()
    assert judgment.first_call is not None and judgment.first_call.pick is JudgePick.A


def test_a_quote_over_its_bound_drops_that_reason_and_keeps_the_pick() -> None:
    reply = _reason(1, text="kept") + _reason(2, a="q" * (MAX_REASON_QUOTE_CHARS + 1)) + "WINNER: B\n"

    judgment = _judge_one_pair(reply, a_diff=diff_text("alpha"), b_diff=diff_text("beta"))

    assert [r.text for r in judgment.first_reasons] == ["kept"]
    assert judgment.first_reasons_dropped == judgment.second_reasons_dropped == 1
    assert judgment.first_call is not None and judgment.first_call.pick is JudgePick.B
