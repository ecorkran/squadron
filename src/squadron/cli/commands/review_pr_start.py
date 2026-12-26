"""What ``sq review pr --background`` does before its start (slice 484 D2).

The launcher waits only so long, so a silent code host has to be given up on before that.
A foreground review waits for its host as it always did.
"""

from __future__ import annotations

from dataclasses import replace

from squadron.cli.background.start_failure import StartFailure
from squadron.cli.background.start_hook import current_start_hook
from squadron.cli.commands.pr import render_code_host_error, resolve_pull_request_target
from squadron.cli.commands.review import ResolvedReviewer
from squadron.cli.commands.review_start_checks import (
    HOST_CALLS_LIMIT_S,
    check_git,
    code_host_kind,
    code_host_message,
)
from squadron.codehost.errors import CodeHostError
from squadron.codehost.models import RepositoryLocator, ResolvedPullRequest
from squadron.codehost.protocol import CodeHost
from squadron.core.limited_runner import LimitedRunner
from squadron.core.process_runner import ProcessTimedOutError, SubprocessRunner
from squadron.recipes.comb_call import StageModel


def resolve_for_review(
    target: str | None, checkout_cwd: str
) -> tuple[CodeHost, RepositoryLocator, ResolvedPullRequest]:
    """``resolve_pull_request_target()``, bounded and with a kind for each failure in the background.

    Raises:
        CodeHostError: the pull request of a foreground review cannot be resolved.
        StartFailure: there is no ``git``, or that of a background review cannot be.
    """
    if current_start_hook() is None:
        return resolve_pull_request_target(target, checkout_cwd)
    check_git()
    # The host keeps this runner for every later call, which then has no shared limit.
    runner = LimitedRunner(SubprocessRunner())
    try:
        with runner.limit(HOST_CALLS_LIMIT_S):
            return resolve_pull_request_target(target, checkout_cwd, runner)
    except (CodeHostError, ProcessTimedOutError) as exc:
        if isinstance(exc, CodeHostError):
            render_code_host_error(exc)
        raise StartFailure(code_host_kind(exc), code_host_message(exc)) from exc


def with_judge(reviewer: ResolvedReviewer, judge: StageModel | None) -> ResolvedReviewer:
    """*reviewer* with the profile of the judge, whose credential is needed as much."""
    if judge is None:
        return reviewer
    return replace(reviewer, profiles=(*reviewer.profiles, (judge.alias, judge.profile)))
