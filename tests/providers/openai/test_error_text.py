"""A failed call's error text carries the provider's message, not its response body."""

from __future__ import annotations

import logging

import httpx
import openai
import pytest

from squadron.core.models import Message, MessageType
from squadron.providers.errors import ProviderAPIError
from squadron.providers.openai.agent import OpenAICompatibleAgent
from squadron.providers.openai.error_text import describe_error

_USER_ID = "user_2abcDEF0123456789abcdefXYZ"
_MESSAGE = "This request requires more credits, or fewer max_tokens."
# The shape OpenRouter returned for the 402 in slice 954's code reviews.
_OPENROUTER_402 = {
    "error": {
        "message": _MESSAGE,
        "code": 402,
        "metadata": {
            "limit_source": "openrouter_credits",
            "provider_name": None,
            "previous_errors": [{"code": 402, "message": _MESSAGE}],
        },
    },
    "user_id": _USER_ID,
}


def _client(response: httpx.Response) -> openai.AsyncOpenAI:
    transport = httpx.MockTransport(lambda _: response)
    return openai.AsyncOpenAI(
        api_key="test", max_retries=0, http_client=httpx.AsyncClient(transport=transport)
    )


async def _failure(response: httpx.Response) -> ProviderAPIError:
    """The error the agent raises when the API answers *response*, through the real SDK."""
    agent = OpenAICompatibleAgent("t", _client(response), "m", None)
    message = Message(sender="u", recipients=["t"], content="hi", message_type=MessageType.chat)
    with pytest.raises(ProviderAPIError) as exc_info:
        async for _ in agent.handle_message(message):
            pass
    return exc_info.value


@pytest.mark.asyncio
async def test_openrouter_402_keeps_the_message_and_drops_the_body(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.WARNING):
        error = await _failure(httpx.Response(402, json=_OPENROUTER_402))

    assert str(error) == f"Error code: 402 - {_MESSAGE}"
    assert error.status_code == 402
    assert "openrouter_credits" in caplog.text  # the log keeps what the error text leaves out
    assert _USER_ID not in caplog.text


@pytest.mark.asyncio
async def test_body_without_a_message_is_not_quoted() -> None:
    error = await _failure(httpx.Response(502, text=f"<html>bad gateway {_USER_ID}</html>"))

    assert str(error) == "Error code: 502 - no message in the response; see the log"


@pytest.mark.asyncio
async def test_null_error_field_does_not_let_the_response_through(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The SDK sets ``body`` to None here, while its text still holds the whole response."""
    body = {"error": None, "metadata": "private", "user_id": _USER_ID}
    with caplog.at_level(logging.WARNING):
        error = await _failure(httpx.Response(502, json=body))

    assert str(error) == "Error code: 502 - no message in the response; see the log"
    assert "private" in caplog.text
    assert _USER_ID not in caplog.text


@pytest.mark.parametrize("account_id", [_USER_ID, "org-AbCdEf0123456789AbCdEf01"])
def test_account_id_inside_the_message_is_redacted(account_id: str) -> None:
    text = describe_error(RuntimeError(f"Rate limit reached in organization {account_id} on TPM"))

    assert account_id not in text
    assert "[redacted] on TPM" in text
