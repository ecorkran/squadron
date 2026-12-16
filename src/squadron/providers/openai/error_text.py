"""What a failed call's error says to callers: the provider's message, never its raw body.

The openai SDK puts the whole response body in ``str(exc)``, and OpenRouter's body carries the
account's ``user_id``. Callers copy a ProviderError's text into review files, which are committed,
so the body goes to the log and only the message goes on.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import cast

import openai

from squadron.logging import get_logger

_log = get_logger("squadron.providers.openai.error_text")

# OpenAI names the organization inside the message text itself ("... in organization org-...").
_ACCOUNT_ID = re.compile(r"\b(user|org|proj)([_-])[A-Za-z0-9]{16,}\b")


def _provider_message(body: object) -> str | None:
    """The ``message`` of an error body, or None when the body has none."""
    if not isinstance(body, Mapping):
        return None
    message = cast("Mapping[str, object]", body).get("message")
    return message.strip() or None if isinstance(message, str) else None


def describe_error(exc: BaseException) -> str:
    """The error's message without the response body or account ids.

    An error with no text gives its type name (raw httpx errors often have none).
    """
    raw = str(exc) or f"{type(exc).__name__} (no error text)"
    text = _ACCOUNT_ID.sub(r"\1\2[redacted]", raw)
    # Not conditional on exc.body: the SDK sets it to None for ``"error": null`` and still quotes
    # the whole response in its text.
    if isinstance(exc, openai.APIStatusError):
        _log.warning("provider error response (status %d): %s", exc.status_code, text)
        message = _provider_message(exc.body) or "no message in the response; see the log"
        text = f"Error code: {exc.status_code} - {message}"
    return _ACCOUNT_ID.sub(r"\1\2[redacted]", text)
