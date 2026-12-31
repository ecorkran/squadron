"""Review result models — structured output from review executions."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from squadron import __version__
from squadron.core.models import Effort, SystemPromptMode
from squadron.core.tool_calls import ToolCallRecord
from squadron.core.usage import CostBasis, TokenUsage
from squadron.models.snapshot import answers_as_requested
from squadron.project_rules.conventions import ConventionsSource
from squadron.review.injected_file import InjectedFile
from squadron.review.read_record import read_record_dict
from squadron.review.run_cost import RunCost

if TYPE_CHECKING:
    from squadron.review.rounds.earlier import EarlierFinding
    from squadron.review.rounds.gating_scope import OutsideChange


class Verdict(StrEnum):
    """Overall review verdict."""

    PASS = "PASS"
    CONCERNS = "CONCERNS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class Severity(StrEnum):
    """Severity level for an individual finding."""

    PASS = "PASS"
    NOTE = "NOTE"
    CONCERN = "CONCERN"
    FAIL = "FAIL"


#: The finding severities a recipe's combs see and a recall run is scored on.
SCORED_SEVERITIES = frozenset({Severity.CONCERN.value, Severity.FAIL.value})


class VerdictSource(StrEnum):
    """Where a review's verdict came from: stated, derived, or imposed.

    A closed vocabulary (D7 of slice 919's design), not a reason string:
    fallback_used already does not distinguish *why* a parse failed, and a
    reason string would need its own vocabulary every consumer switches on —
    string-dispatch on a field whose values are not yet known. The *reason*
    stays in the run digest, which is where a human triages; this field
    answers only "where did this verdict come from?" (a normalized-but-then-
    stated parse, per slice 919 Part 1's D4, is still STATED).

    IMPOSED (slice 927 D5) means squadron overrode a stated verdict from a
    measured fact about the run — not the model's opinion, and not derived
    from parsed findings. The parser never produces it; only
    review.coverage.impose_diff_coverage and impose_output_coverage set it,
    plus review.task_gate for a task file the gate failed with no model run
    (slice 933).
    """

    STATED = "stated"
    DERIVED = "derived"
    IMPOSED = "imposed"


class TemplateValidationError(Exception):
    """Raised when a template YAML file fails validation."""


@dataclass
class StructuredFinding:
    """Machine-readable finding for frontmatter and pipeline consumption."""

    id: str
    severity: str
    category: str
    summary: str
    location: str | None = None
    # Carried from ReviewFinding so JSON consumers see it (slice 195 D12, #139).
    location_verified: bool | None = None
    # The model's own category string when normalization changed it (slice 402).
    raw_category: str | None = None
    # The project file this finding says the document contradicts (slice 438 D1).
    conflicts_with: str | None = None
    # The finding's body, so a later review can carry it from the result alone (954 D7).
    description: str = ""
    # The round that first raised a carried finding; None on a finding that is not carried.
    carried_from: int | None = None

    @property
    def level(self) -> Severity:
        """``severity`` (stored lower-case) as the ``Severity`` member; unknown raises ``ValueError``.

        The one conversion: comparing the lower-case string with the upper-case enum
        never matches.
        """
        return Severity(self.severity.upper())


@dataclass
class ReviewFinding:
    """A single finding from a review."""

    severity: Severity
    title: str
    description: str
    file_ref: str | None = None
    category: str | None = None
    location: str | None = None
    # Was the cited location checked, and did it hold (slice 917 Part 5)?
    #   None  — not checked. The common case: no cwd was supplied, the
    #           citation names no line, or the check could not run.
    #   True  — the path resolved and the cited line is within the file.
    #   False — checked and wrong: the path does not resolve, or the cited
    #           line is past the end of the file. The deterministic signature
    #           of a hallucinated citation.
    # Tri-state deliberately: a plain bool would collapse "checked and bad"
    # with "never checked", and the second is by far the more common. A gate
    # reading False as "hallucinated" would reject most legitimate findings on
    # non-code templates. Read by the gating rule (954 D1): a line citation whose
    # value is not True keeps gating. It is on StructuredFinding and in to_dict,
    # and absent from frontmatter.
    location_verified: bool | None = None
    # The category string the model emitted, kept when write-time normalization
    # changed it (slice 402, D4). None when the emitted string was already canonical.
    raw_category: str | None = None
    # Path from the ``conflicts-with:`` tag (slice 438 D1). None when untagged.
    conflicts_with: str | None = None
    # The round that first raised this finding, set only on a finding a later review
    # carries from an earlier one (954 D7). Never read from a reviewer's own text.
    carried_from: int | None = None


@dataclass(frozen=True)
class DiffFileInjection:
    """How much of one file's section of the diff reached the model (#278).

    ``injected_chars == 0`` with ``total_chars > 0`` means the file was omitted
    entirely (the total-injection limit dropped the diff).
    """

    path: str
    total_chars: int
    injected_chars: int

    @property
    def omitted(self) -> bool:
        return self.total_chars > 0 and self.injected_chars == 0

    @property
    def cut(self) -> bool:
        return self.injected_chars < self.total_chars


@dataclass(frozen=True)
class DiffInjection:
    """How much of the diff produced by git reached the model (slice 927 D1).

    Measured in characters, not bytes, despite the ``*_bytes`` config key
    names: this counts what the injection code actually compares, ``len(content)``
    on a ``str``. ``injected_chars`` never counts the truncation markers appended.
    ``files`` is the per-file record (#278); the totals are its sums when it is set.
    """

    total_chars: int
    injected_chars: int
    files: tuple[DiffFileInjection, ...] = ()

    @classmethod
    def from_files(cls, files: tuple[DiffFileInjection, ...]) -> DiffInjection:
        return cls(
            total_chars=sum(f.total_chars for f in files),
            injected_chars=sum(f.injected_chars for f in files),
            files=files,
        )

    @property
    def truncated(self) -> bool:
        """True when the model saw less than the full diff."""
        return self.injected_chars < self.total_chars

    @property
    def cut_files(self) -> tuple[DiffFileInjection, ...]:
        """Files whose section was cut or omitted."""
        return tuple(f for f in self.files if f.cut)


@dataclass(frozen=True)
class FindingScanCounts:
    """How many finding-shaped matches the parser saw, and where (slice 917).

    The #91 signature made countable: a response that echoes the template's
    own specimen produces a large ``total`` and a much smaller ``surviving``.
    Reported by the artifact's run digest; nothing gates on these.
    """

    total: int
    """Finding-shaped matches anywhere in the raw response."""
    in_fences: int
    """Of those, how many sat inside a fenced code block."""
    in_section: int
    """Matches inside the bounded ``## Findings`` section, fences already
    masked. Equal to the masked whole-response count when no heading exists."""
    surviving: int
    """Matches that became actual findings after severity validation."""


@dataclass(frozen=True)
class RecipeReviewInfo:
    """A recipe review's identity on its merged result (slice 434, D6, D7).

    ``stage_section`` is the rendered "Recipe" markdown section (one row per stage), built
    by ``recipes.recipe_merge``; ``review/`` writes it but never imports ``recipes/``.
    """

    name: str
    complete: bool
    stage_section: str
    #: How many findings are left out of ``findings``: those the recipe's category filter
    #: did not keep (437 D6) and those every verifier disputed (953 D7). They are listed
    #: only in the tables under ``stage_section``'s "Not gating" heading.
    not_gating: int = 0
    #: The aliases that raised each entry of ``ReviewResult.findings``, in that order,
    #: sorted, none twice (955 D6).
    finding_reviewers: tuple[tuple[str, ...], ...] = ()
    #: False when no reviewer got the project's rules (957 D6): the review file then names none.
    sends_rules: bool = True


@dataclass(frozen=True)
class CommandRun:
    """The Claude Code command that did a review (slice 957 D8), as the review file names it."""

    command: str
    effort: Effort
    cli_version: str | None


@dataclass(frozen=True)
class SectionCoverage:
    """How many sections the reviewed document has, and which the review did not cover."""

    sections: int
    missing: tuple[str, ...]
    #: False when the review output has no ``## Coverage`` section at all.
    reported: bool

    @property
    def complete(self) -> bool:
        return self.reported and not self.missing


@dataclass
class ReviewResult:
    """Structured output from a review execution."""

    verdict: Verdict
    findings: list[ReviewFinding]
    raw_output: str
    template_name: str
    input_files: dict[str, str]
    timestamp: datetime = field(default_factory=datetime.now)
    model: str | None = None
    fallback_used: bool = False
    # Whether the verdict was stated by the model or derived from findings
    # (slice 919 Part 2, #97). None means "does not apply" — the
    # nothing-parsed branch, where verdict stays UNKNOWN (D8) — not computed
    # from fallback_used: the findings-parse-mismatch branch sets
    # fallback_used=True for a verdict that was genuinely STATED, so the two
    # fields are independent and must not be conflated.
    verdict_source: VerdictSource | None = None
    # The verdict the reviewer wrote, kept only when squadron raised it to the worst
    # finding's level (#408). None when the recorded verdict is the stated one.
    stated_verdict: Verdict | None = None
    # Numeric scoring foundation (slice 300) — all optional, default None.
    # score/criteria are populated by the parser when present; provenance is a
    # reserved field (added here, never set or read in this slice — slice 301).
    score: float | None = None
    criteria: dict[str, float] | None = None
    provenance: str | None = None
    # Tool-use telemetry (slice 265). Both None when the review ran without tools; a
    # populated tools_given with tool_calls_made == 0 is the distinct "offered but unused"
    # case, which is exactly what issue #68 made invisible.
    tools_given: list[str] | None = None
    tool_calls_made: int | None = None
    # Every tool call in order (#382): what the model opened and searched. None when the
    # provider stamped no record, which the artifact reports as unreported.
    tool_calls: list[ToolCallRecord] | None = None
    # Why tools were withheld (slice 266), or None if they were not. The third state the
    # two fields above cannot express: an empty tools_given is otherwise identical to a
    # review whose template declared no tools at all.
    tools_suppressed_reason: str | None = None
    # Stop-reason evidence (slice 918, issue #92). None means *not reported* — the same
    # tri-state the telemetry fields above use — which is the honest reading for the SDK
    # path, where finish_reason has no equivalent (D12).
    #
    # These live in to_dict() but NOT in frontmatter (D10). The two surfaces are not
    # required to match and already do not: frontmatter is the consumed contract the
    # verdict gate reads, while JSON is what programmatic consumers read, and fallback_used
    # is likewise JSON-only. Promoting a diagnostic into frontmatter would make the gate
    # depend on it.
    #
    # Why the backend stopped, verbatim from the stream; an abnormal value ("length") is a
    # mechanical signal that output was truncated rather than complete.
    stop_reason: str | None = None
    # How many characters the model spent reasoning before answering. Large with an empty
    # or unparseable response is the #92 signature.
    reasoning_chars: int | None = None
    # How many tool calls failed. 0 is a real answer and must render and serialize as 0:
    # the Amoeba orchestrator routes on ``tool_calls_made == failed_tool_calls > 0`` as a
    # retry predicate, which a 0 collapsed into "not reported" would silently defeat.
    failed_tool_calls: int | None = None
    # #92: the first turn ended without a readable review and one more turn was asked for.
    # A recovered verdict is real but came from a second prompt, which the digest shows.
    recovery_turn_used: bool = False
    # Slice 924 D2: the final turn stopped on an exhausted output budget.
    output_budget_exhausted: bool = False
    # Slice 924 D4: the per-request output budget sent. None means no budget was sent.
    max_output_tokens: int | None = None
    # Slice 402: finding categories were normalized against ReviewCategory at write time
    # (the template set normalize_categories). Ingest reads this to tell prompted
    # categories from historical free-form ones.
    categories_normalized: bool = False
    # Parse-scan facts (slice 917 Part 3). None means "not produced by the
    # parser" — a hand-built result — the same convention provenance uses.
    # These feed the artifact's run digest (Part 6); no gate reads them, and they
    # are absent from frontmatter. finding_scan is also in to_dict() (slice 195 D12).
    summary_section_located: bool | None = None
    findings_section_located: bool | None = None
    finding_scan: FindingScanCounts | None = None
    # Newline-free normalization (slice 919 Part 1, #96). 0 means the response
    # contained at least one newline and took the unmodified parse path (D5) —
    # not recoverable from raw_output alone at render time, unlike the
    # newline-free indicator above, since an *inserted-break count* requires
    # having actually run the normalizer. Feeds the run digest (D4) only.
    normalized_break_count: int = 0
    # Prompt capture fields — populated at verbosity >= 2, excluded from to_dict()
    system_prompt: str | None = None
    user_prompt: str | None = None
    rules_content_used: str | None = None
    # Which system prompt the review ran with (slice 932 D12), and the settings sources,
    # rendered by describe_setting_sources. Always set by a run; None on a hand-built
    # result renders as "not reported". A preset mode also tells a reader of the -vv
    # appendix that the recorded text is only the appended part (#85).
    system_prompt_mode: SystemPromptMode | None = None
    setting_sources: str | None = None
    # How much of the diff reached the model (slice 927 D2). None means the review had
    # no diff input at all (slice/arch/tasks reviews) — the key is absent from frontmatter
    # and JSON. A diff input always sets this, even when empty (DiffInjection(0, 0), not
    # truncated): that gives a gate three distinguishable states instead of collapsing
    # "no diff" and "saw it all" together.
    diff_injection: DiffInjection | None = None
    # Squadron's own findings that a CONCERNS or FAIL review read too little (#478). Not in
    # ``findings``: they count only if what holds the review from PASS is set aside. A PASS
    # with such a gap became CONCERNS and has the finding in ``findings`` instead.
    coverage_findings: list[ReviewFinding] = field(default_factory=list["ReviewFinding"])
    # Which conventions file the review injected (slice 935 D7). None on a hand-built
    # result; a review run always sets it, to NONE when no file was found.
    conventions_source: ConventionsSource | None = None
    # Every input file whose text was put in the prompt (#382). None on a hand-built
    # result; a review run always sets it, empty when nothing was injected.
    injected_files: tuple[InjectedFile, ...] | None = None
    # Whether the review covered every section of the reviewed document (#382). None for
    # review types that do not check it.
    section_coverage: SectionCoverage | None = None
    # Language rule files the review was given (slice 935 D7), stamped by the caller that
    # loaded them. None on a hand-built result.
    project_rules: list[str] | None = None
    # The model id squadron asked for (slice 927 D10). None on a hand-built result or a
    # run with no explicit request (the SDK default model — nothing was requested, so
    # nothing can be a substitution, D9).
    requested_model: str | None = None
    # Distinct model ids the provider actually reported, in first-seen order (slice 927
    # D8). None means not produced by review_client (a hand-built result, the finding_scan
    # convention). [] means the provider reported nothing at all (Codex, D11) — a real,
    # observed fact, not "not computed".
    answering_models: list[str] | None = None
    # The pipeline run that produced this review (slice 195 D12, #139). None on the CLI,
    # where a review belongs to no run.
    run_id: str | None = None
    # What the run cost (slice 931 D8, D9). turns and usage come from providers that stamp
    # them (openai); None fields mean "not reported", never 0. duration_seconds is set by
    # review_client for every provider and is None only on a hand-built result.
    turns: int | None = None
    usage: TokenUsage = field(default_factory=TokenUsage)
    # The reasoning effort actually sent (slice 931 D4, D10). None when the alias set
    # none or the provider cannot apply one (Codex): the artifact never claims a level
    # that did not reach the model.
    effort: Effort | None = None
    duration_seconds: float | None = None
    # The resolved cost and where it came from (slice 175 D3), set by review_client.
    # None when neither the provider nor alias pricing produced one: never $0.
    cost_usd: float | None = None
    cost_basis: CostBasis | None = None
    # The provider profile the review ran through (slice 940 D6). None on a hand-built
    # result: the artifact omits aiProfile rather than naming a profile nobody chose.
    profile: str | None = None
    # Set only on a recipe review's merged result (slice 434, D7); not in to_dict().
    recipe: RecipeReviewInfo | None = None
    # Set only when a Claude Code command did the review (slice 957 D8); not in to_dict().
    command: CommandRun | None = None
    # Findings moved out of ``findings`` because they are outside the change (954 D2).
    # None when nothing moved; the only writer is review.rounds.gating_scope.
    outside_change: OutsideChange | None = None
    # What a later review round (954 D5-D7) decided about each earlier finding it checked.
    # None on a first review; the only writer is the pipeline's ``finish_later_round``.
    earlier_findings: list[EarlierFinding] | None = None

    @property
    def run_cost(self) -> RunCost:
        """What this run cost, for the artifact's three renderings (slice 931 D10)."""
        return RunCost(
            turns=self.turns,
            usage=self.usage,
            duration_seconds=self.duration_seconds,
            cost_usd=self.cost_usd,
            cost_basis=self.cost_basis,
        )

    @property
    def model_substituted(self) -> bool:
        """True iff the last answering model differs from what was requested (D10, D12).

        False whenever requested_model or answering_models is None/empty, so a
        hand-built result and a provider that reported nothing never claim a
        substitution.
        """
        if self.requested_model is None or not self.answering_models:
            return False
        return not answers_as_requested(self.requested_model, self.answering_models[-1])

    @property
    def successful_tool_calls(self) -> int:
        """Tool calls that succeeded (slice 927 D4).

        ``or 0`` deliberately, not ``is None``: no tools offered counts as zero
        successes, the same as every call failing — a tool-less model could not
        have read anything either way. Shared by impose_diff_coverage and the
        Run Digest's exemption line so the formula lives in one place.
        """
        return (self.tool_calls_made or 0) - (self.failed_tool_calls or 0)

    def to_dict(self, verdict_override: str | None = None) -> dict[str, object]:
        """Serialize for JSON output.

        Args:
            verdict_override: Explicit verdict string; falls back to
                ``self.verdict.value``. See ``format_review_markdown`` for
                why judge templates need this (score-derived verdict, not
                the always-``UNKNOWN`` raw parse).
        """
        payload: dict[str, object] = {
            "verdict": verdict_override or self.verdict.value,
            "findings": [
                {
                    "severity": f.severity.value,
                    "title": f.title,
                    "description": f.description,
                    "file_ref": f.file_ref,
                    "category": f.category,
                    "raw_category": f.raw_category,
                    "location": f.location,
                    "conflicts_with": f.conflicts_with,
                }
                for f in self.findings
            ],
            # 954 D2: the findings moved out as not gating; [] when nothing moved.
            "outside_change": [
                {
                    "severity": o.finding.severity.value,
                    "title": o.finding.title,
                    "description": o.finding.description,
                    "file_ref": o.finding.file_ref,
                    "category": o.finding.category,
                    "raw_category": o.finding.raw_category,
                    "location": o.finding.location,
                    "conflicts_with": o.finding.conflicts_with,
                    "reason": o.reason.value,
                }
                for o in (self.outside_change.findings if self.outside_change else [])
            ],
            "structured_findings": [
                {
                    "id": sf.id,
                    "severity": sf.severity,
                    "category": sf.category,
                    "raw_category": sf.raw_category,
                    "summary": sf.summary,
                    "description": sf.description,
                    "location": sf.location,
                    "location_verified": sf.location_verified,
                    "conflicts_with": sf.conflicts_with,
                }
                for sf in self.structured_findings
            ],
            "template_name": self.template_name,
            "input_files": self.input_files,
            "timestamp": self.timestamp.isoformat(),
            "model": self.model,
            "score": self.score,
            "criteria": self.criteria,
            "provenance": self.provenance,
            "tools_given": self.tools_given,
            "tool_calls_made": self.tool_calls_made,
            **read_record_dict(self.injected_files, self.tool_calls, self.input_files.get("cwd", ".")),
            # #382: present only for review types that check section coverage.
            **(
                {
                    "sections_in_document": self.section_coverage.sections,
                    "sections_not_covered": list(self.section_coverage.missing),
                    "coverage_reported": self.section_coverage.reported,
                }
                if self.section_coverage is not None
                else {}
            ),
            "categories_normalized": self.categories_normalized,
            # Slice 918: additive and always present, null when the provider stamped
            # nothing, exactly as the two telemetry keys above behave. Emitted
            # unconditionally rather than only-when-set so a consumer can tell "reported
            # zero" from "never reported" without inferring it from a missing key.
            "stop_reason": self.stop_reason,
            "reasoning_chars": self.reasoning_chars,
            "failed_tool_calls": self.failed_tool_calls,
            "recovery_turn_used": self.recovery_turn_used,
            "output_budget_exhausted": self.output_budget_exhausted,
            "max_output_tokens": self.max_output_tokens,
            # Slice 932 D12: always present, null when not reported (stop_reason's convention).
            "system_prompt_mode": (self.system_prompt_mode.value if self.system_prompt_mode else None),
            "setting_sources": self.setting_sources,
            # A degraded parse must be visible to JSON consumers too, or an
            # empty findings list reads as "the model found nothing" (issue #72).
            "fallback_used": self.fallback_used,
            # Slice 919 Part 2 (#97): always present, null when it does not apply (the
            # nothing-parsed branch, D8) — so a consumer can tell "does not apply" from
            # "never computed" without inferring it from a missing key, matching
            # stop_reason's convention above. Must agree with frontmatter's
            # verdictSource line for the same ReviewResult (design SC6).
            "verdictSource": self.verdict_source.value if self.verdict_source else None,
            # #408: null unless the stated verdict was milder than the worst finding.
            "statedVerdict": self.stated_verdict.value if self.stated_verdict else None,
            # Slice 927: always present, null when diff_injection is None (no diff input
            # at all — D2). Mirrors frontmatter's diffTruncated (design SC6).
            "diff_chars": self.diff_injection.total_chars if self.diff_injection else None,
            "diff_chars_injected": (
                self.diff_injection.injected_chars if self.diff_injection else None
            ),
            "diff_truncated": self.diff_injection.truncated if self.diff_injection else None,
            # #278: null with no diff input; otherwise the files cut or omitted (maybe none).
            "diff_cut_files": (
                [
                    {
                        "path": f.path,
                        "total_chars": f.total_chars,
                        "injected_chars": f.injected_chars,
                    }
                    for f in self.diff_injection.cut_files
                ]
                if self.diff_injection
                else None
            ),
            "requested_model": self.requested_model,
            "answering_models": self.answering_models,
            "model_substituted": self.model_substituted,
            # Slice 195 D12: always present, null on the CLI.
            "run_id": self.run_id,
            "squadron_version": __version__,
            # Slice 195 D12: the parse-scan counts, null for a hand-built result.
            "finding_scan": asdict(self.finding_scan) if self.finding_scan else None,
            # Slice 931 D10: always present, null when not reported or not sent.
            "effort": self.effort.value if self.effort else None,
            # Slice 940 D6: always present, null on a hand-built result. Mirrors
            # frontmatter's aiProfile.
            "profile": self.profile,
            **self.run_cost.json_fields(),
        }
        # Slice 266: added only when the gate fired, matching the markdown frontmatter, so
        # an un-gated run's JSON is unchanged.
        if self.tools_suppressed_reason is not None:
            payload["tools_suppressed_reason"] = self.tools_suppressed_reason
        return payload

    @property
    def structured_findings(self) -> list[StructuredFinding]:
        """Derive structured findings from parsed findings list."""
        result: list[StructuredFinding] = []
        for i, f in enumerate(self.findings, 1):
            result.append(
                StructuredFinding(
                    id=f"F{i:03d}",
                    severity=f.severity.value.lower(),
                    category=f.category or "uncategorized",
                    summary=f.title,
                    location=f.location or f.file_ref,
                    location_verified=f.location_verified,
                    raw_category=f.raw_category,
                    conflicts_with=f.conflicts_with,
                    description=f.description,
                    carried_from=f.carried_from,
                )
            )
        return result

    @property
    def has_failures(self) -> bool:
        """True if any finding has FAIL severity."""
        return any(f.severity == Severity.FAIL for f in self.findings)

    @property
    def concern_count(self) -> int:
        """Number of findings with CONCERN severity."""
        return sum(1 for f in self.findings if f.severity == Severity.CONCERN)
