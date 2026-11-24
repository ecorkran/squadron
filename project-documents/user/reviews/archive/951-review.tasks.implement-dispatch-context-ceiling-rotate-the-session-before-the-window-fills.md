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
reviewedSha: 6674953fa5a6c9743ec6425318d3f813060317d7
reviewedBlob: 0d389c5e9786d98b4d7993d1d3936588ea51fbc8
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 70
injected:
  - key: input
    path: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 26335
    sha256: 614d6577dabcefc113a58b60b38d2826742774fb7621ca997133ebe306db2c8d
    whole: true
  - key: against
    path: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 40411
    sha256: 4b46fd3d5bbf9ea54a1e55424551b46c65503dde7064d9ef753b1f7def07ba43
    whole: true
filesRead:
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/pipeline/background_shell_guard.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/pipeline/compaction_templates.py"
  - "scripts/probes/context_ceiling.py"
  - "pyproject.toml"
  - "tests/config/test_cli_config.py"
  - "src/squadron/config/keys.py"
  - "tests/pipeline/test_sdk_budget.py"
  - "tests/pipeline/conftest.py"
  - "tests/pipeline/test_sdk_session.py"
  - "tests/load/test_sdk_budget_bound.py"
  - "tests/pipeline/test_sdk_session_state.py"
  - "tests/pipeline/test_background_shell_guard.py"
  - "tests/pipeline/actions/test_summary.py"
  - "tests/pipeline/test_sdk_wiring.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/pipeline/emit.py"
  - "src/squadron/pipeline/actions/summary.py"
searches:
  - "grep claude-agent-sdk|\\[tool\\.ruff|\\[tool\\.pyright|include\\s*=|exclude\\s*= in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep cache_read_input_tokens|cache_creation_input_tokens|_usage_int|def read_result_usage|def read_context|rawMaxTokens in /Users/manta/source/repos/manta/squadron"
  - "grep def get_positive_int_config|def get_open_unit_interval_config|class BudgetExhaustedError|class ProviderError|class ClaudeSDKError|class ContextCeiling|def cost_cap_stamp|def _provider_failure|def _finish_implementation|def _dispatch_via_session|def continue_until_finished|def pipeline_hooks|BASH_TOO\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files scripts/probes/* in /Users/manta/source/repos/manta/squadron"
  - "grep class SDKExecutionSession|def __init__|def dispatch|def capture_summary|def compact|def seed_context|def set_model|async def _reconnect|def _reconnect|def open_pipeline_session|_seeded_options|cost_meter|max_budget_usd|idle_timeout|background_tasks_waited|background_tasks_stopped|background_shells_r\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep DispatchTurns\\(|SDKExecutionSession\\(|pipeline_hooks\\(|continue_until_finished\\(|capture_summary\\(|_finish_implementation\\(|_provider_failure\\(|AsyncMock\\(spec=SDKExecutionSession\\)|AsyncMock\\(spec= in /Users/manta/source/repos/manta/squadron"
  - "grep _CLASS_OF_KIND|class FailureClass|COST_CAP|UNFINISHED_TASKS|class ProviderAPIError|class ProviderError|class BudgetExhaustedError|telemetry in /Users/manta/source/repos/manta/squadron/src"
  - "grep pipeline\\.|def get_|max_cost|background_idle|foreground_idle|^\\s*\"[a-z_.]+\": \\{|KEYS|Key\\( in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep _CLASS_OF_KIND|class FailureClass|FailureKind in /Users/manta/source/repos/manta/squadron/src/squadron/replay"
  - "grep ^class |telemetry in /Users/manta/source/repos/manta/squadron/src/squadron/providers/errors.py"
  - "grep keep_section|suffix: in /Users/manta/source/repos/manta/squadron/src/squadron/data/compaction"
  - "grep CONFIG_KEYS|config list|len\\(keys|get_default|pipeline\\.foreground_idle in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files src/squadron/data/compaction/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep SDKExecutionSession in /Users/manta/source/repos/manta/squadron/tests"
  - "grep max_budget_usd|_reconnect|cost_meter|BudgetExhausted in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep metadata ==|metadata\\) ==|\\.metadata == \\{|assert .*metadata ==  in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep def receive_response|receive_response = |ClaudeSDKClient\\\"|sdk_session.ClaudeSDKClient|ClaudeSDKClient,|open_pipeline_session\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^from squadron|^import squadron|TYPE_CHECKING|from squadron\\.pipeline\\.sdk_session|from squadron\\.pipeline\\.actions import|from squadron\\.pipeline\\.background_shell_guard in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/__init__.py"
  - "grep ^from squadron\\.pipeline\\.(sdk_session|background_shell_guard|head_stamp|context)|^from squadron\\.pipeline\\.actions|TYPE_CHECKING|^from squadron\\.pipeline\\.sdk_turns in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep FailureClass\\.|FailureKind\\]|dict\\[FailureKind|dict\\[FailureClass|Mapping\\[FailureKind|Mapping\\[FailureClass in /Users/manta/source/repos/manta/squadron/src"
  - "grep --validate|\"--model\"|validate in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep FailureKind|FailureClass|_CLASS|dict\\[|COST_CAP|UNFINISHED in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_outcome.py"
  - "list_files claude_agent_sdk-*.dist-info/METADATA in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep name = \"claude-agent-sdk\"|^version = \"0\\.2\\.\\d+\" in /Users/manta/source/repos/manta/squadron/uv.lock"
  - "grep input_tokens|output_tokens in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^## \\[Unreleased\\]|^## \\[ in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep pipeline\\.(background_idle|foreground_idle|max_cost|auto_memory)|^## |^###  in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep def get_context_usage|message_id: |agent_id: |continue_: |class ContextUsageResponse|rawMaxTokens|class AssistantMessage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep class SystemMessage|subtype: str|def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/implement_progress.py"
  - "grep message_id|agent_id|continue_|ContextUsageResponse|rawMaxTokens in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep def get_context_usage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "grep (new|fresh|replacement|other|client2|second) = (AsyncMock|MagicMock)\\(|(new|fresh|replacement) = ScriptedClient|(new|fresh|replacement) = _make_client in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "list_files run-20261123-p6-ca3ac353* in /Users/manta/.config/squadron/runs"
  - "grep \\.seed_context\\(|\\.compact\\(|_reconnect\\(|BudgetExhaustedError|cost_cap_stamp in /Users/manta/source/repos/manta/squadron/src"
  - "grep def run_git|subprocess\\.|except|return None|raise in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "list_files .venv/bin/{ruff,pyright,pytest} in /Users/manta/source/repos/manta/squadron"
  - "grep \\b(158|932)\\b in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep mock_calls|method_calls|call_count ==|assert_has_calls in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "list_files **/P{6,56,456}*.{yaml,yml} in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 32
sectionsCovered: 32
effort: xhigh
turns: 71
promptTokens: 4810081
cachedTokens: 4533656
cacheWriteTokens: 276367
completionTokens: 162411
durationSeconds: 748.3
costUsd: 0.763474
costBasis: provider
runId: run-20261124-p5-ef00113d
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: error-handling
    summary: "`ContextReport.to_dict` raises when no window or limits were read, so the provider-failure path crashes"
    location: "src/squadron/pipeline/actions/dispatch.py:726-741"
  - id: F002
    severity: fail
    category: sequencing
    summary: "`background_shell_guard` and `context_ceiling` import each other"
    location: "src/squadron/pipeline/background_shell_guard.py:18"
  - id: F003
    severity: concern
    category: existing-code
    summary: "Required `context_gauge` and `gauge` fields sit after defaulted fields in two dataclasses"
    location: "src/squadron/pipeline/sdk_session.py:158-197"
  - id: F004
    severity: concern
    category: sequencing
    summary: "`observe` has a required `enforce` argument that the wiring never passes, and the path that carries `enforce_ceiling` to `collect` is unspecified"
    location: "src/squadron/pipeline/sdk_turns.py:200-218"
  - id: F005
    severity: concern
    category: state
    summary: "The background counters double-count after a pre-check return"
    location: "src/squadron/pipeline/sdk_session.py:279-290"
  - id: F006
    severity: concern
    category: logic
    summary: "A subagent's Bash commit does not refresh the stored HEAD, so an earlier commit can trigger a later rotation"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - id: F007
    severity: concern
    category: error-handling
    summary: "Usage warnings fire on every message, not once per dispatch"
    location: "src/squadron/providers/sdk/usage.py:84-92"
  - id: F008
    severity: concern
    category: error-handling
    summary: "A missing template raises outside any handler, so its failure has no `context` block"
    location: "src/squadron/pipeline/actions/dispatch.py:521-529"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Task 24's \"~50 lines\" target is far from the current method, and the extraction is not specified"
    location: "src/squadron/pipeline/actions/dispatch.py:656-779"
  - id: F010
    severity: concern
    category: state
    summary: "A reconnect that fails the budget check leaves a broken client marked usable"
    location: "src/squadron/pipeline/sdk_session.py:630-645"
  - id: F011
    severity: concern
    category: error-handling
    summary: "Budget exhaustion on the other reconnect paths is swallowed or left unstamped"
    location: "src/squadron/pipeline/emit.py:147-169"
  - id: F012
    severity: concern
    category: state
    summary: "The compact action discards the summary capture's spend when the reconnect budget fails"
    location: "src/squadron/pipeline/actions/compact.py:90-106"
  - id: F013
    severity: concern
    category: test-coverage
    summary: "No test covers the dispatch-path budget failure that the design names"
    location: "tests/pipeline/test_sdk_budget.py:102-112"
  - id: F014
    severity: concern
    category: test-infrastructure
    summary: "Task 16 needs the fake to run the installed `PostToolUse` hook, and no task supplies that"
    location: "tests/pipeline/conftest.py:240-284"
  - id: F015
    severity: note
    category: design-gap
    summary: "Task 5 lists the HEAD-unreadable flag as session state but leaves it out of the reset list"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - id: F016
    severity: note
    category: test-coverage
    summary: "Some success criteria have no direct test"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - id: F017
    severity: note
    category: lint
    summary: "Task 15's broad `except` needs the project's `noqa`"
    location: "pyproject.toml:86-87"
  - id: F018
    severity: note
    category: process
    summary: "The probe file falls under the ruff gate, and Task 1 says to keep it unchanged"
    location: "scripts/probes/context_ceiling.py"
  - id: F019
    severity: note
    category: prerequisites
    summary: "Task 1's version checks already pass; only the specifier changes"
    location: "uv.lock:117-118"
  - id: F020
    severity: note
    category: design-accuracy
    summary: "The design says `_provider_failure` has three other callers; the code has two"
    location: "src/squadron/pipeline/actions/dispatch.py:493"
  - id: F021
    severity: note
    category: proportionality
    summary: "Task 13 is large but cohesive, and splitting it would not help"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - id: F022
    severity: note
    category: unverified
    summary: "The Task 27 baseline could not be found"
    location: "unverified"
  - id: F023
    severity: note
    category: test-coverage
    summary: "An existing load test exercises the budget path that D10 changes, and no task names it"
    location: "tests/load/test_sdk_budget_bound.py:41-74"
  - id: F024
    severity: pass
    category: sequencing
    summary: "Test-with pattern and commit markers"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - id: F025
    severity: pass
    category: existing-code
    summary: "Existing-code claims in the task file check out"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - id: F026
    severity: pass
    category: coverage
    summary: "Success criteria map to tasks, with the gaps noted above"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
---

# Review: tasks — slice 951

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] `ContextReport.to_dict` raises when no window or limits were read, so the provider-failure path crashes

Task 7 (line 115) defines `warn_tokens` as `int(warn_share × window)` and gives a None rule only for `window_tokens`. The window is None in three cases the plan reaches. The window read fails (task line 189). The rotate-over-ceiling error fires in step 1 (line 187), before `begin_dispatch` has stored limits. Any reconnect clears the window (task line 98). Task 24 (line 282) stamps `stamp_context` on the provider-failure result inside the `except ProviderError` branch at dispatch.py:726–741. So `int(0.8 × None)` raises `TypeError` inside the handler, and an unread `limits` raises `AttributeError` on `rotate_tokens`. The exception escapes to `execute()`'s catch-all (dispatch.py:521–529) and the step loses its provider classification. Design line 367 requires a window-read failure to "fail the dispatch with a provider error naming the window read", and design line 352 requires the block on every result after the model switch. As written, neither holds. Fix: state that `rotate_tokens`, `ceiling_tokens` and `warn_tokens` are null when unread, and add a Task 8 test that calls `to_dict()` on a gauge with no window or limits.

### [FAIL] `background_shell_guard` and `context_ceiling` import each other

Task 9 (line 130) has `rotation_hook` in `context_ceiling.py` read `background_shell_guard.BASH_TOOL`. Task 13 (line 172) has `pipeline_hooks(gauge, cwd)` in `background_shell_guard.py` use `rotation_hook`. `BASH_TOOL` is defined at background_shell_guard.py:18 and `pipeline_hooks` at :43–45. With top-level imports in both modules, whichever loads first sees a partly initialised module, and the `from … import` raises `ImportError`. Design lines 98 and 118 do not say where the tool name lives either. Fix: state where the `"Bash"` constant lives, or make one of the two imports lazy, in Task 9 and Task 13.

### [CONCERN] Required `context_gauge` and `gauge` fields sit after defaulted fields in two dataclasses

`SDKExecutionSession` is a plain `@dataclass` with defaulted fields from line 182 onward (`effort`, `current_model`, `cost_meter`, …). Task 13 (line 169) makes `context_gauge` required with no default. A non-default field after a default field raises `TypeError` at class creation. The same applies to `DispatchTurns` (sdk_turns.py:170–191). Task 13 (line 170) says the gauge is a constructor argument "as it does `cost_meter`", but `cost_meter` uses `default_factory`. Copying that pattern would make `DispatchTurns` silently build a second gauge, so the hook and the feed would diverge. Fix: state that the field goes before the first default, or use `kw_only=True`, and that `DispatchTurns` takes no default.

### [CONCERN] `observe` has a required `enforce` argument that the wiring never passes, and the path that carries `enforce_ceiling` to `collect` is unspecified

Task 5 (line 93) defines `observe(tokens, message_id, *, enforce)` with no default. Task 13 (line 170) has `collect` call `gauge.observe` without `enforce`, which raises `TypeError` for every assistant message. Task 14's stream test would hit it. Task 15 (line 190) says `DispatchTurns.collect` "passes `enforce_ceiling` through", but `collect(msg)` takes only the message. The call chain is `dispatch` → `_query_and_collect` → `_collect_turns` → `_read_turn` → `turns.collect` (sdk_session.py:292–296, 304, 407, 458), so the flag must be stored on `DispatchTurns` or threaded through four functions. Neither task says which. Fix: have `dispatch` construct `DispatchTurns` with the flag, as it already passes `cost_meter` (sdk_session.py:279).

### [CONCERN] The background counters double-count after a pre-check return

`dispatch` zeroes `background_tasks_stopped` and `background_shells_running` after it builds `DispatchTurns` (lines 280–281). It sets `background_tasks_waited` in a `finally` on the query path only (line 289). Task 15 step 2 (line 188) returns `ceiling_reached` before any query, so the previous dispatch's counter values survive on the session. Task 21 (line 251) sums the counters over the loop's dispatches and captures but does not say when to read them. If they are read after each call, the stale values are added again. Design line 156 says `dispatch` resets the counters each time, but the task file does not carry that into step 2. Fix: state that the pre-check zeroes the three counters, and that Task 21 reads them immediately after each dispatch or capture.

### [CONCERN] A subagent's Bash commit does not refresh the stored HEAD, so an earlier commit can trigger a later rotation

Task 9 step 1 (line 128) returns `{}` for a subagent call before step 3 reads HEAD. A subagent commit therefore never updates `gauge.head`. The next main-thread Bash call then sees that commit as a move. If the subagent committed before the rotate line was crossed, the session rotates with no main-agent commit after the line. That breaks design success criterion line 355 ("a commit made before the rotate line is passed does not rotate the session"). Task 10 has no case for it. Fix: refresh `gauge.head` on every Bash call and apply the stop logic only to main-thread calls. Add the case to Task 10.

### [CONCERN] Usage warnings fire on every message, not once per dispatch

Task 2 (line 61) says a malformed value "warns as `_usage_int` does today". `_usage_int` logs a WARNING on every call (usage.py:91). `read_context_tokens` runs on every main-agent assistant message (task line 170, design line 196), so one malformed field logs once per request, potentially hundreds of times per dispatch. `DispatchTurns.fold_result` already guards the same warning with `usage_warned` (sdk_turns.py:220–225). Fix: state the once-per-dispatch guard, or say the per-message warning is intended.

### [CONCERN] A missing template raises outside any handler, so its failure has no `context` block

Task 24 (line 280) renders `rotation_instructions` after the model switch and outside the `try` at dispatch.py:723–741. A missing template raises `FileNotFoundError` (compaction_templates.py:62–65). Nothing on that path catches it, so it reaches the `execute()` catch-all at dispatch.py:521–529, which returns a result with no metadata. Task 24 (line 284) says the step "fails through the existing failure path", but that path produces no `context` block, which breaks design line 352. Fix: name the exception, have `rotation_instructions` raise `ProviderError`, and render inside the `try`, or stamp the block in the catch-all.

### [CONCERN] Task 24's "~50 lines" target is far from the current method, and the extraction is not specified

`_dispatch_via_session` spans dispatch.py:656–779, about 124 lines. Task 24 (line 285) asks for "~50 lines … extract a helper if not" without saying what to extract. The new code adds about ten lines (`ContextReport`, `rotation_instructions`, the partial binding, four stamp calls). So the task really means extracting about 75 lines, which is most of its work. `_provider_failure` (dispatch.py:531–569, about 38 lines) is already within budget.

### [CONCERN] A reconnect that fails the budget check leaves a broken client marked usable

`_ensure_usable` sets `unusable_reason = None` (line 644), then calls `_reconnect`. Task 17 (line 209) makes `_reconnect` raise `BudgetExhaustedError` before disconnecting when the remainder is zero or less, and says the session "is not marked unusable". On this path the session was unusable before the call, and the flag is already cleared. The next dispatch then runs on the stalled client with no fast fail. Fix: restore `unusable_reason` when the budget check raises, or clear it only after `_reconnect` succeeds.

### [CONCERN] Budget exhaustion on the other reconnect paths is swallowed or left unstamped

Task 17 (line 211) stamps only the compact action. `_reconnect` is also reached from two other places. `emit.py:155` calls `compact(summary=text)`, and `_emit_rotate` catches `Exception` and returns `EmitResult(ok=False)` (lines 161–169). `summary.py:175` calls `seed_context` for restore, and the failure at summary.py:176–186 carries no `cost_cap_stamp`. Design line 294 says the cap applies "to every rotation". Fix: name both call sites in Task 17 and state, for each, whether the exhaustion propagates or is stamped `COST_CAP`.

### [CONCERN] The compact action discards the summary capture's spend when the reconnect budget fails

`compact()` captures the summary, which spends tokens, and then `_reconnect` raises `BudgetExhaustedError` (task line 209). The compact action's catch-all returns `failed_metadata` with only the effort (compact.py:97–106). The capture's telemetry is lost and never recorded. The run's known spend, which the cap in `pipeline.max_cost_usd` counts (keys.py:191–203), is therefore under-counted on the very failure D10 introduces. Task 17 (line 211) adds only the cost-cap stamp. Fix: attach the capture's telemetry to the error, as `dispatch` does, and record it in `failed_metadata` with `stamp`.

### [CONCERN] No test covers the dispatch-path budget failure that the design names

Design line 369 requires that a rotation into a zero remaining budget leaves "the step … with `FailureKind.COST_CAP` and the session still has its connected client". Task 18 (line 218) tests only the compact action. Task 25 (lines 288–292) has no budget case. The existing test at test_sdk_budget.py:102–112 already maps a dispatch-level `BudgetExhaustedError` to `COST_CAP`, and that mapping holds on the rotation path because `BudgetExhaustedError` is a `ProviderError` (providers/errors.py:73), not a `ClaudeSDKError`. Fix: add a dispatch case that rotates into an exhausted budget and asserts `failure_kind: cost_cap` with the client still connected.

### [CONCERN] Task 16 needs the fake to run the installed `PostToolUse` hook, and no task supplies that

Task 16 (line 196) says "with the hook invoked by the fake". `ScriptedClient` only plays messages (conftest.py:240–272), and `scripted_session` builds options with no hooks (conftest.py:281–284). Task 12 (lines 161–163) adds only `get_context_usage`. Neither Task 12 nor Task 16 says how the fake reaches the hook that `open_pipeline_session` installs. Fix: have Task 12 give the fake a way to call `options.hooks["PostToolUse"]` mid-stream, or have Task 16 build the session through `open_pipeline_session` with a patched client, and say which.

### [NOTE] Task 5 lists the HEAD-unreadable flag as session state but leaves it out of the reset list

Line 91 puts "HEAD-unreadable logged" under session state. Line 98 lists what `reset_connection()` clears and omits it. Design line 97 says reset clears session state, which includes that flag (design line 93), while design line 336 says the WARNING is once per session. The task follows the second reading only implicitly. State it, so Task 6 can test it.

### [NOTE] Some success criteria have no direct test

(a) Design line 356 requires a ceiling rotation to be logged at WARNING. Only the live walkthrough (task line 305) checks it. Task 22 (lines 256–264) has no log assertion. (b) Design line 357 requires that with HEAD unreadable the ceiling still rotates. No task tests that combination. (c) Design line 360 requires the pre-check path's seed to be the captured summary. Task 22 line 264 does not assert it.

### [NOTE] Task 15's broad `except` needs the project's `noqa`

The lint config selects `BLE`, and the existing broad catches carry `# noqa: BLE001` (sdk_session.py:243, 497, 551). Task 15 line 189 says `except Exception` with a comment, and every commit must pass `ruff check` (task line 39). Add the `noqa` to the task text.

### [NOTE] The probe file falls under the ruff gate, and Task 1 says to keep it unchanged

Task 1 (line 52) says to add the probe "unchanged", while every commit runs `ruff format` (line 39). The ruff config has no exclude for `scripts/`. I could not run ruff here, so I have not confirmed the file is already format-clean. If `ruff format` changes it, Task 1 should say that is allowed.

### [NOTE] Task 1's version checks already pass; only the specifier changes

`uv.lock` already records `claude-agent-sdk` 0.2.179 and `.venv` has 0.2.179 installed. The `uv pip show` check in Task 1 (line 51) passes now. What changes is the specifier in `pyproject.toml:29` and the lock's `requires-dist` metadata.

### [NOTE] The design says `_provider_failure` has three other callers; the code has two

Design line 310 says "three other callers". Outside `_dispatch_via_session` the call sites are dispatch.py:493 and :1074, which is two. The task file does not rely on the count, so this is not a task defect.

### [NOTE] Task 13 is large but cohesive, and splitting it would not help

Task 13 (lines 168–177) changes three source modules and names nine test files, all needing a gauge. The required-field change breaks them together, so splitting would leave a broken intermediate state. The task is acceptable as written; the placement fix above is what it needs.

### [NOTE] The Task 27 baseline could not be found

Task 27 line 315 quotes the baseline for `run-20261123-p6-ca3ac353`. Design line 372 gives the same figures. I looked under `~/.config/squadron/runs` and found no run file, so those numbers are unchecked.

### [NOTE] An existing load test exercises the budget path that D10 changes, and no task names it

`_BudgetedClient` subclasses `ScriptedClient`, so Task 12 covers it. It does not rotate, so it should be unaffected. The full-suite run in Task 26 (line 300) includes it. Naming it in Task 18 would make the check explicit.

### [PASS] Test-with pattern and commit markers

Each implementation task is followed by its test task: 2→3, 5→6, 7→8, 9→10, 15→16, 17→18, 19→20, 21→22, 24→25. The 15 `**Commit**:` markers (lines 55, 72, 83, 124, 146, 154, 166, 184, 204, 221, 239, 267, 295, 310, 321) each follow a completed, tested group. Task 4 is the exception: its tests sit inside the task and its commit is at line 83.

### [PASS] Existing-code claims in the task file check out

Verified against the code: `_usage_int` and the key constants (usage.py:22–23, 84), and the prompt sum in `read_result_usage` (usage.py:47–52). `get_positive_int_config` and `get_open_unit_interval_config` (config/manager.py:162, 167). `cost_cap_stamp` (failure_kind.py:62), `_CLASS_OF_KIND` (replay/outcome.py:53), `BASH_TOOL` and `pipeline_hooks()` (background_shell_guard.py:18, 43), `read_head` (head_stamp.py:26). `load_compaction_template`, `render_instructions` and `render_with_params` (compaction_templates.py:35, 85; compact_render.py:22). The `continue_until_finished` signature (implement_progress.py:98) and the two stamps in `_provider_failure` (dispatch.py:550–551). `ProviderError` takes `telemetry` (providers/errors.py:27). `ScriptedClient`, `_make_client` and every test file Task 13 names exist. The probe's keys match the Task 12 fixture keys, and its hook reads `tool_name` and `agent_id` (probe lines 50, 66, 82). The 0.2.179 SDK has `get_context_usage` (client.py:504), `ContextUsageResponse.rawMaxTokens` (types.py:1035–1051), `AssistantMessage.message_id` (types.py:1397) and hook `agent_id` (types.py:344). `minimal.yaml` and `item-reset.yaml` have no `{keep_section}` slot, as Task 20 expects. `P6`, `P56` and `P456` exist, and `sq run` has `--validate`.

### [PASS] Success criteria map to tasks, with the gaps noted above

Each functional and technical criterion in design lines 352–391 has a task. The gaps are the dispatch-path budget test (design line 369), the ceiling WARNING unit test (356), the pre-check seed (360) and the unreadable-HEAD-plus-ceiling case (357). The integration criteria (lines 395–396) map to Tasks 4 and 25. Scope creep: none found. Everything in the task file traces to a criterion or a named decision.

### Run Digest

- Response length: 29740 chars
- Response is newline-free: no
- Tool calls made: 70
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 71
- Tokens — prompt / cached / cache write / completion / reasoning: 4810081 / 4533656 / 276367 / 162411 / not computed
- Duration: 748.3 s
- Cost: $0.76 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
