"""What ``ReviewAction`` does for a review with a ``round_scope`` (954).

The gating rule (D2, D3), the round plan that picks the diff range and the earlier review
(D4, D5), and the stamping of ``review_range_end``. ``review_round_finish`` and
``review_open_check`` finish a later round (D6, D7). ``review_unreviewed`` plans the rounds
of ``round_scope: unreviewed`` (204 D2).
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from squadron.pipeline.actions.review_outputs import latest_review
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.recipes.model_ref import template_takes_diff
from squadron.review.addressed.models import concern_plus, read_findings
from squadron.review.code_content import differing_code_files, project_prefix, range_end_tree
from squadron.review.git_utils import EmptyScopeCase, EmptyScopeError, changed_paths, run_git
from squadron.review.models import ReviewResult
from squadron.review.rounds.changed_lines import range_end, round_exclusions
from squadron.review.rounds.earlier import EARLIER_FINDINGS_INPUT, render_earlier_findings
from squadron.review.rounds.gating_scope import apply_gating_scope
from squadron.review.rounds.scope import ROUND_SCOPE_KEY, RoundScope
from squadron.review.templates import BuiltinReviewTemplate, ReviewTemplate

_logger = logging.getLogger(__name__)

#: Review result metadata: the sha the review's diff range ends at (954 D5). The next
#: review's round range starts here; run state stores it, so a resumed run finds it.
RANGE_END_KEY = "review_range_end"

#: Review result metadata: the git tree the review vouches for (204 D1), as its file has it.
REVIEWED_TREE_KEY = "reviewed_tree"

#: The params with which a step chooses its own subject instead of the slice's whole range.
OWN_SUBJECT_PARAMS = ("diff", "files")


class RoundScopeError(Exception):
    """A review's ``round_scope`` cannot be honored; the step fails before any model call."""


def round_scope_of(params: Mapping[str, object]) -> RoundScope:
    """The review's ``round_scope`` param; ``whole`` when the step sets none."""
    raw = params.get(ROUND_SCOPE_KEY)
    if raw is None:
        return RoundScope.WHOLE
    try:
        return RoundScope(str(raw))
    except ValueError as exc:
        raise RoundScopeError(
            f"'{ROUND_SCOPE_KEY}' must be one of {[s.value for s in RoundScope]}, got {raw!r}"
        ) from exc


def require_diff(
    scope: RoundScope,
    template: ReviewTemplate,
    parts: Sequence[Mapping[str, str]],
    step_name: str,
) -> None:
    """Refuse a ``round_scope`` with round rules on a review that is not of a diff (D4, D10).

    The template must declare a ``diff`` input, and every part must have one. A document
    template declares none: a ``diff`` param its run happens to carry does not make its
    findings measurable against changed lines, and would move them out of the gate.
    """
    if scope is RoundScope.WHOLE:
        return
    if not template_takes_diff(template):
        raise RoundScopeError(
            f"step '{step_name}': '{ROUND_SCOPE_KEY}: {scope}' is for a review of a "
            f"diff; template '{template.name}' takes none (a document review cannot use it)"
        )
    if not all(part.get("diff") for part in parts):
        raise RoundScopeError(
            f"step '{step_name}': '{ROUND_SCOPE_KEY}: {scope}' needs a diff to "
            f"measure changed lines against; this review has none"
        )


async def apply_scope_to_result(result: ReviewResult, diff_range: str, cwd: str) -> None:
    """Move the findings outside the change out of ``result`` (D2), off the event loop."""
    await asyncio.to_thread(apply_gating_scope, result, diff_range, cwd)


def _rev_parse(spec: str, cwd: str) -> str | None:
    """``git rev-parse --verify <spec>``: the sha, or ``None`` when git cannot give one."""
    done = run_git(["rev-parse", "--verify", spec], cwd=cwd)
    sha = done.stdout.strip() if done is not None and done.returncode == 0 else ""
    return sha or None


def stamp_range_end(metadata: dict[str, object], diff_range: str, cwd: str) -> None:
    """Record where ``diff_range`` ends, as a sha, in ``metadata`` (D5).

    A range that ends at a working-tree snapshot (#395) gives a tree sha, any other a
    commit sha. With no end, or when ``git rev-parse`` fails, nothing is stamped and one
    WARNING says so: the next review then runs as a first review (D4).
    """
    end = range_end(diff_range)
    if end is None:
        _logger.warning(
            "review: diff range %r has no end to record; the next round is a whole review", diff_range
        )
        return
    sha = _rev_parse(end, cwd)
    if sha is None:
        _logger.warning(
            "review: git rev-parse %s failed; %s not recorded, so the next round is a whole review",
            end,
            RANGE_END_KEY,
        )
        return
    metadata[RANGE_END_KEY] = sha


async def stamp_range_end_off_thread(metadata: dict[str, object], diff_range: str, cwd: str) -> None:
    """``stamp_range_end`` off the event loop."""
    await asyncio.to_thread(stamp_range_end, metadata, diff_range, cwd)


@dataclass(frozen=True)
class RoundPlan:
    """Which round a review with a ``round_scope`` is, and the range it reviews (D4, D5).

    A first round reviews ``whole_range``. A later round has the earlier review it follows,
    the shas the round range runs between, and the files that range changed.
    """

    whole_range: str
    earlier: ActionResult | None = None
    earlier_end: str | None = None
    this_end: str | None = None
    round_range: str | None = None
    reviewable_files: tuple[str, ...] = ()

    @property
    def is_later(self) -> bool:
        return self.earlier is not None


def later_round_inputs(inputs: Mapping[str, str], plan: RoundPlan) -> dict[str, str]:
    """A part's inputs for a later round: the round range as ``diff`` and the earlier findings (D5).

    The earlier findings are those at concern or above that the earlier review reported, carried
    ones included; the template tells the reviewer to leave them out of what it raises.
    """
    if plan.round_range is None:
        raise RoundScopeError("a later round has no round range")
    earlier = concern_plus(read_findings(plan.earlier))
    return {
        **inputs,
        "diff": plan.round_range,
        EARLIER_FINDINGS_INPUT: render_earlier_findings(earlier),
    }


def first_round(whole_range: str, context: ActionContext, why: str) -> RoundPlan:
    """A first round where a later one was asked for: one WARNING names the failed condition."""
    _logger.warning(
        "review: step %s runs as a first review at loop iteration %d: %s",
        context.step_name,
        context.iteration,
        why,
    )
    return RoundPlan(whole_range=whole_range)


def _earlier_end(
    earlier: ActionResult | None, template: ReviewTemplate, cwd: str
) -> tuple[ActionResult, str] | str:
    """The earlier review and where its range ended, or why neither is usable."""
    if earlier is None or earlier.metadata.get("template") != template.name:
        return f"no earlier '{template.name}' review in this run"
    end = earlier.metadata.get(RANGE_END_KEY)
    if not isinstance(end, str) or not end:
        return f"the earlier review recorded no {RANGE_END_KEY}"
    # ``^{object}`` makes git check the object exists; a bare 40-hex sha is echoed unchecked.
    if _rev_parse(f"{end}^{{object}}", cwd) is None:
        return f"the earlier review's {RANGE_END_KEY} {end} no longer resolves"
    return earlier, end


def resolve_round(
    context: ActionContext, template: ReviewTemplate, inputs: Mapping[str, str]
) -> RoundPlan:
    """Decide first or later round, and for a later one resolve its range (D4, D5 steps 1-2).

    A later round needs, in order: a loop iteration of 1 or more; an earlier review of this
    template; its ``review_range_end``; that sha still resolving; and this review's own range
    end resolving. At iteration 1 or more a failed condition makes this a first round with one
    WARNING. Raises ``EmptyScopeError`` when git cannot list the round range's files: an
    uncomputable range is never read as a round with nothing to review.
    """
    whole_range = inputs["diff"]
    if context.iteration < 1:
        return RoundPlan(whole_range=whole_range)
    earlier = _earlier_end(latest_review(list(context.prior_outputs.values())), template, context.cwd)
    if isinstance(earlier, str):
        return first_round(whole_range, context, earlier)
    result, earlier_end = earlier
    this_end = _rev_parse(range_end(whole_range) or "", context.cwd)
    if this_end is None:
        return first_round(whole_range, context, f"the range {whole_range!r} has no end that resolves")
    round_range = f"{earlier_end}..{this_end}"
    files = changed_paths(
        round_range, context.cwd, [*round_exclusions(), *(template.diff_exclude_patterns or [])]
    )
    if files is None:
        _logger.warning(
            "review: step %s: git could not list the files of round range %s",
            context.step_name,
            round_range,
        )
        raise EmptyScopeError(
            f"Cannot review round range {round_range!r}: git could not compute it.",
            case=EmptyScopeCase.UNCOMPUTABLE,
        )
    return RoundPlan(
        whole_range=whole_range,
        earlier=result,
        earlier_end=earlier_end,
        this_end=this_end,
        round_range=round_range,
        reviewable_files=tuple(files),
    )


def reviewed_tree(
    context: ActionContext, template: ReviewTemplate, whole_range: str, plan: RoundPlan | None
) -> str | None:
    """The tree a code review of a resolved slice vouches for, or ``None`` to record none (204 D1).

    Taken before the reviewer runs. A review of the step's own ``diff`` or ``files`` did not
    read the whole slice. A later round vouches for its end only when the earlier review
    vouched for something and nothing the round leaves out of its diff changed since;
    otherwise it keeps the earlier tree, so what it did not show counts as unreviewed. A
    round of ``unreviewed`` shows all of that, so it vouches for its end.
    """
    if template.name != BuiltinReviewTemplate.CODE:
        return None
    if any(context.params.get(key) is not None for key in OWN_SUBJECT_PARAMS):
        return None
    earlier: str | None = None
    changes_only = round_scope_of(context.params) is RoundScope.CHANGES
    if changes_only and plan is not None and plan.earlier is not None:
        earlier = recorded_tree(plan.earlier)
        if earlier is None:
            return None
    end = range_end_tree(whole_range, context.cwd)
    if end is None:
        _logger.warning(
            "review: git gave no tree for the end of %s; the review is saved without its tree",
            whole_range,
        )
        return None
    if earlier is not None and _hidden_code_changed(earlier, end, template, context.cwd):
        return earlier
    return end


def recorded_tree(review: ActionResult) -> str | None:
    """The tree a review result's metadata says it vouches for."""
    tree = review.metadata.get(REVIEWED_TREE_KEY)
    return tree if isinstance(tree, str) and tree else None


def _hidden_code_changed(earlier: str, end: str, template: ReviewTemplate, cwd: str) -> bool:
    """Whether code a later round does not show differs between two trees; unknown is yes.

    A diff with exclusions also leaves out what lies outside ``cwd``.
    """
    changed = differing_code_files(earlier, end, cwd)
    if not changed:
        return changed is None
    shown = differing_code_files(earlier, end, cwd, also_exclude=template.diff_exclude_patterns or [])
    prefix = project_prefix(cwd)
    if shown is None or prefix is None:
        return True
    return any(path not in shown or not path.startswith(prefix) for path in changed)
