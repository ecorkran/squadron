"""``SliceCaseRunner.run``: registration under the scrubbed home, then ``P6`` up to its revise
loop (slices 426 Task 24, 428 Task 16)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.benchmark.bench_plan import replay_record_id
from squadron.benchmark.case_runners import PRODUCER_ONLY_FLAG
from squadron.benchmark.replay_outcome import ProducerClassification
from squadron.benchmark.slice_runner import (
    BASE_BRANCH_PREFIX,
    CF_TOOLS,
    SLICE_PIPELINE,
    SLICE_PRODUCER_STEP,
    SLICE_UNTIL_STEP,
    SliceCaseRunner,
)
from squadron.core.process_runner import ProcessResult, SubprocessRunner
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.pipeline.git_ops import branch_work_count
from squadron.pipeline.state import RunState
from squadron.pipeline.until import UNTIL_FLAG
from squadron.pr.branch import parse_slice_branch
from squadron.replay.history_free_sandbox import SandboxError
from tests.benchmark.runner_support import REVIEWER_WIRING
from tests.benchmark.slice_runner_support import (
    CAPS,
    CONFIG,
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
from tests.conftest import run_test_git
from tests.stats.producer_support import action, run, step


def _runner(tmp_path: Path, recorder: CfRecorder, invoker: Invoker) -> SliceCaseRunner:
    return SliceCaseRunner(
        sq_path=SQ_PATH,
        invoker=invoker,
        runner=SubprocessRunner(),
        registration_for=registration_factory(recorder),
        **REVIEWER_WIRING,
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
        SQ_PATH, "run", "P6", str(SLICE_INDEX), "-m", "opus", UNTIL_FLAG, SLICE_UNTIL_STEP,
        "--max-cost", "8.0", "--run-id", "implreplay-r1", "--no-pause-hook",
    ]  # fmt: skip
    assert SLICE_UNTIL_STEP == "revise-code"
    assert PRODUCER_ONLY_FLAG not in argv and "--review-model" not in argv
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


def _registered_name(recorder: CfRecorder) -> str:
    init = next(c for c in recorder.calls if c.argv[1] == "init")
    return init.argv[init.argv.index("--name") + 1]


def test_two_sandboxes_of_one_case_register_the_same_project_name(
    tmp_path: Path, events: Events
) -> None:
    # cf writes the project name into the context prompt, and the report compares replays
    # of a case only when their prompts hash the same.
    names: list[str] = []
    for sandbox_name in ("sandbox-1", "sandbox-2"):
        recorder = CfRecorder(events)
        sandbox = _sandbox(tmp_path / sandbox_name, detached=True, name=sandbox_name)
        _runner(tmp_path / sandbox_name, recorder, Invoker(events)).run(
            slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.REVIEW_LOOP
        )
        names.append(_registered_name(recorder))

    assert names[0] == names[1]
    assert "sandbox" not in names[0]


def _registered_target(recorder: CfRecorder) -> str:
    set_branch = next(
        c for c in recorder.calls if c.argv[1:4] == ("config", "set", "git.integration_branch")
    )
    return set_branch.argv[-1]


def test_the_record_id_of_a_slice_replay_ends_in_the_review_loop_arm_suffix() -> None:
    record_id = replay_record_id(
        "bench-0123456789abcdef", "case-0123456789abcdef", "key", 0, ReplayArm.REVIEW_LOOP
    )

    assert record_id.endswith(f"-s0-{ReplayArm.REVIEW_LOOP.value}")


def test_a_tree_on_a_branch_registers_that_branch_and_leaves_the_slice_branch_to_p6(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=False, branch="main")

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
    )

    assert sandbox.created_branches == []
    assert sandbox.branch() == "main"
    assert _registered_target(recorder) == "main"


def test_a_detached_tree_gets_a_base_branch_that_branch_enter_forks_the_slice_branch_from(
    tmp_path: Path, events: Events
) -> None:
    recorder, invoker = CfRecorder(events), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True, name="sandbox-9")

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.PRODUCER_ONLY
    )

    base = f"{BASE_BRANCH_PREFIX}sandbox-9"
    assert sandbox.created_branches == [base]
    assert sandbox.branch() == base
    assert _registered_target(recorder) == base
    # What P6's ``branch: enter`` then does: fork the slice branch from the base branch. It
    # finds a clean tree, and the work count against the target succeeds and is zero.
    assert run_test_git(sandbox.tree, "status", "--porcelain").strip() == ""
    run_test_git(sandbox.tree, "checkout", "-q", "-b", SLICE_BRANCH, base)
    assert parse_slice_branch(SLICE_BRANCH) == SLICE_INDEX
    assert branch_work_count(SLICE_BRANCH, base, cwd=str(sandbox.tree)) == 0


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


def test_the_replay_record_names_p6_implement_and_the_review_loop_arm(
    tmp_path: Path, events: Events
) -> None:
    runner = _runner(tmp_path, CfRecorder(events), Invoker(events))

    assert (runner.pipeline, runner.producer_step) == (SLICE_PIPELINE, SLICE_PRODUCER_STEP)
    assert (SLICE_PIPELINE, SLICE_PRODUCER_STEP) == ("P6", "implement")
    assert runner.arms == (ReplayArm.REVIEW_LOOP,)


def _classify(state: RunState | None, tmp_path: Path, events: Events) -> ProducerClassification:
    runner = _runner(tmp_path, CfRecorder(events), Invoker(events))
    process = ProcessResult(("sq",), 0, "", "")
    return runner.classify(slice_case(), process, state, "1" * 40, "2" * 40)


def _implement_run(*actions: dict[str, object]) -> RunState:
    # The name P6 gives its unnamed implement step ({type}-{index}), as real run files hold it.
    return run("implreplay-r1", [step("implement-1", "implement", list(actions))], pipeline="P6")


def _commit(sha: str | None, *, committed: bool = True) -> dict[str, object]:
    outputs: dict[str, object] = {"committed": committed}
    if sha is not None:
        outputs["sha"] = sha
    return action("commit", outputs=outputs)


def test_the_first_review_sha_is_the_implement_steps_last_commit(
    tmp_path: Path, events: Events
) -> None:
    state = _implement_run(
        action("dispatch"), _commit("a" * 40), _commit(None, committed=False), _commit("b" * 40)
    )

    assert _classify(state, tmp_path, events).first_review_sha == "b" * 40


def test_an_implement_step_with_no_commit_names_no_sha_and_warns_naming_the_replay(
    tmp_path: Path, events: Events, caplog: pytest.LogCaptureFixture
) -> None:
    state = _implement_run(action("dispatch"), _commit(None, committed=False))

    with caplog.at_level(logging.WARNING):
        classification = _classify(state, tmp_path, events)

    assert classification.first_review_sha is None
    assert any(
        r.levelno == logging.WARNING and "implreplay-r1" in r.getMessage() for r in caplog.records
    )


def test_a_replay_with_no_run_state_names_no_sha(tmp_path: Path, events: Events) -> None:
    assert _classify(None, tmp_path, events).first_review_sha is None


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


@pytest.mark.parametrize("tracked_gitignore", [True, False])
def test_the_tree_is_clean_after_registration_wrote_its_local_config(
    tmp_path: Path, events: Events, tracked_gitignore: bool
) -> None:
    """``cf init`` edits or creates ``.gitignore``; P6's branch step needs a clean tree."""
    recorder, invoker = CfRecorder(events, writes_local_config=True), Invoker(events)
    sandbox = _sandbox(tmp_path, detached=True)
    if tracked_gitignore:
        (sandbox.tree / ".gitignore").write_text("__pycache__/\n")
        run_test_git(sandbox.tree, "add", ".gitignore")
        run_test_git(sandbox.tree, "commit", "-q", "-m", "ignore")

    _runner(tmp_path, recorder, invoker).run(
        slice_case(), CONFIG, sandbox, CAPS, "implreplay-r1", ReplayArm.REVIEW_LOOP
    )

    assert run_test_git(sandbox.tree, "status", "--porcelain", "-uall").strip() == ""
    assert (sandbox.tree / ".context-forge.local.toml").exists()
    if tracked_gitignore:
        assert (sandbox.tree / ".gitignore").read_text() == "__pycache__/\n"
