---
docType: review
layer: project
reviewType: slice
slice: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261124
dateUpdated: 20261124
reviewedSha: 05513a5983e0e5c13975e9a23010a32722187f54
reviewedBlob: 7ad19f9b76bcd5e9ab417505e0cd1b25f8b2566f
reviewedBlobCurrent: false
parentBlob: 9617671b21caa416b9f4d4a8b8d8aa60bf1a977f
parentBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 68
injected:
  - key: input
    path: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 22685
    sha256: c646b1a54a9aa16f770b66b41d8f0089601b8e8e4d70f48716ed41ee7ccc96f6
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/pipeline/background_shell_guard.py"
  - "src/squadron/pipeline/compaction_templates.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/providers/errors.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "tests/pipeline/test_sdk_session.py"
  - "tests/pipeline/test_background_shell_guard.py"
  - "tests/pipeline/test_implement_progress.py"
  - "tests/pipeline/conftest.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/pipeline/state.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/data/compaction/minimal-sdk.yaml"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "tests/config/test_keys.py"
  - "src/squadron/replay/outcome.py"
searches:
  - "list_files **/{sdk_session,sdk_turns,background_shell_guard,compaction_templates,failure_kind,usage,implement_progress,dispatch,keys}.py in ."
  - "list_files project-documents/user/{architecture,slices}/*{900,950,951,158,932,175}*.md in ."
  - "grep get_context_usage|rawMaxTokens|isAutoCompactEnabled in ."
  - "grep claude-agent-sdk in ."
  - "grep 951|context in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep \\.dispatch\\(|capture_summary\\(|\\.compact\\(|seed_context\\(|SDKExecutionSession\\(|pipeline_hooks\\(|continue_until_finished in ."
  - "grep \\.dispatch\\(|capture_summary\\(|\\.compact\\(|seed_context\\(|SDKExecutionSession\\(|pipeline_hooks\\(|continue_until_finished|dispatch_within|_dispatch_via_session|_dispatch_via_agent in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\.dispatch\\(|capture_summary\\(|\\.compact\\(|seed_context\\(|SDKExecutionSession\\(|pipeline_hooks\\(|continue_until_finished|_dispatch_via_session|FailureKind|SessionReply\\(|DispatchTurns\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files **/site-packages/claude_agent_sdk/types.py in ."
  - "grep agent_id|continue_|message_id|parent_tool_use_id|class PostToolUseHookInput|class AssistantMessage|usage: |class HookMatcher|class SyncHookJSONOutput|continue_:|stopReason in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep claude-agent-sdk in /Users/manta/source/repos/manta/squadron/uv.lock"
  - "grep def _provider_failure|def _stamped|def stamp\\b|usage_limit_stamp\\(|cost_cap_stamp\\(|def _check_cli_error|def record_from_telemetry|def declares_no_tools in /Users/manta/source/repos/manta/squadron/src"
  - "grep def get_context_usage|rawMaxTokens|isAutoCompactEnabled|def get_positive_int_config|def get_open_unit_interval_config|def get_typed_config in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/*{sdk_session,implement_progress,background_shell,failure_kind,sdk_turns,compaction,usage}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def get_context_usage|get_context_usage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep pipeline_hooks\\(|continue_until_finished\\(|SDKExecutionSession\\(|SessionReply\\(|FailureKind\\.|\\.dispatch = |def dispatch in /Users/manta/source/repos/manta/squadron/tests"
  - "grep FailureKind\\)|for .* in FailureKind|FailureKind\\]|FailureKind\\.__members__|FAILURE_KIND_KEY\\]|failure_kind in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ScriptedClient|def sdk_text|def sdk_result|def scripted_session|AssistantMessage\\(|get_context_usage|usage=|message_id|def _make_client|async def interrupt|def interrupt in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "list_files scripts/probes/*.py in ."
  - "grep \"P6\"|\"P56\"|\"P456\"|P456|\\bP56\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (unset|list|set)\\b|@app\\.command|@config_app|command\\(\\\"(set|unset|list)\\\"|\"unset\"|\"list\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep completed_steps|action_results|\"action_type\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep --model|\\\"-v\\\"|verbose|\\\"--verbose\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def run\\(|typer\\.Argument\\(|pipeline_name|slice_index|\"runs\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep DISPATCH\\s*=\\s*\"dispatch\"|\"runs\"|/ *\"runs\"|def runs_dir|state_dir in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files CHANGELOG*.md in /Users/manta/source/repos/manta/squadron"
  - "grep @app\\.command|typer\\.Argument|\\\"--param\\\"|\\\"--no-pause-hook\\\"|def run_pipeline|def _run_command in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep context_usage|contextUsage|ContextUsage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "list_files .venv/lib/python3.13/site-packages/claude_agent_sdk*.dist-info/METADATA in /Users/manta/source/repos/manta/squadron"
  - "grep ^version|__version__ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep ^    (async )?def \\w+ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "grep stop_task|get_server_info|rewind_files|control_request|get_context in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep ContextUsageResponse|rawMaxTokens|isAutoCompactEnabled|class ContextUsage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep \\b95[01]\\b|context ceiling|context-ceiling|#394 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files src/squadron/data/compaction/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep compact\\.template|compact\\.instructions|load_compaction_template\\(|render_instructions\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep minimal-sdk|CONFIG_KEYS\\)|len\\(CONFIG_KEYS|sq config list|config_list in /Users/manta/source/repos/manta/squadron"
  - "grep D2\\b.*(usage|per-message|message)|per-message|per message|\\*\\*D2 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/175-slice.usage-and-cost-tracking.md"
  - "grep FailureKind\\.\\w+\\s*:|\\{\\s*FailureKind\\.|for kind in FailureKind|in FailureKind\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep FailureKind|failure_kind in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep _KIND|_FAILURE_CLASS|FAILURE_CLASS_BY|\\[kind\\]|\\.get\\(kind|kind\\] in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep \\bquery\\(|ClaudeSDKClient\\(|from claude_agent_sdk import .*\\bquery\\b in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk"
sectionsInDocument: 38
sectionsCovered: 38
effort: xhigh
turns: 69
promptTokens: 3077225
cachedTokens: 2849216
cacheWriteTokens: 227961
completionTokens: 136782
durationSeconds: 691.2
costUsd: 0.563737
costBasis: provider
runId: run-20261124-p4-541eb8c1
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: state
    summary: "Summary capture returns nothing when the session is already at the ceiling, so the fresh session is seeded with an empty summary"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:104"
  - id: F002
    severity: concern
    category: under-specification
    summary: "The stop disarm for summary capture has no mechanism"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:96"
  - id: F003
    severity: concern
    category: integration
    summary: "The step's context report has no path out of the gauge or out of continuation rounds"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:113"
  - id: F004
    severity: concern
    category: under-specification
    summary: "The gauge's owner is stated two ways"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:321"
  - id: F005
    severity: concern
    category: boundary
    summary: "Context size is computed outside the module that owns the SDK's usage keys"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:142"
  - id: F006
    severity: concern
    category: accuracy
    summary: "The design misquotes slice 175 D2 and does not record that it reverses it"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:139"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The first-request bound has no detection point, and the walkthrough's expected result does not follow from the flow"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:180"
  - id: F008
    severity: concern
    category: integration
    summary: "The rotation prompt drops the constraints of the continuation prompt it replaces"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:168"
  - id: F009
    severity: concern
    category: state
    summary: "A stop while a background agent is running has no specified behavior"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:106"
  - id: F010
    severity: concern
    category: state
    summary: "A rerun after a ceiling failure, or a kill during rotation, gets no notice about uncommitted work"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:183"
  - id: F011
    severity: concern
    category: tests
    summary: "Changing `pipeline_hooks()` to take a signal breaks two existing tests the design does not list"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:97"
  - id: F012
    severity: concern
    category: tests
    summary: "Changing `continue_until_finished` to take a dispatch callable breaks its test file and the `_finish_implementation` signature, and the design lists neither"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:98"
  - id: F013
    severity: concern
    category: tests
    summary: "The test plan's fake clients have no `get_context_usage`, so every existing session dispatch takes the unreadable-window path"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:264"
  - id: F014
    severity: concern
    category: under-specification
    summary: "The new session field needs a default, and the session and the hook must share one signal object"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:84"
  - id: F015
    severity: concern
    category: integration
    summary: "The `context` block is specified for two result paths, but the code builds five, and the provider-failure path has no slot for it"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:210"
  - id: F016
    severity: concern
    category: integration
    summary: "`CONTEXT_CEILING` needs an exception type and a stamping helper, and the design names neither"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:183"
  - id: F017
    severity: concern
    category: integration
    summary: "Adding `FailureKind.CONTEXT_CEILING` raises KeyError in replay classification"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:99"
  - id: F018
    severity: concern
    category: under-specification
    summary: "The SDK floor is left for the implementer to decide"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:67"
  - id: F019
    severity: concern
    category: accuracy
    summary: "The probe recorded `usage_present=True`, not the usage shape or `message_id`, so two requirements have no evidence"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:265"
  - id: F020
    severity: concern
    category: accuracy
    summary: "\"Warn once\" is defined three ways"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:230"
  - id: F021
    severity: concern
    category: accuracy
    summary: "The default ceiling's rationale contradicts the design's own probe"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:194"
  - id: F022
    severity: concern
    category: accuracy
    summary: "The Value section says the ceiling bounds every request"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:40"
  - id: F023
    severity: concern
    category: scope
    summary: "The one-shot exclusion is wider than the plan and rests on the wrong reason"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:56"
  - id: F024
    severity: concern
    category: proportionality
    summary: "The design carries more than plan entry 44 asks for"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:43-52"
  - id: F025
    severity: pass
    category: verified
    summary: "The SDK surface the design depends on is present in the installed 0.2.179"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:71-74"
  - id: F026
    severity: pass
    category: verified
    summary: "The existing seams the design extends match the code"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:95-99"
  - id: F027
    severity: note
    category: scope
    summary: "Placement matches the maintenance initiative"
    location: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md:28"
  - id: F028
    severity: note
    category: error-handling
    summary: "The window-read failure path names no exception class and no time bound"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:141"
---

# Review: slice — slice 951

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Summary capture returns nothing when the session is already at the ceiling, so the fresh session is seeded with an empty summary

Data Flow step 2 makes `session.dispatch` return at once, with `ceiling_reached=True` and no query sent, when the gauge's `last_tokens` is at or over the ceiling. Rotation calls `session.compact()` (lines 107, 157). `compact()` captures its summary through `capture_summary()`, which calls `self.dispatch(instructions)` (`src/squadron/pipeline/sdk_session.py:574`, `:608`). That call hits the same pre-check on the same session. No query is sent, so there is no reply text to capture. `compact()` then passes the empty text to `_reconnect` (`sdk_session.py:614`), which seeds the fresh session with the framing prefix only and logs `seeded fresh session ... (0 chars, source: compact)` at INFO (`sdk_session.py:663-667`). Nothing fails. The design does not exempt capture from the pre-check. The path is reachable: an implement turn that ends over the ceiling without a tool call, followed by a continuation (`continue_until_finished`, `src/squadron/pipeline/implement_progress.py:121`). The same `capture_summary` path serves `compact` (`src/squadron/pipeline/actions/compact.py:91`), `summary` (`src/squadron/pipeline/actions/summary.py:334`) and `emit` rotate (`src/squadron/pipeline/emit.py:155`). A silent empty seed violates the general rule against silent fallbacks. Fix: capture bypasses the pre-check, and an empty summary fails the rotation with an explicit error.

### [CONCERN] The stop disarm for summary capture has no mechanism

Line 96 says `capture_summary()` "dispatches with the stop disarmed." But `dispatch()` takes only `prompt` (`sdk_session.py:259`), and `capture_summary` calls `self.dispatch(instructions)` (`:574`). Line 96 also says `dispatch()` sets the signal whenever the gauge reports the ceiling, so the gauge keeps arming during capture. Success criterion line 254 ("the summary capture is never stopped by the hook") has no rule that implements it. Name the mechanism, for example a parameter on `dispatch` that skips arming the signal, and say whether capture's requests are counted.

### [CONCERN] The step's context report has no path out of the gauge or out of continuation rounds

Four gaps. (a) `SessionReply` gains only `ceiling_reached` (line 95), so the window, request count and peak the gauge holds (line 83) never leave the session. (b) `dispatch_within_ceiling` returns `(SessionReply, ContextReport)` (line 90). `continue_until_finished` returns `(SessionReply, TaskProgress)` and gets its reply from the dispatch callable (`implement_progress.py:98-102`, `:121`). Line 98 does not say what that callable returns, so rotations in continuation rounds have no route back to `_dispatch_via_session`. (c) `compact()` replaces the gauge inside `_reconnect` (`sdk_session.py:614`, `:647`), after capture has counted its requests on the old gauge. As written, the summary capture's requests are missing from `peak` and `requests`. Specify the handoff: a gauge snapshot on the reply, harvested before `_reconnect`.

### [CONCERN] The gauge's owner is stated two ways

Lines 96 and 112 put the `ContextGauge` on `SDKExecutionSession`, replaced in `_reconnect`, and living across dispatches. Line 321 says "gauge in `DispatchTurns`." `DispatchTurns` is built per dispatch (`sdk_session.py:279`) and holds only per-dispatch state (`src/squadron/pipeline/sdk_turns.py:170-191`), so it cannot carry a gauge across dispatches. Keep the session as owner, as line 112 requires. Line 321 should say `DispatchTurns` receives it as a constructor argument, as it does `cost_meter`.

### [CONCERN] Context size is computed outside the module that owns the SDK's usage keys

Line 142 says reading "lives in `providers/sdk/usage.py`, the one module that knows the SDK's usage key names." But `ContextGauge` (line 83) and Data Flow step 3 (line 105) compute context from `input_tokens`, `cache_read_input_tokens` and `cache_creation_input_tokens` in `pipeline/`. The module's own docstring says it is the only code that knows these keys (`src/squadron/providers/sdk/usage.py:3`). Move the key reads into `providers/sdk/usage.py` as a function returning an int or `None`, and have the gauge accept the number.

### [CONCERN] The design misquotes slice 175 D2 and does not record that it reverses it

Line 139 says "Slice 175 D2 forbids summing per-message usage for spend; this reads it for size and sums nothing." Slice 175 D2 is "Read only `ResultMessage`; never sum per-message usage," and says "Only `ResultMessage` is read" (`project-documents/user/slices/175-slice.usage-and-cost-tracking.md:127-129`). `providers/sdk/usage.py:5-6` says per-message usage is "never read (D2)." Reading per-message usage reverses that decision. The design should say it supersedes 175 D2 for context size, and the module docstring needs the same update.

### [CONCERN] The first-request bound has no detection point, and the walkthrough's expected result does not follow from the flow

D8 (line 180) fails a step when "a fresh session whose first request is already at or over the ceiling." The flow never checks this. The gauge learns a request's size only from its `AssistantMessage`, after the query is sent. The pre-check (line 104) reads `last_tokens`, which `_reconnect` resets. Walkthrough line 300 says a 5000-token ceiling makes the step "fail at once." But the probe's first request was 21,058 tokens (line 280). As written, the session makes a tool call, stops, rotates with an empty summary (see the FAIL above), and repeats until `context_max_rotations` (20) fails the step. Define the check, for example by measuring a fresh session's first request before any tool call, and make the walkthrough expectation match it.

### [CONCERN] The rotation prompt drops the constraints of the continuation prompt it replaces

Line 168 says one rotation prompt serves both the first prompt and an unchecked-items continuation, and that "the task file tells the agent what remains." `continuation_prompt` (`src/squadron/pipeline/implement_progress.py:74-86`) also says to run task-checker in the foreground, not to end the turn waiting for a background notification, and to write BLOCKED and stop. The task file does not say these things. They exist because the session never delivers background notifications (#293). After a rotation during a continuation, the fresh session gets only the step prompt and notice, so it may background the checker and end its turn. Success criterion line 255 depends on this. When the stop came during a continuation, carry the continuation prompt into the rotation prompt.

### [CONCERN] A stop while a background agent is running has no specified behavior

Line 106 says the dispatch "settles exactly as today (idle frame, background ledger)." Today the ledger holds the dispatch open until the agent finishes (`sdk_session.py:334`), bounded by `pipeline.background_idle_timeout_s` (default 1800). So a stop with a background agent running leaves the stopped dispatch waiting up to that bound. The summary capture waits on the same ledger, and any follow-up turn the agent injects lands in the summary text. The design says none of this. State it, and add a test for it; the walkthrough has none.

### [CONCERN] A rerun after a ceiling failure, or a kill during rotation, gets no notice about uncommitted work

D8 says a rerun "continues the step the way an unfinished implement step is rerun today." The notice that tells the agent to inspect uncommitted changes (line 165) is sent only inside a rotation. A rerun gets the plain step prompt. The tree holds this step's in-progress work (D7, line 173), and a fresh agent with no context may redo or discard it. A kill during rotation has the same result, because the summary lives only in memory and nothing persists (line 114). Either the rerun prompt carries the notice when the tree is dirty, or the design states that a rerun discards the dirty tree and says why that is acceptable.

### [CONCERN] Changing `pipeline_hooks()` to take a signal breaks two existing tests the design does not list

`pipeline_hooks()` takes no arguments (`src/squadron/pipeline/background_shell_guard.py:43`). `tests/pipeline/test_background_shell_guard.py:54` calls `pipeline_hooks()["PreToolUse"]` and would fail with a TypeError. Line 81 asserts `captured["options"].hooks == pipeline_hooks()`. A `stop_at_ceiling(signal)` closure is a new object on each call, so that equality fails even with a default argument. The test list at line 264 does not cover either test. Rewrite the assertion to compare matcher structure, and add the test changes to the list.

### [CONCERN] Changing `continue_until_finished` to take a dispatch callable breaks its test file and the `_finish_implementation` signature, and the design lists neither

`tests/pipeline/test_implement_progress.py:68-77` builds the session as `AsyncMock(spec=SDKExecutionSession)` with `dispatch` set, and calls `continue_until_finished(session, ...)` at lines 144, 162, 177, 192 and 211. Those calls fail once the first argument is a callable. `_finish_implementation(context, session, reply)` (`src/squadron/pipeline/actions/dispatch.py:781-797`) also takes `session` and has to change. Line 98 names only `_dispatch_via_session`. Add both to the change list and the test requirements.

### [CONCERN] The test plan's fake clients have no `get_context_usage`, so every existing session dispatch takes the unreadable-window path

`ScriptedClient` (`tests/pipeline/conftest.py:240-257`) has no `get_context_usage`. `_make_client` in `tests/pipeline/test_sdk_session.py:29-37` is an `AsyncMock`, and its call returns a MagicMock. Under D3 (line 141), each dispatch in these tests logs the window WARNING and records `null`. Existing tests that assert on logs or metadata are affected, and new tests that need a real window get none. Line 264 says "the existing fake-client pattern" without saying the fakes gain `get_context_usage` returning a `ContextUsageResponse` with `rawMaxTokens`. Add that to the change list.

### [CONCERN] The new session field needs a default, and the session and the hook must share one signal object

Line 84 says the `CeilingSignal` is created in `open_pipeline_session` and "held by both the session and the hook." Tests construct `SDKExecutionSession(client=..., base_options=...)` directly (`tests/pipeline/test_sdk_session.py:45`, `:95`, `:107`, `:739`; `tests/pipeline/conftest.py:281`). The new field needs a default. The session's signal must also be the object that `base_options.hooks` captured. Otherwise a session built another way never stops, and no test fails. State the invariant and test it.

### [CONCERN] The `context` block is specified for two result paths, but the code builds five, and the provider-failure path has no slot for it

Line 48 says the block goes on success and failure. Line 210 says "for every session dispatch." `_dispatch_via_session` builds results in five places: set_model failure (`src/squadron/pipeline/actions/dispatch.py:720`), provider failure (`:740-741`), CLI-error result (`:747-751`), unfinished-tasks failure (`:753-754`), and success (`:756-779`). `_provider_failure` (`:531-569`) takes no context argument. `ProviderError` carries `telemetry` as an attribute set in `__init__` (`src/squadron/providers/errors.py:23-35`), and nothing carries context the same way. `providers/errors.py` is not in the change list (lines 93-99). Name each path and the exception attribute.

### [CONCERN] `CONTEXT_CEILING` needs an exception type and a stamping helper, and the design names neither

D8 says both bounds "fail with `FailureKind.CONTEXT_CEILING`." The existing pattern attaches kinds by exception type: `usage_limit_stamp` and `cost_cap_stamp` (`src/squadron/pipeline/failure_kind.py:52-66`), applied in `_provider_failure` (`actions/dispatch.py:550-551`) and in `summary.py:389-390`. Here `_provider_failure` assigns a kind only by `isinstance` for `DispatchStalledError`. The design needs a named exception (a `ProviderError` subclass, so the existing `except ProviderError` catches it), a `context_ceiling_stamp(exc)` helper, and its call in `_provider_failure`. Line 99 lists only the enum member.

### [CONCERN] Adding `FailureKind.CONTEXT_CEILING` raises KeyError in replay classification

`src/squadron/replay/outcome.py:53-64` maps every `FailureKind` to a `FailureClass` in a dict literal, and `:144` indexes it with `_CLASS_OF_KIND[kind]`. A failed run with a context-ceiling failure would raise KeyError when the replay reader classifies it. The change list (line 99) includes neither `replay/outcome.py` nor a new `FailureClass` member. Add both.

### [CONCERN] The SDK floor is left for the implementer to decide

Line 67 says "the implementer confirms the `>=0.2.162` floor has them or raises it." The installed and locked version is 0.2.179 (`uv.lock:118`), and the floor is `pyproject.toml:29`. The three APIs exist in 0.2.179 (see the PASS finding below). The design does not say whether 0.2.162 has them. Decide now: raise the floor to 0.2.179, the version the probe ran on, or cite the release that added them.

### [CONCERN] The probe recorded `usage_present=True`, not the usage shape or `message_id`, so two requirements have no evidence

Counting requests by `message_id` (line 139) and the fixture at line 265 ("built from the real `AssistantMessage.usage` shape the probe recorded") both need evidence the probe output does not contain. Lines 279-282 show only `usage_present=True parent=None`. Line 139's claim that split messages "carry the same usage" is also unverified here. Record the usage keys and `message_id` in the probe, and say what the gauge does when `message_id` is `None`.

### [CONCERN] "Warn once" is defined three ways

Line 230 says "once per session." Line 250 says "exactly one WARNING" per dispatch. Line 83 tracks "whether the WARNING has been logged" on the gauge, which resets in `_reconnect`, so a dispatch that rotates logs one per session. Pick one meaning, and make `warned` in the block (line 222) match.

### [CONCERN] The default ceiling's rationale contradicts the design's own probe

Line 194 says "200,000 is the standard Claude window." Line 125 says both probed models report a 1,000,000-token window, and line 140 says squadron has no table of windows. The 200k figure is a ceiling choice, not a window size. "A size implement steps already run within" is unsupported in this document; the only evidence cited is the failed run. State the default's basis as a choice, and say what it rests on.

### [CONCERN] The Value section says the ceiling bounds every request

Line 40 says "A ceiling of 200k bounds every request at 200k." The stop happens at the next tool boundary (line 35, D4), so the request that crosses the ceiling, and its tool result, land above it. The design's own example shows `peak_tokens: 203112` (line 219). Reword to say growth is limited to about one tool result past the ceiling, and have the measurement in line 259 expect a peak above the ceiling.

### [CONCERN] The one-shot exclusion is wider than the plan and rests on the wrong reason

Plan entry 44 excludes "non-SDK dispatch paths" (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:516`). Line 56 excludes one-shot dispatch "SDK or otherwise," and reviews. Its reason, that one-shot dispatch "does not hold a session across a long agent loop," conflates session with loop. The one-shot SDK agent creates a `ClaudeSDKClient` and runs `query()` itself (`src/squadron/providers/sdk/agent.py:339-342`), so its loop has the same unbounded context. The path is reached only for no-tools steps and runs without a session (`actions/dispatch.py:614-615`), so the gap may be harmless. Narrow the exclusion to non-SDK paths as the plan says, or state the reachability and correct the reason.

### [CONCERN] The design carries more than plan entry 44 asks for

Plan entry 44 (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:516`) asks for three capabilities (record, warn, rotate), a trigger decision, the continuation notice, the window's source, the tree, and one measured run, at effort 3/5. The design adds the following with no plan line.
1. A live probe script and its parallel-batch case (lines 52, 266, 287, 313, 319). The probe already ran, and the plan does not ask for a standing script.
2. D1 restates the findings in `DEVLOG.md:19-20`. A pointer is enough.
3. `pipeline.context_max_rotations` as a user key (line 192). The bound is needed. A centralized constant is enough, and the plan does not ask for an operator knob.
4. `warned` and `requests` in the block (lines 218, 222). The plan asks for peak, window and rotations. Keep `requests` only if the measurement needs it.
5. `dispatch_within_ceiling` as an API "for any later caller" (line 239), with no consumer.
Cut 1, 2 and 5. Move 3 to a constant. Trim 4.

### [PASS] The SDK surface the design depends on is present in the installed 0.2.179

`ClaudeSDKClient.get_context_usage()` exists (`.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py:504-538`) and returns `ContextUsageResponse` with `rawMaxTokens` and `isAutoCompactEnabled` (`types.py:1035-1061`). `AssistantMessage` has `usage`, `message_id` and `parent_tool_use_id` (`types.py:1389-1397`). `PostToolUseHookInput` has `agent_id` (`types.py:344`, `:357`). Hook output has `continue_` (`types.py:798`).

### [PASS] The existing seams the design extends match the code

`compact(instructions, summary_model, restore_model)` (`sdk_session.py:579-585`) and `_reconnect` (`:647`) reset `cost_meter` (`:651`), which the gauge is said to follow. `DispatchTurns.collect` already filters subagent messages by `parent_tool_use_id` (`sdk_turns.py:210`). `SessionReply` is a frozen dataclass, so a defaulted field is safe (`sdk_turns.py:162-167`). `minimal-sdk` has `instructions` and `suffix` (`src/squadron/data/compaction/minimal-sdk.yaml:4-25`), and the design does not send the suffix, as line 157 states. The config helpers exist (`src/squadron/config/manager.py:162-172`). The walkthrough's commands exist: `sq run <pipeline> [target]`, `--model`, `-v` (`src/squadron/cli/commands/run.py:1179-1221`); `sq config set/unset/list` (`src/squadron/cli/commands/config.py:35-89`); and the run-state path `~/.config/squadron/runs/<run-id>.json` (`src/squadron/pipeline/state.py:345-358`).

### [NOTE] Placement matches the maintenance initiative

Plan entry 44 places 951 here as a bug fix to #394, which fits "Bug fixes" (arch line 28). The rotation is new runtime behavior in session management owned by 158 and 932. "New feature areas" (arch line 33) is the line to watch if the scope grows. No action now.

### [NOTE] The window-read failure path names no exception class and no time bound

"If the call fails" covers AttributeError, a MagicMock result, and SDK errors. The SDK raises a bare `Exception` for control-request failures and timeouts (`sdk_session.py:241-243`, `:497-501`), so the catch has to be `except Exception` with a comment, per the general rule on exception handling (b). The bound is the SDK's 60-second control-request limit (`sdk_session.py:131-132`). State both.

### Run Digest

- Response length: 34548 chars
- Response is newline-free: no
- Tool calls made: 68
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 69
- Tokens — prompt / cached / cache write / completion / reasoning: 3077225 / 2849216 / 227961 / 136782 / not computed
- Duration: 691.2 s
- Cost: $0.56 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 28
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 28
- Finding-shaped matches — surviving validation: 28
