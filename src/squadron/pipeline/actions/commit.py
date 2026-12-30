"""Commit action — stages only the planned paths and commits them (slice 196).

What a commit stages and says comes from ``build_commit_plan``, the same builder
the hidden ``sq _commit`` command calls, so SDK and prompt-only runs agree.
"""

from __future__ import annotations

import asyncio
import logging
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import cast

from squadron.integrations.context_forge import ContextForgeError
from squadron.pipeline.actions import ActionType, register_action
from squadron.pipeline.commit_plan import (
    MESSAGE_PARAM,
    PATHS_PARAM,
    PLAN_PARAM,
    REVIEW_TEMPLATE_PARAM,
    SLICE_PARAM,
    SUBJECT_PARAM,
    CommitPlan,
    CommitSubject,
    CommitTarget,
    CommitTargetError,
    build_commit_plan,
)
from squadron.pipeline.control_params import RUN_START_HEAD
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY
from squadron.pipeline.fix_commit import (
    FixCommitRefusal,
    fix_plan_from_context,
    fix_revision_commit_plan,
)
from squadron.pipeline.git_ops import (
    ConfigReader,
    GitEnvironmentError,
    GitStateUnknownError,
    SliceNotInPlanError,
    current_branch,
    index_lock_note,
    parse_slice_index,
    read_integration_target,
    run_git_write,
)
from squadron.pipeline.guarded_commit import GUARDED_PARAM, guarded_plan
from squadron.pipeline.models import ActionContext, ActionResult, ValidationError
from squadron.pipeline.writer_trailer import with_writer_trailers, writer_models
from squadron.pr.branch import parse_slice_branch
from squadron.review.git_utils import run_git

_logger = logging.getLogger(__name__)

# The ``sha`` output of a commit that landed but whose new HEAD could not be read.
UNKNOWN_SHA = "unknown"
# The output naming the paths a fix commit holds.
COMMITTED_PATHS_KEY = "committed_paths"

# Commits that belong on the integration target; code and DEVLOG commits go on the slice branch.
_PLANNING_SUBJECTS = frozenset({CommitSubject.DESIGN, CommitSubject.TASKS, CommitSubject.ARCHITECTURE})


class CommitAction:
    """Pipeline action that stages the planned files and creates a git commit."""

    @property
    def action_type(self) -> str:
        return ActionType.COMMIT

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        """Validate config structure. Actual cwd check happens at execute time."""
        return []

    def preflight(self, params: Mapping[str, object], cwd: str, cf_client: ConfigReader) -> None:
        """Refuse a fresh run whose planning commit would land off the target (#277).

        Design, tasks and architecture commits belong on the integration target, so a
        run started anywhere else would spend its dispatch and review and then fail at
        this commit. Code and DEVLOG commits are placed by the slice branch, which the
        run enters itself, so they are not checked here.

        Raises:
            ValueError: the commit is a planning commit and the checkout is off the target.
        """
        # Only the subject is read from params: a slice may still be an unresolved
        # placeholder at the start of the run, and the check does not need it.
        if params.get(SUBJECT_PARAM) not in _PLANNING_SUBJECTS:
            return
        integration = read_integration_target(cf_client)
        branch = current_branch(cwd)
        if branch != integration:
            scope = _planning_scope(params.get(SLICE_PARAM), params.get(PLAN_PARAM))
            raise ValueError(_planning_refusal(scope, branch, integration))

    async def execute(self, context: ActionContext) -> ActionResult:
        # git and cf run as subprocesses; keep them off the event loop.
        return await asyncio.to_thread(self._commit, context)

    def _commit(self, context: ActionContext) -> ActionResult:
        cwd = Path(context.cwd)
        try:
            target = commit_target_from_params(context.params, context.iteration)
        except ValueError as exc:
            return self._failure(str(exc))
        if target is not None and target.subject is CommitSubject.FIX:
            return self._fix_commit(context, cwd)
        if target is not None and target.subject is CommitSubject.FIX_REVISION:
            return self._fix_revision_commit(context, cwd)
        explicit_paths = _explicit_paths(context.params)

        if context.params.get(GUARDED_PARAM):
            plan_or_error = guarded_plan(
                cwd=context.cwd,
                globs=explicit_paths,
                message=str(context.params.get(MESSAGE_PARAM) or ""),
                start_head=context.params.get(RUN_START_HEAD),
                cf_client=context.cf_client,
            )
        elif target is None:
            if not explicit_paths:
                return self._failure(
                    "commit needs a 'commit_subject' (a scoped commit) or explicit 'paths'; "
                    "refusing to stage everything"
                )
            plan_or_error = _explicit_plan(context, explicit_paths)
        else:
            plan_or_error = self._planned(target, cwd, context)
        if isinstance(plan_or_error, str):
            return self._failure(plan_or_error)
        plan = plan_or_error

        self._warn_left_out(context, plan)
        if not plan.paths:
            _logger.warning("commit: step %s produced no changes to commit", context.step_name)
            return ActionResult(
                success=True, action_type=self.action_type, outputs={"committed": False}
            )
        return self._stage_and_commit(plan, cwd, target, writer_models(context.prior_outputs))

    def _fix_commit(self, context: ActionContext, cwd: Path) -> ActionResult:
        """A fix commit: the plan and every refusal come from ``fix_commit`` (slice 423)."""
        planned = fix_plan_from_context(context)
        if isinstance(planned, FixCommitRefusal):
            metadata: dict[str, object] | None = (
                {FAILURE_KIND_KEY: planned.failure_kind.value} if planned.failure_kind else None
            )
            return self._failure(planned.message, metadata)
        result = self._stage_and_commit(
            planned.plan, cwd, None, writer_models(context.prior_outputs), literal_paths=True
        )
        if result.success:
            result.metadata["fix_report"] = planned.report.model_dump()
        return result

    def _fix_revision_commit(self, context: ActionContext, cwd: Path) -> ActionResult:
        """A revision after a review (slice 429 D4): unguarded, the step's own message."""
        message = context.params.get(MESSAGE_PARAM)
        if not isinstance(message, str) or not message.strip():
            return self._failure("a fix-revision commit needs a 'message'")
        try:
            plan = fix_revision_commit_plan(cwd, message)
        except CommitTargetError as exc:
            return self._failure(str(exc))
        if not plan.paths:
            _logger.warning("commit: step %s produced no changes to commit", context.step_name)
            return ActionResult(
                success=True, action_type=self.action_type, outputs={"committed": False}
            )
        return self._stage_and_commit(
            plan, cwd, None, writer_models(context.prior_outputs), literal_paths=True
        )

    def _planned(self, target: CommitTarget, cwd: Path, context: ActionContext) -> CommitPlan | str:
        """The plan for a scoped commit, or the refusal text when its placement is wrong."""
        refusal = _check_placement(target, str(cwd), context.cf_client)
        if refusal is not None:
            return refusal
        try:
            plan = build_commit_plan(target, cwd, context.cf_client)
        except (CommitTargetError, SliceNotInPlanError, FileNotFoundError, ContextForgeError) as exc:
            # cf could not resolve the slice or plan, or a document is missing: an item
            # failure the batch can flag. Any other error is a fault and propagates.
            _logger.warning("commit: step %s cannot plan its commit: %s", context.step_name, exc)
            return str(exc)
        explicit_message = context.params.get(MESSAGE_PARAM)
        if explicit_message:
            # A caller-supplied message is a contract, not a template: used verbatim.
            return CommitPlan(plan.paths, plan.stage_all, str(explicit_message), plan.left_out)
        return plan

    def _stage_and_commit(
        self,
        plan: CommitPlan,
        cwd: Path,
        target: CommitTarget | None,
        writers: tuple[str, ...],
        *,
        literal_paths: bool = False,
    ) -> ActionResult:
        """Stage and commit ``plan``, naming ``writers`` in the message's trailers (the
        models whose dispatched work it holds). ``literal_paths`` makes git read every path as a file
        name, not a pathspec: a fix's paths are whatever the agent created, and a name such
        as ``:(exclude)x.txt`` would otherwise be read as pathspec magic and left out."""
        cwd_text = str(cwd)
        git_options = ["--literal-pathspecs"] if literal_paths else []
        add_args = (
            [*git_options, "add", "-A"] if plan.stage_all else [*git_options, "add", "--", *plan.paths]
        )
        added = _run_or_unknown(add_args, cwd_text, "git add")
        if added.returncode != 0:
            return self._failure(added.stderr or "git add failed")

        # Limiting the commit to the planned paths keeps anything already in the
        # index (a stray `git add` by the operator) out of this commit.
        message = with_writer_trailers(plan.message, writers)
        commit_args = [*git_options, "commit", "-m", message]
        if not plan.stage_all:
            commit_args += ["--", *plan.paths]
        committed = _run_or_unknown(commit_args, cwd_text, "git commit")
        if committed.returncode != 0:
            return self._failure(committed.stderr or "git commit failed")

        sha_result = run_git(["rev-parse", "HEAD"], cwd=cwd_text)
        if sha_result is None or sha_result.returncode != 0:
            _logger.warning("commit: committed, but cannot read the new HEAD sha")
            sha = UNKNOWN_SHA
        else:
            sha = sha_result.stdout.strip()
        outputs: dict[str, object] = {
            "committed": True,
            "sha": sha,
            "message": message,
            **commit_target_outputs(target),
        }
        if literal_paths:
            # A fix: whoever reads the run sees what the issue's text led to (#328).
            outputs[COMMITTED_PATHS_KEY] = list(plan.paths)
            _logger.warning("commit: %d path(s) in the fix: %s", len(plan.paths), ", ".join(plan.paths))
        return ActionResult(success=True, action_type=self.action_type, outputs=outputs)

    def _warn_left_out(self, context: ActionContext, plan: CommitPlan) -> None:
        if plan.left_out:
            _logger.warning(
                "commit: step %s left %d dirty path(s) out of the commit: %s",
                context.step_name,
                len(plan.left_out),
                ", ".join(plan.left_out),
            )

    def _failure(self, error: str, metadata: dict[str, object] | None = None) -> ActionResult:
        return ActionResult(
            success=False,
            action_type=self.action_type,
            outputs={},
            error=error,
            metadata=metadata or {},
        )


def commit_target_from_params(params: dict[str, object], round_number: int) -> CommitTarget | None:
    """The commit target ``params`` describe, or ``None`` when they name no subject.

    The commit action passes its iteration; a loop's collapse passes 0 (slice 202).
    """
    raw_subject = params.get(SUBJECT_PARAM)
    if raw_subject is None:
        return None
    subject = CommitSubject(str(raw_subject))  # ValueError names the bad subject
    raw_slice = params.get(SLICE_PARAM)
    raw_plan = params.get(PLAN_PARAM)
    raw_template = params.get(REVIEW_TEMPLATE_PARAM)
    return CommitTarget(
        subject=subject,
        slice_index=_slice_index(raw_slice),
        plan=str(raw_plan) if raw_plan not in (None, "") else None,
        review_template=str(raw_template) if raw_template else None,
        round=round_number,
    )


def commit_target_outputs(target: CommitTarget | None) -> dict[str, object]:
    """The subject and scope a commit covered, taken from the target, never the message.

    A loop (slice 202) builds the same dict from its own round commit params to
    recognize the phase commit just before it. An explicit-paths commit has no
    target and reports neither.
    """
    if target is None:
        return {}
    scope: dict[str, object] = (
        {SLICE_PARAM: target.slice_index}
        if target.slice_index is not None
        else {PLAN_PARAM: target.plan}
    )
    return {SUBJECT_PARAM: target.subject.value, **scope}


def _slice_index(raw: object) -> int | None:
    """The slice index a commit names, ``None`` when it names no slice."""
    if raw in (None, ""):
        return None
    try:
        return parse_slice_index(raw)
    except ValueError:
        raise ValueError(f"commit needs a slice index, got {raw!r}") from None


def _explicit_paths(params: dict[str, object]) -> list[str]:
    raw = params.get(PATHS_PARAM)
    if not raw or not isinstance(raw, list):
        return []
    return [str(p) for p in cast(list[object], raw)]


def _explicit_plan(context: ActionContext, paths: list[str]) -> CommitPlan | str:
    """A plan for a caller that named its own paths and message (user pipelines)."""
    message = context.params.get(MESSAGE_PARAM)
    if not message:
        return "commit with explicit 'paths' needs a 'message'"
    status = run_git(["status", "--porcelain", "--", *paths], cwd=context.cwd)
    if status is None or status.returncode != 0:
        return (status.stderr if status else "") or "git status failed — is this a git repository?"
    dirty = bool(status.stdout.strip())
    return CommitPlan(
        paths=tuple(paths) if dirty else (),
        stage_all=False,
        message=str(message),
        left_out=(),
    )


def _check_placement(target: CommitTarget, cwd: str, cf_client: ConfigReader) -> str | None:
    """Refuse a commit made from the wrong branch (D3, D8).

    Returns the refusal text for an item failure (code off its slice branch), or
    ``None`` when placement is right. A planning commit off the target raises:
    every later commit in the run would be misplaced too.
    """
    branch = current_branch(cwd)
    on_slice = parse_slice_branch(branch)
    if target.subject is CommitSubject.CODE:
        if target.slice_index is None:
            return "a code commit needs a slice index"
        if on_slice == target.slice_index:
            return None
        return f"refusing to stage all changes off the slice branch (on {branch})"

    integration = read_integration_target(cf_client)
    if branch == integration:
        return None
    # In a code pipeline the DEVLOG entry is written on the slice's own branch (D7).
    if (
        target.subject is CommitSubject.DEVLOG
        and target.slice_index is not None
        and on_slice == target.slice_index
    ):
        return None
    scope = _planning_scope(target.slice_index, target.plan)
    raise GitEnvironmentError(_planning_refusal(scope, branch, integration))


def _planning_scope(slice_index: object, plan: object) -> str:
    """What a planning commit is for: its slice, else its initiative."""
    return f"slice {slice_index}" if slice_index not in (None, "") else f"initiative {plan}"


def _planning_refusal(scope: str, branch: str, integration: str) -> str:
    return f"planning commit for {scope} on {branch}; expected {integration}"


def _run_or_unknown(args: list[str], cwd: str, label: str) -> subprocess.CompletedProcess[str]:
    """Run git; a timeout means nobody knows whether the write landed (D6)."""
    result = run_git_write(args, cwd=cwd)
    if result is None:
        message = f"{label} timed out or could not run; {index_lock_note(cwd)}"
        _logger.error(message)
        raise GitStateUnknownError(message)
    return result


register_action(ActionType.COMMIT, CommitAction())
