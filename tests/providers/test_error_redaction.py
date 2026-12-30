"""Every provider error drops account ids from its text, whichever provider raised it.

Callers copy a ProviderError's text into review files, which are committed.
"""

from __future__ import annotations

import pytest

from squadron.providers.errors import (
    ProviderAPIError,
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
)

_OPENAI_ORG = "org-AbCdEf0123456789AbCdEf01"
_ANTHROPIC_ORG = "3f2a9c1e-7b4d-4e8a-9c6f-0a1b2c3d4e5f"


@pytest.mark.parametrize(
    "error_type", [ProviderError, ProviderAuthError, ProviderAPIError, ProviderRateLimitError]
)
def test_openai_account_id_is_redacted(error_type: type[ProviderError]) -> None:
    """The shape Codex passes on from the OpenAI API."""
    error = error_type(f"Codex turn failed: Rate limit reached in organization {_OPENAI_ORG} on TPM")

    assert str(error) == "Codex turn failed: Rate limit reached in organization org-[redacted] on TPM"


@pytest.mark.parametrize("label", ["org: ", "organization (", "organization "])
def test_organization_uuid_is_redacted(label: str) -> None:
    error = ProviderError(f"This request would exceed the rate limit ({label}{_ANTHROPIC_ORG}")

    assert _ANTHROPIC_ORG not in str(error)
    assert f"{label}[redacted]" in str(error)


def test_other_uuids_and_fields_are_kept() -> None:
    """A session or request id is not an account id, and the error's other fields stay."""
    session = "9d1c2b3a-0000-4111-8222-333344445555"
    error = ProviderAPIError(f"session {session} failed", status_code=500)

    assert str(error) == f"session {session} failed"
    assert error.status_code == 500
