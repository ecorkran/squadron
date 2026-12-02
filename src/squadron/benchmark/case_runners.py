"""Per-kind case runners: the seam between ``replay_one`` and a kind of case (slice 424 D5).

``replay_one`` calls only this protocol, so adding a kind (426's slice cases) means writing a
runner and registering it, not editing the replay driver. A case set holding a kind with no
registered runner is refused at planning.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Protocol

from squadron.benchmark.bench_plan import BenchConfig, Caps
from squadron.benchmark.replay_outcome import ProducerClassification
from squadron.core.process_runner import ProcessResult
from squadron.metrology.benchmark_environment import EnvironmentIdentity
from squadron.metrology.benchmark_models import (
    BenchmarkCase,
    CandidateRejection,
    CaseKind,
    FixQualification,
)
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.metrology.public_case_models import PublicQualification
from squadron.metrology.slice_case_models import SliceQualification
from squadron.pipeline.state import RunState
from squadron.providers.base import ProfileName

ISSUE_FILE_NAME = "issue.md"
FIX_PIPELINE = "fix"
ISSUE_FILE_PARAM = "issue-file"
COMMIT_TO_PARAM = "commit-to"
COMMIT_TO_CURRENT = "current"
#: The branch a producer commits to in its sandbox: the start commit's tree is detached.
PRODUCER_BRANCH = "benchmark-replay"
#: Every producer run skips ``pipeline.on_pause_command``: the benchmark answers its own pauses.
NO_PAUSE_HOOK = "--no-pause-hook"
#: Strips a pipeline down to its producer step; the producer-only arm passes it.
PRODUCER_ONLY_FLAG = "--producer-only"


def resume_argv(sq_path: str, record_id: str, answer: str, max_cost_usd: float) -> list[str]:
    """``sq run --resume`` for a paused producer run; its other params persist in its state."""
    return [
        sq_path, "run", "--resume", record_id,
        "--instructions", answer,
        "--max-cost", f"{max_cost_usd:.2f}",
        NO_PAUSE_HOOK,
    ]  # fmt: skip


#: The one step of a producer-only ``fix`` run; the replay record names it.
FIX_PRODUCER_STEP = "fix"


class ReplaySandbox(Protocol):
    """What a replay uses of its sandbox; ``BenchmarkSandbox`` satisfies it.

    ``replay_one`` and the case runners depend on this, not on the concrete sandbox, so tests
    run them against a directory-backed double.
    """

    @property
    def tree(self) -> Path: ...

    @property
    def home(self) -> Path: ...

    @property
    def start_sha(self) -> str:
        """The commit the tree started from; the replay diff is taken from it."""
        ...

    @property
    def output_dir(self) -> Path: ...

    @property
    def identity(self) -> EnvironmentIdentity: ...

    def keep(self) -> None: ...

    def producer_env(self, profile: ProfileName, tools: Sequence[str] = ()) -> dict[str, str]: ...

    def checkout_branch(self, name: str) -> None: ...


class SqInvoker(Protocol):
    """Runs ``sq`` as a child. ``env`` is the child's whole environment (see ``run_sq_subprocess``)."""

    def __call__(
        self, argv: Sequence[str], cwd: Path, env: Mapping[str, str] | None = None
    ) -> ProcessResult: ...


#: What re-qualifying a case gives: a stored or fresh qualification record of its kind, or the
#: rejection that ends it (fix cases only; slice and public cases record their rejection).
Requalification = FixQualification | SliceQualification | PublicQualification | CandidateRejection

#: What running the producer returns: the finished ``sq`` process.
ProducerRun = ProcessResult


class CaseKindRunner(Protocol):
    @property
    def arms(self) -> tuple[ReplayArm, ...]:
        """The arms each replay of this kind runs under, in schedule order."""
        ...

    def requalify(self, case: BenchmarkCase, environment: EnvironmentIdentity) -> Requalification:
        """The case's qualification in *environment*, or the rejection that ends it."""
        ...

    def run(
        self,
        case: BenchmarkCase,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        caps: Caps,
        record_id: str,
        arm: ReplayArm,
    ) -> ProducerRun:
        """Run the producer for *case* in *sandbox* under *config* and *arm*; never grades."""
        ...

    def resume(
        self,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        record_id: str,
        answer: str,
        max_cost_usd: float,
    ) -> ProducerRun:
        """Resume paused run *record_id* with *answer* as the PM's instructions, capped."""
        ...

    @property
    def pipeline(self) -> str:
        """The pipeline name a replay record of this kind carries."""
        ...

    @property
    def producer_step(self) -> str:
        """The step name a replay record of this kind carries."""
        ...

    def classify(
        self,
        case: BenchmarkCase,
        process: ProcessResult,
        state: RunState | None,
        head_before: str,
        head_after: str,
    ) -> ProducerClassification:
        """How the finished producer run ended: its outcome, absence class and usage."""
        ...


_RUNNERS: dict[CaseKind, CaseKindRunner] = {}


def register_case_runner(kind: CaseKind, runner: CaseKindRunner) -> None:
    """Make *runner* the runner for cases of *kind*."""
    _RUNNERS[kind] = runner


def case_runner_for(kind: CaseKind) -> CaseKindRunner | None:
    """The runner for *kind*, ``None`` when none is registered."""
    return _RUNNERS.get(kind)
