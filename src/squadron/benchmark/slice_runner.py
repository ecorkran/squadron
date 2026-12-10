"""The slice-case runner on 424's case-kind seam (slice 426 D8, D9).

``SliceCaseRunner.run`` registers the sandbox as a cf project inside the scrubbed home, then
runs the installed ``sq`` on ``P6`` up to its revise loop (``--until``). Registration happens
under the producer's own environment, so cf reads and writes its registry in the scrubbed
home: nothing is added to the user's cf registry and no ``cf project rm`` is ever issued
(removing the home removes the project).
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path

from squadron.benchmark.bench_plan import BenchConfig, Caps
from squadron.benchmark.case_runners import (
    NO_PAUSE_HOOK,
    ProducerRun,
    ReplaySandbox,
    SqInvoker,
    resume_argv,
)
from squadron.benchmark.replay_outcome import ProducerClassification, classify_producer_run
from squadron.benchmark.replay_review_loop import (
    LoopReviewer,
    PipelineLoader,
    ReviewModelClassifier,
    resolve_loop_reviewer,
    step_actions,
)
from squadron.benchmark.slice_case_build import parse_source_ref
from squadron.benchmark.slice_git import SliceHarnessError, run_git
from squadron.benchmark.transcripts import as_mapping
from squadron.codehost.git_refs import GIT_QUERY_TIMEOUT_SECONDS
from squadron.core.process_runner import ProcessRunner
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.pipeline.actions import ActionType
from squadron.pipeline.state import RunState
from squadron.pipeline.until import UNTIL_FLAG
from squadron.providers.base import ProfileName
from squadron.replay.cf_registration import CfRegistration, CfRegistrationError
from squadron.replay.history_free_sandbox import SandboxError

_logger = logging.getLogger(__name__)

SLICE_PIPELINE = "P6"
#: The step a slice replay stops after (``sq run --until``): the revise loop, so the run holds
#: the implementation, its review and the loop's revisions, and nothing after them.
SLICE_UNTIL_STEP = "revise-code"
#: The type of the step that makes the first implementation; the replay record names it.
#: P6 leaves that step unnamed, so its name in run state is ``implement-<index>``.
SLICE_PRODUCER_STEP = "implement"
#: cf is a node script, so the scrubbed ``PATH`` needs ``node`` as well as ``cf`` (Task 10 spike).
CF_TOOLS = ("cf", "node")
#: A detached tree's integration target: a branch at the start commit, named this + the
#: sandbox id. P6 counts the slice branch's commits against the target, so the target must
#: be a different branch from the slice branch, holding the start commit.
BASE_BRANCH_PREFIX = "benchmark-base-"

#: Builds the registration for one environment (the producer's, scrubbed home included).
RegistrationFactory = Callable[[Mapping[str, str]], CfRegistration]


class SliceCaseRunner:
    """Runs ``sq run P6`` on a slice case up to its revise loop, with the pipeline's own reviewer.

    Every collaborator is injected: the installed ``sq`` by absolute path, the invoker, the
    registration factory, the process runner for git, and the reviewer's resolvers.
    """

    pipeline = SLICE_PIPELINE
    producer_step = SLICE_PRODUCER_STEP
    arms = (ReplayArm.REVIEW_LOOP,)

    def __init__(
        self,
        *,
        sq_path: str,
        invoker: SqInvoker,
        runner: ProcessRunner,
        registration_for: RegistrationFactory,
        pipelines: PipelineLoader,
        classify_reviewer: ReviewModelClassifier,
        config_for: Callable[[str], BenchConfig],
    ) -> None:
        self._sq_path = sq_path
        self._invoker = invoker
        self._runner = runner
        self._registration_for = registration_for
        self._pipelines = pipelines
        self._classify = classify_reviewer
        self._config_for = config_for

    def loop_reviewer(self) -> LoopReviewer:
        """``P6``'s ``review-model`` default, resolved to a model."""
        return resolve_loop_reviewer(SLICE_PIPELINE, self._pipelines, self._classify, self._config_for)

    def run(
        self,
        case: BenchmarkCase,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        caps: Caps,
        record_id: str,
        arm: ReplayArm,
    ) -> ProducerRun:
        # Slice cases have one arm, so *arm* changes nothing.
        index, _ = parse_source_ref(case)
        if config.profile is None:
            raise ValueError(f"model alias '{config.alias}' resolves to no provider profile")
        env = sandbox.producer_env(ProfileName(config.profile), CF_TOOLS)
        target = self._enter_slice_branch(sandbox, index)
        try:
            self._registration_for(env).register(sandbox.tree, _project_name(case), target, index)
        except CfRegistrationError as exc:
            # The producer never ran, so replay_one records a harness absence, not the config's.
            _logger.exception(
                "cf registration failed for slice %d replay %s: %s", index, record_id, exc
            )
            raise SandboxError(str(exc)) from exc
        self._hide_registration(sandbox.tree)
        argv = [
            self._sq_path, "run", SLICE_PIPELINE, str(index),
            "-m", config.alias,
            UNTIL_FLAG, SLICE_UNTIL_STEP,
            "--max-cost", str(caps.per_replay_cap_usd),
            "--run-id", record_id,
            NO_PAUSE_HOOK,
        ]  # fmt: skip
        return self._invoker(argv, cwd=sandbox.tree, env=env)

    def resume(
        self,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        record_id: str,
        answer: str,
        max_cost_usd: float,
    ) -> ProducerRun:
        if config.profile is None:
            raise ValueError(f"model alias '{config.alias}' resolves to no provider profile")
        env = sandbox.producer_env(ProfileName(config.profile), CF_TOOLS)
        argv = resume_argv(self._sq_path, record_id, answer, max_cost_usd)
        return self._invoker(argv, cwd=sandbox.tree, env=env)

    def classify(
        self,
        case: BenchmarkCase,
        process: ProducerRun,
        state: RunState | None,
        head_before: str,
        head_after: str,
    ) -> ProducerClassification:
        # P6 has no frozen issue text to check; the loop's reviewer is the pipeline's default.
        classification = classify_producer_run(
            process, state, head_before, head_after, None, self.loop_reviewer()
        )
        return replace(classification, first_review_sha=_first_review_sha(state))

    def _enter_slice_branch(self, sandbox: ReplaySandbox, index: int) -> str:
        """Give a detached tree the base branch ``branch: enter`` forks the slice branch from.

        P6's own ``branch: enter`` creates the slice branch (slice 428 D5), so nothing is
        checked out here. The target is the branch the tree is on, or a new base branch at the
        start commit when HEAD is detached; P6 counts the slice branch's commits against it.
        """
        target = self._current_branch(sandbox.tree)
        if not target:
            target = f"{BASE_BRANCH_PREFIX}{sandbox.tree.name}"
            _checkout(sandbox, target, index)
        return target

    def _current_branch(self, tree: Path) -> str:
        """``git branch --show-current`` in *tree*; empty for a detached HEAD."""
        return self._git(tree, ["branch", "--show-current"]).strip()

    def _git(self, tree: Path, args: list[str]) -> str:
        try:
            return run_git(self._runner, tree, args, GIT_QUERY_TIMEOUT_SECONDS)
        except SliceHarnessError as exc:
            # ``run_git`` logged it; the tree cannot be used.
            raise SandboxError(str(exc)) from exc

    def _hide_registration(self, tree: Path) -> None:
        """Leave the tree as clean as the start commit, whatever ``cf init`` wrote into it.

        cf appends its local config file to ``.gitignore`` (or creates the file), and P6's
        ``branch: enter`` refuses a dirty tree. The tree was clean before registration, so
        tracked edits are undone and each new file is excluded in the sandbox's own
        ``.git/info/exclude``; neither shows in the replay's diff.
        """
        self._git(tree, ["checkout", "--", "."])
        listing = self._git(tree, ["ls-files", "--others", "--exclude-standard", "-z"])
        paths = [path for path in listing.split("\0") if path]
        if not paths:
            return
        exclude = Path(self._git(tree, ["rev-parse", "--git-path", "info/exclude"]).strip())
        exclude = exclude if exclude.is_absolute() else tree / exclude
        exclude.parent.mkdir(parents=True, exist_ok=True)
        with exclude.open("a", encoding="utf-8") as handle:
            handle.writelines(f"/{path}\n" for path in paths)


def _first_review_sha(state: RunState | None) -> str | None:
    """The commit the first review read: the ``sha`` of the implement step's last commit action
    that committed. ``None`` (with a warning naming the replay) when there is no such action."""
    if state is not None:
        for step in state.completed_steps:
            if step.step_type != SLICE_PRODUCER_STEP:
                continue
            commits = [
                outputs
                for action in step_actions(step)
                if action.get("action_type") == ActionType.COMMIT
                and (outputs := as_mapping(action.get("outputs"))) is not None
                and outputs.get("committed") is True
            ]
            if commits and isinstance(sha := commits[-1].get("sha"), str):
                return sha
    run_id = "no run state" if state is None else state.run_id
    _logger.warning(
        "replay %s: the implement step recorded no commit sha; no first-review diff is recorded",
        run_id,
    )
    return None


def _project_name(case: BenchmarkCase) -> str:
    """The cf project name every replay of *case* registers under.

    cf writes the name into the context prompt, so it must not vary between sandboxes: the
    report compares replays of a case only when their prompts hash the same.
    """
    return case.project_id.value.rstrip("/").rsplit("/", 1)[-1]


def _checkout(sandbox: ReplaySandbox, name: str, index: int) -> None:
    try:
        sandbox.checkout_branch(name)
    except SandboxError:
        _logger.exception("could not create branch %s for slice %d", name, index)
        raise
