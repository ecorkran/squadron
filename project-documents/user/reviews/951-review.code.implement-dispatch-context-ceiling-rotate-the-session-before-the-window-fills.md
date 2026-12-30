---
docType: review
layer: project
reviewType: code
slice: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills
targetKind: slice
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261125
dateUpdated: 20261125
reviewedSha: 8f9afb59d28bf9e5628580bd829408abf3dc4099
reviewedBlob: 309a81f453adb65afbde7b84dbd6f27cd0ef0919
reviewedBlobCurrent: true
parentBlob: 9617671b21caa416b9f4d4a8b8d8aa60bf1a977f
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/context_ceiling.py"
  - "src/squadron/pipeline/context_rotation.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/pipeline/background_shell_guard.py"
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - "pyproject.toml"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/pipeline/head_stamp.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/providers/sdk/api_error.py"
  - "src/squadron/config/manager.py"
searches:
  - "list_files src/squadron/pipeline/context_*.py in /Users/manta/source/repos/manta/squadron"
  - "grep SDKExecutionSession\\(|DispatchTurns\\(|pipeline_hooks\\(|continue_until_finished\\(|ContextGauge\\( in /Users/manta/source/repos/manta/squadron"
  - "grep def apply_reply_contract|def extract|json|fenced|startswith|strip\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch_io.py"
  - "list_files **/claude_agent_sdk/types.py in /Users/manta/source/repos/manta/squadron"
  - "grep message_id|class AssistantMessage|continue_|class HookJSONOutput|stopReason|def get_context_usage|class HookCallback|HookCallback = in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep agent_id|class ContextUsageResponse|rawMaxTokens|totalTokens in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep start_soon|_handle_control_request|_message_send|send_nowait|await self._message_send|hook_callback|tg\\.|create_task in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_internal/query.py"
  - "grep 951 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep def get_open_unit_interval_config|def get_positive_int_config|def get_typed_config in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep HookCallback|AssistantMessage|HookContext in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/__init__.py"
  - "grep def read_head|def record_from_telemetry|def stamp\\b|def stamp\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep line-length|line_length|E501|extend-select|\\[tool\\.ruff in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep FailureKind\\.UNFINISHED_TASKS|FailureKind\\.FIX_REPORT|UNFINISHED_TASKS|\"unfinished_tasks\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep except Exception|except:|except BaseException in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def run_git in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def render_instructions|def gather_cf_params|pipeline_params:|def failing_reconnect_patch|def _user_compaction_dir|def load_compaction_template in /Users/manta/source/repos/manta/squadron"
  - "grep \\{[a-z_]+\\} in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep SLICE_PARAM\\s*=|PHASE_PARAM|\"project\"|\"phase\"|\"slice\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep claude-agent-sdk|claude_agent_sdk in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep AssistantMessageError|synthetic in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep AssistantMessageError|<synthetic>|synthetic in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def get_config\\b|def _load|read_text|tomllib|lru_cache|functools\\.cache|_cache|def get_typed_config|def get_positive_int_config in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
turns: 46
promptTokens: 4693433
cachedTokens: 4325430
cacheWriteTokens: 367955
completionTokens: 137161
durationSeconds: 582.1
costUsd: 0.731074
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Context reader drops requests that have no usage, with no signal"
    location: "src/squadron/pipeline/sdk_turns.py:238-249"
  - id: F002
    severity: concern
    category: correctness
    summary: "A failed restore after compact's reconnect drops the summary capture's spend"
    location: "src/squadron/pipeline/sdk_session.py:668-677"
  - id: F003
    severity: note
    category: correctness
    summary: "A synthetic API-error message would be counted as a request if it carries usage"
    location: "src/squadron/pipeline/sdk_turns.py:238-249"
  - id: F004
    severity: note
    category: other
    summary: "The rotation template is rendered on every session dispatch"
    location: "src/squadron/pipeline/actions/dispatch.py:733-735"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "`pipeline_hooks` signature and docstring differ from the slice design"
    location: "src/squadron/pipeline/background_shell_guard.py:43-48"
  - id: F006
    severity: note
    category: error-handling-observability
    summary: "The \"rotate line is inactive\" warning overstates a transient failure"
    location: "src/squadron/pipeline/context_ceiling.py:192-197"
  - id: F007
    severity: note
    category: architectural-decay
    summary: "File and function size"
    location: "src/squadron/pipeline/context_ceiling.py"
  - id: F008
    severity: note
    category: test-debt
    summary: "Loop tests re-implement the gauge's counting rules, and one test name is misleading"
    location: "tests/pipeline/test_context_rotation_loop.py#FakeSession"
  - id: F009
    severity: note
    category: correctness
    summary: "`dataclasses.replace` used in `_reconnect` without a visible `import dataclasses`"
    location: "src/squadron/pipeline/sdk_session.py#_reconnect"
---

# Review: code — slice 951

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.6989 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0322 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/sdk_session.py:325-326 | Synchronous config file reads inside `async def dispatch` |

## Findings

### [CONCERN] Context reader drops requests that have no usage, with no signal

`observe_context` logs only when `read_context_tokens` reports a malformed field (line 245). A main-agent `AssistantMessage` with no `usage` or no `input_tokens` gives `tokens = None`, and the message is skipped silently (line 248). If the CLI stops sending usage, the gauge never observes anything, so the rotate line, the ceiling, and the warning never fire. The only trace is `requests: 0` in the step's `context` block. The project rules require failure paths to be observable. Suggested fix: warn once per dispatch when a main-agent message has no readable input count, using the same flag as the malformed case. `test_context_tokens_without_usage` covers only the reader, not this behavior in the turn tracker.

Reviewer: haiku-xhigh

### [CONCERN] A failed restore after compact's reconnect drops the summary capture's spend

`compact()` attaches the capture's telemetry only around `_reconnect` (lines 668-674). The restore call `await self.set_model(restore_model)` at line 677 sits outside that `try`. If it fails after a successful reconnect, the `ProviderError` leaves with no telemetry. `CompactAction` then records spend only for `BudgetExhaustedError` (`src/squadron/pipeline/actions/compact.py:105`), so the capture's spend is lost. Slice 951 D10 says the caller records that spend with the failure, and the success criteria require recorded usage to include summary captures. A non-`ProviderError` reconnect failure also escapes `compact()` without telemetry. Suggested fix: cover the restore in the same attach step, and have `CompactAction` record `exc.telemetry` for any `ProviderError` that carries it. No test covers this path; `test_a_rotation_refused_at_the_budget...` covers only the budget case.

Reviewer: haiku-xhigh

### [NOTE] A synthetic API-error message would be counted as a request if it carries usage

`AssistantMessage` has an `error` field (`claude_agent_sdk/types.py:1395`). `providers/sdk/api_error.py` documents that the CLI reports API failures as messages from the `<synthetic>` placeholder model with `error` set. The one-shot path filters these (`providers/sdk/agent.py:233-239`), but the context reader does not. If those messages carry zero usage counts, each one counts as a request and sets `last_tokens = 0` (`context_ceiling.py:165`). That skews `requests` and `mean_tokens`, and it can hide an over-ceiling state from the next pre-check. I did not confirm the usage payload of these messages; the slice doc's baseline count mentions excluding "the synthetic error message", which fits either case. Suggested fix: skip messages with `error is not None` or `model == "<synthetic>"`.

Reviewer: haiku-xhigh

### [NOTE] The rotation template is rendered on every session dispatch

`rotation_instructions` runs before every session dispatch, not only before a rotation. A missing or broken `compact.template` now fails every SDK-session step, including runs that never rotate. That matches D5 and fails early, so it is probably intended. If you want the failure to surface only when a rotation needs the template, move the render into `dispatch_within_ceiling` after the stop check.

Reviewer: haiku-xhigh

### [NOTE] `pipeline_hooks` signature and docstring differ from the slice design

The slice design says `pipeline_hooks(gauge, cwd)`. The code takes a built hook callable instead, and its docstring says this module and the gauge "never import each other". That is inaccurate: `context_ceiling.py:26` imports `BASH_TOOL` from this module. The change avoids the reverse import, not any import. Either correct the docstring or update the design doc.

Reviewer: haiku-xhigh

### [NOTE] The "rotate line is inactive" warning overstates a transient failure

`note_head_unreadable` logs once per session that "the rotate line is inactive". After one unreadable HEAD, the next readable one re-enables the line (`_refresh_head`, lines 246-256; `test_baseline_survives_a_transient_failure` confirms this), and nothing logs the recovery. Suggested wording: "HEAD unreadable in {cwd}; rotate line skipped until it is readable again".

Reviewer: haiku-xhigh

### [NOTE] File and function size

This file is about 330 lines and holds four responsibilities: limits, the gauge, the hook, and the step report. That is past the ~300-line guidance. `DispatchAction._dispatch_via_session` (`src/squadron/pipeline/actions/dispatch.py:664-804`) is about 140 lines. It was already long, and this diff adds to it. Moving `ContextReport` and `stamp_context` into their own module would be the cheapest split.

Reviewer: haiku-xhigh

### [NOTE] Loop tests re-implement the gauge's counting rules, and one test name is misleading

`FakeSession._count` copies the gauge's counting rules (requests, peak, sum, first) instead of calling `ContextGauge.observe`. A change to dedupe or peak semantics would not be caught by the loop tests. Separately, `test_the_first_calls_agents_are_reported_after_a_continuation_with_none` in `tests/pipeline/actions/test_dispatch_context.py` is named for a continuation, but the scenario it runs is a rotation.

Reviewer: haiku-xhigh

### [NOTE] `dataclasses.replace` used in `_reconnect` without a visible `import dataclasses`

The new `_reconnect` body calls `dataclasses.replace(self.base_options, max_budget_usd=remainder)`. The hunk shown only includes `from dataclasses import dataclass, field`, and no `import dataclasses` appears in the changed lines. The module's top-level imports (lines 1–15) are outside the hunk, so I cannot confirm the module name is bound. If it is not, the first budgeted rotation raises `NameError`. A ruff F821 run would catch this quickly.

Reviewer: haiku

### Run Digest

- Response length: 6343 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 46
- Tokens — prompt / cached / cache write / completion / reasoning: 4693433 / 4325430 / 367955 / 137161 / not computed
- Duration: 582.1 s
- Cost: $0.73
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

20261125. Reviewed sha 8f9afb59, verdict CONCERNS.

Acted on:

- Requests with no usage dropped silently: `DispatchTurns.observe_context` logs one WARNING per dispatch when a main-agent message has no readable input token count. Tested in `tests/pipeline/test_context_wiring.py`.
- A failed restore after `compact()`'s reconnect drops the capture's spend: the restore is inside the same `try`, so any `ProviderError` after the capture carries the capture's telemetry, and `CompactAction` records it for any `ProviderError` that carries spend, not only `BudgetExhaustedError`. Tested at both levels. The tasks review raised this and it was left as existing behavior; the fix turned out to be four lines.
- A synthetic API-error message counted as a request: confirmed by the measurement run. `run-20261125-p6-fbf201a3` ended on a login failure, whose error reply has usage of all zeros; the gauge counted it, so the step's `context` block reads 579 requests, `last_tokens: 0` and a mean of 171,111 where the transcripts give 578 and 171,407. `observe_context` now skips a message with `error` set, the typed field `providers/sdk/api_error.py` classifies on. Tested. The design's measurement table and the comment on issue #394 carry the corrected figures.
- `pipeline_hooks` docstring: corrected. This module never imports the gauge's; the gauge's imports `BASH_TOOL` from it.
- "The rotate line is inactive" overstates a transient failure: the WARNING now says the rotate line is skipped until HEAD can be read again. The design's two lines say the same.
- File size: `ContextReport` and `stamp_context` moved to `pipeline/context_report.py`. `context_ceiling.py` is 262 lines.
- Misleading test name: `test_the_first_calls_agents_are_reported_after_a_rotation_with_none`.
- Not gating, synchronous config reads in `async def`: `ContextLimits.from_config` runs through `asyncio.to_thread`.

Not acted on:

- The rotation template rendered on every session dispatch: intended (D5). A missing `compact.template` should fail the step before it spends, not at the first rotation hours in.
- `_dispatch_via_session` at about 140 lines: it was long before this slice, and splitting it is a refactor of the dispatch action, not of this change.
- `FakeSession._count` copies the gauge's counting rules: the fake scripts what a dispatch leaves on the gauge, including a first request that differs from the last, which `observe` cannot produce from one value. The counting rules have their own tests in `tests/pipeline/test_context_ceiling.py`.
- `dataclasses.replace` without `import dataclasses`: the module imports `dataclasses` at line 13, outside the hunk the reviewer saw.
