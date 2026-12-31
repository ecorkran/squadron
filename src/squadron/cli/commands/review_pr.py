"""``sq review pr <target>`` — review a pull request over the code-host adapter.

Ties together 381's boundary (resolve, fetch), file 1's worktree lifecycle and
convention-root split, and file 2's PR-metadata block (slice 382). Split out of
``review.py`` rather than growing that module further — it is already well past the
project's ~300-line source guideline.
"""

from __future__ import annotations

import logging
import uuid
from contextlib import ExitStack
from pathlib import Path

import typer
from rich import print as rprint
from rich.console import Console
from rich.markup import escape

from squadron.cli.background.start_failure import StartFailure, printed_failure
from squadron.cli.commands.cwd_resolution import resolve_repo_cwd
from squadron.cli.commands.pr import (
    code_host_logging,
    fetch_pull_request,
    render_code_host_error,
)
from squadron.cli.commands.review import (
    EFFORT_OPTION_HELP,
    SaveOutcome,
    _exit_on,  # pyright: ignore[reportPrivateUsage]
    _resolve_save_outcome,  # pyright: ignore[reportPrivateUsage]
    _resolve_verbosity,  # pyright: ignore[reportPrivateUsage]
    _run_review_command,  # pyright: ignore[reportPrivateUsage]
    caller_gave_rules,
    code_review_model,
    load_review_rules_or_exit,
    named_rules_file,
    resolve_reviewer,
    review_app,
)
from squadron.cli.commands.review_background import OPTION_HELP as BACKGROUND_OPTION_HELP
from squadron.cli.commands.review_background import background_review
from squadron.cli.commands.review_pr_from import check_from_options, post_saved_review
from squadron.cli.commands.review_pr_judge import (
    apply_judgement,
    check_judge_options,
    judge_failure,
    new_review_retry,
    run_judge,
)
from squadron.cli.commands.review_pr_post import post_review
from squadron.cli.commands.review_pr_start import resolve_for_review, with_judge
from squadron.cli.commands.review_progress import (
    failing_as,
    mark_started,
    note_failed,
    note_not_saved,
    note_posted,
    review_start,
)
from squadron.cli.commands.review_recipe import CliPersist
from squadron.cli.commands.review_start_checks import (
    check_rules_file,
    code_host_kind,
    code_host_message,
    empty_scope_kind,
)
from squadron.cli.current_context import ContextCommand
from squadron.codehost.errors import CodeHostError
from squadron.codehost.models import PullRequestRecord, ResolvedPullRequest
from squadron.codehost.protocol import CodeHost
from squadron.codehost.worktree import ScratchWorktree, WorktreeError
from squadron.config.manager import get_config
from squadron.core.models import Effort
from squadron.integrations.context_forge import cf_project_name
from squadron.pipeline.background_review import ReviewType
from squadron.pipeline.review_job import ReviewFailureKind
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.recipes.pr_judge import JudgeError, Judgement
from squadron.review.config_only import template_for_config_only
from squadron.review.default_reviewer import PR_JUDGE_MODEL
from squadron.review.git_utils import EmptyScopeError, assert_reviewable_scope
from squadron.review.models import ReviewResult
from squadron.review.persistence import save_review_result
from squadron.review.postable_review import PostableReview, review_complete
from squadron.review.pr_markers import THREAD_MARKER_PREFIX
from squadron.review.reviews_dir import resolve_reviews_dir
from squadron.review.rules import RULES_SOURCE_FIELD, ReviewRules, RulesSource, resolve_rules_dir
from squadron.review.save_target import TargetKind
from squadron.review.templates import get_template, load_all_templates

_logger = logging.getLogger(__name__)


def assemble_pr_metadata(resolved: ResolvedPullRequest, host: CodeHost) -> str:
    """Raw PR content the CLI assembles: title, body, linked issues, discussions.

    Deliberately unrendered — no fencing, no label, no truncation. ``_pr_block``
    (file 2, Task D.3) does that; this function only gathers the content.
    """
    record = resolved.record
    lines = [f"Title: {resolved.title}", "", "Body:", resolved.body]

    if resolved.linked_issue_numbers:
        issue_list = ", ".join(f"#{n}" for n in resolved.linked_issue_numbers)
        lines += ["", f"Linked issues: {issue_list}"]

    # D13: squadron's own threads are the output of an earlier review, not discussion a
    # reviewer should weigh; a marked thread is left out whoever posted it.
    discussions = [
        d
        for d in host.list_unresolved_discussions(record)
        if not d.body.startswith(THREAD_MARKER_PREFIX)
    ]
    if discussions:
        lines += ["", "Unresolved discussions:"]
        for d in discussions:
            lines += ["", f"- {d.path}:{d.line} ({d.author_login}):", d.body]

    return "\n".join(lines)


def _resolve_pr_max_bytes(cwd: str) -> int:
    max_bytes = get_config("review.max_file_size_bytes", cwd=cwd)
    if not isinstance(max_bytes, int):
        raise TypeError(f"review.max_file_size_bytes config value is not an int: {max_bytes!r}")
    return max_bytes


def _resolve_pr_rules_content(
    checkout_cwd: str,
    rules_dir_flag: str | None,
    rules_flag: str | None,
    changed_paths: list[str],
) -> tuple[ReviewRules, RulesSource]:
    """Rules-directory provenance is part of the two-root split, not only the conventions file.

    Resolved from ``checkout_cwd`` explicitly, never via ``_resolve_review_cwd``
    (Task G.5) — that helper would resolve the rules directory from whichever root
    ``inputs["cwd"]`` ends up holding once the worktree branch runs, which is exactly
    the mistake this function exists to avoid: an unreviewed rules directory planted in
    the PR's own worktree must never reach the reviewer's instructions.

    Returns the assembled rules content **and** which source produced the
    rules. The source is written to the artifact as ``rulesSource`` (D6), so it
    has to survive this call rather than being resolved a second time later —
    a second resolution could disagree with the one the reviewer actually got.
    """
    rules_path = named_rules_file(rules_flag, checkout_cwd)
    manual_content = Path(rules_path).read_text() if rules_path else None

    checkout_rules_dir, rules_source = resolve_rules_dir(checkout_cwd, None, rules_dir_flag)
    # A --rules file with no directory resolving is still rules reaching the
    # reviewer. Reporting NONE there would claim the run got none, the mirror
    # image of the --no-rules reasoning: the key must not under-report any more
    # than it over-reports.
    if checkout_rules_dir is None and manual_content is not None:
        rules_source = RulesSource.FILE
    file_paths = changed_paths if checkout_rules_dir is not None else []
    loaded = load_review_rules_or_exit(
        "code",
        checkout_rules_dir,
        file_paths=file_paths,
        manual_rules_content=manual_content,
        cwd=checkout_cwd,
    )
    return loaded, rules_source


class PrTarget:
    """A review of a pull request, as persistence sees it (slice 383, D3).

    Built here rather than in ``review/``, which must never import
    ``codehost``. Satisfying ``SaveTargetProtocol`` structurally is what lets
    the CLI hand persistence a target the review package never learns about.

    The stem carries no slice-name segment: a PR has no slice name, and
    deriving one from the PR title would be a fabricated identifier that
    changes whenever someone edits the title.

    ``qualify`` appends ``{owner}-{repo}`` for a reviews directory that can hold
    more than one repository's reviews (slice 926, D1/D2). The caller derives it
    from ``ReviewsDirRule.repository_scoped``; the stem never uses ``path_key``,
    which stays the scratch worktree's name.
    """

    def __init__(self, record: PullRequestRecord, rules_source: RulesSource, *, qualify: bool) -> None:
        self._record = record
        self._rules_source = rules_source
        self._qualify = qualify

    @property
    def rules_source(self) -> RulesSource:
        """Which source produced the rules the reviewer was given (D6).

        Carried here so the artifact records the resolution this run actually
        used. Written to frontmatter in Task 8, after byte-identity is green.
        """
        return self._rules_source

    def filename_stem(self, review_type: str) -> str:
        stem = f"pr-{self._record.number}-review.{review_type}"
        if self._qualify:
            return f"{stem}.{self._record.owner}-{self._record.repository}"
        return stem

    def frontmatter_fields(self) -> dict[str, object]:
        # No slice key — this review is not about one. The nested mapping
        # renders as indented lines the way `criteria:` already does (D2).
        return {
            "pr": self._pr_identity(),
            "targetKind": TargetKind.PR.value,
            RULES_SOURCE_FIELD: self._rules_source.value,
        }

    def json_fields(self) -> dict[str, object]:
        """The keys a PR review's JSON adds to ``to_dict()``: who was reviewed, at which sha (D14).

        ``--from`` reads these back, so a saved review can be posted without the PR
        being named again.
        """
        return {"pr": self._pr_identity(), "reviewed_sha": self.reviewed_sha()}

    def _pr_identity(self) -> dict[str, object]:
        return {
            "host": self._record.host,
            "owner": self._record.owner,
            "repository": self._record.repository,
            "number": self._record.number,
            "url": self._record.url,
        }

    def source_document(self) -> str | None:
        return self._record.url

    def local_document(self, source_document: str | None) -> Path | None:
        # The source is the PR's URL, not a file in the operator's tree (#374).
        return None

    def reviewed_sha(self) -> str | None:
        """The PR's head, never the operator's.

        ``save_review_result`` used to stamp ``resolve_reviewed_sha(".")`` —
        the process working directory, which on this path is the operator's
        own tree. That yields a real, plausible-looking sha for a commit the
        review never examined, which is why D3 moved the resolution onto the
        target. 384's staleness check compares this value against the live PR
        head, so a wrong one reads as "up to date" while being unrelated.
        """
        return self._record.head_sha

    def heading_label(self) -> str | None:
        return f"PR #{self._record.number}"


@review_app.command("pr", cls=ContextCommand)
@background_review(ReviewType.PR)
def review_pr(
    ctx: typer.Context,
    target: str | None = typer.Argument(
        None,
        help=(
            "Pull request to review: a number, owner/repo#number, repo#number, "
            "a pull-request URL, or a branch. Omit to use the current branch."
        ),
    ),
    cwd: str | None = typer.Option(None, "--cwd", help="Repository to resolve against."),
    rules: str | None = typer.Option(None, "--rules", help="Path to additional rules file"),
    rules_dir_flag: str | None = typer.Option(None, "--rules-dir", help="Rules directory override"),
    no_rules: bool = typer.Option(False, "--no-rules", help="Suppress all rule injection"),
    model: str | None = typer.Option(None, "--model", help="Model override (e.g. opus, sonnet)"),
    effort: Effort | None = typer.Option(None, "--effort", help=EFFORT_OPTION_HELP),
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
    output_path: str | None = typer.Option(
        None,
        "--output-path",
        help="File path for --output file (a JSON dump, not the review artifact).",
    ),
    reviews_dir_flag: str | None = typer.Option(
        None,
        "--reviews-dir",
        help=(
            "Directory for the saved review artifact. Overrides the project's "
            "reviews directory and review.external_reviews_dir. Distinct from "
            "--output-path, which is a JSON dump destination."
        ),
    ),
    use_json: bool = typer.Option(False, "--json", help="Output and save as JSON instead of markdown"),
    no_save: bool = typer.Option(False, "--no-save", help="Suppress review file save"),
    post: bool = typer.Option(
        False, "--post", help="Post the review to the pull request as one comment."
    ),
    inline: bool = typer.Option(
        False,
        "--inline",
        help=(
            "With --post: also open each concern or fail finding that sits on a line the "
            "pull request added as its own review thread."
        ),
    ),
    judge: bool = typer.Option(
        False,
        "--judge",
        help=(
            "Have a second model sort each concern or fail finding into block, fix, skip or "
            "drop, reading the code. With --post, the sorted review is what is posted. "
            "--judge-model picks the model."
        ),
    ),
    judge_alias: str | None = typer.Option(
        None,
        "--judge-model",
        help=(
            f"With --judge: the model alias that sorts the findings (default: {PR_JUDGE_MODEL}). "
            "A recipe is refused."
        ),
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Print the comment that --post would write, without writing it. Requires --post.",
    ),
    from_file: Path | None = typer.Option(
        None,
        "--from",
        help=(
            "With --post or --judge: use the review saved by `sq review pr --json` instead of "
            "running one. No review runs, and the file is not changed."
        ),
    ),
    drop: list[str] | None = typer.Option(
        None,
        "--drop",
        help=(
            "With --from: finding ids to leave out, comma-separated or repeated "
            "(for example F002,F007)."
        ),
    ),
    background: bool = typer.Option(False, "--background", help=BACKGROUND_OPTION_HELP),
) -> None:
    """Review a pull request's code over its fetched merge-base range."""
    if dry_run and not post:
        # Not a silent no-op: "print what would be posted" is meaningless when
        # nothing would be posted (D3).
        rprint("[red]--dry-run requires --post[/red]")
        raise StartFailure(StartFailureKind.INVALID_PARAMETER, "--dry-run requires --post")

    if inline and not post:
        rprint("[red]--inline requires --post[/red]")
        raise StartFailure(StartFailureKind.INVALID_PARAMETER, "--inline requires --post")

    check_from_options(ctx, post=post, judge=judge, from_file=from_file, drop=drop)

    checkout_cwd = resolve_repo_cwd(cwd)
    # Before any host or model call, so a review is never paid for and left unsorted.
    judge_model = check_judge_options(judge=judge, judge_model=judge_alias, checkout_cwd=checkout_cwd)

    verbosity = _resolve_verbosity(verbose)
    # Print each code host failure once (#186). Entered through the click context so
    # it covers resolution, fetch and posting, and is left when the command ends.
    ctx.with_resource(code_host_logging(verbosity))

    if from_file is not None:
        # D14: no review runs, so the scope, rules and review steps below never run, and the
        # verdict exit codes do not apply: a post or a sort that went through exits 0.
        post_saved_review(
            target,
            checkout_cwd,
            from_file=from_file,
            drop=drop,
            post=post,
            dry_run=dry_run,
            inline=inline,
            judge_model=judge_model,
        )
        return

    load_all_templates()
    code_template = get_template("code")
    # A pull request always has a diff.
    reviewer_name = code_review_model(model, recipe_can_run=not no_tools and profile is None)
    caller_rules = caller_gave_rules(
        no_rules=no_rules, rules=rules, rules_dir=rules_dir_flag, cwd=checkout_cwd
    )

    try:
        host, locator, resolved = resolve_for_review(target, checkout_cwd)
        start = review_start(
            ReviewType.PR, resolved.record.key, named=True, directory=checkout_cwd, post=post
        )
        if start is not None:
            # The fetch can take minutes, so the review starts before it (484 D2). What may
            # stop it is checked here and worked out again below, with the changed files.
            if code_template is None:
                raise printed_failure(StartFailureKind.START_FAILED, "there is no template 'code'.")
            if not no_rules:
                check_rules_file(named_rules_file(rules, checkout_cwd))
                _resolve_pr_rules_content(checkout_cwd, rules_dir_flag, rules, [])
            reviewer = resolve_reviewer(
                "code",
                code_template,
                model_flag=reviewer_name,
                effort_flag=effort,
                profile_flag=profile,
                recipe_dir=Path(checkout_cwd),
                has_diff=True,
                no_tools=no_tools,
                caller_rules=caller_rules,
            )
            mark_started(start, with_judge(reviewer, judge_model))
        with failing_as(StartFailureKind.GIT_FAILED):
            fetched = fetch_pull_request(host, locator, resolved, checkout_cwd)
        # Inside the handler: assemble_pr_metadata fetches unresolved discussions over the
        # adapter, so transport/auth failures there are adapter failures like any other and
        # must render the same way rather than escaping as a traceback.
        pr_metadata = assemble_pr_metadata(resolved, host)
    except CodeHostError as exc:
        # The first note counts: a failed fetch stays git_failed.
        note_failed(code_host_kind(exc), code_host_message(exc))
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    # D2: no range normalization — 381's fetch already produced the correct
    # three-dot merge-base form.
    diff = fetched.diff_range

    if code_template is not None:
        code_template = template_for_config_only(code_template, diff, checkout_cwd)
    exclude_patterns = code_template.diff_exclude_patterns if code_template else None

    # D2: always against the checkout, regardless of whether a worktree exists —
    # the ref store is shared across worktrees.
    try:
        assert_reviewable_scope(diff, checkout_cwd, exclude_patterns)
    except EmptyScopeError as exc:
        raise printed_failure(empty_scope_kind(exc, fetched=True), str(exc)) from exc

    if use_json:
        output = "json"

    # --no-rules reports NONE rather than the source a resolver would have
    # picked: no rules reached the reviewer, so naming a directory in the
    # artifact would claim a provenance this run does not have.
    if no_rules:
        loaded_rules, rules_source = ReviewRules(content=None), RulesSource.NONE
    else:
        loaded_rules, rules_source = _resolve_pr_rules_content(
            checkout_cwd, rules_dir_flag, rules, list(fetched.changed_paths)
        )

    inputs: dict[str, str] = {"diff": diff}
    if exclude_patterns:
        inputs["diff_exclude_patterns"] = ",".join(exclude_patterns)
    inputs["pr"] = pr_metadata
    inputs["pr_max_bytes"] = str(_resolve_pr_max_bytes(checkout_cwd))

    # Resolved before the target is built: the rule decides whether the artifact
    # name carries an owner/repo qualifier (slice 926, D1). Side-effect free —
    # it reads config and checks is_dir(), so a --no-save run is unaffected.
    reviews_dir, rule = resolve_reviews_dir(
        flag=reviews_dir_flag,
        cwd=checkout_cwd,
        host=resolved.record.host,
        owner=resolved.record.owner,
        repository=resolved.record.repository,
    )

    def _save_pr(result: ReviewResult, paths: list[Path], target: PrTarget) -> bool:
        """Persist the review, reporting where it landed and which rule chose there.

        The location is printed whether or not the write succeeds: an operator
        who does not know where their review went has been failed either way
        (D5), and a failed write names the path they would have to fix.
        """
        console = Console(stderr=True)
        try:
            path = save_review_result(
                result,
                "code",
                as_json=use_json,
                reviews_dir=reviews_dir,
                input_file=resolved.record.url,
                target=target,
                project_name=cf_project_name(),
                json_fields={**target.json_fields(), "complete": review_complete(result)},
            )
        except OSError as exc:
            # Never a fall-through to the next precedence rule: writing
            # somewhere the operator did not ask for, and reporting success,
            # is the failure this names the path to avoid (D5).
            note_not_saved(exc)
            console.print(
                f"[red]Review not saved to {escape(str(reviews_dir))} "
                f"({escape(str(rule))}): {escape(str(exc))}[/red]"
            )
            return False
        paths.append(path)
        console.print(
            f"[green]Saved review to {escape(str(path))}[/green] [dim]({escape(str(rule))})[/dim]"
        )
        return True

    def _persist(result: ReviewResult, paths: list[Path]) -> SaveOutcome:
        # The recipe flow saves before it writes its record; a single-model review
        # saves after it returns. Either way the save runs once.
        return _resolve_save_outcome(
            no_save=no_save,
            # A PR review always has a target, so NOT_PERSISTABLE is unreachable
            # here — it survives for the case it actually describes, a slice-less
            # `sq review code` with nothing to name an artifact under (D8).
            target=PrTarget(resolved.record, rules_source, qualify=not rule.repository_scoped),
            save=lambda target: _save_pr(result, paths, target),
            review_type="pr",
        )

    persist = CliPersist(_persist)

    worktree_path: Path | None = None

    def _run(review_cwd: str, convention_root: str | None):
        inputs["cwd"] = review_cwd
        # D8: setting_sources_override=[] regardless of --no-tools — the SDK's own
        # project-settings resolution is not gated by the tool flag.
        return _run_review_command(
            "code",
            inputs,
            output,
            output_path,
            verbosity,
            loaded_rules.content,
            model_flag=reviewer_name,
            effort_flag=effort,
            profile_flag=profile,
            no_tools=no_tools,
            failure_target=None,
            no_save=no_save,
            rules_dir=None,
            convention_root=convention_root,
            setting_sources_override=[],
            language_rules=tuple(loaded_rules.language_rules),
            persist=persist,
            changed_files=tuple(fetched.changed_paths),
            caller_rules=caller_rules,
            template=code_template,
        )

    def _saved_path() -> Path | None:
        return persist.paths[0] if persist.paths else None

    def _judge_failed(error: JudgeError) -> typer.Exit:
        retry = new_review_retry(
            _saved_path(),
            url=resolved.record.url,
            judge_model=judge_alias,
            post=post,
            inline=inline,
            dry_run=dry_run,
        )
        return judge_failure(error, retry=retry)

    def _judge(result: ReviewResult, worktree: Path | None) -> Judgement | None:
        if judge_model is None:
            return None
        # Saved before the judge is asked: a judge that fails leaves a review to retry from.
        persist.run(result)
        with failing_as(ReviewFailureKind.JUDGE_FAILED):
            try:
                return run_judge(
                    PostableReview.from_result(result, fetched.head_sha),
                    model=judge_model,
                    runner=host.runner,
                    record=resolved.record,
                    fetched=fetched,
                    checkout_cwd=checkout_cwd,
                    fetch_submodules=not resolved.is_cross_repository,
                    worktree=worktree,
                )
            except JudgeError as exc:
                raise _judge_failed(exc) from exc

    if no_tools:
        # D5: tools disabled → no worktree. Single root, so convention_root is
        # omitted (None resolves to the same cwd — no split needed).
        result = _run(checkout_cwd, None)
        judgement = _judge(result, None)
    else:
        # ScratchWorktree.__enter__ sweeps orphans itself before creating this one
        # (design D3) — no separate sweep_orphans() call needed here.
        run_id = uuid.uuid4().hex[:8]
        scratch = ScratchWorktree(
            host.runner,
            resolved.record,
            fetched.head_ref,
            run_id,
            checkout_cwd,
            fetch_submodules=not resolved.is_cross_repository,
        )
        # Only setup failures become an error panel (929 D4), not failures in the review
        # run: ExitStack lets the try wrap entry alone while the stack owns cleanup.
        with ExitStack() as stack:
            try:
                with failing_as(StartFailureKind.GIT_FAILED):
                    worktree = stack.enter_context(scratch)
            except WorktreeError as exc:
                render_code_host_error(exc)
                raise typer.Exit(code=1) from exc
            worktree_path = worktree.path
            result = _run(str(worktree.path), checkout_cwd)
            judgement = _judge(result, worktree.path)

    # Both roots are reported alongside the result (design criterion) — a
    # display-layer addition, not a new ReviewResult field: 383 has not yet
    # defined what persistence needs here.
    roots = f"[dim]checkout: {checkout_cwd}"
    if worktree_path is not None:
        roots += f" | worktree: {worktree_path}"
    roots += "[/dim]"
    Console(stderr=True).print(roots)

    outcome = persist.run(result)
    verdict = result.verdict

    # Independent of the save outcome, and after it (D6): the review exists in memory, and the
    # operator asked for it sorted or on the PR whether or not the artifact write succeeded.
    review = PostableReview.from_result(result, fetched.head_sha)
    if judgement is not None:
        with failing_as(ReviewFailureKind.JUDGE_FAILED):
            try:
                review = apply_judgement(review, judgement, review_file=_saved_path(), dry_run=dry_run)
            except JudgeError as exc:
                raise _judge_failed(exc) from exc
        verdict = review.verdict

    if post:
        with failing_as(ReviewFailureKind.POST_FAILED):
            post_review(
                host,
                resolved.record,
                review,
                dry_run=dry_run,
                cwd=checkout_cwd,
                inline=inline,
                fetched=fetched,
            )
        note_posted()

    _exit_on(verdict, outcome)
