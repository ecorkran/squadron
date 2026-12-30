"""A ``gh`` that answers for one pull request from the files beside it (slice 484).

Run as a script: its first argument is the directory with ``pull_request.json`` and
``behavior.json``, the rest is the command line of ``gh``. Each call is a line in ``calls``.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path


def operation(arguments: list[str]) -> str:
    """What the call is for, by the names of ``Call`` in ``code_host.py``."""
    joined = " ".join(arguments)
    if "graphql" in arguments:
        if "viewer{" in joined:
            return "user"
        if "reviewThreads" in joined:
            return "discussions"
        return "branch" if "headRefName:$branch" in joined else "resolve"
    if "PATCH" in arguments:
        return "update"
    if "POST" in arguments:
        return "threads" if "/reviews" in joined else "post"
    return "comments"


def main() -> int:
    directory, arguments = Path(sys.argv[1]), sys.argv[2:]
    called = operation(arguments)
    body = sys.stdin.read() if "--input" in arguments else None
    line = json.dumps({"call": called, "pid": os.getpid(), "body": body, "arguments": arguments})
    with (directory / "calls").open("a") as calls:
        calls.write(f"{line}\n")
    behavior = json.loads((directory / "behavior.json").read_text()).get(called, "answer")
    if behavior == "hang":
        time.sleep(600)
    if behavior == "unauthenticated":
        print("To get started with GitHub CLI, please run:  gh auth login", file=sys.stderr)
        return 4
    if behavior == "refuse":
        print(json.dumps({"message": "Validation Failed", "status": "422"}))
        return 1
    if behavior == "not_found":
        print(json.dumps({"data": None, "errors": [{"type": "NOT_FOUND", "message": "no such one"}]}))
        return 1
    if behavior == "unreachable":
        print("error connecting to github.com", file=sys.stderr)
        return 1
    pull_request = json.loads((directory / "pull_request.json").read_text())
    if called == "branch" and f"branch={pull_request['headRefName']}" not in arguments:
        print(json.dumps({"data": {"repository": {"pullRequests": {"nodes": []}}}}))
        return 0
    print(json.dumps(response(called, body, pull_request)))
    return 0


def response(called: str, body: str | None, pull_request: dict[str, object]) -> object:
    comment = {"id": 1, "user": {"login": "me"}, "html_url": f"{pull_request['url']}#comment-1"}
    found: dict[str, object] = {"pullRequest": pull_request}
    if called == "discussions":
        found = {"pullRequest": {"reviewThreads": {"nodes": [], "pageInfo": {"hasNextPage": False}}}}
    elif called == "branch":
        found = {"pullRequests": {"nodes": [{"number": pull_request["number"]}]}}
    elif called == "user":
        return {"data": {"viewer": {"login": "me"}}}
    elif called == "comments":
        return []
    elif called == "threads":
        return {"id": 2, "html_url": f"{pull_request['url']}#review-2"}
    elif called in ("post", "update"):
        return comment | {"body": json.loads(body or "{}").get("body")}
    return {"data": {"repository": found}}


if __name__ == "__main__":
    sys.exit(main())
