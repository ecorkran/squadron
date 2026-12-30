"""Turning ``gh`` responses into typed records.

Split out of ``github_cli.py``: shaping a response is a different job from
issuing one, and it changes when GitHub's payloads change rather than when the
transport does. Nothing here runs a process.

A field that should be present and is not is ``gh`` drift, reported as
``HostResponseMalformedError`` rather than escaping as a ``KeyError`` or a
``ValueError`` from the middle of a parse.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any, cast

from squadron.codehost.errors import HostResponseMalformedError
from squadron.codehost.models import (
    IssueComment,
    IssueSnapshot,
    PullRequestRecord,
    PullRequestState,
    RepositoryLocator,
    ResolvedPullRequest,
    ReviewDiscussion,
)


def dig(payload: Mapping[str, Any], path: Sequence[str]) -> Any:
    """Walk a nested mapping, returning ``None`` at the first missing step."""
    current: Mapping[str, Any] = payload
    for key in path:
        value: Any = current.get(key)
        if isinstance(value, dict):
            current = cast(Mapping[str, Any], value)
            continue
        # A leaf, or a missing key: either way the walk ends here. Remaining
        # path segments mean the caller asked for something absent.
        return value if key == path[-1] else None
    return current


def dig_list(payload: Mapping[str, Any], path: Sequence[str]) -> list[dict[str, Any]]:
    """Walk to a list of objects, treating anything else as absent."""
    found = dig(payload, path)
    if not isinstance(found, list):
        return []
    items = cast(list[Any], found)
    return [item for item in items if isinstance(item, dict)]


def require(payload: Mapping[str, Any], key: str, argv: Sequence[str]) -> Any:
    """Read a field that must be present."""
    if key not in payload or payload[key] is None:
        raise HostResponseMalformedError(tuple(argv), f"missing field {key!r}")
    return payload[key]


#: GraphQL's type for an app as an author, and the suffix REST and ``viewer`` give its login.
_BOT_TYPENAME = "Bot"
_BOT_LOGIN_SUFFIX = "[bot]"


def author_login(node: Mapping[str, Any]) -> str:
    """The login of a GraphQL node's author, or empty when the account was deleted.

    GraphQL names an app's author ``name``; REST and ``viewer`` name it ``name[bot]``. An
    app gets the suffix here, so one login compares equal wherever it was read (#459).
    """
    login = _nested_str(node, "author", "login")
    if not login or _nested_str(node, "author", "__typename") != _BOT_TYPENAME:
        return login
    return login if login.endswith(_BOT_LOGIN_SUFFIX) else f"{login}{_BOT_LOGIN_SUFFIX}"


def require_str(payload: Mapping[str, Any], key: str, argv: Sequence[str]) -> str:
    """Read a required field as text."""
    return str(require(payload, key, argv))


def require_int(payload: Mapping[str, Any], key: str, argv: Sequence[str]) -> int:
    """Read a required field as an integer.

    A field that should be numeric and is not is drift, not a ``ValueError``
    escaping from the middle of a parse.
    """
    value = require(payload, key, argv)
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise HostResponseMalformedError(
            tuple(argv), f"field {key!r} is not an integer: {value!r}"
        ) from exc


#: Shown for a comment whose author account was deleted (GraphQL gives a null author).
DELETED_AUTHOR_LOGIN = "[deleted account]"


def _nested_str(node: Mapping[str, Any], key: str, inner: str) -> str:
    """Read ``node[key][inner]`` as text, tolerating either being absent."""
    value = node.get(key)
    if not isinstance(value, dict):
        return ""
    return str(cast(Mapping[str, Any], value).get(inner, ""))


def to_resolved(node: Mapping[str, Any], locator: RepositoryLocator) -> ResolvedPullRequest:
    """Build a resolved pull request from a GraphQL node."""
    argv = ("gh", "graphql")
    record = PullRequestRecord(
        host=locator.host,
        owner=locator.owner,
        repository=locator.repository,
        number=require_int(node, "number", argv),
        base_ref=require_str(node, "baseRefName", argv),
        head_ref=require_str(node, "headRefName", argv),
        head_sha=require_str(node, "headRefOid", argv),
        url=require_str(node, "url", argv),
    )

    raw_state = require_str(node, "state", argv)
    try:
        # GraphQL returns these uppercase; map explicitly rather than trusting
        # a case coincidence to hold.
        state = PullRequestState(raw_state)
    except ValueError as exc:
        raise HostResponseMalformedError(argv, f"unknown state {raw_state!r}") from exc

    linked = dig_list(node, ("closingIssuesReferences", "nodes"))
    return ResolvedPullRequest(
        record=record,
        title=str(node.get("title") or ""),
        body=str(node.get("body") or ""),
        state=state,
        author_login=author_login(node),
        base_sha=require_str(node, "baseRefOid", argv),
        # An answer that does not say is taken for a fork, which is the careful case.
        is_cross_repository=node.get("isCrossRepository") is not False,
        head_repository=_nested_str(node, "headRepository", "nameWithOwner"),
        linked_issue_numbers=tuple(int(item["number"]) for item in linked if "number" in item),
    )


def error_entry_text(entry: object) -> str:
    """The string form of one ``errors[]`` entry of a 422: the one place it is defined.

    A string as it is; an object with a string ``message``, that message; any other
    object (the host's ``{"resource", "code", ...}`` shape), its sorted JSON.
    """
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict):
        mapping = cast(dict[str, Any], entry)
        message = mapping.get("message")
        if isinstance(message, str):
            return message
        return json.dumps(mapping, sort_keys=True)
    return json.dumps(entry, sort_keys=True, default=str)


def to_discussions(threads: Mapping[str, Any]) -> list[ReviewDiscussion]:
    """Extract unresolved threads from one page of review threads."""
    discussions: list[ReviewDiscussion] = []
    for thread in dig_list(threads, ("nodes",)):
        if thread.get("isResolved"):
            continue
        for comment in dig_list(thread, ("comments", "nodes")):
            discussions.append(
                ReviewDiscussion(
                    path=str(comment.get("path") or ""),
                    line=int(comment.get("line") or 0),
                    author_login=author_login(comment),
                    body=str(comment.get("body") or ""),
                    url=str(comment.get("url") or ""),
                )
            )
    return discussions


def to_timestamp(payload: Mapping[str, Any], key: str, argv: Sequence[str]) -> datetime:
    """Read a required ISO-8601 field as a timezone-aware datetime."""
    text = require_str(payload, key, argv)
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise HostResponseMalformedError(
            tuple(argv), f"field {key!r} is not a timestamp: {text!r}"
        ) from exc
    if parsed.tzinfo is None:
        raise HostResponseMalformedError(tuple(argv), f"field {key!r} has no timezone: {text!r}")
    return parsed


def to_optional_timestamp(payload: Mapping[str, Any], key: str, argv: Sequence[str]) -> datetime | None:
    """Read an ISO-8601 field that is ``null`` when the thing was never edited."""
    if payload.get(key) is None:
        return None
    return to_timestamp(payload, key, argv)


#: GitHub's ``authorAssociation`` values for people a repository's owner let in. The
#: others (``CONTRIBUTOR``, ``NONE`` and so on) are open to anyone.
_INSIDER_ASSOCIATIONS = frozenset({"OWNER", "MEMBER", "COLLABORATOR"})


def _by_insider(node: Mapping[str, Any]) -> bool:
    """Whether an insider wrote *node*; a node that does not say counts as an outsider's."""
    return node.get("viewerDidAuthor") is True or node.get("authorAssociation") in _INSIDER_ASSOCIATIONS


def to_issue_comment(node: Mapping[str, Any]) -> IssueComment:
    """Build an issue comment from a GraphQL comment node."""
    argv = ("gh", "graphql")
    return IssueComment(
        # A deleted account's comments carry a null author.
        author_login=author_login(node) or DELETED_AUTHOR_LOGIN,
        by_insider=_by_insider(node),
        body=str(node.get("body") or ""),
        created_at=to_timestamp(node, "createdAt", argv),
        last_edited_at=to_optional_timestamp(node, "lastEditedAt", argv),
    )


def to_issue_snapshot(
    locator: RepositoryLocator,
    issue: Mapping[str, Any],
    comments: Sequence[Mapping[str, Any]],
    renames: Sequence[Mapping[str, Any]],
) -> IssueSnapshot:
    """Build an issue snapshot from the first page's issue node and every page's nodes."""
    argv = ("gh", "graphql")
    return IssueSnapshot(
        locator=locator,
        number=require_int(issue, "number", argv),
        author_login=author_login(issue) or DELETED_AUTHOR_LOGIN,
        by_insider=_by_insider(issue),
        title=require_str(issue, "title", argv),
        body=require_str(issue, "body", argv),
        created_at=to_timestamp(issue, "createdAt", argv),
        last_edited_at=to_optional_timestamp(issue, "lastEditedAt", argv),
        comments=tuple(to_issue_comment(comment) for comment in comments),
        title_renamed_at=tuple(to_timestamp(event, "createdAt", argv) for event in renames),
    )
