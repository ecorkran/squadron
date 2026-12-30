"""Shared scaffolding for the ``sq review pr --post`` CLI tests (384, 387).

The fixtures that use these (``hosts_file``, ``patched_host``, ``fake_result``) live in
``tests/cli/conftest.py``; this module holds the plain helpers and scripted-call builders
the post tests need, as ``pr_create_support`` does for ``sq pr create``.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from squadron.codehost.models import PullRequestRecord
from squadron.core.process_runner import ProcessResult
from squadron.review.models import ReviewResult, Verdict
from squadron.review.pr_comment import marker_for
from tests.codehost.fake_runner import FakeProcessRunner

GITHUB = "github.com"
_FIXTURES = Path(__file__).parent.parent / "codehost" / "fixtures" / "gh"

BASE_SHA = "4edf5f1709489da9494906b2178e27dea6a9ae10"
HEAD_SHA = "b67cf55495f01bc2da843d8f96c767a11770e330"
MERGE_BASE = "1111111111111111111111111111111111111111"

PARITY_BASE = ["review", "pr", "83", "--no-tools", "--no-save"]

Script = list[tuple[list[str], ProcessResult | Exception]]

#: The record the scripted PR #83 resolves to, at ``HEAD_SHA``.
RECORD = PullRequestRecord(
    host=GITHUB,
    owner="ecorkran",
    repository="squadron",
    number=83,
    base_ref="main",
    head_ref="feature",
    head_sha=HEAD_SHA,
    url=f"https://{GITHUB}/ecorkran/squadron/pull/83",
)

#: The exact marker the post step builds for PR #83 — comment fixtures must quote this,
#: not an invented placeholder, or discovery never matches.
MARKER = marker_for(RECORD)


def fixture(name: str) -> str:
    return (_FIXTURES / name).read_text(encoding="utf-8")


def ok(stdout: str = "") -> ProcessResult:
    return ProcessResult(argv=(), returncode=0, stdout=stdout, stderr="")


def fail(returncode: int, stdout: str = "", stderr: str = "") -> ProcessResult:
    return ProcessResult(argv=(), returncode=returncode, stdout=stdout, stderr=stderr)


def resolve_script() -> Script:
    """Target resolution + fetch + discussion lookup, as one ``sq review pr`` run makes."""
    return [
        (["git", "remote"], ok("origin\n")),
        (["git", "remote", "get-url"], ok(f"https://{GITHUB}/ecorkran/squadron.git\n")),
        (["gh", "api", "graphql"], ok(fixture("pr83-resolve.json"))),
        (["git", "fetch"], ok()),
        (["git", "rev-parse", "--verify"], ok(BASE_SHA)),
        (["git", "rev-parse", "--verify"], ok(HEAD_SHA)),
        (["git", "merge-base"], ok(MERGE_BASE)),
        (["git", "diff", "--name-only"], ok("src/a.py\n")),
        (["gh", "api", "graphql"], ok(fixture("pr83-reviewthreads.json"))),
    ]


def pr_resolve_payload(head_sha: str = HEAD_SHA, *, author: str | None = "mikemikimike") -> str:
    """A minimal GraphQL PR node; the operator is ``ecorkran``. No *author*: a deleted account."""
    return json.dumps(
        {
            "data": {
                "repository": {
                    "pullRequest": {
                        "number": 83,
                        "title": "t",
                        "body": "b",
                        "state": "OPEN",
                        "author": None if author is None else {"login": author},
                        "url": f"https://{GITHUB}/ecorkran/squadron/pull/83",
                        "baseRefName": "main",
                        "headRefName": "feature",
                        "baseRefOid": BASE_SHA,
                        "headRefOid": head_sha,
                        "isCrossRepository": True,
                        "headRepository": {"nameWithOwner": "mikemikimike/squadron"},
                        "closingIssuesReferences": {"nodes": []},
                    }
                }
            }
        }
    )


def comments_page(*comments: dict[str, object]) -> str:
    return json.dumps(list(comments))


def comment(comment_id: int, login: str, body: str, created_at: str) -> dict[str, object]:
    return {
        "id": comment_id,
        "user": {"login": login},
        "body": body,
        "created_at": created_at,
        "html_url": f"https://example/{comment_id}",
    }


def comment_from_deleted_account(comment_id: int, body: str, created_at: str) -> dict[str, object]:
    """A comment whose author account no longer exists: no ``user`` object at all."""
    return {
        "id": comment_id,
        "user": None,
        "body": body,
        "created_at": created_at,
        "html_url": f"https://example/{comment_id}",
    }


def post_result(payload: dict[str, object]) -> str:
    return json.dumps(payload)


def arm(
    patched_host: dict[str, object], *script_tail: tuple[list[str], ProcessResult | Exception]
) -> None:
    holder = patched_host["script_holder"]
    holder["script"] = resolve_script() + list(script_tail)  # type: ignore[index]


def runner_of(patched_host: dict[str, object]) -> FakeProcessRunner:
    runner = patched_host["runner"]
    assert isinstance(runner, FakeProcessRunner)
    return runner


def stub_review_result(**overrides: object) -> ReviewResult:
    """The minimal real ``ReviewResult`` the post path reads (verdict, model, findings)."""
    fields: dict[str, object] = {
        "verdict": Verdict.PASS,
        "findings": [],
        "raw_output": "ok",
        "template_name": "code",
        "input_files": {"input": "pr"},
        "timestamp": datetime(2026, 4, 1, 12, 0, 0),
        "model": "z-ai/glm-5.3",
    }
    fields.update(overrides)
    return ReviewResult(**fields)  # type: ignore[arg-type]
