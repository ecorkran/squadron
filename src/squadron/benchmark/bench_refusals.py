"""Planning refusals for ``sq benchmark run`` (slice 424 D5, D6, D8).

Everything here runs before any sandbox exists or any model is called, and never calls a
runner or an invoker: it only reads what the plan and the registries already say.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

import squadron
from squadron.benchmark.auth_check import AuthAnswer
from squadron.benchmark.bench_plan import BenchConfig, BenchmarkRefusal
from squadron.benchmark.case_runners import CaseKindRunner
from squadron.benchmark.fix_case_candidate import issue_number
from squadron.benchmark.transcripts import TranscriptSource
from squadron.config.keys import BENCHMARK_PLANNED_SAMPLES_KEY
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind
from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.replay_models import ProducerConfigRef
from squadron.providers.base import ProfileName

SAMPLES_FLAG = "--samples"
AUTH_CHECK_COMMAND = "sq benchmark auth-check"
AUTH_YES = frozenset({AuthAnswer.YES, AuthAnswer.YES_CARRYOVER_REPLACED})


def _check_samples(samples: int | None) -> int:
    if samples is None:
        raise BenchmarkRefusal(
            f"no sample count: set {SAMPLES_FLAG} or the config key {BENCHMARK_PLANNED_SAMPLES_KEY}"
        )
    return samples


def _check_profile(
    config: BenchConfig,
    transcript_sources: Callable[[ProfileName], TranscriptSource | None],
    auth_state: Mapping[ProfileName, AuthAnswer],
) -> None:
    if config.profile is None:
        raise BenchmarkRefusal(f"model alias '{config.alias}' resolves to no provider profile")
    profile = ProfileName(config.profile)
    if transcript_sources(profile) is None:
        raise BenchmarkRefusal(
            f"profile {profile.value} has no transcript source; its replays cannot be leak-scanned"
        )
    if auth_state.get(profile) not in AUTH_YES:
        raise BenchmarkRefusal(
            f"profile {profile.value} (alias '{config.alias}') has no passing auth check; "
            f"run `{AUTH_CHECK_COMMAND}` first"
        )


def _check_case(case: BenchmarkCase, runners: Callable[[CaseKind], CaseKindRunner | None]) -> None:
    if runners(case.kind) is None:
        raise BenchmarkRefusal(
            f"case {case.case_id} is of kind '{case.kind.value}', which has no case runner"
        )
    if case.kind is CaseKind.FIX and issue_number(case) is None:
        raise BenchmarkRefusal(
            f"fix case {case.case_id} has no provenance issue ref the producer can use "
            f"(got {case.provenance.source_ref!r}); it needs the issue number"
        )


def _check_public_only(cases: Sequence[BenchmarkCase]) -> None:
    """A public set holds only public cases: their replays run in a container, the rest do not."""
    kinds = {case.kind for case in cases}
    if CaseKind.PUBLIC in kinds and len(kinds) > 1:
        others = sorted(kind.value for kind in kinds - {CaseKind.PUBLIC})
        raise BenchmarkRefusal(
            f"the set holds '{CaseKind.PUBLIC.value}' cases together with "
            f"{', '.join(repr(kind) for kind in others)} cases; a public benchmark "
            f"runs only public cases"
        )


def check_plan(
    cases: Sequence[BenchmarkCase],
    configs: Sequence[BenchConfig],
    samples: int | None,
    runners: Callable[[CaseKind], CaseKindRunner | None],
    transcript_sources: Callable[[ProfileName], TranscriptSource | None],
    auth_state: Mapping[ProfileName, AuthAnswer],
) -> int:
    """Raise ``BenchmarkRefusal`` for the first problem found; else return the sample count."""
    checked_samples = _check_samples(samples)
    _check_public_only(cases)
    for config in configs:
        _check_profile(config, transcript_sources, auth_state)
    for case in cases:
        _check_case(case, runners)
    return checked_samples


#: The wire settings of a config that the benchmark id does not hash (slice 428 D11).
_UNHASHED_CONFIG_FIELDS = ("tool_use", "max_output_tokens")


def check_unchanged_setup(
    benchmark_id: str,
    replays: Sequence[ImplementationReplay],
    current_ref: Callable[[str], ProducerConfigRef],
) -> None:
    """Refuse to add replays to a benchmark whose recorded setup differs from today's.

    Compares each stored replay's squadron version with the running one, and each config's
    ``tool_use`` and ``max_output_tokens`` with the alias's current values; the benchmark id
    hashes none of them. A changed setup needs a new set name, which gives a new benchmark id.
    """
    for version in sorted({replay.squadron_version for replay in replays}):
        if version != squadron.__version__:
            raise _changed_setup(benchmark_id, "squadron_version", version, squadron.__version__)
    stored_by_alias = {replay.config.alias: replay.config for replay in replays}
    for alias, stored in sorted(stored_by_alias.items()):
        current = current_ref(alias)
        for name in _UNHASHED_CONFIG_FIELDS:
            if getattr(stored, name) != getattr(current, name):
                raise _changed_setup(
                    benchmark_id, f"{name} of '{alias}'", getattr(stored, name), getattr(current, name)
                )


def _changed_setup(benchmark_id: str, field: str, stored: object, current: object) -> BenchmarkRefusal:
    return BenchmarkRefusal(
        f"benchmark {benchmark_id} was recorded with {field} {stored}, now {current}; "
        f"a changed setup needs a new set name, which gives a new benchmark id"
    )
