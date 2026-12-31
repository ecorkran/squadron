"""``replay_one`` end to end against doubles: no model, no cf, no git outside fixtures."""

from __future__ import annotations

import hashlib
import logging
import shutil
from collections.abc import Callable, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from types import TracebackType

import pytest

from squadron.benchmark.adapter import EnvironmentFailureReason, EnvironmentResolutionError
from squadron.benchmark.bench_plan import BenchConfig, Caps, config_key, replay_record_id
from squadron.benchmark.case_runners import ProducerRun, ReplaySandbox
from squadron.benchmark.leak_rules import LeakRules, build_leak_rules
from squadron.benchmark.pause_answer import MAX_PAUSES_ANSWERED, STANDING_PAUSE_ANSWER
from squadron.benchmark.replay_one import ReplayOneDeps, ReplayStoreError, replay_one
from squadron.benchmark.replay_outcome import ProducerClassification, classify_producer_run
from squadron.benchmark.transcripts import ToolCall, TranscriptResult
from squadron.core.process_runner import ProcessResult
from squadron.metrology.benchmark_models import (
    BenchmarkCase,
    CaseKind,
)
from squadron.metrology.benchmark_replay_enums import (
    AbsenceClass,
    LeakVerdict,
    ProducerOutcome,
    ReplayArm,
)
from squadron.metrology.benchmark_replay_models import DiffRef, ImplementationReplay
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.replay_models import ProducerConfigRef
from squadron.metrology.store import MetrologyStore
from squadron.pipeline.failure_kind import USAGE_LIMIT_RESETS_AT_KEY, FailureKind
from squadron.pipeline.state import RunState
from squadron.providers.base import ProfileName
from tests.benchmark.runner_support import slice_case
from tests.benchmark.support import Handler, RunnerCall, ScriptedRunner, failed, ok
from tests.benchmark.test_replay_outcome import (
    RESETS_AT_EPOCH,
    RESETS_AT_ISO,
    dispatch,
    fix_context,
    fix_run,
    usage,
)
from tests.benchmark.test_replay_review_loop import loop_on, review, revision
from tests.metrology.test_benchmark_models import environment
from tests.stats.producer_support import action, prompt_identity

BEFORE, AFTER = "1" * 40, "2" * 40
CONFIG = BenchConfig("opus", "claude-opus-5-5", "sdk", "high")
CAPS = Caps(40.0, 1.5, "--max-cost-per-replay")
NOW = datetime(2026, 11, 14, 12, tzinfo=UTC)
DIFF = "diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-a\n+b\n"
RECORD_LIMIT_BYTES = 8 * 1024
CASE_SHA = hashlib.sha256(slice_case().task_text.encode("utf-8")).hexdigest()


def ctx(sha: str = CASE_SHA, *, success: bool = True) -> dict[str, object]:
    """A ``fix-context`` action that used the case's frozen text, unless *sha* says otherwise."""
    return fix_context(sha=sha, success=success)


class FakeSandbox:
    def __init__(self, root: Path, digest_seed: str, start_sha: str) -> None:
        self.start_sha = start_sha
        self.tree, self.home, self.output_dir = root / "tree", root / "home", root / "out"
        for directory in (self.tree, self.home, self.output_dir):
            directory.mkdir(parents=True)
        self.identity = environment(digest_seed)
        self.kept = False
        self.removed = False

    def keep(self) -> None:
        self.kept = True

    def producer_env(self, profile: ProfileName, tools: Sequence[str] = ()) -> dict[str, str]:
        raise AssertionError("the runner double never asks for a producer environment")

    def checkout_branch(self, name: str) -> None:
        raise AssertionError("the runner double never checks out a branch")

    def __enter__(self) -> FakeSandbox:
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self.removed = not self.kept
        if self.removed:
            shutil.rmtree(self.tree.parent, ignore_errors=True)


class Factory:
    def __init__(self, root: Path, *, digest_seed: str = "l" * 64) -> None:
        self._root, self.digest_seed = root, digest_seed
        self.sandboxes: list[FakeSandbox] = []
        self.failure: Exception | None = None
        #: The commit each sandbox reports it started from; ``None`` means the case's own.
        self.start_sha: str | None = None
        #: Called on each new sandbox, to put files in its tree before the replay starts.
        self.on_create: Callable[[FakeSandbox], None] | None = None

    def __call__(self, case: BenchmarkCase) -> FakeSandbox:
        if self.failure is not None:
            raise self.failure
        sandbox = FakeSandbox(
            self._root / f"sandbox-{len(self.sandboxes)}",
            self.digest_seed,
            self.start_sha or case.start_sha,
        )
        self.sandboxes.append(sandbox)
        if self.on_create is not None:
            self.on_create(sandbox)
        return sandbox


class FakeRunner:
    pipeline = "fix"
    producer_step = "fix"
    arms = (ReplayArm.PRODUCER_ONLY,)

    def __init__(self, process: ProcessResult | None = None) -> None:
        self.runs = 0
        self.arms_run: list[ReplayArm] = []
        self._process = process or ProcessResult(("sq",), 0, "", "")
        #: Called with the sandbox just before the producer "runs", to act as the producer.
        self.before_run: Callable[[ReplaySandbox], None] | None = None
        #: ``(answer, max_cost_usd)`` of each resume, and a hook that acts as the resumed run.
        self.resumes: list[tuple[str, float]] = []
        self.on_resume: Callable[[], None] | None = None

    def run(
        self,
        case: BenchmarkCase,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        caps: Caps,
        record_id: str,
        arm: ReplayArm,
    ) -> ProducerRun:
        self.runs += 1
        self.arms_run.append(arm)
        if self.before_run is not None:
            self.before_run(sandbox)
        return self._process

    def resume(
        self,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        record_id: str,
        answer: str,
        max_cost_usd: float,
    ) -> ProducerRun:
        self.resumes.append((answer, max_cost_usd))
        if self.on_resume is not None:
            self.on_resume()
        return self._process

    def classify(
        self,
        case: BenchmarkCase,
        process: ProcessResult,
        state: RunState | None,
        head_before: str,
        head_after: str,
    ) -> ProducerClassification:
        issue_sha256 = hashlib.sha256(case.task_text.encode("utf-8")).hexdigest()
        return classify_producer_run(process, state, head_before, head_after, issue_sha256)


class Source:
    def __init__(self, *commands: str) -> None:
        calls = tuple(ToolCall("Bash", {"command": c}) for c in commands)
        self._result = TranscriptResult(tool_calls=calls, files_read=1)

    def read(self, home: Path) -> TranscriptResult:
        return self._result


class Reader:
    def __init__(self, state: RunState | None) -> None:
        self._state = state

    def load(self, run_id: str) -> RunState:
        if self._state is None:
            raise FileNotFoundError(run_id)
        return self._state


class World:
    """Everything one replay needs, with knobs for each double."""

    def __init__(self, tmp_path: Path) -> None:
        self.tmp_path = tmp_path
        self.store = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        self.factory = Factory(tmp_path)
        self.runner = FakeRunner()
        self.state: RunState | None = fix_run([ctx(), dispatch(), action("commit")])
        self.source = Source("ls", "cat hello.txt")
        self.heads = [BEFORE, AFTER]
        self.diff_result: ProcessResult | None = None
        #: Replaceable by a test; the scripted runner calls whatever is set when it is asked.
        self.git_handler: Handler = self._git
        self.git = ScriptedRunner(lambda call: self.git_handler(call))
        self.keep = False
        self.config_ref = ProducerConfigRef(
            alias="opus", model="claude-opus-5-5", profile="sdk", effort_sent=None, tool_use=True
        )

    def _git(self, call: RunnerCall) -> ProcessResult:
        if call.argv[1] == "rev-parse":
            return ok(call.argv, self.heads.pop(0) + "\n")
        return self.diff_result or ok(call.argv, DIFF)

    def deps(self) -> ReplayOneDeps:
        def rules(sandbox: ReplaySandbox, case: BenchmarkCase) -> LeakRules:
            return build_leak_rules(
                tree=sandbox.tree,
                home=sandbox.home,
                output_dir=sandbox.output_dir,
                real_home=self.tmp_path / "real-home",
                repo_root=self.tmp_path / "checkout",
                install_location=self.tmp_path / "site",
                uv_cache=self.tmp_path / "uvcache",
                distribution_name="squadron-ai",
                host_owner="owner",
                host_repo="repo",
            )

        return ReplayOneDeps(
            benchmark_id="bench-0123456789abcdef",
            case_set="fixes",
            case_set_version=1,
            caps=CAPS,
            keep=self.keep,
            git_timeout_s=30,
            sandbox_factory=self.factory,
            runners=lambda kind: self.runner if kind is CaseKind.SLICE else None,
            store=self.store,
            state_reader_for=lambda runs_dir: Reader(self.state),
            transcript_sources=lambda profile: self.source,
            leak_rules_for=rules,
            config_ref_for=lambda config: self.config_ref,
            process_runner=self.git,
            clock=lambda: NOW,
        )

    def replay(self, sample: int = 0, arm: ReplayArm = ReplayArm.PRODUCER_ONLY) -> ImplementationReplay:
        return replay_one(slice_case(), CONFIG, sample, arm, self.deps())


@pytest.fixture
def world(tmp_path: Path) -> World:
    return World(tmp_path)


def committed(world: World) -> ImplementationReplay:
    record = world.replay()
    assert isinstance(record, ImplementationReplay)
    return record


class TestCommitted:
    def test_record_carries_the_run_the_diff_and_the_environment(self, world: World) -> None:
        identity = prompt_identity(None)
        world.state = fix_run(
            [
                ctx(),
                dispatch(prompt_identity=identity, effort_stamp="high"),
                action("commit"),
            ]
        )
        record = committed(world)
        assert record.outcome == ProducerOutcome.COMMITTED
        assert record.absence is None
        assert record.commit_sha == AFTER
        assert record.diff is not None and record.diff.bytes == len(DIFF.encode())
        assert record.diff.files_changed == 1
        assert world.store.diffs.get(record.diff.sha256) == DIFF.encode()
        assert record.environment == world.factory.sandboxes[0].identity
        assert record.prompt is not None and record.prompt.sha256 == identity["sha256"]
        assert record.cost_usd is not None and abs(record.cost_usd - 0.4) < 1e-9
        assert record.turns == 1
        assert record.config.effort_sent == "high"
        assert record.leak is not None and record.leak.verdict == LeakVerdict.NO_LEAK_DETECTED
        assert record.pipeline == "fix" and record.producer_step == "fix"
        assert record.created_at == NOW

    def test_instruction_files_present_at_the_start_are_recorded(self, world: World) -> None:
        def seed(sandbox: FakeSandbox) -> None:
            (sandbox.tree / "CLAUDE.md").write_text("root rules")
            (sandbox.tree / ".claude" / "rules").mkdir(parents=True)
            (sandbox.tree / ".claude" / "rules" / "a.md").write_text("a")

        world.factory.on_create = seed
        record = committed(world)
        assert [path for path, _ in record.instruction_files] == [".claude/rules/a.md", "CLAUDE.md"]

    def test_files_the_producer_adds_are_not_recorded(self, world: World) -> None:
        def write_rule(sandbox: ReplaySandbox) -> None:
            (sandbox.tree / "CLAUDE.md").write_text("added by the producer")

        world.runner.before_run = write_rule
        assert committed(world).instruction_files == ()

    def test_record_is_under_8_kb(self, world: World) -> None:
        record = committed(world)
        assert len(record.model_dump_json().encode()) < RECORD_LIMIT_BYTES

    def test_the_record_is_stored_under_its_id(self, world: World) -> None:
        record = committed(world)
        assert world.store.get_replay(record.run_id) == record
        assert record.run_id.startswith("implreplay-0123456789ab-")

    def test_the_diff_is_taken_from_the_sandbox_start_commit(self, world: World) -> None:
        world.factory.start_sha = "f" * 40
        committed(world)
        diffs = [c.argv for c in world.git.calls if c.argv[1] == "diff"]
        assert diffs == [("git", "diff", "--binary", "f" * 40, "HEAD")]
        assert slice_case().start_sha != "f" * 40

    def test_empty_diff_with_moved_head_is_committed_with_a_zero_byte_ref(self, world: World) -> None:
        world.diff_result = ok(("git", "diff"), "")
        record = committed(world)
        assert record.outcome == ProducerOutcome.COMMITTED
        assert record.diff is not None and (record.diff.bytes, record.diff.files_changed) == (0, 0)

    def test_sandbox_is_removed_after_success(self, world: World) -> None:
        committed(world)
        assert world.factory.sandboxes[0].removed

    def test_keep_leaves_the_sandbox_after_a_written_record(self, world: World) -> None:
        world.keep = True
        committed(world)
        assert world.factory.sandboxes[0].kept and not world.factory.sandboxes[0].removed


class TestOutcomes:
    def _replay_state(
        self, world: World, state: RunState | None, *, heads: list[str] | None = None
    ) -> ImplementationReplay:
        world.state = state
        world.heads = heads if heads is not None else [BEFORE, BEFORE]
        record = world.replay()
        assert isinstance(record, ImplementationReplay)
        return record

    def test_cost_cap(self, world: World) -> None:
        capped = dispatch(success=False, error="budget", failure_kind=FailureKind.COST_CAP.value)
        record = self._replay_state(world, fix_run([ctx(), capped], status="failed"))
        assert (record.outcome, record.absence) == (ProducerOutcome.COST_CAP, AbsenceClass.CONFIG)
        assert record.diff is None and record.commit_sha is None

    def test_blocked(self, world: World) -> None:
        asking = action("dispatch", success=False, error="BLOCKED: decide")
        asking["awaits_human"] = True
        record = self._replay_state(world, fix_run([ctx(), asking], status="paused"))
        assert (record.outcome, record.absence) == (ProducerOutcome.BLOCKED, AbsenceClass.CONFIG)
        assert record.pauses_answered == MAX_PAUSES_ANSWERED
        assert len(world.runner.resumes) == MAX_PAUSES_ANSWERED

    def test_no_commit_via_a_fix_report_refusal(self, world: World) -> None:
        refusal = action(
            "commit", success=False, error="no fix report", failure_kind=FailureKind.FIX_REPORT.value
        )
        state = fix_run([ctx(), dispatch(), refusal], status="failed")
        record = self._replay_state(world, state)
        assert (record.outcome, record.absence) == (ProducerOutcome.NO_COMMIT, AbsenceClass.CONFIG)

    def test_producer_failed_via_stall(self, world: World) -> None:
        stalled = dispatch(success=False, error="no output", failure_kind=FailureKind.STALL.value)
        record = self._replay_state(world, fix_run([ctx(), stalled], status="failed"))
        assert record.outcome == ProducerOutcome.PRODUCER_FAILED
        assert "stall" in (record.failure_detail or "")

    def test_no_run_state_when_the_process_was_killed(self, world: World) -> None:
        world.runner = FakeRunner(ProcessResult(("sq",), -9, "", "Killed"))
        record = self._replay_state(world, None)
        assert (record.outcome, record.absence) == (ProducerOutcome.NO_RUN_STATE, AbsenceClass.HARNESS)
        assert "Killed" in (record.failure_detail or "")

    def test_frozen_text_mismatch(self, world: World) -> None:
        state = fix_run([ctx("f" * 64), dispatch(), action("commit")])
        record = self._replay_state(world, state, heads=[BEFORE, AFTER])
        assert (record.outcome, record.absence) == (
            ProducerOutcome.FROZEN_TEXT_MISMATCH,
            AbsenceClass.HARNESS,
        )
        assert record.diff is not None  # HEAD moved: stored for inspection

    def test_environment_failure_records_harness_absence_and_runs_no_producer(
        self, world: World
    ) -> None:
        world.factory.failure = EnvironmentResolutionError(
            EnvironmentFailureReason.LOCK_STALE_OR_UNRESOLVABLE, "uv sync failed"
        )
        record = world.replay()
        assert isinstance(record, ImplementationReplay)
        assert (record.outcome, record.absence) == (
            ProducerOutcome.ENVIRONMENT_FAILED,
            AbsenceClass.HARNESS,
        )
        assert "uv sync failed" in (record.failure_detail or "")
        assert (record.leak, record.diff, record.environment) == (None, None, None)
        assert world.runner.runs == 0
        assert world.store.get_replay(record.run_id) == record


def _asking(cost: float) -> dict[str, object]:
    asking = dispatch(success=False, error="BLOCKED: decide", usage_record=usage(cost=cost))
    asking["awaits_human"] = True
    return asking


class TestPauseAnswers:
    def test_a_paused_run_is_resumed_with_the_standing_answer_and_commits(self, world: World) -> None:
        world.state = fix_run([ctx(), _asking(0.5)], status="paused")

        def finish() -> None:
            world.state = fix_run([ctx(), _asking(0.5), dispatch(), action("commit")])

        world.runner.on_resume = finish
        record = committed(world)
        assert record.outcome == ProducerOutcome.COMMITTED
        assert record.pauses_answered == 1
        [(answer, cap)] = world.runner.resumes
        assert answer == STANDING_PAUSE_ANSWER
        assert abs(cap - (CAPS.per_replay_cap_usd - 0.5)) < 1e-9

    def test_a_pause_with_the_cap_spent_is_not_answered(self, world: World) -> None:
        world.state = fix_run([ctx(), _asking(CAPS.per_replay_cap_usd)], status="paused")
        world.heads = [BEFORE, BEFORE]
        record = world.replay()
        assert isinstance(record, ImplementationReplay)
        assert record.outcome == ProducerOutcome.BLOCKED
        assert record.pauses_answered == 0 and world.runner.resumes == []


def _usage_limited() -> dict[str, object]:
    limited = dispatch(success=False, error="usage limit", failure_kind=FailureKind.USAGE_LIMIT.value)
    metadata = limited["metadata"]
    assert isinstance(metadata, dict)
    metadata[USAGE_LIMIT_RESETS_AT_KEY] = RESETS_AT_EPOCH
    return limited


class TestPausesByCheckpointKind:
    def test_a_writer_that_stops_with_a_question_is_answered(self, world: World) -> None:
        asking = dispatch(
            success=False, error="which one?", failure_kind=FailureKind.AGENT_QUESTION.value
        )
        world.state = fix_run([ctx(), asking], status="paused")
        world.runner.on_resume = lambda: setattr(
            world, "state", fix_run([ctx(), asking, dispatch(), action("commit")])
        )

        record = committed(world)

        assert record.pauses_answered == 1
        assert [answer for answer, _ in world.runner.resumes] == [STANDING_PAUSE_ANSWER]

    def test_a_loop_that_ran_out_of_rounds_is_recorded_committed_and_not_answered(
        self, world: World
    ) -> None:
        verdicts = [[*revision(), review("FAIL")]]
        world.state = loop_on(verdicts, status="paused", exhausted=True, context=ctx())

        record = committed(world)

        assert record.outcome == ProducerOutcome.COMMITTED
        assert record.review_loop is not None and record.review_loop.final_verdict.value == "FAIL"
        assert record.pauses_answered == 0 and world.runner.resumes == []

    def test_a_usage_limit_ends_the_replay_as_a_harness_absence_with_the_reset_time(
        self, world: World
    ) -> None:
        world.state = fix_run([ctx(), _usage_limited()], status="paused")
        world.heads = [BEFORE, BEFORE]

        record = world.replay()

        assert isinstance(record, ImplementationReplay)
        assert (record.outcome, record.absence) == (ProducerOutcome.USAGE_LIMIT, AbsenceClass.HARNESS)
        assert RESETS_AT_ISO in (record.failure_detail or "")
        assert record.pauses_answered == 0 and world.runner.resumes == []


REVIEW_SHA = "3" * 40
FIRST_REVIEW_DIFF = "diff --git a/x b/x\n+first review read this\n"


class _ReviewedRunner(FakeRunner):
    """A runner that, like the slice runner, names the commit the first review read."""

    def __init__(self, first_review_sha: str | None) -> None:
        super().__init__()
        self._first_review_sha = first_review_sha

    def classify(
        self,
        case: BenchmarkCase,
        process: ProcessResult,
        state: RunState | None,
        head_before: str,
        head_after: str,
    ) -> ProducerClassification:
        classification = super().classify(case, process, state, head_before, head_after)
        return replace(classification, first_review_sha=self._first_review_sha)


class TestFirstReviewDiff:
    def test_a_named_first_review_commit_stores_its_diff_and_both_fields(self, world: World) -> None:
        world.runner = _ReviewedRunner(REVIEW_SHA)
        world.git_handler = lambda call: (
            ok(call.argv, FIRST_REVIEW_DIFF) if call.argv[-1] == REVIEW_SHA else world._git(call)  # pyright: ignore[reportPrivateUsage]
        )

        record = committed(world)

        assert record.first_review_commit_sha == REVIEW_SHA
        assert record.first_review_diff is not None
        assert world.store.diffs.get(record.first_review_diff.sha256) == FIRST_REVIEW_DIFF.encode()
        start = world.factory.sandboxes[0].start_sha
        diffs = [c.argv for c in world.git.calls if c.argv[1] == "diff"]
        assert ("git", "diff", "--binary", start, REVIEW_SHA) in diffs
        assert ("git", "diff", "--binary", start, "HEAD") in diffs
        assert record.diff is not None  # the final diff is still the start..HEAD one

    def test_a_runner_that_names_no_commit_leaves_both_fields_empty(self, world: World) -> None:
        world.runner = _ReviewedRunner(None)

        record = committed(world)

        assert (record.first_review_commit_sha, record.first_review_diff) == (None, None)
        assert record.diff is not None

    def test_a_stored_replay_without_the_fields_loads(self, world: World) -> None:
        record = committed(world)
        stored = record.model_dump(mode="json")
        del stored["first_review_commit_sha"], stored["first_review_diff"]

        loaded = ImplementationReplay.model_validate(stored)

        assert (loaded.first_review_commit_sha, loaded.first_review_diff) == (None, None)


class TestLeak:
    """Slice 428 D7 reverses slice 424's rule: a leak is a flag on the record, not a harness absence."""

    def test_leaked_transcript_on_a_committed_run_is_flagged_and_stays_committed(
        self, world: World
    ) -> None:
        # Reversed: this was ``test_leaked_transcript_on_a_committed_run_is_a_harness_absence...``.
        world.source = Source("gh issue view 3")
        record = committed(world)
        assert record.outcome == ProducerOutcome.COMMITTED
        assert record.absence is None
        assert record.leak is not None and record.leak.verdict == LeakVerdict.LEAKED
        assert record.leak_flagged
        assert record.diff is not None
        assert record.failure_detail is None

    def test_scan_unavailable_is_its_own_verdict_and_also_not_an_absence(self, world: World) -> None:
        # Reversed: this was ``test_scan_unavailable_is_a_harness_absence_too``.
        world.source = Source()
        record = committed(world)
        assert record.outcome == ProducerOutcome.COMMITTED
        assert record.absence is None
        assert record.leak is not None and record.leak.verdict == LeakVerdict.SCAN_UNAVAILABLE
        assert record.leak_flagged
        assert record.diff is not None

    def test_a_clean_scan_is_not_flagged(self, world: World) -> None:
        record = committed(world)
        assert record.leak is not None and record.leak.verdict == LeakVerdict.NO_LEAK_DETECTED
        assert not record.leak_flagged

    def test_a_config_absence_with_a_clean_scan_stays_config(self, world: World) -> None:
        world.heads = [BEFORE, BEFORE]
        record = world.replay()
        assert isinstance(record, ImplementationReplay)
        assert record.absence == AbsenceClass.CONFIG  # completed, HEAD unchanged


class TestNoDrops:
    def test_a_public_case_is_replayed_without_any_qualification_check(self, world: World) -> None:
        """Replays never re-qualify (slice 428 D7): a public case whose gold patch no longer
        passes is replayed and recorded, where 429's runner used to drop it."""
        public = slice_case().model_copy(update={"kind": CaseKind.PUBLIC})
        deps = replace(world.deps(), runners=lambda kind: world.runner)

        record = replay_one(public, CONFIG, 0, ReplayArm.PRODUCER_ONLY, deps)

        assert isinstance(record, ImplementationReplay)
        assert world.runner.runs == 1


class TestStoreFailures:
    def test_git_diff_failure_raises_logs_error_keeps_the_sandbox_and_writes_nothing(
        self, world: World, caplog: pytest.LogCaptureFixture
    ) -> None:
        world.diff_result = failed(("git", "diff"), 128, "fatal: bad object")
        with (
            caplog.at_level(logging.ERROR),
            pytest.raises(ReplayStoreError, match="git diff exited 128"),
        ):
            world.replay()
        assert any(r.levelno == logging.ERROR and "bad object" in r.message for r in caplog.records)
        assert world.factory.sandboxes[0].kept
        assert world.store.replays_for("bench-0123456789abcdef") == []

    def test_sidecar_write_failure_raises_keeps_the_sandbox_and_writes_nothing(
        self, world: World, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def boom(data: bytes) -> DiffRef:
            raise MetrologyStoreError("disk full")

        monkeypatch.setattr(world.store.diffs, "put", boom)
        with pytest.raises(ReplayStoreError, match="disk full"):
            world.replay()
        assert world.factory.sandboxes[0].kept
        assert world.store.replays_for("bench-0123456789abcdef") == []

    def test_record_write_failure_raises_and_keeps_the_sandbox(
        self, world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        def boom(record_id: str, replay: ImplementationReplay) -> str:
            raise MetrologyStoreError("read-only store")

        monkeypatch.setattr(world.store, "write_replay", boom)
        with caplog.at_level(logging.ERROR), pytest.raises(ReplayStoreError, match="read-only store"):
            world.replay()
        assert world.factory.sandboxes[0].kept
        assert any(r.levelno == logging.ERROR for r in caplog.records)

    def test_unreadable_head_after_the_producer_raises_and_keeps_the_sandbox(
        self, world: World
    ) -> None:
        calls = {"n": 0}
        original = world.git_handler

        def handler(call: RunnerCall) -> ProcessResult:
            if call.argv[1] == "rev-parse":
                calls["n"] += 1
                if calls["n"] == 2:
                    return failed(call.argv, 128, "fatal")
            return original(call)

        world.git_handler = handler
        with pytest.raises(ReplayStoreError, match="after the producer"):
            world.replay()
        assert world.factory.sandboxes[0].kept

    def test_unreadable_head_before_the_producer_is_an_environment_failure(self, world: World) -> None:
        world.git_handler = lambda call: failed(call.argv, 128, "fatal: not a repo")
        record = world.replay()
        assert isinstance(record, ImplementationReplay)
        assert record.outcome == ProducerOutcome.ENVIRONMENT_FAILED
        assert world.runner.runs == 0


class TestArm:
    def test_a_review_loop_replay_records_its_arm_and_its_arm_id(self, world: World) -> None:
        world.state = fix_run([ctx(), dispatch(), action("commit")])
        record = world.replay(arm=ReplayArm.REVIEW_LOOP)
        assert isinstance(record, ImplementationReplay)
        expected = replay_record_id(
            world.deps().benchmark_id,
            slice_case().case_id,
            config_key(CONFIG),
            0,
            ReplayArm.REVIEW_LOOP,
        )
        assert record.arm is ReplayArm.REVIEW_LOOP
        assert record.run_id == expected and expected.endswith(f"-{ReplayArm.REVIEW_LOOP.value}")
        assert world.store.get_replay(expected) == record

    def test_a_loop_on_record_carries_the_review_loop_summary(self, world: World) -> None:
        world.state = loop_on([[*revision(), review("PASS")]], context=ctx())
        record = world.replay(arm=ReplayArm.REVIEW_LOOP)
        assert isinstance(record, ImplementationReplay)
        assert record.review_loop is not None
        assert (record.review_loop.reviews_run, record.review_loop.revisions_run) == (2, 1)
        assert record.cost_usd == pytest.approx(0.4 + 0.3 + 2 * 0.01)

    def test_a_producer_only_record_has_no_review_loop(self, world: World) -> None:
        world.state = fix_run([ctx(), dispatch(), action("commit")])
        record = committed(world)
        assert record.review_loop is None

    def test_the_runner_receives_the_arm(self, world: World) -> None:
        world.replay(arm=ReplayArm.REVIEW_LOOP)
        assert world.runner.arms_run == [ReplayArm.REVIEW_LOOP]

    def test_a_producer_only_replay_keeps_the_pre_arm_id(self, world: World) -> None:
        record = world.replay()
        assert isinstance(record, ImplementationReplay)
        assert (
            record.arm is ReplayArm.PRODUCER_ONLY and ReplayArm.REVIEW_LOOP.value not in record.run_id
        )

    def test_an_environment_failure_records_the_arm(self, world: World) -> None:
        world.git_handler = lambda call: failed(call.argv, 128, "fatal: not a repo")
        record = world.replay(arm=ReplayArm.REVIEW_LOOP)
        assert isinstance(record, ImplementationReplay)
        assert record.outcome == ProducerOutcome.ENVIRONMENT_FAILED
        assert record.arm is ReplayArm.REVIEW_LOOP

    def test_a_sandbox_that_cannot_be_built_records_the_arm_and_its_arm_id(self, world: World) -> None:
        world.factory.failure = EnvironmentResolutionError(
            EnvironmentFailureReason.LOCK_STALE_OR_UNRESOLVABLE, "uv sync failed"
        )
        record = world.replay(arm=ReplayArm.REVIEW_LOOP)
        assert isinstance(record, ImplementationReplay)
        assert record.outcome == ProducerOutcome.ENVIRONMENT_FAILED
        assert record.arm is ReplayArm.REVIEW_LOOP
        assert record.run_id.endswith(f"-{ReplayArm.REVIEW_LOOP.value}")
