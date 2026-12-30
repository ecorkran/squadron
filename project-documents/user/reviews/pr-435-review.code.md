---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 435
  url: https://github.com/ecorkran/squadron/pull/435
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/435
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 7fe0765d8cd14e91c78ec88ad063307df7f9d8a1
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/src/squadron/providers/openai/error_text.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/tests/providers/openai/test_error_text.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/src/squadron/providers/redaction.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/.github/workflows/ci.yml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/pyproject.toml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/src/squadron/providers/openai/agent.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/src/squadron/providers/openai/provider.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/tests/providers/openai/test_usage_loop.py"
  - "/Users/manta/.cache/uv/archive-v0/FFJzPK8aWlszqkZh/openai/_streaming.py"
  - "/Users/manta/.cache/uv/archive-v0/FFJzPK8aWlszqkZh/openai/_httpx2.py"
  - "/Users/manta/.cache/uv/archive-v0/FFJzPK8aWlszqkZh/openai/_base_client.py"
searches:
  - "list_files .github/workflows/* in ."
  - "grep locked_versions|newest-libraries|recorded_version in ."
  - "grep describe_error|redact_account_ids in ."
  - "grep ^name = \"(openai|httpx|httpx2|claude-agent-sdk|mcp|typer)\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/uv.lock"
  - "list_files .venv/lib/python*/site-packages/{openai,httpx,httpx2}*/**/{_exceptions.py,_models.py} in ."
  - "grep httpx2|http_client|AsyncOpenAI\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304"
  - "grep httpx\\.(ReadTimeout|ReadError|RemoteProtocolError|ConnectError|TimeoutException|TransportError|HTTPError|HTTPStatusError|RequestError) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304"
  - "grep name = \"openai\"[\\s\\S]{0,900} in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/uv.lock"
  - "list_files **/site-packages/openai/_exceptions.py in /Users/manta/.cache/uv"
  - "list_files **/openai/_exceptions.py in /Users/manta/.cache/uv"
  - "list_files **/openai-3*.dist-info/METADATA in /Users/manta/.cache/uv"
  - "grep ^Requires-Dist: (httpx|httpx2) in /Users/manta/.cache/uv/archive-v0/FFJzPK8aWlszqkZh/openai-3.76.1.dist-info/METADATA"
  - "grep httpx2?\\b in /Users/manta/.cache/uv/archive-v0/FFJzPK8aWlszqkZh/openai/_streaming.py"
  - "grep httpx2|TransportError|TimeoutException|legacy|http_client in /Users/manta/.cache/uv/archive-v0/FFJzPK8aWlszqkZh/openai/_base_client.py"
  - "grep httpx in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-435-a3b79304/src/squadron/providers/openai"
  - "grep class (StreamError|ResponseNotRead|StreamClosed)\\b in /Users/manta/.cache/uv"
turns: 28
promptTokens: 339693
cachedTokens: 282269
cacheWriteTokens: 57408
completionTokens: 10757
durationSeconds: 77.0
costUsd: 0.365821
squadronVersion: 0.26.4
findings:
  - id: F001
    severity: note
    category: documentation-drift
    summary: "Some statements about the SDK are still true only before `openai` 3"
    location: "tests/providers/openai/test_error_text.py:74"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "The new CI job repeats the setup steps of `test`"
    location: ".github/workflows/ci.yml:45-62"
  - id: F003
    severity: pass
    category: security-hygiene
    summary: "The log keeps the response body, with account ids removed"
    location: "src/squadron/providers/openai/error_text.py:48-52"
---

# Review: code — PR #435

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3658 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/squadron/providers/openai/error_text.py:31-36 | The unread-response fallback is untested, and its log line doesn't say the body is missing |

## Findings

### [NOTE] Some statements about the SDK are still true only before `openai` 3

The PR added "before 3.0" to the comments in `error_text.py`, but two other places were not updated:
- `tests/providers/openai/test_error_text.py:74` says the error text "still holds the whole response". With `openai` 3 it does not.
- `src/squadron/providers/openai/agent.py:341-342` says the SDK does not wrap errors raised while iterating a stream. `openai` 3.76.1 does: `AsyncStream._iter_events` turns them into `APITimeoutError` or `APIConnectionError`.

Production behaviour is still handled, because `agent.py:333-336` catches both wrapped types. However, the mid-stream tests in `tests/providers/openai/test_usage_loop.py:325-374` raise raw `httpx` errors from a mocked stream. In the `newest-libraries` job they therefore exercise a path that 3.76.1 does not take, and would not detect a change in how it wraps stream errors.

Reviewer: sonnet-high

### [NOTE] The new CI job repeats the setup steps of `test`

Checkout, the `main` ref fetch, Node, Context Forge, `cf init` and uv setup are copied from the `test` job. A change to the test environment now has to be made in both places. A composite action, or a matrix dimension for locked versus newest libraries with the lint and type steps made conditional, would keep it in one place.

Reviewer: sonnet-high

### [PASS] The log keeps the response body, with account ids removed

The body passes through `redact_account_ids` before it is logged, and the caller still gets only the status and provider message. The updated null-`error` test checks both that the body reaches the log and that the user id does not. The comment that `ResponseNotRead` is a `RuntimeError` also holds for `httpx2`.

Reviewer: sonnet-high

### Run Digest

- Response length: 2318 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 28
- Tokens — prompt / cached / cache write / completion / reasoning: 339693 / 282269 / 57408 / 10757 / not computed
- Duration: 77.0 s
- Cost: $0.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
