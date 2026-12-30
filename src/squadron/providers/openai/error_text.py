"""What a failed call's error says to callers: the provider's message, never its raw body.

The openai SDK before 3.0 puts the whole response body in ``str(exc)``, and OpenRouter's body
carries the account's ``user_id``. Callers copy a ProviderError's text into review files, which are
committed, so the body goes to the log and only the message goes on.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import cast

import openai

from squadron.logging import get_logger
from squadron.providers.redaction import redact_account_ids

_log = get_logger("squadron.providers.openai.error_text")


def _provider_message(body: object) -> str | None:
    """The ``message`` of an error body, or None when the body has none."""
    if not isinstance(body, Mapping):
        return None
    message = cast("Mapping[str, object]", body).get("message")
    return message.strip() or None if isinstance(message, str) else None


def _response_text(exc: openai.APIStatusError) -> str:
    """The response as the server sent it; the error's own text when it was never read."""
    try:
        return exc.response.text
    # ResponseNotRead: a closed response has no text to log. It is a RuntimeError both in httpx
    # and in httpx2, which openai 3 uses.
    except RuntimeError:
        return str(exc)


def describe_error(exc: BaseException) -> str:
    """The error's message without the response body or account ids.

    An error with no text gives its type name (raw httpx errors often have none).
    """
    raw = str(exc) or f"{type(exc).__name__} (no error text)"
    text = redact_account_ids(raw)
    # Not conditional on exc.body: the SDK sets it to None for ``"error": null``, and before 3.0
    # still quotes the whole response in its text.
    if isinstance(exc, openai.APIStatusError):
        response = redact_account_ids(_response_text(exc))
        _log.warning("provider error response (status %d): %s", exc.status_code, response)
        message = _provider_message(exc.body) or "no message in the response; see the log"
        text = f"Error code: {exc.status_code} - {message}"
    return redact_account_ids(text)
