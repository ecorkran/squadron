"""The head-to-head report: comparability, completeness, ranking and side measures (slice 428 D11)."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from squadron.benchmark.diff_pairs import FIRST_REVIEW_SUFFIX
from squadron.benchmark.h2h_report import build_h2h_report
from squadron.benchmark.h2h_report_models import (
    SHIPPED,
    H2HReport,
    MeasureRow,
    NotComparableKind,
    RankingRow,
)
from squadron.benchmark.h2h_report_render import render_text
from squadron.metrology.benchmark_replay_enums import (
    AbsenceClass,
    LeakVerdict,
    ProducerOutcome,
)
from squadron.metrology.benchmark_replay_models import LeakScanResult
from squadron.metrology.grade_models import PairVerdict
from squadron.metrology.replay_models import PairOutcome
from tests.benchmark.h2h_support import REFERENCE_DIFF, World, diff_bytes
from tests.benchmark.slice_case_support import judge_check, judgment, over_size, reason
from tests.benchmark.test_grade_identity import make_identity
from tests.benchmark.test_grade_records import make_reference

# Between two writers the pair is (opus, sonnet): configs sort by identity, "model-opus" first.
OPUS_V_SONNET = ("opus", "sonnet")


def complete_world(cases: int = 2) -> World:
    world = World(cases=cases)
    world.replay_everyone()
    return world


def row(report: H2HReport, name: str) -> RankingRow:
    return next(item for item in report.ranking if item.contestant == name)


def measure(report: H2HReport, name: str) -> MeasureRow:
    return next(item for item in report.measures if item.contestant == name)


def left_out_kinds(report: H2HReport) -> Counter[NotComparableKind]:
    return Counter(item.kind for item in report.footer.not_comparable)


class TestComparability:
    def test_config_prompt_and_grader_differences_are_left_out_and_counted(self) -> None:
        world = complete_world(cases=3)
        first_case, second_case, _ = world.case_ids
        odd_config = next(
            index
            for index, (_, replay) in enumerate(world.replays)
            if replay.case_id == first_case and replay.config.alias == "sonnet"
        )
        record_id, replay = world.replays[odd_config]
        world.replays[odd_config] = (
            record_id,
            replay.model_copy(update={"config": replay.config.model_copy(update={"model": "other"})}),
        )
        odd_prompt = next(
            index
            for index, (_, replay) in enumerate(world.replays)
            if replay.case_id == second_case and replay.config.alias == "opus"
        )
        record_id, replay = world.replays[odd_prompt]
        assert replay.prompt is not None
        world.replays[odd_prompt] = (
            record_id,
            replay.model_copy(
                update={"prompt": replay.prompt.model_copy(update={"guide_version": "v0"})}
            ),
        )
        world.judge_all()
        kept = [rid for rid, _ in world.replays]
        world.grade(kept[3])
        world.grade(
            kept[4],
            grader=make_identity(review_floor_runs=9),
            created_at=datetime(2026, 12, 1, tzinfo=UTC),
        )

        report = build_h2h_report(world.inputs())

        kinds = left_out_kinds(report)
        assert kinds[NotComparableKind.REPLAY_CONFIG] == 1
        assert kinds[NotComparableKind.REPLAY_PROMPT] == 1
        assert kinds[NotComparableKind.GRADE] == 1
        by_kind = {item.kind: item for item in report.footer.not_comparable}
        assert "model 'other'" in by_kind[NotComparableKind.REPLAY_CONFIG].detail
        assert "guide_version" in by_kind[NotComparableKind.REPLAY_PROMPT].detail

    def test_replays_whose_prompts_differ_only_in_text_are_compared(self) -> None:
        # The prompt names each replay's own sandbox branch and the date it ran.
        world = complete_world(cases=1)
        for index, (record_id, replay) in enumerate(world.replays):
            assert replay.prompt is not None
            prompt = replay.prompt.model_copy(update={"sha256": f"{index:064d}"})
            world.replays[index] = (record_id, replay.model_copy(update={"prompt": prompt}))
        world.judge_all()

        report = build_h2h_report(world.inputs())

        assert left_out_kinds(report)[NotComparableKind.REPLAY_PROMPT] == 0

    def test_a_replay_of_another_set_version_is_left_out(self) -> None:
        world = complete_world(cases=1)
        record_id, replay = world.replays[0]
        world.replays[0] = (record_id, replay.model_copy(update={"case_set_version": 2}))
        world.judge_all()

        report = build_h2h_report(world.inputs())

        assert left_out_kinds(report)[NotComparableKind.REPLAY_SET] == 1

    def test_another_reviewer_is_left_out(self) -> None:
        world = complete_world(cases=2)
        world.judge_all()
        record_id, replay = world.replays[0]
        assert replay.review_loop is not None
        other = replay.review_loop.model_copy(update={"reviewer_model": "someone-else"})
        world.replays[0] = (record_id, replay.model_copy(update={"review_loop": other}))

        report = build_h2h_report(world.inputs())

        assert left_out_kinds(report)[NotComparableKind.REPLAY_REVIEWER] == 1

    def test_judgments_of_another_prompt_hash_are_left_out(self) -> None:
        world = complete_world()
        world.judge_all()
        stale = world.judgments[0]
        newer = stale.judge.model_copy(update={"prompt_hash": "7" * 64})
        world.judgments.append(
            stale.model_copy(
                update={"judge": newer, "created_at": datetime(2026, 12, 2, tzinfo=UTC), "a": "x"}
            )
        )

        report = build_h2h_report(world.inputs())

        assert left_out_kinds(report)[NotComparableKind.JUDGE] == len(world.judgments) - 1


class TestCompleteness:
    def test_a_case_with_one_writer_not_replayed_is_left_out_of_every_table(self) -> None:
        world = World(cases=2)
        first, second = world.case_ids
        world.replay(first, "sonnet")
        world.replay(first, "opus")
        world.replay(second, "sonnet")  # opus never replayed this case
        world.judge_all()

        report = build_h2h_report(world.inputs())

        assert report.footer.cases_total == 2
        assert report.footer.cases_ranked == 1
        assert report.footer.cases_incomplete == 1
        assert all(item.cases <= 1 for item in report.ranking)
        assert measure(report, "sonnet").replays == 1

    def test_an_unranked_case_is_logged_with_its_reason(self, caplog: pytest.LogCaptureFixture) -> None:
        world = complete_world(cases=1)  # no judge records: every pair is pending

        with caplog.at_level("WARNING"):
            build_h2h_report(world.inputs())

        (message,) = [r.getMessage() for r in caplog.records if "is not ranked" in r.getMessage()]
        assert world.case_ids[0] in message
        assert "0 expected replays not recorded" in message
        assert "pairs pending" in message and " 0 pairs pending" not in message

    def test_an_unjudged_pair_makes_the_case_pending_and_incomplete(self) -> None:
        world = complete_world(cases=1)  # no judge records at all

        report = build_h2h_report(world.inputs())

        assert report.footer.cases_ranked == 0
        assert report.footer.cases_incomplete == 1

    def test_forfeit_skipped_unchanged_unknown_and_over_size_are_not_pending(self) -> None:
        world = World(cases=1)
        (case_id,) = world.case_ids
        world.replay(case_id, "sonnet", absence=AbsenceClass.CONFIG)  # forfeits its pairs
        world.replay(case_id, "opus", final=REFERENCE_DIFF, first=None)  # unknown; unchanged vs shipped
        world.judge_all()

        report = build_h2h_report(world.inputs())

        assert report.footer.cases_ranked == 1
        assert report.footer.pairs.pending == 0
        assert report.footer.pairs.forfeit == 2  # versus opus and versus shipped
        assert report.footer.pairs.unknown == 2


class TestRanking:
    def test_rows_are_ordered_by_mean_score_with_shipped_among_them(self) -> None:
        world = complete_world()
        world.judge_all({OPUS_V_SONNET: PairOutcome.A})  # opus beats sonnet; both beat shipped

        report = build_h2h_report(world.inputs())

        assert [item.contestant for item in report.ranking] == ["opus", "sonnet", SHIPPED]
        assert [item.mean for item in report.ranking] == [1.0, 0.5, 0.0]
        assert row(report, "opus").versus_next is PairVerdict.TOO_FEW_CASES
        assert report.ranking[-1].versus_next is None
        shipped_row = next(item for item in report.against_shipped if item.writer == "sonnet")
        assert (shipped_row.wins, shipped_row.ties, shipped_row.losses) == (2, 0, 0)
        assert shipped_row.win_rate == 1.0

    def test_every_writer_environment_failed_scores_no_pair_and_counts_in_no_mean(self) -> None:
        world = World(cases=2)
        scored_case, failed_case = world.case_ids
        for writer in world.writers:
            world.replay(scored_case, writer)
            world.replay(
                failed_case,
                writer,
                absence=AbsenceClass.HARNESS,
                outcome=ProducerOutcome.ENVIRONMENT_FAILED,
            )
        world.judge_all()

        report = build_h2h_report(world.inputs())

        assert report.footer.cases_ranked == 2
        assert [item.cases for item in report.ranking] == [1, 1, 1]  # shipped included
        assert report.footer.pairs.skipped == 5

    def test_an_invalid_pick_is_in_no_score_and_not_in_the_noise_share(self) -> None:
        world = complete_world()
        world.judge_all({OPUS_V_SONNET: PairOutcome.INVALID})

        report = build_h2h_report(world.inputs())

        assert report.footer.pairs.invalid == 2
        assert row(report, "opus").wins == 2  # only its pairs against the shipped code
        assert report.footer.noise_inconsistent == 0
        assert (
            report.footer.noise_pairs == 4
        )  # 6 judged pairs (the before/after pairs are unchanged) less 2 invalid

    def test_a_tie_is_not_noise_but_a_disagreement_is(self) -> None:
        world = complete_world()
        first, second = world.case_ids
        world.judge_all({OPUS_V_SONNET: PairOutcome.TIE}, only_cases=(first,))
        world.judge_all({OPUS_V_SONNET: PairOutcome.INCONSISTENT}, only_cases=(second,))

        report = build_h2h_report(world.inputs())

        assert report.footer.noise_inconsistent == 1
        assert report.footer.noise_pairs == 6
        assert report.footer.noise_share == pytest.approx(1 / 6)
        assert row(report, "opus").ties == 2
        assert row(report, "sonnet").ties == 2

    def test_a_writer_absence_is_a_loss_and_a_forfeit(self) -> None:
        world = World(cases=1)
        (case_id,) = world.case_ids
        world.replay(case_id, "sonnet", absence=AbsenceClass.CONFIG)
        world.replay(case_id, "opus")
        world.judge_all()

        report = build_h2h_report(world.inputs())

        sonnet = row(report, "sonnet")
        assert (sonnet.wins, sonnet.losses, sonnet.forfeits) == (0, 2, 2)
        assert row(report, "opus").wins == 2  # the absent sonnet, and the shipped code
        assert measure(report, "sonnet").forfeits == 1


class TestSideMeasures:
    def test_effect_of_review_counts_no_commit_as_unknown_and_first_time_pass_as_unchanged(
        self,
    ) -> None:
        world = World(cases=2)
        first, second = world.case_ids
        world.replay(first, "sonnet", first=None)  # the implement step made no commit
        world.replay(first, "opus")
        world.replay(second, "sonnet", first=diff_bytes("before"))  # the review changed it
        world.replay(second, "opus")
        world.judge_all({("sonnet", "sonnet"): PairOutcome.B})

        report = build_h2h_report(world.inputs())

        effect = {item.writer: item for item in report.review_effect}
        assert effect["sonnet"].unknown == 1
        assert effect["sonnet"].after_better == 1
        assert effect["opus"].unchanged == 2
        assert effect["opus"].revisions_run == 2

    def test_effect_of_review_counts_over_size_and_invalid_before_after_pairs(self) -> None:
        world = World(cases=2)
        first, second = world.case_ids
        for case_id in (first, second):
            world.replay(case_id, "sonnet", first=diff_bytes(f"before-{case_id}"))
            world.replay(case_id, "opus")
        world.judge_all({("sonnet", "sonnet"): PairOutcome.INVALID})
        sonnet_first = next(
            rid for rid, r in world.replays if r.case_id == second and r.config.alias == "sonnet"
        )
        recorded = next(j for j in world.judgments if j.a == f"{sonnet_first}{FIRST_REVIEW_SUFFIX}")
        world.judgments.remove(recorded)
        world.over_size.append(
            over_size(
                judge=recorded.judge,
                a=recorded.a,
                b=recorded.b,
            ).model_copy(update={"case_id": second})
        )

        report = build_h2h_report(world.inputs())

        effect = next(item for item in report.review_effect if item.writer == "sonnet")
        assert (effect.invalid, effect.over_size) == (1, 1)
        assert (effect.after_better, effect.tie, effect.before_better) == (0, 0, 0)
        assert "over size 1, invalid 1" in render_text(report)

    def test_without_grades_the_measures_are_not_measured_and_the_ranking_is_complete(self) -> None:
        world = complete_world()
        world.judge_all()

        report = build_h2h_report(world.inputs())

        assert report.footer.cases_ranked == 2
        for item in report.measures:
            assert item.graded == 0
            assert item.suite_failed.n == 0 and item.suite_failed.mean is None
            assert item.lint_total.mean is None

    def test_cost_total_is_not_measured_when_no_replay_was_priced(self) -> None:
        world = complete_world(cases=1)
        world.judge_all()
        world.replays = [
            (rid, replay.model_copy(update={"cost_usd": None})) for rid, replay in world.replays
        ]

        report = build_h2h_report(world.inputs())

        assert measure(report, "sonnet").cost_total is None

    def test_grades_give_means_with_the_n_measured(self) -> None:
        world = complete_world()
        world.judge_all()
        sonnet_ids = [rid for rid, r in world.replays if r.config.alias == "sonnet"]
        world.grade(sonnet_ids[0])
        world.grade(sonnet_ids[1])

        report = build_h2h_report(world.inputs())

        sonnet = measure(report, "sonnet")
        assert sonnet.graded == 2
        assert sonnet.suite_failed.n == 2 and sonnet.suite_failed.mean == 0
        assert sonnet.lint_total.n == 0  # lint_total is None in the grade: not measured
        assert measure(report, "opus").graded == 0

    def test_a_leak_flagged_replay_is_ranked_and_the_flag_counted(self) -> None:
        world = World(cases=1)
        (case_id,) = world.case_ids
        leak = LeakScanResult(
            verdict=LeakVerdict.LEAKED, rules_version=1, tool_calls_seen=3, hits=(), detail=""
        )
        world.replay(case_id, "sonnet", leak=leak)
        world.replay(case_id, "opus")
        world.judge_all()

        report = build_h2h_report(world.inputs())

        assert report.footer.cases_ranked == 1
        assert measure(report, "sonnet").leak_flags == 1
        assert measure(report, "opus").leak_flags == 0

    def test_judge_checks_give_agreement_and_reasons_true_with_n(self) -> None:
        world = complete_world()
        world.judge_all()
        ranked = world.case_ids[0]
        world.checks += [
            judge_check(same_pick=True).model_copy(update={"case_id": ranked}),
            judge_check(same_pick=False, a="implreplay-other").model_copy(update={"case_id": ranked}),
        ]

        report = build_h2h_report(world.inputs())

        check = report.footer.pm_check
        assert (check.pairs, check.same_pick) == (2, 1)
        assert (check.reasons, check.reasons_true, check.reasons_matter) == (2, 2, 0)

    def test_a_check_of_a_case_that_is_not_ranked_is_not_counted(self) -> None:
        world = complete_world(cases=1)
        world.judge_all()
        world.checks.append(judge_check())  # its case is not one of this benchmark's

        report = build_h2h_report(world.inputs())

        assert report.footer.pm_check.pairs == 0

    def test_reference_grades_are_left_out_when_no_implementation_is_graded(self) -> None:
        world = complete_world(cases=1)
        world.judge_all()
        inputs = replace(world.inputs(), reference_grades=[make_reference(case_id=world.case_ids[0])])

        report = build_h2h_report(inputs)

        (item,) = [i for i in report.footer.not_comparable if i.kind is NotComparableKind.GRADE]
        assert item.record_id == f"reference:{world.case_ids[0]}"

    def test_a_committed_replay_with_no_diff_raises_instead_of_pending(self) -> None:
        world = complete_world(cases=1)
        record_id, replay = world.replays[0]
        world.replays[0] = (record_id, replay.model_copy(update={"diff": None}))

        with pytest.raises(ValueError, match="committed but has no diff"):
            build_h2h_report(world.inputs())

    def test_quotes_and_picks_without_reasons_are_counted(self) -> None:
        world = complete_world(cases=1)
        world.judge_all()
        target = next(j for j in world.judgments if j.outcome is PairOutcome.A and not j.forfeit)
        index = world.judgments.index(target)
        world.judgments[index] = judgment(
            a=target.a,
            b=target.b,
            case_id=target.case_id,
            first_reasons=(reason(quote_b="x = 1"), reason("Invented.", quote_a_found=False)),
        ).model_copy(update={"a_diff": target.a_diff, "b_diff": target.b_diff})

        report = build_h2h_report(world.inputs())

        footer = report.footer
        assert footer.quotes == 3
        assert footer.quotes_found == 2
        assert footer.picks_without_reasons == footer.pairs.judged - 1
