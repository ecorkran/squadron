---
docType: review
layer: project
reviewType: tasks
slice: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261124
dateUpdated: 20261124
reviewedSha: 021b9d44928a63fca1efe20fb159250d1bcbd2f8
reviewedBlob: 19239bb09ce5cd565b47839768aa659b1674d3aa
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 76
injected:
  - key: input
    path: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 34135
    sha256: e29ba75326486ec838847bda9c8840ff76518d3ce3a235bb66d6817af0e482d7
    whole: true
  - key: against
    path: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 40967
    sha256: f8ffbe5acc017cafd9e816eb3afc179fedc4c28ad5dc811092f9cf992605c19f
    whole: true
filesRead:
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/providers/errors.py"
  - "scripts/probes/context_ceiling.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/pipeline/background_shell_guard.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/pipeline/summary_render.py"
  - "src/squadron/pipeline/compaction_templates.py"
  - "src/squadron/replay/outcome.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "tests/pipeline/conftest.py"
  - "tests/cli/commands/test_run_pipeline_sdk.py"
  - "tests/pipeline/test_sdk_wiring.py"
  - "src/squadron/config/keys.py"
  - "tests/load/test_sdk_budget_bound.py"
  - "tests/benchmark/test_test_first.py"
  - "tests/benchmark/test_replay_outcome.py"
  - ".github/workflows/ci.yml"
  - "tests/pipeline/test_sdk_budget.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run.py"
searches:
  - "grep claude-agent-sdk in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep ^(class |def |    def |    async def |@dataclass|    [a-z_]+: .*=|    [a-z_]+: [A-Za-z\\[\\] |.]+$) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep spec=SDKExecutionSession|SDKExecutionSession\\( in /Users/manta/source/repos/manta/squadron"
  - "grep compact\\.instructions|compact\\.template|get_open_unit_interval_config|def get_positive_int_config|def get_typed_config|background_idle_timeout_s|pipeline_hooks\\(|def read_head|resolve_template_instructions|def gather_cf_params|def load_compaction_template|def render_instructions|keep_section in /Users/manta/source/repos/manta/squadron/src"
  - "grep CONTEXT_CEILING|COST_CAP|_CLASS_OF_KIND|class FailureClass|cost_cap_stamp|context_ceiling in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^(async )?def |^class |continue_until_finished|_finish_implementation|_provider_failure|cost_cap_stamp|context_|set_model|capture_summary|\\.compact\\(|_reconnect|BudgetExhausted|ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^(async )?def |^class |continue_until_finished|_finish_implementation|dispatch|session|ProviderError|BudgetExhausted in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/implement_progress.py"
  - "grep _with_reply_contract|def _check_cli_error|def _stamped|ActionResult\\(|BudgetExhausted|cost_cap_stamp|_reconnect|capture_summary|seed_context|except in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/summary.py"
  - "grep _emit_rotate|capture_summary|seed_context|compact\\(|_reconnect|BudgetExhausted|except |def _emit_rotate in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/emit.py"
  - "grep async def _with_reply_contract|def _check_cli_error|def _stamped|def _unfinished_failure|def _resolve_prompt|def _dispatch_via_session|async def _dispatch\\b|async def _dispatch\\(|self\\._dispatch_via_session|def stamp_effort_sent|^from|^import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep def apply_reply_contract|ActionResult\\(|metadata in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/reply_contract.py"
  - "grep def apply_reply_contract in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ScriptedClient|def scripted_session|def _make_client|def _make_options|class _BudgetedClient|_BudgetedClient\\(|ScriptedClient|get_context_usage|def ToolCall|class ToolCall|hooks in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ClaudeSDKClient|sdk_session\\.ClaudeSDKClient|open_pipeline_session in /Users/manta/source/repos/manta/squadron/tests"
  - "grep new = |new=AsyncMock|= AsyncMock\\(\\)|= MagicMock\\(\\)|_make_client\\(\\)|def _make_client in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_sdk_session.py"
  - "grep \"--validate\"|\"--model\"|\"--verbose\"|\"-v\"|def run\\(|\"P6\"|P56|P456 in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep Pipeline run config keys|Unreleased|pipeline\\.background_idle_timeout_s|pipeline\\.foreground_idle_timeout_s in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/data/compaction/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files **/P{6,56,456}*.yaml in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep name = \"claude-agent-sdk\" in /Users/manta/source/repos/manta/squadron/uv.lock"
  - "list_files .venv/lib/python3*/site-packages/claude_agent_sdk/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def get_context_usage|message_id|class ContextUsageResponse|rawMaxTokens|class AssistantMessage|usage: dict|parent_tool_use_id: str \\| None|class HookMatcher|continue_|stopReason in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep DispatchTurns\\(|continue_until_finished\\(|_finish_implementation\\(|capture_summary\\(|input_tokens|cache_read_input_tokens|cache_creation_input_tokens in /Users/manta/source/repos/manta/squadron"
  - "grep tests/load|pytest.*load|-m load|load_test|tests/load in /Users/manta/source/repos/manta/squadron"
  - "grep COST_CAP|cost_cap in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "list_files .github/workflows/*.y*ml in /Users/manta/source/repos/manta/squadron"
  - "grep FailureKind\\)|in FailureKind|list\\(FailureKind|set\\(FailureKind|len\\(CONFIG_KEYS|CONFIG_KEYS\\)|_CLASS_OF_KIND in /Users/manta/source/repos/manta/squadron"
  - "grep len\\(|== \\d+|sorted\\(|keys\\(\\)|count in /Users/manta/source/repos/manta/squadron/tests/config/test_keys.py"
  - "grep import.*FailureKind|from squadron.*import.*FailureKind in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_test_first.py"
  - "grep def sdk_text|def sdk_result|usage=|AssistantMessage\\(|message_id in /Users/manta/source/repos/manta/squadron/tests/pipeline/conftest.py"
  - "grep FailureKind in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_test_first.py"
  - "grep def apply_reply_contract|ActionResult\\(|dataclasses\\.replace|metadata= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch_io.py"
  - "grep dispatch\\.assert_|session\\.dispatch\\.assert_|dispatch\\.assert_awaited|capture_summary\\.assert_|continue_until_finished|_finish_implementation in /Users/manta/source/repos/manta/squadron/tests"
  - "grep FailureKind\\.TOOL_ISOLATION|FailureClass\\.USAGE_LIMIT|\"tool_isolation\"|usage_limit\" in /Users/manta/source/repos/manta/squadron"
  - "grep metadata == \\{|\\.metadata\\)\\.to_equal|== expected_metadata|max_budget_usd|base_options ==|options == |call_args.*options in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep def remaining_budget|def open_pipeline_session|open_pipeline_session\\(|max_budget_usd= in /Users/manta/source/repos/manta/squadron/src"
  - "grep ContextUsageResponse in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/__init__.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep \\[tool\\.pyright\\]|include|exclude|\\[tool\\.ruff[^\\]]*\\]|src = |extend-exclude|^\\s*\"scripts in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "list_files project-documents/user/slices/947-*.md in /Users/manta/source/repos/manta/squadron"
  - "grep \"completed_steps\"|\"action_results\"|/ \"runs\"|\"runs\"\\)|\\.config.*squadron.*runs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep completed_steps|action_results in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep raise Exception\\(|Control request timeout|def connect\\(|initialize in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_internal/query.py"
  - "grep async def connect|await self._query.initialize|_query.start|raise |except  in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "grep TimeoutError|timed out|timeout|Exception\\(f?\"Control|raise Exception in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_internal/query.py"
sectionsInDocument: 33
sectionsCovered: 33
effort: xhigh
turns: 77
promptTokens: 5413919
cachedTokens: 5138091
cacheWriteTokens: 275766
completionTokens: 172687
durationSeconds: 971.5
costUsd: 0.828032
costBasis: provider
runId: run-20261124-p5-ef00113d
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: error-handling
    summary: "Task 21 maps only ClaudeSDKError from seed_context; a reconnect timeout escapes the rotation loop"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:279"
  - id: F002
    severity: concern
    category: existing-code
    summary: "Task 15 says the query path zeroes all three background counters; it zeroes two"
    location: "src/squadron/pipeline/sdk_session.py:280-289"
  - id: F003
    severity: concern
    category: sequencing
    summary: "The Task 16 commit marker lands a live ceiling stop that nothing consumes"
    location: "src/squadron/pipeline/actions/dispatch.py:724-725"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Task 2 leaves a present but non-int input_tokens unspecified, so messages drop silently"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:60"
  - id: F005
    severity: concern
    category: error-handling
    summary: "The hook returns `{}` silently on malformed input, which can disable the commit path without a log"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:153"
  - id: F006
    severity: concern
    category: observability
    summary: "The HEAD-unreadable WARNING fires only from a Bash call, so a dispatch with no Bash call logs nothing"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:140"
  - id: F007
    severity: concern
    category: budget
    summary: "compact() attaches the capture's spend only to a ProviderError from _reconnect; other failures drop it"
    location: "src/squadron/pipeline/sdk_session.py:614-617"
  - id: F008
    severity: concern
    category: tests
    summary: "D10's multi-connection budget has no load-tier coverage; Task 18 only re-runs the single-connection test"
    location: "tests/load/test_sdk_budget_bound.py:41"
  - id: F009
    severity: concern
    category: conventions
    summary: "Threshold comparisons are written inline instead of on the gauge"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:203"
  - id: F010
    severity: concern
    category: sizing
    summary: "Task 13 is too large for one task"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:180"
  - id: F011
    severity: concern
    category: sizing
    summary: "Task 21 bundles the accumulator, charge and loop in one Effort 4 task"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:269"
  - id: F012
    severity: concern
    category: conventions
    summary: "sdk_session.py and dispatch.py are already past the ~300-line guideline, and the plan grows both"
    location: "src/squadron/pipeline/sdk_session.py"
  - id: F013
    severity: note
    category: spec-consistency
    summary: "The pipeline_hooks signature deviates from the design, which still asks for the old one"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:385"
  - id: F014
    severity: note
    category: spec-consistency
    summary: "The design's observe() signature lacks enforce, which the plan adds"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:97"
  - id: F015
    severity: note
    category: sequencing
    summary: "Task 12 refers to context_gauge before Task 13 introduces it"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:173"
  - id: F016
    severity: note
    category: tests
    summary: "No test checks the messages the design names for the key and window errors"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:218"
  - id: F017
    severity: note
    category: tests
    summary: "Design Data Flow step 6 (flags held through a follow-up turn) has no test"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:137"
  - id: F018
    severity: note
    category: spec-consistency
    summary: "Subagent commits never trigger the rotate line, and the plan codifies this"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:152"
  - id: F019
    severity: note
    category: tests
    summary: "Task 20's user-template test must redirect HOME"
    location: "src/squadron/pipeline/compaction_templates.py:21-22"
  - id: F020
    severity: note
    category: tests
    summary: "Task 28's baseline excludes the synthetic error message, but the gauge has no matching rule"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:357"
  - id: F021
    severity: note
    category: conventions
    summary: "read_context_window has no type in Task 2, and src is checked in pyright strict mode"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:62"
  - id: F022
    severity: note
    category: conventions
    summary: "The Context Summary says each task cites a decision or section; four tasks do not"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:36"
---

# Review: tasks — slice 951

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Task 21 maps only ClaudeSDKError from seed_context; a reconnect timeout escapes the rotation loop

Task 21 step 12 says "A `ClaudeSDKError` from `seed_context` is re-raised as `ProviderError` with the spend so far." `seed_context` calls `_reconnect`, which awaits `connect()`. `connect()` awaits `initialize()` (`.venv/.../claude_agent_sdk/client.py:243-244`). On timeout, `_send_control_request` raises a bare `Exception("Control request timeout: ...")` (`query.py:777-780`, reached from `query.py:367-369`). `_reconnect` re-raises it unchanged (`src/squadron/pipeline/sdk_session.py:657-662`). The loop does not catch it, so `charge` never runs. `_dispatch_via_session` catches only `ProviderError` (`src/squadron/pipeline/actions/dispatch.py:726`). The exception reaches `DispatchAction.execute`'s generic handler (`dispatch.py:521-529`), so the step has no `context` block, no spend and no `failure_kind`. Design success criterion line 366 requires a provider failure carrying the block and spend for a reconnect that fails during a rotation. `set_model` already handles this SDK behavior with a bare-`Exception` catch and a comment (`sdk_session.py:241-246`). Fix: in Task 21, catch `Exception` (`# noqa: BLE001`, with the SDK comment), log with `logger.exception`, and raise `ProviderError` carrying the spend.

### [CONCERN] Task 15 says the query path zeroes all three background counters; it zeroes two

Task 15 step 2 says the pre-check zeros "the three background counters as the query path does." Design Data Flow line 156 says the same of `session.dispatch`. The code zeroes only `background_tasks_stopped` and `background_shells_running` before the query (lines 280-281). `background_tasks_waited` is assigned only in the `finally` (line 289), so the pre-check keeps the previous dispatch's value. Task 21 then calls `report.add_background(...)` with that stale count and double-counts the previous dispatch's waited agents. Task 16 line 213 does not catch this, because a fresh session has all three at zero. Fix: say "set all three to 0" explicitly, and add a test in which a prior dispatch waited on an agent before the pre-check.

### [CONCERN] The Task 16 commit marker lands a live ceiling stop that nothing consumes

The marker at task line 222 commits Tasks 15 and 16. After that commit, `dispatch` returns `ceiling_reached=True` and `enforce_ceiling` defaults to True. `_dispatch_via_session` still calls `session.dispatch` (dispatch.py:724) and treats the reply as complete, and nothing reads `ceiling_reached` until Task 24. A non-implement step that reaches the ceiling therefore returns truncated text as success. An implement step loops through `continue_until_finished` until it stalls. Move the marker to after Task 25 (line 329), or consume `ceiling_reached` in the same commit.

### [CONCERN] Task 2 leaves a present but non-int input_tokens unspecified, so messages drop silently

Line 60 says tokens are `None` when there is no int `input_tokens`. Line 61 sets `malformed` for "a present but malformed field" without saying whether `input_tokens` counts. If `input_tokens: "12"` returns `None` without setting `malformed`, the gauge drops every such message, nothing is logged, and the ceiling never fires. Design D3 says a malformed value "is returned as malformed." Fix: state that a present non-int `input_tokens` sets `malformed`, and add that case to Task 3.

### [CONCERN] The hook returns `{}` silently on malformed input, which can disable the commit path without a log

Task 10 line 153 and Task 9 line 141 require `{}` with no log for malformed input. A missing or renamed `tool_name` skips the HEAD read in step 1, which silently disables rotation at a commit. The project rule "Never use silent fallback values" applies. The hook must not raise, so it should log one WARNING per session for malformed input and still return `{}`. The ceiling stop is unaffected, because step 3 does not check the tool name. Add the log to Task 10 with a caplog test.

### [CONCERN] The HEAD-unreadable WARNING fires only from a Bash call, so a dispatch with no Bash call logs nothing

Design line 355 requires one WARNING in a directory where HEAD cannot be read. Task 9 line 140 emits it only from the hook's Bash path. Task 15 step 1 (line 201) reads HEAD at dispatch start without logging. A dispatch with no Bash call in a non-git directory is silent. Emit the warning from the dispatch-start read too, through one helper that uses the gauge's flag.

### [CONCERN] compact() attaches the capture's spend only to a ProviderError from _reconnect; other failures drop it

Task 17 line 230 attaches telemetry only when `_reconnect` raises a `ProviderError`. Three cases escape it. (a) `connect()` raises `ClaudeSDKError` such as `CLIConnectionError`, which `_query_and_collect` maps to `ProviderError` at lines 297-302 but `_reconnect` does not. (b) The bare `Exception` from a timed-out initialize (see the FAIL above). (c) `set_model(restore_model)` at lines 616-617 can raise `ProviderError` after the capture has already spent. In each case `_execute_sdk_rotate`'s `except Exception` (`src/squadron/pipeline/actions/compact.py:96-106`) drops the capture's spend, although D10 says it must count toward the run's cap. Fix: attach telemetry to any exception raised after the capture, covering both the reconnect and the restore.

### [CONCERN] D10's multi-connection budget has no load-tier coverage; Task 18 only re-runs the single-connection test

The file's docstring calls the SDK budget a budget path, required by the load-test tier. Its only test streams on one connection and never reconnects, so D10's per-rotation budget is not exercised under load. Task 18 line 244 only requires it to "pass unchanged." Add a load case that rotates through `seed_context` and asserts that summed spend across connections stays within the cap plus one message. CI gating: `.github/workflows/ci.yml:38` runs `uv run pytest` over the whole tree, so a new file under `tests/load/` is gated with no extra wiring. Say so in the plan rather than leaving it implicit.

### [CONCERN] Threshold comparisons are written inline instead of on the gauge

Task 5 line 100 requires each threshold comparison to be defined once on the gauge and reused. Task 15 step 2 (line 203) compares `gauge.last_tokens` to the ceiling inline, and Task 21 step 10 (line 277) compares `first_tokens` to the ceiling inline. Both are ceiling comparisons outside the gauge. Add a gauge method (for example `at_ceiling(tokens)`) and call it from the pre-check and the loop, per the general rule against scattered comparison values.

### [CONCERN] Task 13 is too large for one task

Task 13 is Effort 3. It changes the required field, `DispatchTurns`, `SessionReply`, `pipeline_hooks`, `open_pipeline_session`, and about eleven test files. Those test updates are needed for a required field, but they bury the wiring. Split it into 13a (the required gauge and the test doubles) and 13b (the `DispatchTurns` feed and hook install). Both can still share the Task 14 commit.

### [CONCERN] Task 21 bundles the accumulator, charge and loop in one Effort 4 task

Task 21 combines `_RotationTotals`, `charge`, background-counter summing, text rules, the two bounds, the blank-summary check, seeding, logging and error mapping. The accumulator and `charge` can be tested on their own. Split them into a task before the loop, so Task 22's telemetry and background tests run against a stable unit.

### [CONCERN] sdk_session.py and dispatch.py are already past the ~300-line guideline, and the plan grows both

`sdk_session.py` is 714 lines and `actions/dispatch.py` is 1214 lines. The project guideline is about 300 lines "where practical." Tasks 13, 15, 17 and 24 add to both without acknowledging it. Move the gauge wiring (limits read, window read, pre-check) or the D10 reconnect budget into a helper module, or state the exception explicitly.

### [NOTE] The pipeline_hooks signature deviates from the design, which still asks for the old one

Task 13 passes the built hook to `pipeline_hooks` instead of `(gauge, cwd)`. That is correct, because `context_ceiling` imports `BASH_TOOL` from `background_shell_guard`, so the reverse import would be circular. But design line 385 ("pass a gauge and a cwd") and line 118 still describe the old signature. Update the design.

### [NOTE] The design's observe() signature lacks enforce, which the plan adds

Design line 97 gives `observe(tokens, message_id)`. Task 5 adds `*, enforce`, which Data Flow step 4 and the summary-capture rule need. Update line 97.

### [NOTE] Task 12 refers to context_gauge before Task 13 introduces it

Task 12 describes attaching `rotation_hook(session.context_gauge, cwd)`, which does not exist until Task 13. The ToolCall harness is first exercised in Task 16, so it is committed without a test for several tasks. This is harmless but worth reordering the description.

### [NOTE] No test checks the messages the design names for the key and window errors

Design lines 364-365 require the errors to name the config key and the window read. Tasks 16 and 22 assert only the exception type.

### [NOTE] Design Data Flow step 6 (flags held through a follow-up turn) has no test

Nothing in Task 16 checks that a follow-up turn injected by a finishing agent is stopped at its first tool call. Add one case.

### [NOTE] Subagent commits never trigger the rotate line, and the plan codifies this

Task 10 requires a subagent Bash commit to update `gauge.head` without stopping. That matches design line 208, but it means "rotate at the agent's next commit" holds only for main-thread commits. The design should state the trade-off.

### [NOTE] Task 20's user-template test must redirect HOME

`resolve_template_instructions` takes no user directory, and `load_compaction_template` reads `Path.home()`. A test that writes a user template must patch HOME, or it writes into the developer's real config. Say so in Task 20 line 262.

### [NOTE] Task 28's baseline excludes the synthetic error message, but the gauge has no matching rule

Task 28 says the baseline excludes the synthetic error message so the two columns are comparable. Nothing in Tasks 2, 5 or 13 excludes that message from the gauge. If it carries usage, the new run's request count is inflated. Confirm the message's shape, or add an exclusion.

### [NOTE] read_context_window has no type in Task 2, and src is checked in pyright strict mode

Task 2 gives `read_context_window(response) -> int | None` without a type. `pyproject.toml:113` sets strict mode for `src`, so the parameter needs its type. Use the design's `ContextUsageResponse`, which the SDK exports at top level.

### [NOTE] The Context Summary says each task cites a decision or section; four tasks do not

Tasks 1 (line 49), 12 (line 170), 23 (line 305) and 26 (line 331) cite no decision or design section.

### Run Digest

- Response length: 29166 chars
- Response is newline-free: no
- Tool calls made: 76
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 77
- Tokens — prompt / cached / cache write / completion / reasoning: 5413919 / 5138091 / 275766 / 172687 / not computed
- Duration: 971.5 s
- Cost: $0.83 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22

## Resolution

20261124, after the revise loop ended at FAIL. The task file was edited by hand for the findings below.

Acted on:

- The FAIL (Task 21 maps only `ClaudeSDKError` from `seed_context`): Task 21 now catches any exception from `seed_context`, logs it and raises `ProviderError` with the spend, with the same bare-`Exception` comment `set_model` has. Task 22 tests both a `ClaudeSDKError` and a bare `Exception`. The design's Data Flow line says the same.
- Background counters (Task 15 zeroes two, not three): confirmed in `sdk_session.py`; the query path sets `background_tasks_waited` only in its `finally`. Task 15's pre-check now sets all three, and Task 16 tests it after a dispatch that waited on an agent.
- Non-int `input_tokens` (Task 2): a present non-int `input_tokens` sets `malformed`. Task 3 tests it.
- Silent `{}` on malformed hook input (Tasks 9, 10): input with no `tool_name` logs one WARNING per session. Task 10 tests it.
- HEAD-unreadable WARNING only from a Bash call: Task 15's dispatch-start read logs it through the same helper.

Not acted on:

- The Task 16 commit marker: the commit is on the slice branch, its tests pass, and nothing reads the stop until Task 24 in the same slice. Nothing ships between the two.
- `compact()` dropping capture spend on other failures: that is the `compact` step's existing behavior on a failed reconnect, one summary's cost. The rotation path this slice adds is covered by the FAIL's fix.
- A load test for the multi-connection budget: Task 18's unit tests cover the reconnect budget. No new load test.
- Threshold comparisons inline, Task 13 and Task 21 too large, file sizes: left to the implementer.
- The ten notes: not changed.
