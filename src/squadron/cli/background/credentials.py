"""The credential check that every background start makes in its worker (slice 482 D6)."""

from __future__ import annotations

from squadron.cli.background.start_failure import printed_failure
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.providers.auth import resolve_auth_strategy_for_profile
from squadron.providers.errors import ProviderAuthError
from squadron.providers.profiles import get_profile


def check_profile(profile_name: str, used_by: str) -> None:
    """Refuse the start when *profile_name* cannot sign in. *used_by* says what needs it."""
    if (problem := _credential_problem(profile_name)) is not None:
        raise printed_failure(
            StartFailureKind.MISSING_CREDENTIAL,
            f"{used_by} runs with profile '{profile_name}': {problem}",
        )


def _credential_problem(profile_name: str) -> str | None:
    """Why *profile_name* cannot sign in, by the test ``sq auth status`` makes, or ``None``."""
    try:
        strategy = resolve_auth_strategy_for_profile(get_profile(profile_name))
    except KeyError as exc:
        return str(exc.args[0])  # no such profile; the text names the ones there are
    except ProviderAuthError as exc:
        return str(exc)  # an auth_type that does not exist
    return None if strategy.is_valid() else f"no credential found. {strategy.setup_hint}."
