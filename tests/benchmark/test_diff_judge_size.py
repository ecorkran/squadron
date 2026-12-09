"""The over-size rule (slice 426 Task 29), per pair since slice 428 D8."""

from __future__ import annotations

from squadron.benchmark.diff_judge import check_size, normalized_diffs
from squadron.benchmark.diff_normalize import NormalizedDiff
from squadron.benchmark.diff_pairs import Pair, contestants_for, pairs_for
from squadron.benchmark.diff_prompt import diff_prompt
from tests.benchmark.diff_judge_support import CONFIG_ABSENCES, diff_text, grid, replay_input
from tests.benchmark.slice_runner_support import slice_case

CASE = slice_case()


def _setup(reference_lines: int = 1) -> tuple[list[Pair], dict[str, NormalizedDiff]]:
    big = b"".join(diff_text(f"reference{n}") for n in range(reference_lines))
    # Before/after pairs have no diff here (no before-review result was stored): not judged.
    pairs = [
        pair
        for pair in pairs_for(contestants_for(CASE, grid(CASE, {"opus": 1, "sol": 1}), big))
        if not pair.before_after
    ]
    return pairs, normalized_diffs(pairs)


def _longest(pairs: list[Pair], normalized: dict[str, NormalizedDiff]) -> int:
    return max(
        len(diff_prompt(CASE.task_text, normalized[p.a.ref].text, normalized[p.b.ref].text))
        for p in pairs
    )


def _length(pair: Pair, normalized: dict[str, NormalizedDiff]) -> int:
    return len(diff_prompt(CASE.task_text, normalized[pair.a.ref].text, normalized[pair.b.ref].text))


def test_a_prompt_at_the_limit_passes_and_one_character_over_fails() -> None:
    pairs, normalized = _setup(reference_lines=3)
    longest = _longest(pairs, normalized)

    assert check_size(CASE, pairs, longest, normalized) == []
    over = check_size(CASE, pairs, longest - 1, normalized)
    assert [item.prompt_chars for item in over] == [longest]  # only the longest pair


def test_each_over_size_pair_names_its_refs_and_length() -> None:
    pairs, normalized = _setup(reference_lines=3)

    over = check_size(CASE, pairs, 1, normalized)

    assert [item.refs for item in over] == [(p.a.ref, p.b.ref) for p in pairs]
    assert [item.prompt_chars for item in over] == [_length(p, normalized) for p in pairs]


def test_one_oversized_contestant_excludes_only_its_own_pairs() -> None:
    pairs, normalized = _setup(reference_lines=40)
    limit = _longest([p for p in pairs if p.between_writers], normalized) + 10

    # Every replay-vs-replay prompt fits, yet the reference's two pairs do not; the other
    # pairs of the case are judged.
    assert check_size(CASE, [p for p in pairs if p.between_writers], limit, normalized) == []
    over = check_size(CASE, pairs, limit, normalized)
    assert len(over) == 2
    assert all(item.refs[1].startswith("reference:") for item in over)


def test_no_pair_prompt_is_shortened() -> None:
    pairs, normalized = _setup(reference_lines=5)
    longest = _longest(pairs, normalized)

    over = check_size(CASE, pairs, longest - 1, normalized)

    assert over
    assert {item.prompt_chars for item in over} == {longest}
    for diff in normalized.values():
        assert diff.text in diff_prompt(CASE.task_text, diff.text, diff.text)


def test_forfeit_pairs_are_ignored() -> None:
    absent = replay_input(CASE, "sol", 1, outcome=CONFIG_ABSENCES[0])
    pairs = pairs_for(
        contestants_for(CASE, [replay_input(CASE, "opus", 1), absent], diff_text("reference"))
    )
    normalized = normalized_diffs(pairs)
    forfeits = [p for p in pairs if not (p.a.present and p.b.present)]
    assert forfeits  # the fixture holds forfeits

    assert check_size(CASE, forfeits, 1, normalized) == []
