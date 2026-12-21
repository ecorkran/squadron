"""Remove account ids from text a provider handed back.

Error text is copied into review files, which are committed, so an account id in it is
published. OpenAI names the organization in the message itself ("... in organization
org-..."); OpenRouter's is ``user_...``; Anthropic gives the organization as a UUID.
"""

from __future__ import annotations

import re

REDACTED = "[redacted]"

_PREFIXED_ID = re.compile(r"\b(user|org|proj)([_-])[A-Za-z0-9]{16,}\b")
_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
# Only a UUID that directly follows the word: session and request ids are not account ids.
_ORGANIZATION_UUID = re.compile(rf"\b(org(?:anization)?\W{{1,3}}){_UUID}\b", re.IGNORECASE)


def redact_account_ids(text: str) -> str:
    """*text* with each account id replaced by a placeholder, its label kept."""
    text = _PREFIXED_ID.sub(rf"\1\2{REDACTED}", text)
    return _ORGANIZATION_UUID.sub(rf"\1{REDACTED}", text)
