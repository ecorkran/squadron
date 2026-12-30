---
docType: review
layer: project
reviewType: slice
slice: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261124
dateUpdated: 20261124
reviewedSha: 733575b0b37aaa116764aecf34ae8b0f046be2e7
reviewedBlob: 15f5a59b947a4f7ee65e9dd2220e4066337fbc9c
reviewedBlobCurrent: false
parentBlob: 9617671b21caa416b9f4d4a8b8d8aa60bf1a977f
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 76
injected:
  - key: input
    path: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 30150
    sha256: afcd8521c47fed22a6cec77ee937a45a78ee2cd87309f545226d9bc856171fcd
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/pipeline/background_shell_guard.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/replay/outcome.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/config/manager.py"
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-squadron/1eb7bc14-dd24-4a79-b04c-3679142e78f1/tool-results/toolu_01VvJ3tPC2x3w9rjWSG1GMyF.txt"
  - "src/squadron/pipeline/actions/compact.py"
  - "scripts/probes/context_ceiling.py"
  - "src/squadron/providers/errors.py"
  - "src/squadron/pipeline/emit.py"
  - "src/squadron/pipeline/actions/summary.py"
  - "src/squadron/pipeline/run_session.py"
  - "src/squadron/pipeline/run_spend.py"
  - "src/squadron/pipeline/executor.py"
  - "tests/pipeline/conftest.py"
  - "tests/pipeline/test_background_shell_guard.py"
  - "tests/pipeline/test_sdk_session.py"
  - "src/squadron/pipeline/summary_context.py"
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - "tests/replay/test_outcome.py"
  - "tests/config/test_cli_config.py"
searches:
  - "grep read_result_usage|_usage_int|def read_ in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{sdk_session,sdk_turns,usage,background_shell_guard,implement_progress,failure_kind,outcome,keys,dispatch}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/**/*plan*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files scripts/probes/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep continue_until_finished|_finish_implementation|_dispatch_via_session|_provider_failure|open_pipeline_session|SDKExecutionSession\\(|pipeline_hooks\\(|DispatchTurns\\(|SessionReply\\(|\\.compact\\(|capture_summary|seed_context\\(|_reconnect\\( in /Users/manta/source/repos/manta/squadron"
  - "grep FailureClass|FailureKind\\b|CONFIG_KEYS|get_open_unit_interval_config|def get_positive_int_config|def get_typed_config in /Users/manta/source/repos/manta/squadron"
  - "grep claude-agent-sdk|claude_agent_sdk in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep autoCompactEnabled|context ceiling|Context ceiling|context_ceiling in /Users/manta/source/repos/manta/squadron/DEVLOG.md"
  - "list_files **/claude_agent_sdk/**/{client,types}.py in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "grep name = \"claude-agent-sdk\"|version = \"0\\.2\\.\\d+\" in /Users/manta/source/repos/manta/squadron/uv.lock"
  - "grep get_context_usage|message_id|continue_|agent_id|rawMaxTokens|class AssistantMessage|class HookMatcher|class PostToolUseHookInput in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "list_files *.dist-info in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep def interrupt|def set_model|def get_server_info|async def in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "grep version in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_version.py"
  - "grep ContextUsageResponse|rawMaxTokens|message_id|parent_tool_use_id|continue_|agent_id|class AssistantMessage|class HookMatcher|usage: |max_budget_usd|class ClaudeAgentOptions in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep remaining_budget\\(|max_budget_usd|cost_cap_stamp|FAILURE_KIND_KEY\\] = FailureKind\\.COST_CAP|FailureKind\\.COST_CAP\\.value in /Users/manta/source/repos/manta/squadron/src"
  - "grep blank|empty summary|summary=\"\"|summary=\" \"|\\.strip\\(\\) == \"\" in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "list_files project-documents/user/**/*maintenance-and-refactoring*.md in /Users/manta/source/repos/manta/squadron"
  - "grep rotate the session|context ceiling|one dispatch in one SDK session|context_ceiling|#394|#399|#400 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep DispatchTurns\\(|ScriptedClient\\(|_make_client\\(|get_context_usage|rawMaxTokens in /Users/manta/source/repos/manta/squadron/tests"
  - "grep context|951|rotate|ceiling|^\\s*4[3-6][\\.\\)|]|44 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep typed_config\\(|get_typed_config\"|get_positive_int_config\"|_MOD\\}\\.get_ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep UNFINISHED_TASKS|unfinished_tasks|DispatchTurns\\( in /Users/manta/source/repos/manta/squadron"
  - "grep FailureClass\\b|failure_class in /Users/manta/source/repos/manta/squadron"
  - "grep def .*unset|\"unset\"|name = \"squadron|squadron-ai|^\\[project\\.scripts\\]|^sq ?= in /Users/manta/source/repos/manta/squadron"
  - "grep runs\"|\"runs\"|completed_steps|action_results in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep DEVLOG|497|35\\.23|977|11 commits|eleven in /Users/manta/source/repos/manta/squadron/DEVLOG.md"
  - "grep @app\\.command|def run\\(|typer\\.Argument|typer\\.Option\\(\\s*$|\"--model\"|\"--verbose\"|\"-v\"|\"--slice\"|\"--index\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep runs_dir|def default_runs_dir|\\.config.*squadron.*runs|\"runs\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep \\{slice\\} in /Users/manta/source/repos/manta/squadron/src/squadron/data/compaction"
  - "grep compact\\.template|compact\\.instructions|minimal-sdk in /Users/manta/source/repos/manta/squadron/src"
  - "grep (?i).{0,140}(ceiling|rotat|context usage|context size).{0,220} in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep def _with_reply_contract|def _check_cli_error|_reply_artifact|outputs\\[\\\"response\\\"\\]|\\\"response\\\"\\)|get\\(\\\"response\\\"|AGENT_TEXT_KEY|agent_question in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def apply_reply_contract|def has_reply_contract in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep SDKExecutionSession\\(|spec=SDKExecutionSession|create_autospec\\(SDKExecutionSession|_finish_implementation\\(|_provider_failure\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep SDKExecutionSession\\(|spec=SDKExecutionSession in /Users/manta/source/repos/manta/squadron/src"
  - "grep get_positive_int_config in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep def sdk_text|def sdk_result|usage=|message_id|AssistantMessage\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/conftest.py"
  - "grep FailureClass\\b|failure_class|UNFINISHED_TASKS|unfinished_tasks|COST_CAP|TOOL_ISOLATION in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/replay_models.py"
  - "grep FailureClass\\b|failure_class|_CLASS|COST_CAP|TOOL_ISOLATION|cost_cap in /Users/manta/source/repos/manta/squadron/src/squadron/cli/replay_views.py"
  - "grep FailureClass\\b|failure_class in /Users/manta/source/repos/manta/squadron/src/squadron/replay/runner.py"
  - "grep PostToolUse|rawMaxTokens|1,000,000|1000000|stop_reason|get_context_usage|context_ceiling in /Users/manta/source/repos/manta/squadron/DEVLOG.md"
  - "grep len\\(CONFIG_KEYS\\)|list\\(FailureKind\\)|list\\(FailureClass\\)|for .* in FailureKind\\b|for .* in FailureClass\\b|\\.hooks\\b|PreToolUse\"\\]|config list|\"pipeline\\.background_idle_timeout_s\",\\s*$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep FailureKind in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_test_first.py"
sectionsInDocument: 38
sectionsCovered: 36
sectionsNotCovered:
  - "Implementation Details"
  - "Risk Assessment"
effort: xhigh
turns: 77
promptTokens: 5254466
cachedTokens: 5009088
cacheWriteTokens: 245312
completionTokens: 143503
durationSeconds: 810.4
costUsd: 0.735271
costBasis: provider
runId: run-20261124-p4-541eb8c1
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Rotation loop nests the prior rotation prompt, growing it by a full step prompt per rotation"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:138"
  - id: F002
    severity: concern
    category: error-handling
    summary: "Summary-capture spend is dropped when `compact()` fails, and the blank-summary check's scope is unclear"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:107"
  - id: F003
    severity: concern
    category: state
    summary: "Budget decrement runs after the old client is disconnected, leaving the session in a broken state"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:244"
  - id: F004
    severity: concern
    category: architecture
    summary: "D10 mutates `base_options` in place and repeats an existing budget check"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:244"
  - id: F005
    severity: concern
    category: correctness
    summary: "Required gauge field and `DispatchTurns` argument are placed in dataclasses whose fields all have defaults"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:103"
  - id: F006
    severity: concern
    category: under-specification
    summary: "`ContextGauge` does not hold the values its methods need"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:83-88"
  - id: F007
    severity: concern
    category: integration
    summary: "The combined reply carries the rotation summary into step output and reply-contract consumers"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:142"
  - id: F008
    severity: concern
    category: scope
    summary: "\"Every dispatch on the persistent session\" is not what the design delivers"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:51"
  - id: F009
    severity: concern
    category: error-handling
    summary: "The summary capture is exempt from the stop and has no bound of its own"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:130"
  - id: F010
    severity: concern
    category: correctness
    summary: "The mean-context measurement may mix subagent spend with main-agent requests"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:274"
  - id: F011
    severity: concern
    category: integration
    summary: "Dependencies on other slices' code are missing from the design"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:287"
  - id: F012
    severity: concern
    category: scope
    summary: "One-shot SDK dispatch is excluded, which narrows plan entry 44"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:57"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Mechanism count is heavier than the plan's effort and the architecture's lighter-weight guideline"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:88-90"
  - id: F014
    severity: concern
    category: architecture
    summary: "The ceiling's `PostToolUse` matcher is registered in the issue #199 shell-guard module"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:109"
  - id: F015
    severity: note
    category: error-handling
    summary: "Warning on each malformed usage field is not guarded"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:179"
  - id: F016
    severity: note
    category: documentation
    summary: "The rotation bound is titled \"per dispatch\" but counts per step"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:215"
  - id: F017
    severity: note
    category: testing
    summary: "Test plan does not say how the hook-stop path gets exercised, and the shared patch helper reaches the new read"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:317"
  - id: F018
    severity: note
    category: documentation
    summary: "The probe is untracked but the design's walkthrough and D4 depend on it"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:333"
  - id: F019
    severity: note
    category: documentation
    summary: "Baseline figures and the window value are not verifiable from the repo"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:309"
  - id: F020
    severity: pass
    category: correctness
    summary: "SDK surface and existing-code claims check out"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:73-75"
  - id: F021
    severity: pass
    category: architecture
    summary: "Architecture alignment: the SDK floor bump and config keys are in scope, and no NFR applies"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:114"
---

# Review: slice — slice 951

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Rotation loop nests the prior rotation prompt, growing it by a full step prompt per rotation

Step 8 sends `prompt` on each pass, and step 12 reassigns it: `prompt = rotation_prompt(step_prompt, interrupted=prompt)`. On the first rotation, `prompt` is the caller's prompt, so the notice carries it only if it differs from the step prompt (D6, line 208). On the second rotation, `prompt` is the first notice-plus-step-prompt, which differs from the step prompt, so the notice appends it again. Each rotation adds one more copy of the step prompt to the next fresh session's first request. After six rotations (the design's own estimate at the default ceiling), that request carries six copies. It can then exceed the ceiling, and the first-request bound at line 136 reports it as a `ContextCeilingError`. Fix: keep the caller's prompt in its own variable and pass that as `interrupted` on every rotation.

### [CONCERN] Summary-capture spend is dropped when `compact()` fails, and the blank-summary check's scope is unclear

Line 107 makes `compact()` raise on a blank captured summary before `_reconnect`. Line 143 re-raises a reconnect `ClaudeSDKError` as `ProviderError`. Neither says the capture's spend survives. `compact()` holds the capture's `SessionReply` in a local (`src/squadron/pipeline/sdk_session.py:608-614`), so a raise discards its telemetry. `dispatch` attaches telemetry only to errors raised inside `dispatch` (`sdk_session.py:284-287`). Line 307 requires the step's usage to include captures, and `RunSpend` tallies only what the step records (`src/squadron/pipeline/run_spend.py:117-141`), so the run's cap undercounts by the lost spend. Lines 144 and 146 also need the loop to read the capture's background counters right after `compact()` returns, before the next dispatch resets them. The design does not say so.

Scope: line 107 says the check "holds for every caller of the rotate flow," but `src/squadron/pipeline/emit.py:155-159` calls `compact(summary=text)`, which captures nothing, so the check never runs there. A blank rotate emit still seeds an empty summary. The design should say which callers the check covers.

### [CONCERN] Budget decrement runs after the old client is disconnected, leaving the session in a broken state

Line 244 lowers the budget "before it builds the new client." In `_reconnect`, the old client is disconnected first (`src/squadron/pipeline/sdk_session.py:649`). A `BudgetExhaustedError` raised after that leaves `self.client` pointing at a disconnected client. The check also sits outside `_reconnect`'s own try (`sdk_session.py:655-662`), so nothing sets `unusable_reason`, and `_ensure_usable` does not replace the client.

The compact action catches the error as a plain failure and stamps no `failure_kind` (`src/squadron/pipeline/actions/compact.py:96-106`). `executor._crossed_cost_cap` (`src/squadron/pipeline/executor.py:2408-2413`) then does not end the run under the CONTINUE item policy, so the next item dispatches on the disconnected client. Line 306's success criterion (`FailureKind.COST_CAP`) is met only on the dispatch path. Fix: check the remainder before line 649, and stamp the compact action's failure with `cost_cap_stamp` (or state that it is classified otherwise).

### [CONCERN] D10 mutates `base_options` in place and repeats an existing budget check

`base_options` is documented as the unseeded configuration every client is built from (`src/squadron/pipeline/sdk_session.py:173-175`). `_seeded_options` says `base` is never mutated and uses `dataclasses.replace` (`sdk_session.py:110-125`). Line 244 changes `base_options.max_budget_usd` in place, which breaks that invariant. Use `dataclasses.replace` and store the result, or keep the remaining budget in its own field.

The "remainder zero or less raises `BudgetExhaustedError`" check repeats `run_spend.remaining_budget` (`src/squadron/pipeline/run_spend.py:69-83`), which already does this with the cap and spend in the message. Reuse it, or factor out a shared helper.

### [CONCERN] Required gauge field and `DispatchTurns` argument are placed in dataclasses whose fields all have defaults

Line 103 makes `context_gauge` a required field of `SDKExecutionSession`, and line 101 makes the gauge a constructor argument of `DispatchTurns`. In both classes every existing field has a default (`src/squadron/pipeline/sdk_session.py:178-197`; `src/squadron/pipeline/sdk_turns.py:170-191`). A field without a default after them raises `TypeError` at class definition. The design must say where the field goes (before the first defaulted field) or use `kw_only=True`. Line 101 says the gauge is passed "as it does cost_meter," but `cost_meter` has a default.

### [CONCERN] `ContextGauge` does not hold the values its methods need

`begin_dispatch(ceiling, warn_share)` and `observe(tokens, message_id)` take the ceiling and warn threshold, but the listed state (lines 84-86) does not store them. `observe` therefore cannot decide the WARNING or the stop at line 125. Step 3 (line 124) reads the window but does not say it is stored on the gauge. Line 180 counts requests by distinct `message_id`, which needs a set of seen IDs for the dispatch, and that set is not in the listed state. The duplicate-message-ID test at line 313 cannot pass without it. The design should list every stored field and say which method sets it.

### [CONCERN] The combined reply carries the rotation summary into step output and reply-contract consumers

Line 142 says replies are combined, "the summary's included." The combined text becomes `outputs["response"]` (`src/squadron/pipeline/actions/dispatch.py:745-776`). Two consumers the design does not mention read it:
- `apply_reply_contract` writes the whole response to the step's `reply_file` and parses it as JSON when the step asks for JSON (`src/squadron/pipeline/actions/dispatch_io.py:260-289`).
- `summary_context._extract_content` quotes a dispatch's response in the summary step's input (`src/squadron/pipeline/summary_context.py:83`).

The summary is an internal capture of agent state, not work product. The design should say whether it is part of the response or kept out (in metadata or a separate field).

### [CONCERN] "Every dispatch on the persistent session" is not what the design delivers

Line 51 says the ceiling "applies to every dispatch on the persistent session." Line 106 makes `capture_summary` call `dispatch(instructions, enforce_ceiling=False)`, and `capture_summary` is also the summary action's SDK path (`src/squadron/pipeline/actions/summary.py:334`). So a summary step runs on the persistent session with no pre-check, no stop, and no `context` block. Line 295 covers only `_dispatch_via_session` results, which the summary action does not produce. The design does not name this path or say it is excluded. Either exclude it in Scope and in the success criteria, or route it through the ceiling.

### [CONCERN] The summary capture is exempt from the stop and has no bound of its own

Lines 130 and 300 exempt the capture from the hook stop, and nothing else bounds it. The capture runs on a connection already at the ceiling, with the session's tools (the tool set is fixed at connect, `src/squadron/pipeline/actions/dispatch.py:672-676`). `SUMMARY_INSTRUCTIONS` (line 197) says to output only the summary, not to avoid tool calls. A capture that calls tools grows the same over-ceiling context with no stop and can reach the window, which is the failure issue #394 describes. The design should bound the capture (a higher hook limit or a request cap), or say why tool calls in it are impossible.

### [CONCERN] The mean-context measurement may mix subagent spend with main-agent requests

Line 274 defines mean context as the step's recorded prompt tokens divided by main-agent requests. The recorded usage is the sum of result-message usage (`src/squadron/providers/sdk/usage.py:27-59`). The design never says whether that sum includes subagent requests. Line 298 says subagent usage does not count toward the gauge. If the result total includes subagent requests, numerator and denominator cover different requests, and the mean is inflated for any step that uses subagents, including the amoeba run. The baseline at line 309 has no subagent requests, so the comparison would be unfair. The definition needs to be fixed before the measurement is taken.

### [CONCERN] Dependencies on other slices' code are missing from the design

Lines 287-289 say "158 and 932 as listed," and the frontmatter lists the same two (lines 6-8). The design changes or relies on code that other slices own:
- `continue_until_finished` (issue #293, `src/squadron/pipeline/implement_progress.py:98`);
- the background shell guard (issue #199, `src/squadron/pipeline/background_shell_guard.py`);
- `read_result_usage` and `SessionCostMeter` (slice 175, `src/squadron/providers/sdk/usage.py`);
- `remaining_budget` and the `COST_CAP` stamp (slices 424 and 947);
- the session-state settle logic (slice 947 D12, `src/squadron/pipeline/sdk_turns.py:204-251`), which decides when a stopped dispatch has finished;
- the idle timeouts (slice 174).

Name each one in Consumes, and in the frontmatter if it is a slice dependency.

### [CONCERN] One-shot SDK dispatch is excluded, which narrows plan entry 44

Plan entry 44 (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:516`) excludes "non-SDK dispatch paths, and usage limits (950)." It does not exclude the one-shot SDK dispatch (`src/squadron/providers/sdk/agent.py`). Line 57 defers that path to #400. The rotation argument holds, because a one-shot agent has no session to rotate. Record and warn do not need a session, though, and the plan's "Record" capability is stated for every dispatch. Either record and warn on the one-shot path in this slice, or record in the design that the plan's scope is narrowed, with the reason.

### [CONCERN] Mechanism count is heavier than the plan's effort and the architecture's lighter-weight guideline

Architecture 900 says maintenance slices are "lighter-weight" (line 41) and that feature areas belong to a feature initiative (line 33). Plan entry 44 is "Effort: 3/5." The bug fits the architecture's bug-fix scope, but this design has ten decisions, two new modules, changes to about a dozen existing modules, two config keys, a new failure kind and replay class, a new metadata block, a dependency floor bump, and a probe. Candidate cuts:
- **`ContextReport` and the absorb-twice protocol** (lines 90, 134, 137). Carry the dispatch's `requests` and `peak_tokens` on `SessionReply` and on `exc.telemetry`, the way spend already travels (`sdk_session.py:284-290`). That removes a class, two `finally` absorbs, and the gauge-zeroing rule.
- **`last_tokens` and `warn_tokens` in the metadata block** (lines 262-272). The measurement list (line 308) does not use them.
- **D1's "is it the smaller change" discussion** (lines 161-168). DEVLOG line 19 already records the finding.
- **The per-test enumeration** (lines 313, 322). The existing parametrized test `tests/replay/test_outcome.py:159-165` already covers every `FailureKind` member, so a separate replay test adds nothing once the mapping exists.

Keep the first-request bound (line 220; walkthrough step 4 depends on it) and the warning (plan entry 44 asks for it).

### [CONCERN] The ceiling's `PostToolUse` matcher is registered in the issue #199 shell-guard module

Line 109 puts the ceiling matcher in `background_shell_guard.pipeline_hooks(gauge)`. That module is the issue #199 guard for background shells (`src/squadron/pipeline/background_shell_guard.py:1-10`), and `pipeline_hooks()` is the composition point `open_pipeline_session` calls (`src/squadron/pipeline/sdk_session.py:703`). Registering the context hook there makes a shell-guard module depend on `context_ceiling` and take on the ceiling's concern. Move the composition to `sdk_session` (or a neutral hooks module) and keep the guard exporting only its own matcher.

### [NOTE] Warning on each malformed usage field is not guarded

`read_context_tokens` reads through `_usage_int`, which logs a warning on each malformed field (`src/squadron/providers/sdk/usage.py:84-92`). The reader runs on every main-agent message, so one malformed field can log hundreds of warnings in one dispatch. `DispatchTurns.fold_result` already guards its warning with `usage_warned` (`src/squadron/pipeline/sdk_turns.py:222-225`). Apply the same once-per-dispatch guard, or say the warning is intentionally per message.

### [NOTE] The rotation bound is titled "per dispatch" but counts per step

The heading says "Rotations per dispatch are bounded," but the text (lines 218-221) and Data Flow step 10 (line 136) count per step, through the step-level `ContextReport`. Change the heading to "per step."

### [NOTE] Test plan does not say how the hook-stop path gets exercised, and the shared patch helper reaches the new read

`ScriptedClient` never runs hooks (`tests/pipeline/conftest.py:240-272`), and `sdk_text` carries no usage or `message_id` (`tests/pipeline/conftest.py:138-144`). The hook-stop test at line 317 therefore has to call the hook by hand, which the design does not say. Separately, `_stall_patches` patches `sdk_session.get_positive_int_config` to 0.05 for every key (`tests/pipeline/test_sdk_session.py:1277-1283`). The new ceiling read uses the same name in the same module, so it gets 0.05 under that helper. No current test breaks, because the fakes carry no usage. A ceiling test cannot share that helper, though, and the design should say so.

### [NOTE] The probe is untracked but the design's walkthrough and D4 depend on it

`scripts/probes/context_ceiling.py` is untracked (`?? scripts/probes/context_ceiling.py` in the git status snapshot). Line 333 says the walkthrough can be re-run at any time, and D4 (line 187) cites it. Commit it with the slice's implementation.

### [NOTE] Baseline figures and the window value are not verifiable from the repo

The baseline (497 message IDs, peak 976,721, mean 541,092, $35.23, 170 items) and the claim that the probe saw 1,000,000 for both models (line 384) are not recorded in the repo. DEVLOG line 27 records only that the window is readable before any query. Treat these as unverified until the transcript and probe output are attached.

### [PASS] SDK surface and existing-code claims check out

Verified against the installed SDK (0.2.179, `.venv/lib/python3.13/site-packages/claude_agent_sdk/`): `ClaudeSDKClient.get_context_usage()` (`client.py:504`), `ContextUsageResponse.rawMaxTokens` (`types.py:1035-1051`), `AssistantMessage.usage` and `message_id` (`types.py:1389-1397`), the hook output `continue_` (`types.py:782-800`), and `agent_id` present only inside a subagent (`types.py:323-344`). Verified in the repo: the `KeyError` gap in `_CLASS_OF_KIND` (`src/squadron/replay/outcome.py:53-64,135-146`), `cost_cap_stamp` (`failure_kind.py:62-66`), the two `_provider_failure` stamps (`actions/dispatch.py:550-551`), the `{slice}` placeholder in `minimal-sdk` (`src/squadron/data/compaction/minimal-sdk.yaml:9`), and the `pyproject.toml` floor (`pyproject.toml:29`). The test-file list covers every file that constructs or mocks `SDKExecutionSession`.

### [PASS] Architecture alignment: the SDK floor bump and config keys are in scope, and no NFR applies

Architecture 900 lists dependency version bumps and operational configuration spanning subsystems as in scope (lines 26-29). The design's floor bump (line 69) and config keys (line 114) fit. The architecture states no NFRs (its scope and guidelines sections, lines 14-41), so the design owes no NFR restatement. A window that cannot be read fails explicitly (line 182), which matches the general rule against silent fallbacks.

### Run Digest

- Response length: 30496 chars
- Response is newline-free: no
- Tool calls made: 76
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 77
- Tokens — prompt / cached / cache write / completion / reasoning: 5254466 / 5009088 / 245312 / 143503 / not computed
- Duration: 810.4 s
- Cost: $0.74 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21

### Raw Response

I'll start by locating the code the design names, then check each claim against it.
Next I'll read the SDK usage module and the session code the design modifies.
The session and usage code matches the design's references in most places, with some differences I'll track. Next I'll read the hook, progress loop, failure classification and config files.
The hook, progress loop, failure-kind and replay classification files are read. Next I'll locate every caller and test the design says it changes, and check the SDK version it depends on.
The DEVLOG claim on `autoCompactEnabled` is recorded. Next I'll read the dispatch action where the design adds its stamps and rotation callable.
The dispatch path matches the design's description. I still need the full caller list, which was truncated, so I'll read the saved grep output and check the compact action.
The compact action's failure path matters here: it catches `Exception`, stamps only `effort_sent`, and drops any capture spend. Next I'll check the SDK the design depends on: `get_context_usage`, `message_id`, the hook input's `agent_id`, and the installed version.
The probe matches the design's description of it. Next I'll confirm the SDK API surface the design depends on in the installed package.
The grep returned nothing, which is suspicious for a package that has `client.py`. I'll check the installed SDK directly.
`get_context_usage` is present in 0.2.179. I'll check the types the design relies on, specifically `ContextUsageResponse`, `AssistantMessage` fields, and the hook output shape.
The SDK surface checks out: `get_context_usage`, `usage`, `message_id`, `continue_`, `rawMaxTokens`, and `BudgetExhaustedError` as a `ProviderError`. Next I'll check the other `compact()` caller, the summary action's use of `capture_summary`, and how the run's cost cap reaches `open_pipeline_session`.
`remaining_budget` in `run_spend.py` already implements the budget-exhausted check that D10 proposes to re-implement, and `RunSpend` tallies action usage for the run-level cap. Next I'll confirm how the executor passes the budget and reacts to `COST_CAP`, and whether any test pins blank-summary or hook-equality behavior.
The executor computes the session's budget through `remaining_budget` at line 689. I'll read that block and the two places the executor handles `COST_CAP`, to see whether a run continues after a budget failure.
The executor's `_crossed_cost_cap` ends a run only on a `COST_CAP`-stamped failure. That makes the compact action's unstamped budget failure matter. Next I'll find the slice plan the design cites, entry 44, and check whether it matches the design's stated scope.
The test fakes use `AsyncMock` clients, so the `get_context_usage` addition the design requires is real work. Next I'll read the slice plan entry the design cites and the `ScriptedClient` fake.
`ScriptedClient` has no `get_context_usage`, so every dispatch test on it fails until the fake is updated, as the design says. I also see a `typed_config` stub that raises on unlisted keys. I'll check where it's used, along with the test for the hook and the background-shell guard.
The guard test's `hooks ==` assertion and the `pipeline_hooks()` call both break under the design, as it notes. Next I'll check whether other code enumerates failure kinds, since a new `FailureKind` value would need to be classified there too.
The design's `interrupted=prompt` in the rotation loop looks like it reuses a reassigned variable, which I'll confirm against the design text next. First I'll verify the operator commands in the walkthrough and the replay consumers the design touches.
`sq config unset` exists and the package name matches. Next I'll check the `sq run` argument shape the walkthrough uses (`P6 <slice-index>`, `--model`, `-v`) and the run-state path it reads with `jq`.
The walkthrough's CLI shape checks out: `sq run` takes a pipeline and target, `--model`, and `-v`, and the run state lives under `~/.config/squadron/runs`. Next I'll verify the D5 claim about the `minimal-sdk` template and the plan entry the design cites.
The plan entry is at line 516 of the slice plan, and it names three capabilities and "Effort: 3/5". The design also adds a one-shot exclusion the plan doesn't name. Next I'll check whether the combined reply, which the design says includes the rotation summary, feeds an artifact or a parser.
`apply_reply_contract` parses the reply text, and `summary_context.py:83` reads `outputs["response"]`. Both would see the rotation summary if the design's "summary's included" holds. I'll confirm what the second consumer does with it.
`summary_context._extract_content` takes the dispatch `response` verbatim, so the summary would flow into later summary inputs. I'll check whether `apply_reply_contract` writes the whole reply into an output file.
Confirmed: `apply_reply_contract` writes the full response to `reply_file`, so a summary folded into the reply would land in that file. Next I'll make sure the test-file list in the design is complete, since the design enumerates the files it expects to change.
The design's test list covers the files that construct sessions or mock them. Next I'll check one hidden coupling: a test patches `sdk_session.get_positive_int_config` to a fixed value, and the design's new ceiling read will call the same name.
The stall-test helper patches `sdk_session.get_positive_int_config` to 0.05 for every key, and the design's ceiling read will use that same name. I'll check whether the fake assistant messages carry usage, which decides whether that patch actually changes behavior.
The fake assistant messages carry no usage, so the 0.05 patch does not change existing stall tests today. Last, I'll check whether the replay reporting code keys on `FailureClass` members. A new member would need a mapping there too.
The replay record stores `failure_class` as a plain string, so the new `FailureClass` member needs no further mapping. Last check: whether the DEVLOG records the probe results the design cites, so I can tell which claims rest on evidence.
The DEVLOG records the probe results the design cites, and the window figure of 1,000,000 is not in it. Before writing up, I'll check the remaining pins the design's changes would move: exhaustive enum and config-key counts, hook-dict assertions, and snapshot tests of `sq config list`.
Two pins may move: an exhaustive parametrize over the pipeline `FailureKind`, and a `config list` test. I'll read both and confirm which `FailureKind` the benchmark test imports.
## Summary

Verdict: **FAIL**. The rotation loop, as written, nests its prompt on every rotation, so the fix has to land before implementation. The rest is 13 CONCERN items on the design's gaps and its fit with the plan and architecture. The SDK surface and most code references check out against the repo.

## Findings

### [FAIL] Rotation loop nests the prior rotation prompt, growing it by a full step prompt per rotation
category: correctness
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:138

Step 8 sends `prompt` on each pass, and step 12 reassigns it: `prompt = rotation_prompt(step_prompt, interrupted=prompt)`. On the first rotation, `prompt` is the caller's prompt, so the notice carries it only if it differs from the step prompt (D6, line 208). On the second rotation, `prompt` is the first notice-plus-step-prompt, which differs from the step prompt, so the notice appends it again. Each rotation adds one more copy of the step prompt to the next fresh session's first request. After six rotations (the design's own estimate at the default ceiling), that request carries six copies. It can then exceed the ceiling, and the first-request bound at line 136 reports it as a `ContextCeilingError`. Fix: keep the caller's prompt in its own variable and pass that as `interrupted` on every rotation.

### [CONCERN] Summary-capture spend is dropped when `compact()` fails, and the blank-summary check's scope is unclear
category: error-handling
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:107

Line 107 makes `compact()` raise on a blank captured summary before `_reconnect`. Line 143 re-raises a reconnect `ClaudeSDKError` as `ProviderError`. Neither says the capture's spend survives. `compact()` holds the capture's `SessionReply` in a local (`src/squadron/pipeline/sdk_session.py:608-614`), so a raise discards its telemetry. `dispatch` attaches telemetry only to errors raised inside `dispatch` (`sdk_session.py:284-287`). Line 307 requires the step's usage to include captures, and `RunSpend` tallies only what the step records (`src/squadron/pipeline/run_spend.py:117-141`), so the run's cap undercounts by the lost spend. Lines 144 and 146 also need the loop to read the capture's background counters right after `compact()` returns, before the next dispatch resets them. The design does not say so.

Scope: line 107 says the check "holds for every caller of the rotate flow," but `src/squadron/pipeline/emit.py:155-159` calls `compact(summary=text)`, which captures nothing, so the check never runs there. A blank rotate emit still seeds an empty summary. The design should say which callers the check covers.

### [CONCERN] Budget decrement runs after the old client is disconnected, leaving the session in a broken state
category: state
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:244

Line 244 lowers the budget "before it builds the new client." In `_reconnect`, the old client is disconnected first (`src/squadron/pipeline/sdk_session.py:649`). A `BudgetExhaustedError` raised after that leaves `self.client` pointing at a disconnected client. The check also sits outside `_reconnect`'s own try (`sdk_session.py:655-662`), so nothing sets `unusable_reason`, and `_ensure_usable` does not replace the client.

The compact action catches the error as a plain failure and stamps no `failure_kind` (`src/squadron/pipeline/actions/compact.py:96-106`). `executor._crossed_cost_cap` (`src/squadron/pipeline/executor.py:2408-2413`) then does not end the run under the CONTINUE item policy, so the next item dispatches on the disconnected client. Line 306's success criterion (`FailureKind.COST_CAP`) is met only on the dispatch path. Fix: check the remainder before line 649, and stamp the compact action's failure with `cost_cap_stamp` (or state that it is classified otherwise).

### [CONCERN] D10 mutates `base_options` in place and repeats an existing budget check
category: architecture
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:244

`base_options` is documented as the unseeded configuration every client is built from (`src/squadron/pipeline/sdk_session.py:173-175`). `_seeded_options` says `base` is never mutated and uses `dataclasses.replace` (`sdk_session.py:110-125`). Line 244 changes `base_options.max_budget_usd` in place, which breaks that invariant. Use `dataclasses.replace` and store the result, or keep the remaining budget in its own field.

The "remainder zero or less raises `BudgetExhaustedError`" check repeats `run_spend.remaining_budget` (`src/squadron/pipeline/run_spend.py:69-83`), which already does this with the cap and spend in the message. Reuse it, or factor out a shared helper.

### [CONCERN] Required gauge field and `DispatchTurns` argument are placed in dataclasses whose fields all have defaults
category: correctness
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:103

Line 103 makes `context_gauge` a required field of `SDKExecutionSession`, and line 101 makes the gauge a constructor argument of `DispatchTurns`. In both classes every existing field has a default (`src/squadron/pipeline/sdk_session.py:178-197`; `src/squadron/pipeline/sdk_turns.py:170-191`). A field without a default after them raises `TypeError` at class definition. The design must say where the field goes (before the first defaulted field) or use `kw_only=True`. Line 101 says the gauge is passed "as it does cost_meter," but `cost_meter` has a default.

### [CONCERN] `ContextGauge` does not hold the values its methods need
category: under-specification
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:83-88

`begin_dispatch(ceiling, warn_share)` and `observe(tokens, message_id)` take the ceiling and warn threshold, but the listed state (lines 84-86) does not store them. `observe` therefore cannot decide the WARNING or the stop at line 125. Step 3 (line 124) reads the window but does not say it is stored on the gauge. Line 180 counts requests by distinct `message_id`, which needs a set of seen IDs for the dispatch, and that set is not in the listed state. The duplicate-message-ID test at line 313 cannot pass without it. The design should list every stored field and say which method sets it.

### [CONCERN] The combined reply carries the rotation summary into step output and reply-contract consumers
category: integration
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:142

Line 142 says replies are combined, "the summary's included." The combined text becomes `outputs["response"]` (`src/squadron/pipeline/actions/dispatch.py:745-776`). Two consumers the design does not mention read it:
- `apply_reply_contract` writes the whole response to the step's `reply_file` and parses it as JSON when the step asks for JSON (`src/squadron/pipeline/actions/dispatch_io.py:260-289`).
- `summary_context._extract_content` quotes a dispatch's response in the summary step's input (`src/squadron/pipeline/summary_context.py:83`).

The summary is an internal capture of agent state, not work product. The design should say whether it is part of the response or kept out (in metadata or a separate field).

### [CONCERN] "Every dispatch on the persistent session" is not what the design delivers
category: scope
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:51

Line 51 says the ceiling "applies to every dispatch on the persistent session." Line 106 makes `capture_summary` call `dispatch(instructions, enforce_ceiling=False)`, and `capture_summary` is also the summary action's SDK path (`src/squadron/pipeline/actions/summary.py:334`). So a summary step runs on the persistent session with no pre-check, no stop, and no `context` block. Line 295 covers only `_dispatch_via_session` results, which the summary action does not produce. The design does not name this path or say it is excluded. Either exclude it in Scope and in the success criteria, or route it through the ceiling.

### [CONCERN] The summary capture is exempt from the stop and has no bound of its own
category: error-handling
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:130

Lines 130 and 300 exempt the capture from the hook stop, and nothing else bounds it. The capture runs on a connection already at the ceiling, with the session's tools (the tool set is fixed at connect, `src/squadron/pipeline/actions/dispatch.py:672-676`). `SUMMARY_INSTRUCTIONS` (line 197) says to output only the summary, not to avoid tool calls. A capture that calls tools grows the same over-ceiling context with no stop and can reach the window, which is the failure issue #394 describes. The design should bound the capture (a higher hook limit or a request cap), or say why tool calls in it are impossible.

### [CONCERN] The mean-context measurement may mix subagent spend with main-agent requests
category: correctness
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:274

Line 274 defines mean context as the step's recorded prompt tokens divided by main-agent requests. The recorded usage is the sum of result-message usage (`src/squadron/providers/sdk/usage.py:27-59`). The design never says whether that sum includes subagent requests. Line 298 says subagent usage does not count toward the gauge. If the result total includes subagent requests, numerator and denominator cover different requests, and the mean is inflated for any step that uses subagents, including the amoeba run. The baseline at line 309 has no subagent requests, so the comparison would be unfair. The definition needs to be fixed before the measurement is taken.

### [CONCERN] Dependencies on other slices' code are missing from the design
category: integration
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:287

Lines 287-289 say "158 and 932 as listed," and the frontmatter lists the same two (lines 6-8). The design changes or relies on code that other slices own:
- `continue_until_finished` (issue #293, `src/squadron/pipeline/implement_progress.py:98`);
- the background shell guard (issue #199, `src/squadron/pipeline/background_shell_guard.py`);
- `read_result_usage` and `SessionCostMeter` (slice 175, `src/squadron/providers/sdk/usage.py`);
- `remaining_budget` and the `COST_CAP` stamp (slices 424 and 947);
- the session-state settle logic (slice 947 D12, `src/squadron/pipeline/sdk_turns.py:204-251`), which decides when a stopped dispatch has finished;
- the idle timeouts (slice 174).

Name each one in Consumes, and in the frontmatter if it is a slice dependency.

### [CONCERN] One-shot SDK dispatch is excluded, which narrows plan entry 44
category: scope
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:57

Plan entry 44 (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:516`) excludes "non-SDK dispatch paths, and usage limits (950)." It does not exclude the one-shot SDK dispatch (`src/squadron/providers/sdk/agent.py`). Line 57 defers that path to #400. The rotation argument holds, because a one-shot agent has no session to rotate. Record and warn do not need a session, though, and the plan's "Record" capability is stated for every dispatch. Either record and warn on the one-shot path in this slice, or record in the design that the plan's scope is narrowed, with the reason.

### [CONCERN] Mechanism count is heavier than the plan's effort and the architecture's lighter-weight guideline
category: proportionality
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:88-90

Architecture 900 says maintenance slices are "lighter-weight" (line 41) and that feature areas belong to a feature initiative (line 33). Plan entry 44 is "Effort: 3/5." The bug fits the architecture's bug-fix scope, but this design has ten decisions, two new modules, changes to about a dozen existing modules, two config keys, a new failure kind and replay class, a new metadata block, a dependency floor bump, and a probe. Candidate cuts:
- **`ContextReport` and the absorb-twice protocol** (lines 90, 134, 137). Carry the dispatch's `requests` and `peak_tokens` on `SessionReply` and on `exc.telemetry`, the way spend already travels (`sdk_session.py:284-290`). That removes a class, two `finally` absorbs, and the gauge-zeroing rule.
- **`last_tokens` and `warn_tokens` in the metadata block** (lines 262-272). The measurement list (line 308) does not use them.
- **D1's "is it the smaller change" discussion** (lines 161-168). DEVLOG line 19 already records the finding.
- **The per-test enumeration** (lines 313, 322). The existing parametrized test `tests/replay/test_outcome.py:159-165` already covers every `FailureKind` member, so a separate replay test adds nothing once the mapping exists.

Keep the first-request bound (line 220; walkthrough step 4 depends on it) and the warning (plan entry 44 asks for it).

### [CONCERN] The ceiling's `PostToolUse` matcher is registered in the issue #199 shell-guard module
category: architecture
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:109

Line 109 puts the ceiling matcher in `background_shell_guard.pipeline_hooks(gauge)`. That module is the issue #199 guard for background shells (`src/squadron/pipeline/background_shell_guard.py:1-10`), and `pipeline_hooks()` is the composition point `open_pipeline_session` calls (`src/squadron/pipeline/sdk_session.py:703`). Registering the context hook there makes a shell-guard module depend on `context_ceiling` and take on the ceiling's concern. Move the composition to `sdk_session` (or a neutral hooks module) and keep the guard exporting only its own matcher.

### [NOTE] Warning on each malformed usage field is not guarded
category: error-handling
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:179

`read_context_tokens` reads through `_usage_int`, which logs a warning on each malformed field (`src/squadron/providers/sdk/usage.py:84-92`). The reader runs on every main-agent message, so one malformed field can log hundreds of warnings in one dispatch. `DispatchTurns.fold_result` already guards its warning with `usage_warned` (`src/squadron/pipeline/sdk_turns.py:222-225`). Apply the same once-per-dispatch guard, or say the warning is intentionally per message.

### [NOTE] The rotation bound is titled "per dispatch" but counts per step
category: documentation
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:215

The heading says "Rotations per dispatch are bounded," but the text (lines 218-221) and Data Flow step 10 (line 136) count per step, through the step-level `ContextReport`. Change the heading to "per step."

### [NOTE] Test plan does not say how the hook-stop path gets exercised, and the shared patch helper reaches the new read
category: testing
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:317

`ScriptedClient` never runs hooks (`tests/pipeline/conftest.py:240-272`), and `sdk_text` carries no usage or `message_id` (`tests/pipeline/conftest.py:138-144`). The hook-stop test at line 317 therefore has to call the hook by hand, which the design does not say. Separately, `_stall_patches` patches `sdk_session.get_positive_int_config` to 0.05 for every key (`tests/pipeline/test_sdk_session.py:1277-1283`). The new ceiling read uses the same name in the same module, so it gets 0.05 under that helper. No current test breaks, because the fakes carry no usage. A ceiling test cannot share that helper, though, and the design should say so.

### [NOTE] The probe is untracked but the design's walkthrough and D4 depend on it
category: documentation
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:333

`scripts/probes/context_ceiling.py` is untracked (`?? scripts/probes/context_ceiling.py` in the git status snapshot). Line 333 says the walkthrough can be re-run at any time, and D4 (line 187) cites it. Commit it with the slice's implementation.

### [NOTE] Baseline figures and the window value are not verifiable from the repo
category: documentation
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:309

The baseline (497 message IDs, peak 976,721, mean 541,092, $35.23, 170 items) and the claim that the probe saw 1,000,000 for both models (line 384) are not recorded in the repo. DEVLOG line 27 records only that the window is readable before any query. Treat these as unverified until the transcript and probe output are attached.

### [PASS] SDK surface and existing-code claims check out
category: correctness
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:73-75

Verified against the installed SDK (0.2.179, `.venv/lib/python3.13/site-packages/claude_agent_sdk/`): `ClaudeSDKClient.get_context_usage()` (`client.py:504`), `ContextUsageResponse.rawMaxTokens` (`types.py:1035-1051`), `AssistantMessage.usage` and `message_id` (`types.py:1389-1397`), the hook output `continue_` (`types.py:782-800`), and `agent_id` present only inside a subagent (`types.py:323-344`). Verified in the repo: the `KeyError` gap in `_CLASS_OF_KIND` (`src/squadron/replay/outcome.py:53-64,135-146`), `cost_cap_stamp` (`failure_kind.py:62-66`), the two `_provider_failure` stamps (`actions/dispatch.py:550-551`), the `{slice}` placeholder in `minimal-sdk` (`src/squadron/data/compaction/minimal-sdk.yaml:9`), and the `pyproject.toml` floor (`pyproject.toml:29`). The test-file list covers every file that constructs or mocks `SDKExecutionSession`.

### [PASS] Architecture alignment: the SDK floor bump and config keys are in scope, and no NFR applies
category: architecture
location: project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:114

Architecture 900 lists dependency version bumps and operational configuration spanning subsystems as in scope (lines 26-29). The design's floor bump (line 69) and config keys (line 114) fit. The architecture states no NFRs (its scope and guidelines sections, lines 14-41), so the design owes no NFR restatement. A window that cannot be read fails explicitly (line 182), which matches the general rule against silent fallbacks.

## Coverage

- Overview: checked the run figures against plan entry 44 (`900-slices...md:516`); the figures are not in the repo.
- Value: checked the arithmetic (312 − 170 = 142) and the cost-per-token claims; not verifiable from the repo.
- Technical Scope: compared included and excluded items with plan entry 44; found the one-shot exclusion and the "every dispatch" claim.
- Dependencies: checked frontmatter and Dependencies against the code the design touches; found missing consumed slices.
- Prerequisites: confirmed the seed-as-system-prompt behavior (`sdk_session.py:110-125`) and the `pyproject` floor (line 29).
- Interfaces Required: confirmed all three SDK surfaces in the installed SDK.
- Architecture: read the whole section; found the boundary issue with `pipeline_hooks`.
- Component Structure: checked each new and changed module and name against the code; found the gauge-state gaps and the dataclass ordering issue.
- Data Flow: walked steps 1-12 and the across-loop bullets; found the prompt-nesting defect, the reply composition issue, and the lost capture spend.
- State Management: checked the gauge lifetime against `_reconnect`; no separate finding beyond the reconnect ordering.
- Technical Decisions: read the section overall; findings are cited under the decisions they touch.
- D1 — Automatic compaction is left as the operator set it: checked against DEVLOG line 19; a proportionality cut candidate.
- D2 — The trigger is a token ceiling, not `**Commit**:` markers: reasoning only, no code claim.
- D3 — Context size comes from per-request usage; the window comes from the CLI: checked `_usage_int` and `read_result_usage`; found the warning-per-message note and the window-storage gap.
- D4 — The dispatch is stopped by a `PostToolUse` hook, not an interrupt: matched against DEVLOG line 27 and the probe script.
- D5 — The summary is captured on the step's own model, from fixed instructions: verified the `minimal-sdk` `{slice}` placeholder and the config-level user override.
- D6 — The fresh session gets the step's prompt again, behind a rotation notice: the nesting defect is here (line 208 of `rotation_prompt`'s rule).
- D7 — Uncommitted work stays in the tree: reasoning only; consistent with the commit cadence in the rules.
- D8 — Rotations per dispatch are bounded: checked the bounds' arithmetic; found the per-dispatch/per-step heading mismatch and the walkthrough dependence on the first-request bound.
- D9 — Configuration: confirmed `get_positive_int_config` and `get_open_unit_interval_config` exist (`config/manager.py:162-172`) and that `CONFIG_KEYS` supplies defaults; no finding.
- D10 — A fresh connection gets what is left of the run's budget: found the ordering, mutation, and duplication issues.
- Step metadata: the `context` block: checked the stamp call sites in `_dispatch_via_session` (`actions/dispatch.py:720-779`); the five-result count matches.
- Log lines: checked against the existing `_reconnect` info line (`sdk_session.py:663-667`); no finding.
- Integration Points: checked the "provides nothing" claim; found the consumed-slice gap.
- Provides to Other Slices: no other consumer of the `context` block in the repo.
- Consumes from Other Slices: listed the missing contracts.
- Success Criteria: checked each criterion's mechanism; found the lost-capture-spend, compact-action, and "every dispatch" gaps.
- Functional Requirements: checked each item against its mechanism; the window-failure and budget items are covered only on the dispatch path.
- Technical Requirements: checked against the existing test files; found the hook-test gap and the shared patch helper.
- Integration Requirements: `sq config list` uses `CONFIG_KEYS` (`src/squadron/cli/commands/config.py:94-95`); no finding.
- Verification Walkthrough: checked each command (`sq config set/unset`, `sq run` arguments, `--model`, `-v`, the run-state path under `~/.config/squadron/runs`); the probe's CLI matches.
- Technical Risks: reasoning only; the summary-loss risk is acknowledged, and the one-shot and tool-call risks are not listed.
- Mitigation Strategies: reasoning only; the low-ceiling run is a reasonable check, subject to the defects above.
- Implementation Notes: checked the development approach against the file dependencies; no finding.
- Development Approach: checked step order against the code dependencies; no finding.
- Special Considerations: checked the claims about the `get_context_usage` control request and the window; the 1,000,000 value is unverified.

## Resolution

20261124, after the revise loop ended at FAIL. The design was edited by hand for the findings below and for three Project Manager decisions made the same day.

Project Manager decisions:

- D2: one ceiling is replaced by two lines. Past `pipeline.context_rotate_tokens` (200,000) the session rotates at the agent's next commit; past `pipeline.context_ceiling_tokens` (now 500,000) it rotates at the next tool call. The hook sees a commit as a move of HEAD after a main-thread Bash call.
- D5: the summary uses the configured summary template (`compact.template`, or `compact.instructions`), not a fixed string, with a `ROTATION_KEEP` block appended that asks for the task item in progress, failing tests and what was ruled out, uncommitted changes, and the next intended step.
- D1: automatic compaction is not used. The "is it the smaller change" discussion is removed.

Findings acted on:

- F001 (rotation prompt nests): the loop keeps the prompt it was called with in `caller_prompt` and passes that as `interrupted` on every rotation. A criterion checks the step prompt is carried once after several rotations.
- F002 (capture spend lost, blank-check scope): the loop calls `capture_summary` and `seed_context` itself and holds the capture's reply, so its spend and background counters are counted before the reconnect. The blank check is the loop's. `compact()` is unchanged, so `emit.py` is unaffected.
- F003 (budget check after disconnect): `_reconnect` works out the remainder before it disconnects, so an exhausted budget leaves the session connected. The `compact` action stamps `BudgetExhaustedError` with `cost_cap_stamp`.
- F004 (mutating `base_options`): the lowered budget is stored with `dataclasses.replace`. The three-line remainder check is not merged with `run_spend.remaining_budget`, which takes a `CostCap` and a run total, not a connection's budget.
- F006 (gauge state): the rewritten gauge lists its limits, the id set, the sum and the flags.
- F007 (summary in the step's reply): the summary's text is never part of the combined reply. A criterion covers a JSON-reply step that rotates.
- F008 ("every dispatch"): Scope now says every dispatch through `_dispatch_via_session`, and excludes the `summary` and `compact` steps by name.
- F010 (mean context): `mean_tokens` is the gauge's own sum over its own requests, not recorded prompt tokens divided by requests.
- F016 (heading): D8 is "per step".
- F017 (hook test): the hook's tests call it directly with a hook input.

Findings not acted on:

- F005: a required field after defaulted ones fails when the class is defined; the implementer orders the fields.
- F009: with the ceiling at half the window, a capture has half the window left, and the warn line logs a capture that runs long.
- F011: the frontmatter lists slice dependencies; the other items are code this slice edits, named under Component Structure.
- F012: the one-shot exclusion and its reason are already in Scope, with #400.
- F013: only the D1 discussion was cut. The two-line trigger adds to the design; that is the Project Manager's decision.
- F014: `pipeline_hooks` is already the one place session hooks are composed.
- F015: `_usage_int`'s per-field warning is existing behavior.
- F018: the probe is committed with the implementation; the task breakdown carries it.
- F019: the baseline is from the session transcript, which is not kept in the repo.
