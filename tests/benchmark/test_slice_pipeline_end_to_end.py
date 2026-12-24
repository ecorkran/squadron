"""A slice case replayed through the real ``SliceCaseRunner`` on the fixture project
(slice 426, Task 26; Task 41 extends this file with grading and judging;
the head-to-head report is slice 428 Task 32).

Sandboxes, git, cf registration under the scrubbed home, uv and pytest are real; the
runner's ``sq run P6 --until revise-code`` call is scripted (``slice_pipeline_support``). The
world is built once per module: it installs the fixture project several times.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from squadron.benchmark.h2h_report import build_h2h_report
from squadron.benchmark.h2h_report_models import SHIPPED
from squadron.benchmark.slice_runner import SLICE_UNTIL_STEP
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ProducerOutcome
from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.grade_records import ImplementationGrade
from squadron.metrology.grade_store import GradeRecordStore
from squadron.metrology.slice_case_store import SliceCaseRecordStore
from squadron.models.aliases import resolve_model_alias
from squadron.pipeline.until import UNTIL_FLAG
from tests.benchmark.slice_pipeline_grading import (
    GradedRun,
    Judged,
    grade_all,
    judge_all,
    report_inputs,
)
from tests.benchmark.slice_pipeline_support import (
    BENCHMARK_ID,
    BREAKING_LINE,
    CONFIG_BREAKING,
    CONFIG_REFERENCE,
    CONFIG_SILENT,
    SliceWorld,
    replay_world,
)

pytestmark = [pytest.mark.network, pytest.mark.host_cf]


def cf_project_names() -> list[str]:
    """The project names ``cf project list`` prints under the real home (the registry the
    replays must not touch). Only the name column: other sessions move a project's slice and
    phase columns while this test runs, but they do not add this test's sandboxes."""
    result = subprocess.run(
        ["cf", "project", "list"], capture_output=True, text=True, check=True, env=dict(os.environ)
    )
    # Two header lines; each row is a two-character current-project marker, then the name.
    # A long value wraps onto a continuation line that starts with spaces.
    bodies = [row[2:] for row in result.stdout.splitlines()[2:]]
    return sorted(body.split()[0] for body in bodies if body and not body[0].isspace())


@pytest.fixture(scope="module")
def world(tmp_path_factory: pytest.TempPathFactory, hermetic_git_config: Path) -> SliceWorld:
    before = cf_project_names()
    # Module scope runs before the function-scoped hermetic_environment, so the git
    # identity has to be pinned here or the fixture borrows the host's (none on CI).
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("GIT_CONFIG_GLOBAL", str(hermetic_git_config))
        patch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        built = replay_world(tmp_path_factory.mktemp("slice-pipeline"))
    assert cf_project_names() == before, "the replays changed the real cf registry"
    return built


def diff_of(world: SliceWorld, replay: ImplementationReplay) -> str:
    assert replay.diff is not None
    return world.setup.records.diffs.get(replay.diff.sha256).decode()


def test_the_reference_config_commits_the_reference_change(world: SliceWorld) -> None:
    replay = world.replays[CONFIG_REFERENCE.alias]
    assert replay.outcome is ProducerOutcome.COMMITTED
    assert replay.absence is None
    text = diff_of(world, replay)
    assert "+def mul(left: int, right: int)" in text
    assert "tests/test_mul.py" in text


def test_the_breaking_config_commits_a_diff_against_the_fork(world: SliceWorld) -> None:
    replay = world.replays[CONFIG_BREAKING.alias]
    assert replay.outcome is ProducerOutcome.COMMITTED
    text = diff_of(world, replay)
    assert BREAKING_LINE.strip() in text
    assert "mul" not in text


def test_the_silent_config_is_the_no_commit_absence(world: SliceWorld) -> None:
    replay = world.replays[CONFIG_SILENT.alias]
    assert replay.outcome is ProducerOutcome.NO_COMMIT
    assert replay.absence is AbsenceClass.CONFIG
    assert replay.diff is None and replay.commit_sha is None


def test_each_replay_ran_the_producer_in_its_own_tree_with_the_run_id(world: SliceWorld) -> None:
    assert len(world.producer.calls) == 3
    trees = {cwd for _, cwd in world.producer.calls}
    assert len(trees) == 3
    for argv, _ in world.producer.calls:
        assert argv[1:4] == ["run", "P6", "511"]
        assert f"{UNTIL_FLAG} {SLICE_UNTIL_STEP}".split() == argv[argv.index(UNTIL_FLAG) :][:2]
        assert "--producer-only" not in argv


def test_a_committed_replay_records_the_recipe_review_loop_of_p6(world: SliceWorld) -> None:
    """The loop's reviewer is P6's own default: a recipe, named with its reviewer's model and
    sending no single effort."""
    committed = [
        replay for _, replay in world.replays_with_ids() if replay.outcome is ProducerOutcome.COMMITTED
    ]

    assert committed
    for replay in committed:
        assert replay.review_loop is not None
        assert replay.review_loop.reviewer_alias == "sonnet-high-behavior"
        assert replay.review_loop.reviewer_model == resolve_model_alias("sonnet-high")[0]
        assert replay.review_loop.effort_sent is None


def test_a_committed_replay_records_the_tree_its_first_review_read(world: SliceWorld) -> None:
    for _, replay in world.replays_with_ids():
        if replay.outcome is not ProducerOutcome.COMMITTED:
            assert (replay.first_review_commit_sha, replay.first_review_diff) == (None, None)
            continue
        # The scripted implement step committed once and no revision followed, so the first
        # review read the final tree: both diffs are the same bytes.
        assert replay.first_review_commit_sha == replay.commit_sha
        assert replay.first_review_diff is not None and replay.diff is not None
        records = world.setup.records
        assert records.diffs.get(replay.first_review_diff.sha256) == records.diffs.get(
            replay.diff.sha256
        )


def test_the_replays_are_stored_under_the_benchmark(world: SliceWorld) -> None:
    stored = world.setup.records.replays_for("bench-0123456789abcdef")
    assert len(stored) == 3
    assert {replay.outcome for _, replay in stored} == {
        ProducerOutcome.COMMITTED,
        ProducerOutcome.NO_COMMIT,
    }


# --- Task 41: grade, judge and report the same replays --------------------------------------


@pytest.fixture(scope="module")
def graded(world: SliceWorld, tmp_path_factory: pytest.TempPathFactory) -> GradedRun:
    locks = tmp_path_factory.mktemp("locks")
    plan, summary, lines = grade_all(world, locks)
    return GradedRun(plan, summary, lines)


@pytest.fixture(scope="module")
def judged(world: SliceWorld, graded: GradedRun, tmp_path_factory: pytest.TempPathFactory) -> Judged:
    return judge_all(world, tmp_path_factory.mktemp("judge-locks"))


def grades_by_alias(world: SliceWorld) -> dict[str, ImplementationGrade]:
    """Each stored replay grade, keyed by the alias of the replay it graded."""
    aliases = {record_id: replay.config.alias for record_id, replay in world.replays_with_ids()}
    stored = GradeRecordStore(world.setup.records).grades_for(BENCHMARK_ID)
    return {aliases[grade.replay_id]: grade for _, grade in stored}


def test_grading_counts_the_breaking_replays_failing_test_and_no_other(
    world: SliceWorld, graded: GradedRun
) -> None:
    records = world.setup.records
    reference = GradeRecordStore(records).get_reference_grade(
        world.case.case_id, graded.plan.grader.digest, graded.plan.references[0].environment_digest
    )
    assert reference is not None and reference.result is not None
    assert reference.result.suite_failed == 0
    by_alias = grades_by_alias(world)
    assert set(by_alias) == {CONFIG_REFERENCE.alias, CONFIG_BREAKING.alias}, (
        "the no-commit replay is not graded"
    )
    good, broken = by_alias[CONFIG_REFERENCE.alias], by_alias[CONFIG_BREAKING.alias]
    assert good.result is not None and good.result.suite_failed == 0
    assert broken.result is not None
    assert (broken.result.suite_failed, broken.result.suite_errors) == (1, 0)
    assert broken.result.suite_passed == good.result.suite_passed - 1
    assert (graded.summary.references_graded, graded.summary.replays_graded) == (1, 2)


def test_every_pair_with_the_silent_replay_is_a_forfeit_and_the_rest_are_judged(
    world: SliceWorld, judged: Judged
) -> None:
    silent_id = next(
        record_id
        for record_id, replay in world.replays_with_ids()
        if replay.config.alias == CONFIG_SILENT.alias
    )
    judgments = SliceCaseRecordStore(world.setup.records).diff_judgments_for(BENCHMARK_ID)
    # The "reference" writer replays the shipped diff itself, so its pair against the shipped
    # code is unchanged: no call, no record (slice 428 D8).
    assert len(judgments) == 5
    with_silent = [j for j in judgments if silent_id in (j.a, j.b)]
    others = [j for j in judgments if silent_id not in (j.a, j.b)]
    assert len(with_silent) == 3 and all(j.forfeit for j in with_silent)
    assert len(others) == 2 and not any(j.forfeit for j in others)
    assert len(judged.dispatcher.prompts) == 4, (
        "two judged pairs, two orders each, no call for a forfeit or an unchanged pair"
    )
    assert (judged.result.summary.judged, judged.result.summary.forfeits) == (2, 3)
    # Unchanged: that pair, and the two reviewed replays whose review changed nothing; the
    # silent replay has no before-review result, so its before/after pair is unknown.
    assert (judged.result.unchanged, judged.result.unknown) == (3, 1)
    bound, *pair_lines = judged.lines
    assert "pairs 5 (3 forfeits)" in bound, "the bound is the first thing printed"
    assert len(pair_lines) == 5


def test_the_report_ranks_the_case_from_the_stored_records(
    world: SliceWorld, graded: GradedRun, judged: Judged
) -> None:
    report = build_h2h_report(report_inputs(world))

    footer = report.footer
    assert (footer.cases_ranked, footer.cases_incomplete) == (1, 0)
    # The pair counts the judge's own run printed, now read back from the records alone.
    assert footer.pairs.judged == 2 and footer.pairs.forfeit == 3
    assert footer.pairs.unchanged == 3 and footer.pairs.unknown == 1
    assert footer.pairs.pending == 0
    by_name = {row.contestant: row for row in report.ranking}
    assert set(by_name) == {CONFIG_REFERENCE.alias, CONFIG_BREAKING.alias, CONFIG_SILENT.alias, SHIPPED}
    assert by_name[CONFIG_SILENT.alias].forfeits == 3  # against both writers and the shipped code
    measures = {row.contestant: row for row in report.measures}
    assert measures[CONFIG_BREAKING.alias].suite_failed.mean == 1
    assert measures[CONFIG_REFERENCE.alias].suite_failed.mean == 0
    assert measures[SHIPPED].graded == 1 and measures[SHIPPED].suite_failed.mean == 0
    assert measures[CONFIG_SILENT.alias].forfeits == 1
