"""Which stored entries a recipe stage uses (slice 430 D4 entry selection). Pure.

A live entry matches a recipe stage when its identity, (``config_key``, ``effort_sent``),
equals what the injected resolver gives for the stage's alias and reviewer options. An
imported entry matches when the model, profile and effort it was run with are the ones the
alias resolves to now, whatever alias it was run under: aliases move to new models. Its own
alias counts only when the resolver does not know the recipe's alias. It never serves a
reviewer with options, which an import does not record. Comb
chains are walked stage by stage, so a two-stage chain matches only under its matching
first stage.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from squadron.core.models import Effort
from squadron.metrology.recall_run_models import (
    COMB_KEY_SEPARATOR,
    UNKNOWN_MARKER,
    RecallRun,
    StageEntry,
    StageKind,
    chain_key,
)
from squadron.recipes.recipe import ReviewerOptions


@dataclass(frozen=True)
class StageCall:
    """What a stage was run with, as opposed to the alias it was named by."""

    model: str | None
    profile: str | None
    effort: Effort | None

    @property
    def label(self) -> str:
        """``claude-opus-5-5 (high)``; an unset effort is the backend's default."""
        return f"{self.model} ({self.effort.value if self.effort else 'default effort'})"


#: The hand-run comb outputs (20261113-comb) hold an alias but no model. These are the models
#: those aliases named then, from the run logs and the alias tables of that date.
HAND_RUN_COMB_CALLS: dict[str, StageCall] = {
    "haiku-xhigh": StageCall("claude-haiku-5-5", "sdk", Effort.xhigh),
    "luna-r": StageCall("openai/gpt-6-luna", "openrouter", None),
    "luna-r-high": StageCall("openai/gpt-6-luna", "openrouter", Effort.high),
    "opus-high": StageCall("claude-opus-5-5", "sdk", Effort.high),
    "opus-medium": StageCall("claude-opus-5-5", "sdk", Effort.medium),
    "qwen38-27b": StageCall("qwen/qwen3.8-27b", "openrouter", None),
    "sol": StageCall("gpt-6.1-sol", "openai-oauth", None),
    "sol-high": StageCall("gpt-6.1-sol", "openai-oauth", Effort.high),
    "sol-r": StageCall("openai/gpt-6.1-sol", "openrouter", None),
    "sonnet-high": StageCall("claude-sonnet-5-5", "sdk", Effort.high),
    "terra-r": StageCall("openai/gpt-6.1-terra", "openrouter", None),
}


def recorded_call(entry: StageEntry) -> StageCall | None:
    """What *entry* was run with; ``None`` when no record says."""
    if entry.config.model != UNKNOWN_MARKER:
        return StageCall(entry.config.model, entry.config.profile, entry.effort_configured)
    return HAND_RUN_COMB_CALLS.get(entry.alias) if entry.kind is StageKind.COMB else None


@dataclass(frozen=True)
class StageIdentity:
    """D4's report identity of a stage: ``config_key`` and the effort actually sent.

    ``call`` is what the alias resolves to now; imported entries are matched by it.
    """

    config_key: str
    effort_sent: Effort | None
    call: StageCall | None = field(default=None, compare=False)


class StageIdentityResolver(Protocol):
    """The live identity an alias resolves to now; ``None`` when no live identity is known.

    *options* are the reviewer's recipe options that change its call, ``None`` for none.
    """

    def resolve(
        self, alias: str, stage_kind: StageKind, options: ReviewerOptions | None = None
    ) -> StageIdentity | None: ...


class ImportOnlyResolver:
    """Knows no live aliases, so only imported entries match (by alias)."""

    def resolve(
        self, alias: str, stage_kind: StageKind, options: ReviewerOptions | None = None
    ) -> StageIdentity | None:
        return None


def identity_of(entry: StageEntry) -> StageIdentity:
    return StageIdentity(entry.config.config_key, entry.effort_sent)


def entry_matches(
    entry: StageEntry,
    alias: str,
    kind: StageKind,
    resolver: StageIdentityResolver,
    options: ReviewerOptions | None = None,
) -> bool:
    if not entry.is_live and options is not None:
        return False
    wanted = resolver.resolve(alias, kind, options)
    if not entry.is_live:
        if wanted is None or wanted.call is None:
            return entry.alias == alias
        # A no-tools run is another config of the same model, not this alias.
        return entry.config.tool_use is not False and recorded_call(entry) == wanted.call
    return wanted is not None and identity_of(entry) == wanted


def matching_reviews(
    run: RecallRun,
    alias: str,
    resolver: StageIdentityResolver,
    options: ReviewerOptions | None = None,
) -> list[tuple[str, StageEntry]]:
    """(entry key, entry) of every review in *run* that serves the recipe's *alias*,
    called with *options*."""
    return [
        (key, entry)
        for key, entry in sorted(run.reviews.items())
        if entry_matches(entry, alias, StageKind.REVIEW, resolver, options)
    ]


def matching_chains(
    run: RecallRun, review_key: str, aliases: tuple[str, ...], resolver: StageIdentityResolver
) -> list[tuple[StageEntry, ...]]:
    """Every stored comb chain under *review_key* whose stages serve *aliases*, in order."""
    chains: list[tuple[tuple[str, ...], tuple[StageEntry, ...]]] = [((), ())]
    for alias in aliases:
        extended: list[tuple[tuple[str, ...], tuple[StageEntry, ...]]] = []
        for keys, entries in chains:
            for slot, entry in sorted(run.combs.items()):
                expected = f"{review_key}{COMB_KEY_SEPARATOR}{chain_key([*keys, entry.entry_key])}"
                if slot == expected and entry_matches(entry, alias, StageKind.COMB, resolver):
                    extended.append(((*keys, entry.entry_key), (*entries, entry)))
        chains = extended
    return [entries for _, entries in chains]
