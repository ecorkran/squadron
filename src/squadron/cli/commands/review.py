"""review subcommand — execute review workflows via templates."""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import typer
from openai import RateLimitError
from rich import print as rprint
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from squadron.cli.background.start_failure import StartFailure, printed_failure
from squadron.cli.background.start_hook import current_start_hook
from squadron.cli.commands.cwd_resolution import resolve_repo_cwd
from squadron.cli.commands.param_parsing import STRAY_PARAM_COMMAND
from squadron.cli.commands.review_background import OPTION_HELP as BACKGROUND_OPTION_HELP
from squadron.cli.commands.review_background import background_review
from squadron.cli.commands.review_model_param import PARAM_OPTION_HELP, resolve_review_model
from squadron.cli.commands.review_output import OutputMode
from squadron.cli.commands.review_progress import (
    ReviewStart,
    current_review_job,
    mark_started,
    note_end,
    note_failed,
    note_not_saved,
    review_start,
    unnamed_target,
)
from squadron.cli.commands.review_recipe import CliPersist, CliRecipeReview, run_recipe_cli
from squadron.cli.commands.review_revise import (
    refuse_revise_model_without_max,
    run_review_revise,
    validate_max_options,
)
from squadron.cli.commands.review_start_checks import (
    check_git,
    check_rules_file,
    empty_scope_kind,
    require_rules_file,
)
from squadron.config.manager import get_config
from squadron.core.models import Effort
from squadron.integrations.context_forge import (
    ContextForgeClient,
    ContextForgeError,
    ContextForgeNotAvailable,
    cf_project_name,
)
from squadron.models.aliases import (
    UnknownModelAliasError,
    effort_refusal,
    model_allows_tools,
    model_effort,
    model_max_output_tokens,
    require_known_model,
    resolve_model_alias,
)
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.judge import judge_verdict
from squadron.pipeline.actions.review_recipe import recipe_isolation_failure
from squadron.pipeline.background_review import ReviewType
from squadron.pipeline.review_job import ReviewFailureKind
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.project_rules.errors import ProjectRulesError
from squadron.providers.base import ProfileName
from squadron.providers.errors import ProviderError
from squadron.recipes.model_ref import (
    MissingKeyError,
    RecipeRef,
    ReviewModelError,
    resolve_review_model_ref,
)
from squadron.recipes.recipe_search import production_recipe_dirs
from squadron.review.code_content import range_end_tree
from squadron.review.default_reviewer import default_code_reviewer
from squadron.review.document_target import DocumentKind, slice_for_document
from squadron.review.git_utils import (
    DiffRangeUnresolvedError,
    DiffSpecError,
    EmptyScopeError,
    assert_reviewable_scope,
    commit_diff_spec,
    normalize_diff_spec,
    resolve_slice_diff_range,
)
from squadron.review.models import ReviewResult, Severity, Verdict
from squadron.review.parts import ReviewPart, review_parts, worst_verdict
from squadron.review.persistence import (
    NO_GATING_FINDINGS_LINE,
    REVIEWED_TREE_FIELD,
    TASKS_DIR,
    SaveTargetProtocol,
    SliceInfo,
    not_gating_count,
    resolve_arch_file,
    resolve_reviewed_sha,
    resolve_slice_info,
    save_provider_failure,
    save_review_result,
)
from squadron.review.profile_resolution import resolve_review_profile, review_profile_source
from squadron.review.repeat_review import template_for_whole_slice
from squadron.review.review_client import run_review_with_profile
from squadron.review.reviews_dir import unnamed_reviews_dir
from squadron.review.rounds.gating_scope import OutsideChange, apply_code_diff_scope
from squadron.review.rounds.sections import (
    OUTSIDE_CHANGE_COLUMNS,
    OUTSIDE_CHANGE_HEADING,
    VERDICT_BEFORE_LINE,
    outside_change_cells,
)
from squadron.review.rules import (
    ReviewRules,
    RulesSource,
    extract_diff_paths,
    guide_rules_dir,
    load_review_rules,
    resolve_rules_dir,
)
from squadron.review.run_cost import RunCost
from squadron.review.save_target import ArchTarget, SliceTarget
from squadron.review.saved_review import code_review_path
from squadron.review.stale_parts import archive_stale_parts
from squadron.review.table_cells import NO_VALUE
from squadron.review.task_gate_files import TaskFileReadError, gate_task_files
from squadron.review.template_inputs import missing_input_files
from squadron.review.templates import (
    BuiltinReviewTemplate,
    ReviewTemplate,
    get_template,
    list_templates,
    load_all_templates,
)

_logger = logging.getLogger(__name__)

#: The step name the CLI gives an isolation refusal, which a pipeline names after its step.
CLI_STEP_NAME = "sq review"

review_app = typer.Typer(
    name="review",
    help="Run review workflows using built-in templates.",
    no_args_is_help=True,
)

_VERDICT_COLORS: dict[Verdict, str] = {
    Verdict.PASS: "bright_green",
    Verdict.CONCERNS: "yellow",
    Verdict.FAIL: "red",
    Verdict.UNKNOWN: "dim",
}

#: ``--effort`` on every review command (slice 958).
EFFORT_OPTION_HELP = (
    f"Reasoning effort of this review: {', '.join(Effort)}. Replaces the effort the model's alias "
    "sets; with a recipe, every reviewer's. A level the model does not take is refused."
)
_MODEL_OPTION_HELP = (
    "Model override (e.g. opus, sonnet). A name that is not a known alias is "
    "rejected unless --profile is also given."
)

_SEVERITY_COLORS: dict[Severity, str] = {
    Severity.PASS: "bright_green",
    Severity.NOTE: "cyan",
    Severity.CONCERN: "yellow",
    Severity.FAIL: "red",
}


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------


def display_result(
    result: ReviewResult,
    output_mode: str,
    output_path: str | None,
    verbosity: int = 0,
) -> None:
    """Format and deliver review results based on output mode."""
    match output_mode:
        case OutputMode.TERMINAL:
            _display_terminal(result, verbosity)
        case OutputMode.JSON:
            _display_json(result)
        case OutputMode.FILE:
            _write_file(result, output_path)
        case _:
            rprint(f"[red]Unknown output mode: {escape(str(output_mode))}[/red]")
            raise typer.Exit(code=1)


def _display_tool_telemetry(console: Console, result: ReviewResult) -> None:
    """Print one ``Tools:`` line describing this review's tool use, or nothing.

    Three forms for the three states slices 265/266 record. "Offered but never called"
    gets warning styling because it looks identical to a healthy review otherwise, and
    it is the state that produces a confident verdict from a model that read nothing.
    A result carrying no telemetry at all (tools were never part of the run) prints
    nothing rather than a line asserting an absence.
    """
    if result.tools_suppressed_reason is not None:
        console.print(
            f"  Tools: suppressed (reason={result.tools_suppressed_reason})",
            style="dim",
        )
        return

    if not result.tools_given:
        return

    names = ", ".join(result.tools_given)
    calls = result.tool_calls_made or 0
    if calls == 0:
        console.print(
            f"  Tools: {names} — 0 calls (offered, none used)",
            style="bold yellow",
        )
    else:
        console.print(f"  Tools: {escape(str(names))} — {calls} calls", style="dim")


def _print_outside_change(console: Console, outside: OutsideChange) -> None:
    """The "Outside the change" table; every cell is model text, so none is parsed as markup."""
    console.print()
    console.print(Text(OUTSIDE_CHANGE_HEADING.removeprefix("## "), style="bold"))
    if outside.verdict_before is not None:
        console.print(
            VERDICT_BEFORE_LINE.format(verdict=outside.verdict_before.value), style="dim", markup=False
        )
    grid = Table(show_header=True, header_style="bold", box=None, pad_edge=False)
    for column in OUTSIDE_CHANGE_COLUMNS:
        grid.add_column(column)
    for row in outside_change_cells(outside):
        grid.add_row(*(Text(value or NO_VALUE) for value in row))
    console.print(grid)


def _display_terminal(result: ReviewResult, verbosity: int = 0) -> None:
    """Rich-formatted terminal output with verbosity levels.

    Level 0: verdict badge + finding headings with severity
    Level 1: above + full finding descriptions
    """
    console = Console()
    color = _VERDICT_COLORS.get(result.verdict, "dim")

    header = Text(f"Review: {result.template_name}", style="bold")
    header.append("  Verdict: ", style="dim")
    header.append(result.verdict.value, style=f"bold {color}")
    if result.model is not None:
        header.append("  Model: ", style="dim")
        header.append(result.model)
        if result.model_substituted:
            header.append(f" (requested {result.requested_model})", style="dim")

    console.print(Panel(header, expand=False))

    # Printed before the early return below so a findings-less review still reports its
    # tool use. Slices 265/266 made the three states distinct in the artifact; without
    # this they collapse on the terminal, where most reviews are actually read.
    if verbosity >= 1:
        _display_tool_telemetry(console, result)

    # Always printed, saved or not: with --no-save this is the only place the spend shows.
    console.print(f"  {result.run_cost.summary_line()}", style="dim", markup=False)

    if result.outside_change is not None and result.outside_change.findings:
        _print_outside_change(console, result.outside_change)

    if not result.findings:
        # Two distinct degraded parses, both of which used to print as clean. A verdict
        # that parsed with no findings (#72), and a parse that recovered neither (#61) —
        # the artifact distinguishes them, so the terminal does too. Keyed on
        # result.verdict rather than a resolved one because the judge path renders
        # through _display_resolution and never reaches here, so no score-derived
        # UNKNOWN can arrive.
        if not_gating := not_gating_count(result):
            console.print(f"  {NO_GATING_FINDINGS_LINE.format(count=not_gating)}", style="dim")
        elif result.fallback_used:
            console.print(
                "  Review degraded: verdict parsed, findings did not.",
                style="bold yellow",
            )
            console.print(
                "  The model's findings are in the saved review's `### Raw Response` section.",
                style="dim",
            )
        elif result.verdict is Verdict.UNKNOWN:
            console.print(
                "  Review degraded: no verdict and no findings could be parsed.",
                style="bold yellow",
            )
            console.print(
                "  The model's response is in the saved review's `### Raw Response` section.",
                style="dim",
            )
        else:
            console.print("  No specific findings.", style="dim")
        return

    for finding in result.findings:
        sev_color = _SEVERITY_COLORS.get(finding.severity, "dim")
        console.print()  # blank line before each finding
        # Everything below is model text, so it is never parsed as Rich markup: a
        # literal like `[//]` in a finding otherwise raises MarkupError mid-display.
        title = Text(f"[{finding.severity.value}]", style=sev_color)
        title.append(" ")
        title.append(finding.title, style="bold white")
        console.print(title)
        if verbosity >= 1 and finding.category:
            console.print(f"  category: {finding.category}", style="dim", markup=False)
            console.print()  # blank line after category
        if verbosity >= 1 and finding.description:
            for line in finding.description.split("\n"):
                console.print(line, markup=False)
        if verbosity >= 1 and finding.file_ref:
            console.print(f"  -> {finding.file_ref}", style="cyan", markup=False)


def _display_json(result: ReviewResult) -> None:
    """JSON output to stdout."""
    typer.echo(json.dumps(result.to_dict(), indent=2))


def _write_file(result: ReviewResult, output_path: str | None) -> None:
    """Write JSON to file."""
    if not output_path:
        rprint("[red]Error: --output file requires a path argument.[/red]")
        raise typer.Exit(code=1)
    path = Path(output_path)
    path.write_text(json.dumps(result.to_dict(), indent=2))
    rprint(f"[green]Review result written to {escape(str(path))}[/green]")


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _resolve_review_cwd(
    cwd: str | None, rules_dir_flag: str | None
) -> tuple[str, Path | None, RulesSource]:
    """Resolve the reviewing agent's working directory, rules directory, and source.

    The cwd half is shared with ``sq pr show`` — see
    :func:`squadron.cli.commands.cwd_resolution.resolve_repo_cwd` for why the
    git root is the anchor (issue #86).

    Rules live in the repo root (``.claude/rules/``), so they resolve from the
    same root rather than from the configured subdirectory.
    """
    review_cwd = resolve_repo_cwd(cwd)
    rules_dir, rules_source = resolve_rules_dir(review_cwd, None, rules_dir_flag)
    return review_cwd, rules_dir, rules_source


class SaveOutcome(StrEnum):
    """What actually happened to the review artifact.

    The prior model was a bare ``saved`` boolean initialized to ``True``,
    which reported success for a write that was never attempted (issue #70).
    These four members are the whole space, and every branch that decides exit
    behavior reads this enum rather than reconstructing intent from flags.
    """

    #: Written to disk.
    SAVED = "saved"
    #: ``--no-save``: the operator asked for no artifact. Not a problem.
    SUPPRESSED = "suppressed"
    #: No slice identifier, so there is no name to save under. The review is
    #: real and displayed, but nothing downstream can see it.
    NOT_PERSISTABLE = "not_persistable"
    #: A write was attempted and failed. The only outcome that is an error.
    UNSAVED = "unsaved"


#: Precedence for combining per-part outcomes in a multi-part tasks review:
#: the worst outcome across parts is the one the run earned. Higher wins.
_OUTCOME_SEVERITY: dict[SaveOutcome, int] = {
    SaveOutcome.SUPPRESSED: 0,
    SaveOutcome.SAVED: 1,
    SaveOutcome.NOT_PERSISTABLE: 2,
    SaveOutcome.UNSAVED: 3,
}


def _worst_outcome(left: SaveOutcome, right: SaveOutcome) -> SaveOutcome:
    """Combine two save outcomes, keeping the more serious one."""
    return left if _OUTCOME_SEVERITY[left] >= _OUTCOME_SEVERITY[right] else right


_DEFAULT_NOT_PERSISTABLE_REASON = "no slice identifier"


def _warn_not_persistable(review_type: str, reason: str) -> None:
    """Report that no artifact was written, and how to get one.

    A warning that only reports absence leaves the operator where they
    started, so this names the remedy alongside the fact. ``reason`` names
    *why* there is nothing to name an artifact with — distinct callers (a
    slice-less ``sq review code``, or ``sq review pr`` before 383's
    persistence lands) have distinct reasons.
    """
    _logger.warning(
        "%s review was not saved: %s, so there is no artifact "
        "name to write under. Supply a slice number, or use --output file with "
        "--output-path to choose a destination.",
        review_type,
        reason,
    )
    # stderr, not stdout: --output json must stay machine-parseable, and this
    # warning is operator-facing rather than part of the review payload.
    Console(stderr=True).print(
        f"[yellow]Review not saved: {reason}.[/yellow]\n"
        "[yellow]Supply a slice number, or use --output file with --output-path.[/yellow]"
    )


def _resolve_save_outcome[SaveTargetT](
    *,
    no_save: bool,
    target: SaveTargetT | None,
    save: Callable[[SaveTargetT], bool],
    review_type: str,
    not_persistable_reason: str = _DEFAULT_NOT_PERSISTABLE_REASON,
) -> SaveOutcome:
    """Decide and perform the save, returning what actually happened.

    Centralizing this keeps the four subcommands from each re-deriving the
    outcome from their own flag combination (design C5, interface parity).

    ``target`` is what the review would be saved under — a ``SliceInfo``, or an
    initiative index. ``None`` means there is nothing to name an artifact with.
    It is passed *into* ``save`` rather than captured by it so the non-None
    narrowing reaches the callee: a checker cannot carry a
    ``target is not None`` test across a closure boundary.

    ``not_persistable_reason`` overrides the warning's wording for callers whose
    "no target" reason isn't the default slice-less case (e.g. ``sq review pr``,
    which has no target until 383 lands regardless of slice identifier).
    """
    if no_save:
        return SaveOutcome.SUPPRESSED
    if target is None:
        _warn_not_persistable(review_type, not_persistable_reason)
        return SaveOutcome.NOT_PERSISTABLE
    return SaveOutcome.SAVED if save(target) else SaveOutcome.UNSAVED


def _save_and_report(
    result: ReviewResult,
    review_type: str,
    target: SaveTargetProtocol,
    *,
    as_json: bool = False,
    input_file: str | None = None,
    name_suffix: str | None = None,
    project_name: str | None = None,
    json_stdout: bool = False,
    saved_paths: list[Path] | None = None,
    reviews_dir: Path | None = None,
    reviewed_tree: str | None = None,
) -> bool:
    """Persist a review, reporting either where it landed or why it did not.

    Takes a save target rather than a ``SliceInfo`` (slice 383, D1). The four
    review subcommands all persist through here, so this is the one place the
    contract has to be honoured — a caller that has a slice wraps it in a
    ``SliceTarget``, and one that does not supplies its own implementation.

    Returns whether the file was written. ``save_review_result`` refuses to
    overwrite an existing review whose prior content it could not archive
    (slice 306 Part D). That refusal is reported here rather than surfacing as
    a traceback — the review itself has already been displayed, so the run is
    not lost — but the caller must still exit non-zero: an unwritten review is
    a review Context Forge and every other downstream reader cannot see, and
    reporting success for it would be a silent failure.
    """
    try:
        path = save_review_result(
            result,
            review_type,
            as_json=as_json,
            reviews_dir=reviews_dir,
            input_file=input_file,
            name_suffix=name_suffix,
            target=target,
            project_name=project_name,
            reviewed_tree=reviewed_tree,
        )
    except OSError as exc:
        note_not_saved(exc)
        _report_console(json_stdout).print(f"[red]Review not saved: {escape(str(exc))}[/red]")
        return False
    _report_console(json_stdout).print(f"[green]Saved review to {escape(str(path))}[/green]")
    if saved_paths is not None:
        saved_paths.append(Path(path))
    return True


@dataclass(frozen=True)
class _SavePlace:
    """What a review is saved as, and where."""

    target: SaveTargetProtocol
    project_name: str | None
    reviews_dir: Path | None  # None is the project's


def _slice_place(
    slice_info: SliceInfo | None, document: str | None, cwd: str, rules_source: RulesSource
) -> _SavePlace | None:
    """Where the review of a slice goes. Without one only a background review is saved (484 D5)."""
    if slice_info is None:
        return _unnamed_place(document, cwd, rules_source)
    target = SliceTarget(slice_info, cwd=cwd, rules_source=rules_source)
    return _SavePlace(target, slice_info["project"], None)


def _unnamed_place(document: str | None, cwd: str, rules_source: RulesSource) -> _SavePlace | None:
    target = unnamed_target(document, cwd, rules_source)
    return None if target is None else _SavePlace(target, None, unnamed_reviews_dir())


def _report_console(json_stdout: bool) -> Console:
    """Where save reports go: stderr under ``--output json`` (slice 195 D12, #139),
    so stdout carries only the JSON payload and pipes into ``jq``."""
    return Console(stderr=True) if json_stdout else Console()


def _exit_on(verdict: Verdict, outcome: SaveOutcome) -> None:
    """Exit with the code the run earned: 2 for FAIL, 1 for a failed save or no verdict.

    A FAIL verdict keeps precedence — it is the more specific signal, and both
    codes are non-zero — but a review whose write was attempted and failed must
    never exit 0. Downstream readers gate on the file, not on the terminal
    output.

    A review that was never persistable exits on its verdict: the review itself
    is sound and was displayed, and the operator was warned. Failing the command
    would break every documented ``--diff``-only invocation for a condition the
    operator may have chosen (issue #70, revised).

    An UNKNOWN verdict exits 1 whatever the save did: a script gating on the exit
    code must not take a review nobody could read for a pass (issue #360).
    """
    note_end()
    if verdict == Verdict.FAIL:
        raise typer.Exit(code=2)
    if verdict == Verdict.UNKNOWN or outcome == SaveOutcome.UNSAVED:
        raise typer.Exit(code=1)


# Loggers whose records answer "what did the reviewing agent actually do": each tool call
# with its arguments and a result preview, and the agentic loop's guard warnings.
_AGENT_LOG_NAMES = ("squadron.providers", "squadron.tools", "squadron.review")


def _configure_agent_logging(verbosity: int) -> None:
    """Route agent/tool logs to stderr at -v (INFO) and -vv (DEBUG).

    Mirrors ``sq run``'s verbosity wiring. At the default verbosity nothing is attached,
    so a plain review's output is unchanged. Without this, the per-tool-call DEBUG records
    the agentic loop already emits are unreachable from the review CLI.
    """
    if verbosity <= 0:
        return
    level = logging.DEBUG if verbosity >= 2 else logging.INFO
    for name in _AGENT_LOG_NAMES:
        agent_logger = logging.getLogger(name)
        agent_logger.setLevel(level)
        if not agent_logger.handlers:
            handler = logging.StreamHandler(sys.stderr)
            handler.setFormatter(logging.Formatter("%(message)s"))
            agent_logger.addHandler(handler)


def _resolve_verbosity(verbose: int) -> int:
    """Resolve verbosity: CLI flag overrides config default.

    Also attaches agent/tool log handlers for the resolved level — every review subcommand
    routes through here, so the wiring cannot drift between them.
    """
    if verbose > 0:
        resolved = verbose
    else:
        config_val = get_config("verbosity")
        resolved = config_val if isinstance(config_val, int) else 0
    _configure_agent_logging(resolved)
    return resolved


def load_review_rules_or_exit(
    template_name: str,
    rules_dir: Path | None,
    file_paths: list[str] | None = None,
    manual_rules_content: str | None = None,
    cwd: str | None = None,
) -> ReviewRules:
    """``load_review_rules`` for a CLI boundary: a rules problem prints one error and exits 1.

    A typo'd ``steps`` value or unreadable conventions file is the user's to fix; the
    message names the file, so a traceback adds nothing (slice 935 review F003).
    """
    try:
        return load_review_rules(
            template_name,
            rules_dir,
            file_paths,
            manual_rules_content,
            cwd,
            guide_rules_dir=guide_rules_dir(cwd) if cwd is not None else None,
        )
    except ProjectRulesError as exc:
        raise printed_failure(StartFailureKind.INVALID_PARAMETER, str(exc)) from exc


def named_rules_file(flag: str | None, cwd: str = ".") -> str | None:
    """The rules file the caller names: ``--rules``, else the ``default_rules`` config key."""
    if flag:
        return flag
    configured = get_config("default_rules", cwd=cwd)
    return configured if isinstance(configured, str) else None


def caller_gave_rules(
    *, no_rules: bool, rules: str | None, rules_dir: str | None, cwd: str = "."
) -> bool:
    """Whether the review's rules are the caller's own, not ones squadron finds by itself.

    The ``rules_dir`` config key does not count: it says where a project's rules are (957 D2).
    """
    if no_rules:
        return False
    return rules_dir is not None or named_rules_file(rules, cwd) is not None


def _resolve_rules_content(rules_path: str | None) -> str | None:
    """Read rules file content if a path is provided."""
    if not rules_path:
        return None
    require_rules_file(rules_path)
    return Path(rules_path).read_text()


def _resolve_arch_file(num: str) -> str:
    """Resolve an initiative index to an architecture document path.

    Searches ``project-documents/user/architecture/`` for files matching
    ``{num}-arch.*.md``.
    """
    try:
        return resolve_arch_file(int(num))
    except FileNotFoundError as exc:
        raise printed_failure(StartFailureKind.TARGET_NOT_FOUND, str(exc)) from None


def _resolve_slice_number(num: str) -> SliceInfo:
    """Resolve a bare slice number to file paths via Context-Forge.

    Delegates to ``resolve_slice_info`` (shared with pipeline review
    action) and wraps errors in CLI-friendly messages.
    """
    try:
        client = ContextForgeClient()
        return resolve_slice_info(client, int(num))
    except ContextForgeNotAvailable:
        rprint(
            "[red]Error: Context Forge (cf) is not installed or not on PATH.[/red]\n"
            "Install it with: [bold]npm install -g @context-forge/cli[/bold]\n"
            "Then run: [bold]sq install-commands[/bold]"
        )
        raise StartFailure(
            StartFailureKind.CF_MISSING, "Context Forge (cf) is not installed or not on PATH."
        ) from None
    except ContextForgeError as exc:
        raise printed_failure(StartFailureKind.CF_FAILED, str(exc)) from exc
    except ValueError as exc:
        raise printed_failure(StartFailureKind.TARGET_NOT_FOUND, str(exc)) from exc


def _slice_for_path(path: str, kind: DocumentKind) -> SliceInfo | None:
    """The slice a conventionally named input path belongs to (#142), or None.

    None leaves the review without a name. In the foreground it is then not saved, which the
    save step reports as not persistable.
    """
    try:
        return slice_for_document(
            path, kind, lambda index: resolve_slice_info(ContextForgeClient(), index)
        )
    except (ContextForgeNotAvailable, ContextForgeError, ValueError) as exc:
        # The review still runs. This says why it is not saved, or not under the slice.
        outcome = "will not be saved" if current_start_hook() is None else "is saved without a name"
        _logger.warning("Could not match %s to a slice, so the review %s: %s", path, outcome, exc)
        return None


def _reject_unknown_alias(
    name: str,
    profile_flag: str | None,
    template: ReviewTemplate | None,
) -> None:
    """Reject a name that resolved to no alias and has no profile to justify it.

    ``resolve_model_alias`` returns ``(name, None)`` for anything it doesn't
    recognize, on the assumption that it's a literal model ID. That makes a
    typo'd alias indistinguishable from a real ID, so it dispatches and fails
    downstream as an UNKNOWN verdict (issue #67). A supplied profile is the
    signal that the caller meant a literal ID; with no profile from any of the
    three channels the shared cascade consults, treat it as a typo and fail
    fast here.

    The profile-source test is ``review_profile_source``, the same one pipeline
    review steps use, which excludes the sdk fallback that silently rescued typos.
    """
    profile_source = review_profile_source(profile_flag is not None, template)
    try:
        require_known_model(name, profile_source=profile_source)
    except UnknownModelAliasError as exc:
        # Same message and close matches as the pipeline pre-run check (#175).
        raise printed_failure(StartFailureKind.CLASSIFICATION_FAILED, str(exc)) from None


def _resolve_model_and_profile(
    model_flag: str | None,
    profile_flag: str | None,
    template: ReviewTemplate | None = None,
    template_name: str | None = None,
) -> tuple[str | None, str]:
    """Resolve the model and profile every review command dispatches with.

    The one place alias resolution and the unknown-alias guard live together,
    so the two cannot drift apart and no call site has to re-derive the guard's
    placement. Returns ``(model, profile)``.

    The guard runs only when a model was actually supplied: ``alias_model`` and
    ``alias_profile`` are ``None`` when ``raw_model`` is, and a guard outside
    this branch would read ``None == None and None is None`` as a typo and
    reject every model-less invocation.
    """
    raw_model = _resolve_model(model_flag, template, template_name)
    alias_model: str | None = None
    alias_profile: str | None = None
    if raw_model is not None:
        alias_model, alias_profile = resolve_model_alias(raw_model)
        if alias_model == raw_model and alias_profile is None:
            _reject_unknown_alias(raw_model, profile_flag, template)

    choice = resolve_review_profile(profile_flag, alias_profile, template)
    return alias_model or raw_model, choice.name


def _configured_model(flag: str | None, template_name: str | None) -> str | None:
    """The model a flag or config names: CLI flag → per-template config → global config.

    Per-template config keys follow the pattern ``default_model_{template}``
    (e.g. ``default_model_arch``).
    """
    if flag is not None:
        return flag
    # Per-template config (e.g. default_model_arch)
    if template_name is not None:
        try:
            tmpl_val = get_config(f"default_model_{template_name}")
            if isinstance(tmpl_val, str):
                return tmpl_val
        except KeyError:
            pass
    # Global default
    config_val = get_config("default_model")
    return config_val if isinstance(config_val, str) else None


def _resolve_model(
    flag: str | None,
    template: ReviewTemplate | None = None,
    template_name: str | None = None,
) -> str | None:
    """Resolve model: CLI flag → per-template config → global config → template default."""
    configured = _configured_model(flag, template_name)
    if configured is not None:
        return configured
    if template is not None and template.model is not None:
        return template.model
    return None


def code_review_model(flag: str | None, *, recipe_can_run: bool) -> str:
    """The model ``sq review code`` and ``sq review pr`` run: the one named on the command
    line, otherwise the one code review default. No config key changes it."""
    return flag if flag is not None else default_code_reviewer(recipe_can_run=recipe_can_run)


def _run_revise_loop_if_requested(
    ctx: typer.Context,
    kind: BuiltinReviewTemplate,
    slice_input: str | None,
    *,
    model: str | None,
    effort: Effort | None,
    revise_model: str | None,
    max_rounds: int | None,
    cwd: str | None,
    verbose: int,
) -> None:
    """Without ``--max`` do nothing; with it, run the revise loop and exit (slice 941)."""
    refuse_revise_model_without_max(max_rounds, revise_model)
    if max_rounds is None:
        return
    review_cwd = resolve_repo_cwd(cwd)
    validate_max_options(ctx, kind, slice_input, cwd=review_cwd)
    load_all_templates()
    reviewer = _resolve_model(model, get_template(kind.value), kind.value)
    if reviewer is None:
        rprint("[red]Error: --max needs a reviewer model: pass --model or set default_model.[/red]")
        raise typer.Exit(code=1)
    _resolve_verbosity(verbose)  # also attaches the agent log handlers
    raise typer.Exit(
        run_review_revise(
            kind,
            str(slice_input),
            reviewer,
            revise_model,
            max_rounds,
            review_cwd,
            review_effort=effort,
        )
    )


def _exit_on_missing_inputs(inputs: dict[str, str]) -> None:
    """Exit when input/against name no real file.

    A stale or mistyped path would otherwise reach the model with its content
    silently absent, and the model reviews a document it never saw (issue #18).
    """
    for key, value in missing_input_files(inputs):
        raise printed_failure(StartFailureKind.TARGET_NOT_FOUND, f"{key} file not found: {value}")


def _gate_task_parts(part_inputs: list[dict[str, str]]) -> dict[str, ReviewResult]:
    """Run the merge-step gate over every part before any model call (slice 933)."""
    for inputs in part_inputs:
        _exit_on_missing_inputs(inputs)
    try:
        return gate_task_files(part_inputs)
    except TaskFileReadError as exc:
        # Process boundary: report the unreadable file and exit; never skip the scan.
        raise printed_failure(StartFailureKind.TARGET_NOT_FOUND, str(exc)) from exc


def _classify_or_exit(
    name: str | None,
    profile_flag: str | None,
    template: ReviewTemplate,
    *,
    recipe_dir: Path,
    has_diff: bool,
    no_tools: bool,
    caller_rules: bool,
    effort_flag: Effort | None = None,
) -> RecipeRef | None:
    """A ``RecipeRef`` for a recipe name, else ``None``; a bad name or a refused recipe
    prints the error and exits 1 before any call (slice 434, D2)."""
    if name is None:
        return None
    try:
        ref = resolve_review_model_ref(
            name,
            profile_source=review_profile_source(profile_flag is not None, template),
            search_dirs=production_recipe_dirs(recipe_dir),
            template=template,
            has_diff=has_diff,
            explicit_profile=profile_flag,
            no_tools=no_tools,
            caller_rules=caller_rules,
            effort=effort_flag,
        )
    except MissingKeyError as exc:
        raise printed_failure(StartFailureKind.MISSING_CREDENTIAL, str(exc)) from None
    except ReviewModelError as exc:
        raise printed_failure(StartFailureKind.CLASSIFICATION_FAILED, str(exc)) from None
    if not isinstance(ref, RecipeRef):
        return None
    # The same per-reviewer `tools: false` check a pipeline review step gets (#306).
    refusal = recipe_isolation_failure(
        ref.recipe, action_type=ActionType.REVIEW, step_name=CLI_STEP_NAME
    )
    if refusal is not None:
        raise printed_failure(StartFailureKind.CLASSIFICATION_FAILED, str(refusal.error))
    return ref


@dataclass(frozen=True)
class SingleModel:
    """The one model of a review without a recipe, and what its alias sets."""

    #: ``None`` leaves the choice to the provider.
    model: str | None
    profile: str
    allows_tools: bool
    max_output_tokens: int | None
    effort: Effort | None


@dataclass(frozen=True)
class ResolvedReviewer:
    """Who runs a review, worked out before any call."""

    #: The alias or the recipe as given; ``None`` when nothing names a model.
    name: str | None
    runs: SingleModel | RecipeRef
    #: Every alias that is called, with the profile it signs in with.
    profiles: tuple[tuple[str | None, str], ...]


def resolve_reviewer(
    template_name: str,
    template: ReviewTemplate,
    *,
    model_flag: str | None,
    profile_flag: str | None,
    recipe_dir: Path,
    has_diff: bool,
    no_tools: bool = False,
    caller_rules: bool = False,
    effort_flag: Effort | None = None,
) -> ResolvedReviewer:
    """Turn the flags and the config into the recipe or the model that reviews.

    *recipe_dir* is the directory whose project recipes count. A name that cannot run
    prints the error and exits 1. So does an *effort_flag* the model does not take; one it
    takes replaces its alias's (slice 958).
    """
    # flag → per-template config → config → template default. The capabilities are read
    # from the alias name, before resolution collapses it to a model id (slice 266).
    name = _resolve_model(model_flag, template, template_name)
    recipe = _classify_or_exit(
        name,
        profile_flag,
        template,
        recipe_dir=recipe_dir,
        has_diff=has_diff,
        no_tools=no_tools,
        caller_rules=caller_rules,
        effort_flag=effort_flag,
    )
    if recipe is not None:
        members = dict.fromkeys(recipe.recipe.member_aliases)
        return ResolvedReviewer(
            name,
            recipe,
            tuple((alias, resolve_model_alias(alias)[1] or ProfileName.SDK) for alias in members),
        )
    allows_tools = model_allows_tools(name)
    max_output_tokens = model_max_output_tokens(name)
    model, profile = _resolve_model_and_profile(model_flag, profile_flag, template, template_name)
    effort = model_effort(name) if effort_flag is None else _asked_effort_or_exit(name, effort_flag)
    single = SingleModel(model, profile, allows_tools, max_output_tokens, effort)
    return ResolvedReviewer(name, single, ((name, profile),))


def _asked_effort_or_exit(name: str | None, effort: Effort) -> Effort:
    """*effort*, or the printed refusal when the one model *name* cannot run at it."""
    refusal = "--effort needs a model; pass --model" if name is None else effort_refusal(name, effort)
    if refusal is not None:
        raise printed_failure(StartFailureKind.CLASSIFICATION_FAILED, refusal)
    return effort


def _require_persist(
    persist: CliPersist[SaveOutcome] | None, ref: RecipeRef
) -> CliPersist[SaveOutcome]:
    """Only the subcommands that hand over their save step run recipes."""
    if persist is None:
        raise printed_failure(
            StartFailureKind.CLASSIFICATION_FAILED,
            f"recipe '{ref.recipe.name}' is not supported here; recipe "
            "reviews run from sq review code, pr, slice, tasks and arch.",
        )
    return persist


def _run_review_command(
    template_name: str,
    inputs: dict[str, str],
    output: str,
    output_path: str | None,
    verbosity: int = 0,
    rules_content: str | None = None,
    model_flag: str | None = None,
    effort_flag: Effort | None = None,
    profile_flag: str | None = None,
    rules_dir: Path | None = None,
    no_tools: bool = False,
    failure_target: SliceInfo | None = None,
    no_save: bool = False,
    failure_name_suffix: str | None = None,
    convention_root: str | None = None,
    setting_sources_override: list[str] | None = None,
    language_rules: tuple[str, ...] = (),
    persist: CliPersist[SaveOutcome] | None = None,
    changed_files: tuple[str, ...] = (),
    caller_rules: bool = False,
    start: ReviewStart | None = None,
    template: ReviewTemplate | None = None,
) -> ReviewResult:
    """Common logic for running a review and displaying results.

    Returns the ReviewResult so callers can save it.

    ``language_rules`` names the language rule files already assembled into
    ``rules_content`` by the caller; they are recorded as ``projectRules``.

    ``template`` is a changed copy of the one ``template_name`` names, when the caller made one.

    ``caller_rules`` is ``caller_gave_rules``'s answer: a recipe whose reviewer runs a command
    is refused then, since the command would not get them (slice 957 D2).

    ``start`` is what a background review starts here, once everything was checked and
    before the first model call.

    ``failure_target`` and ``no_save`` govern what happens when the provider
    raises: a failure artifact is written into the review's own slot so the
    run leaves a durable record of why nothing came back (#84). Passing no
    ``failure_target`` (or ``no_save``) keeps the previous behavior of
    printing and exiting.
    """
    load_all_templates()
    template = template or get_template(template_name)
    if template is None:
        available = [t.name for t in list_templates()]
        rprint(
            f"[red]Error: Unknown template '{escape(str(template_name))}'. "
            f"Available: {escape(str(available))}[/red]"
        )
        raise typer.Exit(code=1)

    # Validate required inputs
    for req in template.required_inputs:
        if req.name not in inputs:
            rprint(
                f"[red]Error: Missing required input '{req.name}' for template '{template_name}'.[/red]"
            )
            raise typer.Exit(code=1)

    _exit_on_missing_inputs(inputs)

    # Prepend template-specific rules (review.md / review-{template}.md).
    # Language auto-detection is handled by the caller (review_code) where
    # file paths are known; _run_review_command only sees the template.
    selected_rules = list(language_rules)
    if rules_dir is not None:
        loaded = load_review_rules_or_exit(
            template_name,
            rules_dir,
            file_paths=None,
            manual_rules_content=rules_content,
        )
        rules_content = loaded.content
        selected_rules += loaded.language_rules

    reviewer = resolve_reviewer(
        template_name,
        template,
        model_flag=model_flag,
        profile_flag=profile_flag,
        recipe_dir=Path(inputs.get("cwd") or "."),
        has_diff=bool(inputs.get("diff")),
        no_tools=no_tools,
        caller_rules=caller_rules,
        effort_flag=effort_flag,
    )
    mark_started(start, reviewer)
    runs = reviewer.runs
    if isinstance(runs, RecipeRef):
        review = CliRecipeReview(
            template=template,
            inputs=inputs,
            rules_content=rules_content,
            verbosity=verbosity,
            no_tools=no_tools,
            language_rules=selected_rules,
            persist=_require_persist(persist, runs),
            changed_files=list(changed_files),
        )
        result = run_recipe_cli(runs, review, json_stdout=output == OutputMode.JSON)
        display_result(result, output, output_path, verbosity)
        if verbosity >= 1 and output != OutputMode.JSON and result.recipe is not None:
            rprint(escape(result.recipe.stage_section))
        if result.verdict is Verdict.UNKNOWN:
            raise typer.Exit(code=1)
        return result

    try:
        result = asyncio.run(
            _execute_review(
                template,
                inputs,
                rules_content,
                runs.model,
                runs.profile,
                verbosity=verbosity,
                model_allows_tools=runs.allows_tools,
                no_tools=no_tools,
                convention_root=convention_root,
                setting_sources_override=setting_sources_override,
                max_output_tokens=runs.max_output_tokens,
                effort=runs.effort,
                alias=reviewer.name,
            )
        )
    except RateLimitError as exc:
        note_failed(ReviewFailureKind.PROVIDER_ERROR, str(exc))
        rprint("[red]Error: Rate limited by the API. Please wait a moment and try again.[/red]")
        raise typer.Exit(code=1) from exc
    except ProviderError as exc:
        # The provider collected the only evidence there is about why the model
        # stopped. Printing and exiting discards it; the artifact keeps it.
        # Escaped: provider messages can carry brackets that are not Rich tags.
        rprint(f"[red]Error: Review failed — {escape(str(exc))}[/red]")
        rprint(f"[dim]  {escape(RunCost.from_error(exc).summary_line())}[/dim]")
        reason = str(exc)
        if failure_target is not None and not no_save:
            saved = save_provider_failure(
                exc,
                template_name,
                failure_target,
                model=runs.model,
                source_document=inputs.get("input"),
                tools_given=(
                    list(template.allowed_tools)
                    if template.allowed_tools and runs.allows_tools and not no_tools
                    else None
                ),
                reviewed_sha=resolve_reviewed_sha(inputs.get("cwd") or "."),
                cwd=inputs.get("cwd"),
                name_suffix=failure_name_suffix,
                profile=runs.profile,
            )
            if saved is not None:
                rprint(f"[yellow]Provider failure recorded: {escape(str(saved))}[/yellow]")
                reason += f"\nProvider failure recorded: {Path(saved).absolute()}"
        note_failed(ReviewFailureKind.PROVIDER_ERROR, reason)
        raise typer.Exit(code=1) from exc
    except Exception as exc:
        if current_review_job() is not None:
            # Nobody watches a background review, so its log has to say where this came from.
            _logger.exception("the review ended on an unexpected error")
        note_failed(None, str(exc))
        # Escaped: provider messages can carry brackets that are not Rich tags.
        rprint(f"[red]Error: Review failed — {escape(str(exc))}[/red]")
        raise typer.Exit(code=1) from exc

    result.project_rules = selected_rules
    apply_code_diff_scope(template_name, inputs, result)
    if template.is_judge:
        # The parse leaves a judge's verdict UNKNOWN; the score decides it. Set it here
        # so terminal, JSON and the saved artifact all carry the threshold verdict (#140).
        verdict, _ = judge_verdict(result, template.name, template.judge, None, _logger)
        result.verdict = Verdict(verdict)
    display_result(result, output, output_path, verbosity)

    return result


async def _execute_review(
    template: ReviewTemplate,
    inputs: dict[str, str],
    rules_content: str | None,
    model: str | None,
    profile: str,
    verbosity: int = 0,
    model_allows_tools: bool = True,
    no_tools: bool = False,
    convention_root: str | None = None,
    setting_sources_override: list[str] | None = None,
    max_output_tokens: int | None = None,
    effort: Effort | None = None,
    alias: str | None = None,
) -> ReviewResult:
    """Execute the review asynchronously."""
    return await run_review_with_profile(
        template,
        inputs,
        profile=profile,
        rules_content=rules_content,
        model=model,
        verbosity=verbosity,
        model_allows_tools=model_allows_tools,
        no_tools=no_tools,
        convention_root=convention_root,
        setting_sources_override=setting_sources_override,
        max_output_tokens=max_output_tokens,
        effort=effort,
        alias=alias,
    )


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


@review_app.command("slice", **STRAY_PARAM_COMMAND)
@background_review(ReviewType.SLICE)
def review_slice(
    ctx: typer.Context,
    input_file: str = typer.Argument(help="Document to review (or slice number)"),
    against: str | None = typer.Option(
        None, "--against", help="Architecture document to review against"
    ),
    cwd: str | None = typer.Option(None, "--cwd", help="Working directory (default: config or .)"),
    model: str | None = typer.Option(None, "--model", help=_MODEL_OPTION_HELP),
    effort: Effort | None = typer.Option(None, "--effort", help=EFFORT_OPTION_HELP),
    param: list[str] | None = typer.Option(None, "--param", "-p", help=PARAM_OPTION_HELP),
    no_tools: bool = typer.Option(
        False,
        "--no-tools",
        help="Run this review without tools, even if the template declares them.",
    ),
    profile: str | None = typer.Option(
        None,
        "--profile",
        help="Provider profile (e.g. openrouter, openai, local, sdk)",
    ),
    verbose: int = typer.Option(0, "--verbose", "-v", count=True, help="Verbosity level (-v, -vv)"),
    max_rounds: int | None = typer.Option(
        None, "--max", min=1, help="Revise and re-review up to N rounds (needs a slice index)"
    ),
    revise_model: str | None = typer.Option(
        None, "--revise-model", help="Model that revises between reviews (needs --max)"
    ),
    output: str = typer.Option("terminal", "--output", help="Output format: terminal, json, file"),
    output_path: str | None = typer.Option(None, "--output-path", help="File path for --output file"),
    use_json: bool = typer.Option(False, "--json", help="Output and save as JSON instead of markdown"),
    no_save: bool = typer.Option(False, "--no-save", help="Suppress review file save"),
    rules_dir_flag: str | None = typer.Option(None, "--rules-dir", help="Rules directory override"),
    background: bool = typer.Option(False, "--background", help=BACKGROUND_OPTION_HELP),
) -> None:
    """Run a slice design review."""
    model = resolve_review_model(model, param)
    _run_revise_loop_if_requested(
        ctx,
        BuiltinReviewTemplate.SLICE,
        input_file,
        model=model,
        effort=effort,
        revise_model=revise_model,
        max_rounds=max_rounds,
        cwd=cwd,
        verbose=verbose,
    )

    slice_info: SliceInfo | None = None
    if input_file.isdigit():
        slice_info = _resolve_slice_number(input_file)
        if not slice_info["design_file"]:
            raise printed_failure(
                StartFailureKind.TARGET_NOT_FOUND, f"No design file for slice {slice_info['index']}."
            )
        input_file = slice_info["design_file"]
        against = slice_info["arch_file"]
    else:
        slice_info = _slice_for_path(input_file, DocumentKind.SLICE)

    review_cwd, resolved_rules_dir, rules_source = _resolve_review_cwd(cwd, rules_dir_flag)
    start = review_start(
        ReviewType.SLICE,
        input_file if slice_info is None else str(slice_info["index"]),
        named=slice_info is not None,
        directory=review_cwd,
    )
    if not against:
        raise printed_failure(
            StartFailureKind.MISSING_PARAMETER, "--against is required when not using a slice number."
        )

    if use_json:
        output = OutputMode.JSON

    verbosity = _resolve_verbosity(verbose)
    inputs = {
        "input": input_file,
        "against": against,
        "cwd": review_cwd,
    }

    place = None if no_save else _slice_place(slice_info, input_file, review_cwd, rules_source)

    def save(result: ReviewResult, paths: list[Path]) -> SaveOutcome:
        return _resolve_save_outcome(
            no_save=no_save,
            target=place,
            save=lambda place: _save_and_report(
                result,
                "slice",
                place.target,
                as_json=use_json,
                json_stdout=output == OutputMode.JSON,
                input_file=input_file,
                project_name=place.project_name,
                saved_paths=paths,
                reviews_dir=place.reviews_dir,
            ),
            review_type="slice",
        )

    persist = CliPersist(save)
    result = _run_review_command(
        "slice",
        inputs,
        output,
        output_path,
        verbosity,
        model_flag=model,
        effort_flag=effort,
        profile_flag=profile,
        no_tools=no_tools,
        rules_dir=resolved_rules_dir,
        failure_target=slice_info,
        no_save=no_save,
        persist=persist,
        start=start,
    )

    _exit_on(result.verdict, persist.run(result))


def _arch_slice_info(index: int, input_file: str) -> SliceInfo:
    """The minimal SliceInfo an arch review's *failure* artifact is named under.

    The save path no longer needs this — it uses ``ArchTarget`` (D1). But
    ``save_provider_failure`` still takes a ``SliceInfo``, and migrating that
    path is not in this slice's scope, so the fabrication survives for its one
    remaining consumer rather than being deleted out from under it.
    """
    arch_name = (
        Path(input_file).stem.split(".", 1)[1]
        if "." in Path(input_file).stem
        else Path(input_file).stem
    )
    return SliceInfo(
        index=index,
        name=arch_name,
        slice_name=arch_name,
        design_file=None,
        task_files=[],
        arch_file=input_file,
        project=cf_project_name(),
    )


@review_app.command("arch", **STRAY_PARAM_COMMAND)
@background_review(ReviewType.ARCH)
def review_arch(
    input_file: str = typer.Argument(help="Architecture document to review (path or initiative index)"),
    cwd: str | None = typer.Option(None, "--cwd", help="Working directory (default: config or .)"),
    model: str | None = typer.Option(None, "--model", help=_MODEL_OPTION_HELP),
    effort: Effort | None = typer.Option(None, "--effort", help=EFFORT_OPTION_HELP),
    param: list[str] | None = typer.Option(None, "--param", "-p", help=PARAM_OPTION_HELP),
    no_tools: bool = typer.Option(
        False,
        "--no-tools",
        help="Run this review without tools, even if the template declares them.",
    ),
    profile: str | None = typer.Option(
        None,
        "--profile",
        help="Provider profile (e.g. openrouter, openai, local, sdk)",
    ),
    verbose: int = typer.Option(0, "--verbose", "-v", count=True, help="Verbosity level (-v, -vv)"),
    output: str = typer.Option("terminal", "--output", help="Output format: terminal, json, file"),
    output_path: str | None = typer.Option(None, "--output-path", help="File path for --output file"),
    use_json: bool = typer.Option(False, "--json", help="Output and save as JSON instead of markdown"),
    no_save: bool = typer.Option(False, "--no-save", help="Suppress review file save"),
    rules_dir_flag: str | None = typer.Option(None, "--rules-dir", help="Rules directory override"),
    background: bool = typer.Option(False, "--background", help=BACKGROUND_OPTION_HELP),
) -> None:
    """Review an architecture document on its own merits."""
    model = resolve_review_model(model, param)
    arch_index: int | None = None
    if input_file.isdigit():
        arch_index = int(input_file)
        input_file = _resolve_arch_file(input_file)

    if use_json:
        output = OutputMode.JSON

    verbosity = _resolve_verbosity(verbose)
    review_cwd, resolved_rules_dir, rules_source = _resolve_review_cwd(cwd, rules_dir_flag)
    start = review_start(
        ReviewType.ARCH,
        input_file if arch_index is None else str(arch_index),
        named=arch_index is not None,
        directory=review_cwd,
    )
    inputs = {
        "input": input_file,
        "cwd": review_cwd,
    }
    # Only an index names a review. A path stays without a name, also when it is the
    # document of an initiative (484 D4).
    failure_target: SliceInfo | None = None
    place: _SavePlace | None
    if arch_index is None:
        place = _unnamed_place(input_file, review_cwd, rules_source)
    else:
        # A provider failure is saved under a slice. The review itself never is, or it
        # would say targetKind: slice.
        failure_target = _arch_slice_info(arch_index, input_file)
        arch_target = ArchTarget(arch_index, input_file, cwd=review_cwd, rules_source=rules_source)
        place = _SavePlace(arch_target, failure_target["project"], None)

    def save(result: ReviewResult, paths: list[Path]) -> SaveOutcome:
        return _resolve_save_outcome(
            no_save=no_save,
            target=place,
            save=lambda place: _save_and_report(
                result,
                "arch",
                place.target,
                as_json=use_json,
                json_stdout=output == OutputMode.JSON,
                input_file=input_file,
                project_name=place.project_name,
                saved_paths=paths,
                reviews_dir=place.reviews_dir,
            ),
            review_type="arch",
        )

    persist = CliPersist(save)
    result = _run_review_command(
        "arch",
        inputs,
        output,
        output_path,
        verbosity,
        model_flag=model,
        effort_flag=effort,
        profile_flag=profile,
        no_tools=no_tools,
        rules_dir=resolved_rules_dir,
        failure_target=failure_target,
        no_save=no_save,
        persist=persist,
        start=start,
    )

    _exit_on(result.verdict, persist.run(result))


@review_app.command("tasks", **STRAY_PARAM_COMMAND)
@background_review(ReviewType.TASKS)
def review_tasks(
    ctx: typer.Context,
    input_file: str = typer.Argument(help="Task breakdown file to review (or slice number)"),
    against: str | None = typer.Option(None, "--against", help="Parent slice design to review against"),
    cwd: str | None = typer.Option(None, "--cwd", help="Working directory (default: config or .)"),
    model: str | None = typer.Option(None, "--model", help=_MODEL_OPTION_HELP),
    effort: Effort | None = typer.Option(None, "--effort", help=EFFORT_OPTION_HELP),
    param: list[str] | None = typer.Option(None, "--param", "-p", help=PARAM_OPTION_HELP),
    no_tools: bool = typer.Option(
        False,
        "--no-tools",
        help="Run this review without tools, even if the template declares them.",
    ),
    profile: str | None = typer.Option(
        None,
        "--profile",
        help="Provider profile (e.g. openrouter, openai, local, sdk)",
    ),
    verbose: int = typer.Option(0, "--verbose", "-v", count=True, help="Verbosity level (-v, -vv)"),
    max_rounds: int | None = typer.Option(
        None, "--max", min=1, help="Revise and re-review up to N rounds (needs a slice index)"
    ),
    revise_model: str | None = typer.Option(
        None, "--revise-model", help="Model that revises between reviews (needs --max)"
    ),
    output: str = typer.Option("terminal", "--output", help="Output format: terminal, json, file"),
    output_path: str | None = typer.Option(None, "--output-path", help="File path for --output file"),
    use_json: bool = typer.Option(False, "--json", help="Output and save as JSON instead of markdown"),
    no_save: bool = typer.Option(False, "--no-save", help="Suppress review file save"),
    rules_dir_flag: str | None = typer.Option(None, "--rules-dir", help="Rules directory override"),
    background: bool = typer.Option(False, "--background", help=BACKGROUND_OPTION_HELP),
) -> None:
    """Run a task plan review.

    When the slice's task breakdown is split across multiple files
    (e.g. ``161-tasks.name-1.md`` / ``161-tasks.name-2.md``), each
    file is reviewed separately against the same parent design and
    persisted under its own ``part-N`` suffix. The command's exit
    code reflects the worst verdict across all parts.
    """
    model = resolve_review_model(model, param)
    _run_revise_loop_if_requested(
        ctx,
        BuiltinReviewTemplate.TASKS,
        input_file,
        model=model,
        effort=effort,
        revise_model=revise_model,
        max_rounds=max_rounds,
        cwd=cwd,
        verbose=verbose,
    )

    slice_info: SliceInfo | None = None
    task_file_paths: list[str] = []
    whole_breakdown = input_file.isdigit()
    if whole_breakdown:
        slice_info = _resolve_slice_number(input_file)
        if not slice_info["task_files"]:
            raise printed_failure(
                StartFailureKind.TARGET_NOT_FOUND, f"No task file for slice {slice_info['index']}."
            )
        if not slice_info["design_file"]:
            raise printed_failure(
                StartFailureKind.TARGET_NOT_FOUND, f"No design file for slice {slice_info['index']}."
            )
        task_file_paths = [str(TASKS_DIR / f) for f in slice_info["task_files"]]
        against = slice_info["design_file"]
    else:
        task_file_paths = [input_file]
        slice_info = _slice_for_path(input_file, DocumentKind.TASKS)

    review_cwd, resolved_rules_dir, rules_source = _resolve_review_cwd(cwd, rules_dir_flag)
    start = review_start(
        ReviewType.TASKS,
        input_file if slice_info is None else str(slice_info["index"]),
        named=slice_info is not None,
        directory=review_cwd,
    )
    if not against:
        raise printed_failure(
            StartFailureKind.MISSING_PARAMETER, "--against is required when not using a slice number."
        )

    if use_json:
        output = OutputMode.JSON

    verbosity = _resolve_verbosity(verbose)

    results: list[tuple[str, ReviewResult]] = []
    saved: list[Path] = []
    # Seeded with the least-serious outcome; each part's own outcome is folded
    # in, so the run reports the worst thing that happened to any part.
    outcome = SaveOutcome.SUPPRESSED
    parts = review_parts(task_file_paths)
    part_inputs = [{"input": part.input_path, "against": against, "cwd": review_cwd} for part in parts]
    # Without a slice there is one part: the path as given.
    place = None if no_save else _slice_place(slice_info, input_file, review_cwd, rules_source)

    def _save_part(
        part_result: ReviewResult, path: str, suf: str | None, paths: list[Path]
    ) -> SaveOutcome:
        def _save(place: _SavePlace) -> bool:
            return _save_and_report(
                part_result,
                "tasks",
                place.target,
                as_json=use_json,
                json_stdout=output == OutputMode.JSON,
                input_file=path,
                name_suffix=suf,
                project_name=place.project_name,
                saved_paths=paths,
                reviews_dir=place.reviews_dir,
            )

        return _resolve_save_outcome(no_save=no_save, target=place, save=_save, review_type="tasks")

    def _persist_part(part: ReviewPart) -> CliPersist[SaveOutcome]:
        return CliPersist(
            lambda result, paths: _save_part(result, part.input_path, part.name_suffix, paths)
        )

    # Any merge step in any part stops the whole review: offending parts get the
    # gate's FAIL result in their own slot, clean parts get nothing, no model runs.
    gate_results = _gate_task_parts(part_inputs)
    if gate_results:
        mark_started(start, None)
        for part in parts:
            gated = gate_results.get(part.input_path)
            if gated is not None:
                display_result(gated, output, output_path, verbosity)
                results.append((part.input_path, gated))
                outcome = _worst_outcome(outcome, _persist_part(part).run(gated))
        _exit_on(Verdict.FAIL, outcome)
        return

    for part_idx, (part, inputs) in enumerate(zip(parts, part_inputs, strict=True), start=1):
        task_path, suffix = part.input_path, part.name_suffix
        if len(parts) > 1:
            rprint(
                f"[bold]Reviewing tasks part {part_idx} of {len(parts)}: "
                f"{escape(str(task_path))}[/bold]"
            )
        # The suffix is bound before the run so a provider failure lands in this
        # part's own slot, the same one its success path would write.
        persist = _persist_part(part)
        result = _run_review_command(
            "tasks",
            inputs,
            output,
            output_path,
            verbosity,
            model_flag=model,
            effort_flag=effort,
            profile_flag=profile,
            no_tools=no_tools,
            rules_dir=resolved_rules_dir,
            failure_target=slice_info,
            no_save=no_save,
            failure_name_suffix=suffix,
            persist=persist,
            start=start,
        )
        results.append((task_path, result))
        # Every part is saved before the next runs: the reviews have already been
        # paid for, so a later part's failure must not cost this one.
        outcome = _worst_outcome(outcome, persist.run(result))
        saved += persist.paths

    if whole_breakdown and len(saved) == len(parts):
        for stale in archive_stale_parts(saved):
            _report_console(output == OutputMode.JSON).print(
                f"[dim]Archived {escape(stale.name)}, a review of an earlier split[/dim]"
            )

    _exit_on(Verdict(worst_verdict(str(r.verdict) for _, r in results)), outcome)


@review_app.command("code", **STRAY_PARAM_COMMAND)
@background_review(ReviewType.CODE)
def review_code(
    ctx: typer.Context,
    slice_number: str | None = typer.Argument(
        None, help="Optional slice number for context (e.g. 118)"
    ),
    cwd: str | None = typer.Option(None, "--cwd", help="Project directory (default: config or .)"),
    files: str | None = typer.Option(None, "--files", help="Glob pattern to scope the review"),
    diff: str | None = typer.Option(None, "--diff", help="Git ref to diff against"),
    commit: str | None = typer.Option(
        None, "--commit", help="Review only the changes one commit introduced (short SHA is fine)"
    ),
    rules: str | None = typer.Option(None, "--rules", help="Path to additional rules file"),
    rules_dir_flag: str | None = typer.Option(None, "--rules-dir", help="Rules directory override"),
    no_rules: bool = typer.Option(False, "--no-rules", help="Suppress all rule injection"),
    model: str | None = typer.Option(None, "--model", help=_MODEL_OPTION_HELP),
    effort: Effort | None = typer.Option(None, "--effort", help=EFFORT_OPTION_HELP),
    param: list[str] | None = typer.Option(None, "--param", "-p", help=PARAM_OPTION_HELP),
    no_tools: bool = typer.Option(
        False,
        "--no-tools",
        help="Run this review without tools, even if the template declares them.",
    ),
    profile: str | None = typer.Option(
        None,
        "--profile",
        help="Provider profile (e.g. openrouter, openai, local, sdk)",
    ),
    verbose: int = typer.Option(0, "--verbose", "-v", count=True, help="Verbosity level (-v, -vv)"),
    max_rounds: int | None = typer.Option(
        None, "--max", min=1, help="Revise and re-review up to N rounds (needs a slice index)"
    ),
    revise_model: str | None = typer.Option(
        None, "--revise-model", help="Model that revises between reviews (needs --max)"
    ),
    output: str = typer.Option("terminal", "--output", help="Output format: terminal, json, file"),
    output_path: str | None = typer.Option(None, "--output-path", help="File path for --output file"),
    use_json: bool = typer.Option(False, "--json", help="Output and save as JSON instead of markdown"),
    no_save: bool = typer.Option(False, "--no-save", help="Suppress review file save"),
    fan: int | None = typer.Option(
        None,
        "--fan",
        help="Fan-out width (reserved for slice 182; not yet functional)",
    ),
    background: bool = typer.Option(False, "--background", help=BACKGROUND_OPTION_HELP),
) -> None:
    """Run a code review."""
    model = resolve_review_model(model, param)
    _run_revise_loop_if_requested(
        ctx,
        BuiltinReviewTemplate.CODE,
        slice_number,
        # --max needs a slice index, and a slice's diff range is what the recipe reviews.
        model=code_review_model(model, recipe_can_run=True),
        effort=effort,
        revise_model=revise_model,
        max_rounds=max_rounds,
        cwd=cwd,
        verbose=verbose,
    )

    if fan is not None:
        rprint("[yellow]--fan is reserved for future fan-out support (slice 182); ignored.[/yellow]")

    # Load template early to access diff_exclude_patterns
    load_all_templates()
    code_template = get_template("code")
    exclude_patterns = code_template.diff_exclude_patterns if code_template else None

    review_cwd, code_rules_dir, rules_source = _resolve_review_cwd(cwd, rules_dir_flag)

    slice_index = int(slice_number) if slice_number is not None and slice_number.isdigit() else None
    reviewed = diff or commit or files if slice_index is None else str(slice_index)
    if not reviewed:
        if slice_number is not None:
            raise printed_failure(
                StartFailureKind.INVALID_PARAMETER,
                f"slice number '{slice_number}' is not numeric; "
                "provide a numeric slice, --diff, or --files.",
            )
        raise printed_failure(
            StartFailureKind.MISSING_PARAMETER,
            "provide a slice number, --diff, --commit, or --files.",
        )
    start = review_start(ReviewType.CODE, reviewed, named=slice_index is not None, directory=review_cwd)
    rules_file = None if no_rules else named_rules_file(rules)
    if start is not None:
        if slice_index is not None or diff or commit:
            check_git()
        check_rules_file(rules_file)

    # A user-supplied --diff is normalized whether or not a slice number came
    # with it: `sq review code 118 --diff main` overrides the range but keeps
    # the slice's metadata for saving, and that ref needs merge-base semantics
    # exactly as much as the slice-less form (issue #89).
    if diff:
        # Normalize before either consumer sees it, so the path extraction and
        # the prompt are given the same range.
        try:
            diff = normalize_diff_spec(diff, review_cwd)
        except DiffSpecError as exc:
            _logger.error("review code: %s", exc)
            raise printed_failure(StartFailureKind.INVALID_PARAMETER, str(exc)) from exc

    if commit:
        if diff:
            raise printed_failure(
                StartFailureKind.INVALID_PARAMETER, "--commit and --diff cannot be combined; pass one."
            )
        # Already an explicit range — it must not be normalized again.
        try:
            diff = commit_diff_spec(commit, review_cwd)
        except DiffSpecError as exc:
            _logger.error("review code: %s", exc)
            raise printed_failure(StartFailureKind.INVALID_PARAMETER, str(exc)) from exc

    slice_info: SliceInfo | None = None
    reviewed_tree: str | None = None
    if slice_index is not None:
        slice_info = _resolve_slice_number(str(slice_index))
        if not diff:
            # resolve_slice_diff_range already yields an explicit range — it
            # must not be normalized again.
            try:
                diff = resolve_slice_diff_range(slice_index, review_cwd)
            except DiffRangeUnresolvedError as exc:
                raise printed_failure(StartFailureKind.NOTHING_TO_REVIEW, str(exc)) from exc
            # Taken before the reviewer runs, so it names what the reviewer was sent. A
            # review of chosen files or of a given diff did not read the whole slice.
            if not files:
                reviewed_tree = range_end_tree(diff, review_cwd)
                if reviewed_tree is None:
                    _logger.warning(
                        "review code: git gave no tree for %s; the review is saved without %s",
                        diff,
                        REVIEWED_TREE_FIELD,
                    )
                if code_template is not None:
                    code_template = template_for_whole_slice(
                        code_template,
                        code_review_path(slice_info, review_cwd),
                        reviewed_tree,
                        review_cwd,
                    )
                    exclude_patterns = code_template.diff_exclude_patterns

    if use_json:
        output = OutputMode.JSON

    # Pre-flight: a range with nothing reviewable in it must not reach the
    # model. Deliberately outside the rules-dir branch below — a review with no
    # rules directory needs this guard just as much (issue #62).
    changed_files: list[str] = []
    if diff:
        try:
            changed_files = assert_reviewable_scope(diff, review_cwd, exclude_patterns)
        except EmptyScopeError as exc:
            raise printed_failure(empty_scope_kind(exc), str(exc)) from exc

    verbosity = _resolve_verbosity(verbose)

    rules_content: str | None = None
    language_rules: list[str] = []
    resolved_rules_dir: Path | None = None

    if not no_rules:
        manual_content = _resolve_rules_content(rules_file)

        # Changed-file paths drive language auto-detection for the rules load.
        resolved_rules_dir = code_rules_dir
        file_paths: list[str] = []
        if resolved_rules_dir is not None:
            file_paths = extract_diff_paths(diff, review_cwd, exclude_patterns) if diff else []
            if not file_paths and files:
                import glob as _glob

                file_paths = _glob.glob(files, root_dir=review_cwd)

        loaded = load_review_rules_or_exit(
            "code",
            resolved_rules_dir,
            file_paths=file_paths,
            manual_rules_content=manual_content,
            cwd=review_cwd,
        )
        rules_content = loaded.content
        language_rules = loaded.language_rules

    inputs: dict[str, str] = {"cwd": review_cwd}
    if files:
        inputs["files"] = files
    if diff:
        inputs["diff"] = diff
    if exclude_patterns:
        inputs["diff_exclude_patterns"] = ",".join(exclude_patterns)

    place = None if no_save else _slice_place(slice_info, None, review_cwd, rules_source)

    def save(result: ReviewResult, paths: list[Path]) -> SaveOutcome:
        return _resolve_save_outcome(
            no_save=no_save,
            target=place,
            save=lambda place: _save_and_report(
                result,
                "code",
                place.target,
                as_json=use_json,
                json_stdout=output == OutputMode.JSON,
                project_name=place.project_name,
                saved_paths=paths,
                reviews_dir=place.reviews_dir,
                reviewed_tree=reviewed_tree,
            ),
            review_type="code",
        )

    persist = CliPersist(save)
    result = _run_review_command(
        "code",
        inputs,
        output,
        output_path,
        verbosity,
        rules_content,
        # A recipe is refused with no diff, --no-tools or --profile; those reviews run the
        # recipe's model alone.
        model_flag=code_review_model(
            model, recipe_can_run=bool(diff) and not no_tools and profile is None
        ),
        effort_flag=effort,
        profile_flag=profile,
        no_tools=no_tools,
        failure_target=slice_info,
        no_save=no_save,
        # rules_content is already fully assembled above (template rules +
        # language auto-detection + manual override) — passing rules_dir here
        # too would make _run_review_command redundantly re-prepend template
        # rules onto content that already has them (issue #24).
        rules_dir=None,
        language_rules=tuple(language_rules),
        persist=persist,
        changed_files=tuple(changed_files),
        caller_rules=caller_gave_rules(no_rules=no_rules, rules=rules, rules_dir=rules_dir_flag),
        start=start,
        template=code_template,
    )

    _exit_on(result.verdict, persist.run(result))


@review_app.command("list")
def review_list() -> None:
    """List available review templates."""
    load_all_templates()
    templates = list_templates()
    if not templates:
        rprint("[dim]No templates available.[/dim]")
        return

    rprint("[bold]Available review templates:[/bold]")
    max_name_len = max(len(t.name) for t in templates)
    for t in templates:
        rprint(f"  {escape(t.name.ljust(max_name_len))}  {escape(str(t.description))}")
