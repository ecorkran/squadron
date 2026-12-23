"""``sq review pr --post --judge``: the CLI side of the PR judge (slice 389).

``recipes/pr_judge.py`` asks the question. This module checks the options, gives the judge
a worktree and a review call, and says and saves what it decided. ``run_judge`` and
``apply_judgement`` raise ``JudgeError`` and never exit, so a caller posting many PRs can
go on to the next.
"""

from __future__ import annotations

from squadron.cli.commands.refusal import refuse
from squadron.config.keys import REVIEW_PR_JUDGE_MODEL_KEY
from squadron.config.manager import get_config
from squadron.recipes.comb_call import StageModel
from squadron.recipes.model_ref import unusable_alias_reason
from squadron.recipes.stage_config import stage_model

_ROLE = "judge"


def check_judge_options(*, judge: bool, post: bool, checkout_cwd: str) -> StageModel | None:
    """The judge's model, or ``None`` without ``--judge``.

    Every refusal here comes before any host or model call, so a review is never paid for
    and then left unposted (D6).
    """
    if not judge:
        return None
    if not post:
        raise refuse("--judge requires --post")
    # Read from the operator's checkout, so nothing a PR changes can pick the judge (D4).
    configured = get_config(REVIEW_PR_JUDGE_MODEL_KEY, cwd=checkout_cwd)
    alias = configured.strip() if isinstance(configured, str) else ""
    if not alias:
        raise refuse(
            f"--judge needs a model: {REVIEW_PR_JUDGE_MODEL_KEY} is unset. Set it with "
            f"`sq config set {REVIEW_PR_JUDGE_MODEL_KEY} ALIAS`."
        )
    reason = unusable_alias_reason(_ROLE, alias)
    if reason is not None:
        raise refuse(reason)
    return stage_model(alias)
