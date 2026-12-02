"""``SliceCaseRunner.run``: registration under the scrubbed home, then producer-only ``P6``
(slice 426, Task 24)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.benchmark.fix_case_runner import FixCaseRunner
from squadron.benchmark.slice_runner import (
    BASE_BRANCH_PREFIX,
    CF_TOOLS,
    SLICE_PIPELINE,
    SLICE_PRODUCER_STEP,
    SliceCaseRunner,
)
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind, CaseProvenance
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.pipeline.git_ops import branch_work_count
from squadron.pr.branch import parse_slice_branch
from squadron.replay.history_free_sandbox import SandboxError
from tests.benchmark.slice_qualify_support import typical_setup
from tests.benchmark.slice_repos import two_parent_landing
from tests.benchmark.slice_runner_support import (
    CAPS,
    CONFIG,
    DESIGN,
    SLICE_BRANCH,
    SLICE_INDEX,
    SQ_PATH,
    CfRecorder,
    Events,
    Invoker,
    SandboxDouble,
    make_tools_dir,
    registration_factory,
    slice_case,
)


def _runner(tmp_path: Path, recorder: CfRecorder, invoker: Invoker) -> SliceCaseRunner:
    setup = typical_setup(tmp_path / "setup", two_parent_landing(tmp_path / "repo"))
    return SliceCaseRunner(
        sq_path=SQ_PATH,
        invoker=invoker,
        runner=SubprocessRunner(),
        registration_for=registration_factory(recorder),
        qualify_deps=setup.deps,
        candidate_for=lambda case: setup.candidate,
    )


def _sandbox(
    tmp_path: Path, *, detached: bool, name: str = "sandbox-1", branch: str = "main"
) -> SandboxDouble:
    return SandboxDouble(
        tmp_path / "sandboxes", name, make_tools_dir(tmp_path), detached=detached, branch=branch
    )


@pytest.fixture
def events() -> Events:
    return Events()


def test_the_producer_runs_with_the_exact_argv_cwd_and_scrubbed_env(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True)

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
    )

    ((argv, cwd, env),) = invoker.calls
    assert argv == [
        SQ_PATH, "run", "P6", str(SLICE_INDEX), "-m", "opus", "--producer-only",
        "--max-cost", "8.0", "--run-id", "implreplay-r1", "--no-pause-hook",
    ]  # fmt: skip
    assert cwd == sandbox.tree
    assert env is not None
    assert env["HOME"] == str(sandbox.home)
    assert (sandbox.home / "bin" / "cf").is_symlink()
    assert (sandbox.home / "bin" / "node").is_symlink()
    assert sandbox.tool_requests == [CF_TOOLS]


def test_registration_happens_before_the_producer_and_under_the_same_env(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True)

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
    )

    assert events.items[-1] == "sq run"
    assert [event.split()[1] for event in events.items[:-1]] == ["init", "config", "set"]
    producer_env = invoker.calls[0][2]
    assert all(call.env == producer_env and call.replace_env for call in recorder.calls)
    assert {call.cwd for call in recorder.calls} == {str(sandbox.tree)}


def _registered_target(recorder: CfRecorder) -> str:
    set_branch = next(
        c for c in recorder.calls if c.argv[1:4] == ("config", "set", "git.integration_branch")
    )
    return set_branch.argv[-1]


def test_a_tree_on_a_branch_registers_that_branch_and_works_on_the_slice_branch(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=False, branch="main")

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
    )

    assert sandbox.created_branches == [SLICE_BRANCH]
    assert sandbox.branch() == SLICE_BRANCH
    assert _registered_target(recorder) == "main"


def test_a_detached_tree_gets_a_base_target_and_the_branch_cf_names_for_the_slice(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True, name="sandbox-9")

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
    )

    base = f"{BASE_BRANCH_PREFIX}sandbox-9"
    assert sandbox.created_branches == [base, SLICE_BRANCH]
    assert sandbox.branch() == SLICE_BRANCH
    assert parse_slice_branch(SLICE_BRANCH) == SLICE_INDEX  # what --producer-only checks
    assert _registered_target(recorder) == base
    # P6's implement step counts the slice branch's work against the target before it
    # dispatches; at the start commit that count must succeed and be zero.
    assert branch_work_count(SLICE_BRANCH, base, cwd=str(sandbox.tree)) == 0


def test_a_tree_without_the_slice_design_is_a_harness_absence_and_no_producer(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True)
    (sandbox.tree / DESIGN).unlink()

    with pytest.raises(SandboxError, match=f"{SLICE_INDEX}-slice"):
        _runner(tmp_path, recorder, invoker).run(
            slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
        )

    assert invoker.calls == []


def test_a_failing_registration_is_a_harness_absence_with_an_error_log_and_no_producer(
    tmp_path: Path, events: Events, caplog: pytest.LogCaptureFixture
) -> None:
    recorder, invoker = CfRecorder(events, fail_prefix=("set", "arch")), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True)

    with caplog.at_level(logging.ERROR), pytest.raises(SandboxError, match="cf exploded"):
        _runner(tmp_path, recorder, invoker).run(
            slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
        )

    assert invoker.calls == []
    assert any(
        r.levelno == logging.ERROR and "slice 403" in r.getMessage() and "cf exploded" in r.getMessage()
        for r in caplog.records
    )


def test_no_cf_project_rm_is_ever_issued(tmp_path: Path, events: Events) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True)

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
    )

    assert not any(call.argv[1:3] == ("project", "rm") for call in recorder.calls)
    assert not any(call.argv[1:3] == ("project", "list") for call in recorder.calls)


def test_a_fix_case_runner_never_asks_for_extra_tools(tmp_path: Path, events: Events) -> None:
    sandbox = _sandbox(tmp_path, detached=True)
    sandbox.output_dir.mkdir()
    fix_case = BenchmarkCase.build(
        project_id=slice_case().project_id,
        kind=CaseKind.FIX,
        start_sha="f" * 40,
        reference_sha="a" * 40,
        task_text="issue",
        hidden_tests=("t::x",),
        hidden_fixtures=(),
        superseded_tests=(),
        excluded_tests=(),
        grader_commands=(),
        provenance=CaseProvenance(
            source_ref="owner/repo#12", created_at=slice_case().provenance.created_at, built_by="t"
        ),
    )
    runner = FixCaseRunner(
        sq_path=SQ_PATH,
        invoker=Invoker(events),
        qualify_deps=object(),  # type: ignore[arg-type]
        candidate_for=lambda case: None,  # type: ignore[arg-type,return-value]
    )

    runner.run(fix_case, CONFIG, sandbox, CAPS, "implreplay-f1", ReplayArm.PRODUCER_ONLY)

    assert sandbox.tool_requests == [()]
    assert not (sandbox.home / "bin" / "cf").exists()


def test_the_replay_record_names_p6_and_implement(tmp_path: Path, events: Events) -> None:
    runner = _runner(tmp_path, CfRecorder(events), Invoker(events))

    assert (runner.pipeline, runner.producer_step) == (SLICE_PIPELINE, SLICE_PRODUCER_STEP)
    assert (SLICE_PIPELINE, SLICE_PRODUCER_STEP) == ("P6", "implement")


def test_a_config_without_a_profile_is_refused_before_anything_runs(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True)
    unresolved = CONFIG.__class__(alias="x", model="m", profile=None, effort_configured=None)

    with pytest.raises(ValueError, match="no provider profile"):
        _runner(tmp_path, recorder, invoker).run(
            slice_case(), unresolved, sandbox, CAPS, "r", ReplayArm.PRODUCER_ONLY
        )

    assert recorder.calls == [] and invoker.calls == []
