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
reviewedSha: 9a62db83b7f3d81faca7d9873ee0c92d0cac7611
reviewedBlob: 81ec5f01782b7e89e7c011edc9233f4f44396bfb
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 87
injected:
  - key: input
    path: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 30338
    sha256: 165c76b3ccbb5ab0b296362669907394c90d9017bda5ce133b8d45f9d539f76a
    whole: true
  - key: against
    path: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 40409
    sha256: 8ed1102f500428cef76f47415540c278900a6dfdc0b21718bd1f9b3baa9c2436
    whole: true
filesRead:
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/pipeline/compaction_templates.py"
  - "tests/load/test_sdk_budget_bound.py"
  - "tests/pipeline/conftest.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "tests/pipeline/test_sdk_budget.py"
  - "tests/pipeline/test_sdk_session_state.py"
  - "tests/pipeline/actions/test_summary.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/pipeline/background_shell_guard.py"
  - "docs/COMMANDS.md"
  - "src/squadron/cli/commands/summary_instructions.py"
  - "src/squadron/pipeline/summary_render.py"
  - "src/squadron/pipeline/actions/summary.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/pipeline/compact_render.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "tests/pipeline/test_sdk_wiring.py"
searches:
  - "list_files src/squadron/{providers/sdk/usage.py,providers/sdk/sdk_turns.py,providers/sdk/sdk_session.py,providers/sdk/background_shell_guard.py,pipeline/failure_kind.py,replay/outcome.py,config/keys.py,pipeline/context_ceiling.py,pipeline/context_rotation.py,pipeline/implement_progress.py,actions/dispatch.py,a\u2026 in ."
  - "grep SDKExecutionSession\\(|spec=SDKExecutionSession in /Users/manta/source/repos/manta/squadron"
  - "grep claude-agent-sdk in /Users/manta/source/repos/manta/squadron"
  - "list_files src/**/{sdk_turns,sdk_session,background_shell_guard,head_stamp,compaction_templates,dispatch,compact,implement_progress}.py in ."
  - "grep _strict_int|_usage_int|def read_result_usage|rawMaxTokens|input_tokens|cache_read_input_tokens|cache_creation_input_tokens|^\"\"\"|^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/usage.py"
  - "grep ^class |^def |    def |max_budget_usd|background_|unusable_reason|cost_meter|_seeded_options|idle_timeout|get_positive|get_open|pipeline_hooks|base_options|field\\(|kw_only|dataclass in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep ^class |^def |    def |cost_meter|usage_warned|parent_tool_use_id|read_result_usage|fold_result|field\\(|ceiling|SessionReply|telemetry in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_turns.py"
  - "grep def pipeline_hooks|BASH_TOOL|PostToolUse|PreToolUse|matcher|HookMatcher|def |cwd in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/background_shell_guard.py"
  - "grep ^def |^async def |^class |stamp|background_|_finish_implementation|continue_until_finished|capture_summary|\\.dispatch\\(|try:|except|telemetry|set_model|cost_cap|failure_kind in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^def |^async def |^class |session|dispatch|reply|telemetry|BudgetExhausted|ProviderError|except|raise in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/implement_progress.py"
  - "grep def cost_cap_stamp|def usage_limit_stamp|class FailureKind|CONTEXT|COST_CAP|UNFINISHED|FAILURE_KIND_KEY|_CLASS_OF_KIND|class FailureClass|COST_CAP|def stamp|FailureKind\\. in /Users/manta/source/repos/manta/squadron/src"
  - "grep def get_positive_int_config|def get_open_unit_interval_config|def get_typed_config|pipeline\\.(background_idle|foreground_idle|user_settings|claude_settings|auto_memory)|pipeline\\.|^    \"pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep ^def |^class |^[A-Z_]+ = |^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/compaction_templates.py"
  - "grep FailureClass|_CLASS_OF_KIND|CONTEXT|COST_CAP|cost_cap|class |FailureKind in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep def render_with_params|render_with_params in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/data/compaction/*.yaml in ."
  - "grep in FailureKind|for .* in FailureKind|len\\(FailureKind|FailureKind\\]|: FailureClass|dict\\[FailureKind|Mapping\\[FailureKind|FailureKind,  in /Users/manta/source/repos/manta/squadron"
  - "grep class ScriptedClient|def scripted_session|def _make_client|def _make_options|get_context_usage|max_budget|rawMaxTokens|AssistantMessage|def .*usage|parent_tool_use_id|SDKExecutionSession\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep pipeline_hooks|options\\.hooks|PreToolUse|matcher in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files .venv/lib/python3*/site-packages/claude_agent_sdk/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep __version__|class AssistantMessage|class ContextUsageResponse|usage: |message_id|parent_tool_use_id: |def get_context_usage|rawMaxTokens|class HookContext|continue_|class PostToolUseHookInput|agent_id|class HookMatcher|stopReason in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep ^(name|version) = |^version|^Version in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep class AssistantMessage|usage|message_id|get_context_usage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep get_context_usage|interrupt in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "list_files .venv/lib/python3.13/site-packages/claude_agent_sdk*/** in /Users/manta/source/repos/manta/squadron"
  - "grep PostToolUse|agent_id|tool_use_id|class HookContext|HookCallback|continue_|stopReason|stop_reason|async def \\w+\\(\\s*input in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep ^class |def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/errors.py"
  - "grep keep_section|instructions|suffix in /Users/manta/source/repos/manta/squadron/src/squadron/data/compaction"
  - "grep ^(class |def |from |import )|ClaudeSDKError|BudgetExhaustedError|ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep ClaudeSDKClient|open_pipeline_session\\(|_make_client\\(\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep dispatch|receive_response|query|sdk_session|def test_|provider|model in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run_pipeline_sdk.py"
  - "grep _emit_rotate|seed_context\\(|\\.compact\\(|capture_summary\\(|_reconnect|def _emit_rotate in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def |^async def |^class |_MOD|import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_turns.py"
  - "grep ^from |^import |^def run_git|raise|except|timeout|FileNotFound|OSError in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep ^from |^import |sdk_session|SDKExecutionSession in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/__init__.py"
  - "grep ^from squadron|^import squadron|SDKExecutionSession|sdk_session in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep DispatchTurns\\(|_finish_implementation\\(|continue_until_finished\\(|pipeline_hooks\\( in /Users/manta/source/repos/manta/squadron"
  - "grep \"compact\\.(template|instructions)\"|CONFIG_KEYS|config list|len\\(CONFIG in /Users/manta/source/repos/manta/squadron"
  - "grep add_argument|argv|sys\\.argv|argparse|usage|input_tokens|cache_read_input_tokens|cache_creation_input_tokens|rawMaxTokens|serial|parallel|def main|__main__ in /Users/manta/source/repos/manta/squadron/scripts/probes/context_ceiling.py"
  - "grep metadata == \\{|metadata\\) == \\{|assert .*metadata ==|\\.metadata\\.keys\\(\\)|set\\(.*metadata in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files src/squadron/data/pipelines/P{6,56,456}*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep ^## \\[Unreleased\\]|^## |pipeline\\.max_cost|pipeline\\.background_idle|^###  in /Users/manta/source/repos/manta/squadron"
  - "list_files docs/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep pipeline\\.|compact\\.|##  in /Users/manta/source/repos/manta/squadron/docs"
  - "grep pipeline\\.[a-z_]+|config set|max_cost|idle_timeout|metadata in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep compact\\.instructions|resolve_template_instructions|load_compaction_template|render_instructions|render_with_params|get_config\\(|_instructions\\(|def _.*instructions in /Users/manta/source/repos/manta/squadron/src"
  - "grep instructions\"|\"compact\\.|COMPACT_.*KEY|compact_instructions|\\.instructions\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"--validate\"|\"--model\"|\"-v\"|\"--verbose\"|def unset|\"unset\"|@config_app\\.command|config_app\\.command\\(\"unset|command\\(\\\"unset in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep claude-haiku-5-5|claude-haiku-4-5|haiku in /Users/manta/source/repos/manta/squadron/src/squadron/models"
  - "grep per-message|never read|D2|AssistantMessage.*usage|usage.*AssistantMessage|read_result_usage|_usage_int|_strict_int in /Users/manta/source/repos/manta/squadron/tests"
  - "grep 951|context|NFR|latency|performance|must not block|event loop|load test|tests/load|budget in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep #394|#400|#399|#401|951|rotat|context ceiling|context window|compaction in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep .{0,120}(951|#394|rotation).{0,160} in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep completed_steps|action_results|\"metadata\"|metadata: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep _provider_failure\\(|_unfinished_failure\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep create_autospec\\(SDKExecutionSession|MagicMock\\(spec=SDKExecutionSession|spec_set=SDKExecutionSession|Mock\\(spec=SDKExecutionSession|SDKExecutionSession\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\[tool\\.pyright\\]|include|exclude|\\[tool\\.ruff|extend-exclude|\\[tool\\.coverage|testpaths in /Users/manta/source/repos/manta/squadron/pyproject.toml"
sectionsInDocument: 32
sectionsCovered: 5
sectionsNotCovered:
  - "Task 1: SDK floor and probe script \u2014 Effort 1"
  - "Task 2: Context readers in `providers/sdk/usage.py` (D3) \u2014 Effort 2"
  - "Task 3: Tests for the context readers \u2014 Effort 1"
  - "Task 4: Config keys (D9) \u2014 Effort 1"
  - "Task 5: `ContextLimits`, `RotationCause` and `ContextGauge` (Component Structure) \u2014 Effort 3"
  - "Task 6: Tests for `ContextLimits` and `ContextGauge` \u2014 Effort 2"
  - "Task 7: `ContextReport`, `ContextCeilingError`, `MAX_ROTATIONS` \u2014 Effort 2"
  - "Task 8: Tests for `ContextReport` \u2014 Effort 1"
  - "Task 9: `rotation_hook(gauge, cwd)` (D4) \u2014 Effort 2"
  - "Task 10: Tests for the hook \u2014 Effort 2"
  - "Task 11: `FailureKind.CONTEXT_CEILING` and replay class \u2014 Effort 1"
  - "Task 12: Fake clients answer `get_context_usage` (test infrastructure) \u2014 Effort 1"
  - "Task 13: Required gauge, `DispatchTurns` feed, hook install \u2014 Effort 3"
  - "Task 14: Tests for the wiring \u2014 Effort 2"
  - "Task 15: `dispatch(prompt, *, enforce_ceiling=True)` (Data Flow steps 1\u20137) \u2014 Effort 3"
  - "Task 16: Session tests for the ceiling \u2014 Effort 2"
  - "Task 17: Reconnect resets the gauge and lowers the budget (D10) \u2014 Effort 2"
  - "Task 18: Tests for the reconnect budget \u2014 Effort 2"
  - "Task 19: Rotation instructions and prompt (D5, D6) \u2014 Effort 2"
  - "Task 20: Tests for instructions and prompt \u2014 Effort 1"
  - "Task 21: `dispatch_within_ceiling` (Data Flow steps 8\u201313) \u2014 Effort 4"
  - "Task 22: Tests for the rotation loop \u2014 Effort 3"
  - "Task 23: Dispatch callable through implement continuations \u2014 Effort 2"
  - "Task 24: `_dispatch_via_session` integration \u2014 Effort 3"
  - "Task 25: Integration tests for dispatch \u2014 Effort 2"
  - "Task 26: Docs, changelog and verification walkthrough \u2014 Effort 2"
  - "Task 27: Measurement on a long amoeba implement step \u2014 Effort 2"
effort: xhigh
turns: 88
promptTokens: 7163835
cachedTokens: 6860682
cacheWriteTokens: 303071
completionTokens: 168798
durationSeconds: 1190.3
costUsd: 0.903597
costBasis: provider
runId: run-20261124-p5-ef00113d
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: coverage
    summary: "Step-level background counters miss continuation dispatches"
    location: "src/squadron/pipeline/actions/dispatch.py:760"
  - id: F002
    severity: concern
    category: design-consistency
    summary: "`read_context_tokens` contradicts design D3 on the reader, logging and signature"
    location: "src/squadron/providers/sdk/usage.py:84"
  - id: F003
    severity: concern
    category: design-consistency
    summary: "The task file says `compact()` is unchanged, but Task 17 changes it"
    location: "src/squadron/pipeline/sdk_session.py:579"
  - id: F004
    severity: concern
    category: design-consistency
    summary: "Task 9's hook order differs from D4 and the design does not record the change"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:129"
  - id: F005
    severity: concern
    category: existing-code
    summary: "`compact.instructions` has no reader, so \"the way the summary commands do\" is false"
    location: "src/squadron/config/keys.py:127"
  - id: F006
    severity: concern
    category: state-management
    summary: "Summary, compact and rotate-emit steps now fail on the window read, which the design excludes"
    location: "src/squadron/pipeline/actions/summary.py:334"
  - id: F007
    severity: concern
    category: measurement
    summary: "Task 27's measurement source contradicts itself"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:329"
  - id: F008
    severity: concern
    category: task-size
    summary: "Task 21 is too large for one function"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:254"
  - id: F009
    severity: concern
    category: task-clarity
    summary: "Six implementation tasks have no success criterion"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:111"
  - id: F010
    severity: note
    category: sequencing
    summary: "Task 13 needs `enforce_ceiling`, which Task 15 introduces"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:175"
  - id: F011
    severity: note
    category: state-management
    summary: "`ContextReport.absorb` can overwrite a known window with `None`"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:114"
  - id: F012
    severity: note
    category: layering
    summary: "`ContextCeilingError` is placed in a module the failure-kind enum would import"
    location: "src/squadron/pipeline/failure_kind.py:13"
  - id: F013
    severity: note
    category: test-infrastructure
    summary: "Test fixtures need setup the task does not state"
    location: "tests/pipeline/conftest.py:275"
  - id: F014
    severity: note
    category: test-coverage
    summary: "No session-level test for a commit-triggered stop"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:203"
  - id: F015
    severity: note
    category: task-size
    summary: "Task 26 bundles documentation with live runs"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:312"
  - id: F016
    severity: note
    category: docs
    summary: "A second pipeline-keys table in `docs/COMMANDS.md` is not in Task 26"
    location: "docs/COMMANDS.md:784"
  - id: F017
    severity: note
    category: dry
    summary: "Template load-and-render is repeated a fifth time"
    location: "src/squadron/pipeline/summary_render.py:39"
  - id: F018
    severity: pass
    category: coverage
    summary: "Success criteria map to tasks, apart from the multi-call counter gap"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:348"
  - id: F019
    severity: pass
    category: existing-code
    summary: "Existing-code claims that check out"
    location: "pyproject.toml:29"
  - id: F020
    severity: pass
    category: sequencing
    summary: "Commit markers and test-with ordering"
    location: "project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:55"
---

# Review: tasks — slice 951

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Step-level background counters miss continuation dispatches

Design line 156 and success criterion line 364 require the step's background counters to "cover every dispatch of the step." Task 21 (line 264) sums the counters only inside one `dispatch_within_ceiling` call and sets the session attributes to those sums. An implement step calls that bound callable once per continuation (`implement_progress.py:121` today calls `session.dispatch` in a loop). Each call overwrites the session attributes, and `_dispatch_via_session` reads them once after the loop (`dispatch.py:760-762`). The metadata therefore reports only the last call. `session.dispatch` already overwrites the counters per call (`sdk_session.py:280-289`), so the code does this today; the slice's new requirement is not met. Task 22's counter test covers one loop, and Task 25 (lines 300-310) has no background-counter case. Fix: keep the counter sums on `ContextReport`, accumulated across calls, and set the session attributes from the report totals. Add a Task 25 case: a background agent in the first call, none in the continuation, and the step reports the first call's counters.

### [CONCERN] `read_context_tokens` contradicts design D3 on the reader, logging and signature

Task 2 (lines 58-61) gives the signature `-> tuple[int | None, bool]`, says the reader uses `_strict_int`, and says it logs nothing. Design line 109 gives `-> int | None`. D3 (line 196) says the reader uses the existing `_usage_int` and "a malformed value warns, as `_usage_int` does today." `_usage_int` (lines 84-92) warns on each malformed field. Task 3 (line 67) pins "logs nothing." Task 2 also says one helper serves both readers, but the readers differ (warn versus silent), and the task does not say the helper takes the reader as a parameter. Task 13 (line 176) says the malformed-reading flag is "guarded as `usage_warned` guards `fold_result`" without saying whether it is a new flag. Reusing `usage_warned` (`sdk_turns.py:189`) would suppress the ResultMessage warning. Decide the behavior, then make D3, line 109 and Tasks 2, 3 and 13 match. The task's one-warning-per-dispatch version is reasonable.

### [CONCERN] The task file says `compact()` is unchanged, but Task 17 changes it

Design line 117 and Task 15 line 199 say `compact()` is unchanged. Task 17 line 219 changes it so that a `ProviderError` from `_reconnect` carries the capture's telemetry. That change is needed, because `compact()` now runs the capture through the new `dispatch`, and the emit and compact paths depend on the telemetry. The "unchanged" statements will mislead the implementer, so fix them.

### [CONCERN] Task 9's hook order differs from D4 and the design does not record the change

Task 9 step 1 reads HEAD for subagent Bash calls before the `agent_id` early return (step 2 at line 130). D4 step 1 (design line 208) returns `{}` for any `agent_id` first. The task's order is a sound fix: a subagent commit refreshes `gauge.head`, so it is not later seen as a main-thread move, and Task 10 (line 146) tests that. But the task says the design governs, and the design still says the opposite. Update D4 to match.

### [CONCERN] `compact.instructions` has no reader, so "the way the summary commands do" is false

Design line 226 says `rotation_instructions` builds its text "the way the summary commands do," and Task 19 (line 243) renders `compact.instructions` when it is set. Nothing in `src/` reads `compact.instructions`. `cli/commands/summary_instructions.py:61` reads only `compact.template`, and `summary.py`, `summary_render.py` and `summary_run.py` never read the key. The key's own description (keys.py:131-134) says it applies to "summary and compaction commands." As written, Task 19 makes the key live for rotation only and leaves the summary command ignoring it. Either wire it into the summary path with the same helper, or state that it is new and rotation-only, and correct the description.

### [CONCERN] Summary, compact and rotate-emit steps now fail on the window read, which the design excludes

Design line 63 excludes the summary and compact steps and says "neither line stops them." Task 15 (lines 194-196, 199) runs the limits read, the window read (`get_context_usage`, which raises on failure) and the rotate-over-ceiling check on every `dispatch`, including `capture_summary` (`enforce_ceiling=False`). Three paths reach that code: `summary.py:334`, `compact()` (`sdk_session.py:579`), and `_emit_rotate` (`emit.py:155`). A failed control request, or a misconfigured rotate line, now fails those steps, and the design does not mention it. The window feeds only the WARNING and the metadata block, so decide whether a capture-only dispatch should fail on it. Either way, record the decision in the design's scope.

### [CONCERN] Task 27's measurement source contradicts itself

Line 329 says to extract the `context` block and `usage` "as in walkthrough step 3," and step 3 reads the squadron run file. Line 330 says the table is "counted from that run's amoeba session transcript, not a squadron run file." Design line 372 says the baseline is counted from the transcript "the way the gauge counts." The task must say which source fills which column, and how the transcript count for the new run is made: distinct main-agent `message_id`s, the synthetic error message excluded, the same three-field sum. Otherwise the comparison is not like for like.

### [CONCERN] Task 21 is too large for one function

Task 21 is Effort 4 with eleven bullets: the loop, both bounds, the blank-summary check, the `seed_context`/`set_model` error mapping, logging, the combined reply, telemetry, the `ProviderError` spend, background counters and absorb. That is one function, likely well over the repo's ~50-line guideline. Split it into an accumulator (telemetry, counter sums, report updates, which also resolves the FAIL above) and a loop with its bounds and error mapping.

### [CONCERN] Six implementation tasks have no success criterion

Tasks 7 (lines 111-116), 9 (127-137), 15 (193-200), 17 (213-222), 19 (240-245) and 21 (254-264) have no `Success:` line. Their test tasks (8, 10, 16, 18, 20, 22) do, so acceptance comes only after the code is written. Add one line each, such as "module imports; pyright clean" or "`dispatch` returns for a plain stream."

### [NOTE] Task 13 needs `enforce_ceiling`, which Task 15 introduces

Task 13 says `dispatch` builds `DispatchTurns` with the gauge and `enforce_ceiling`, but the parameter is added in Task 15 (line 193). The implementer must hard-code `True` in Task 13 and change it later. Say so, or move the parameter into Task 13.

### [NOTE] `ContextReport.absorb` can overwrite a known window with `None`

`absorb` copies window, limits and `last_tokens` from the gauge without checking for `None`. Reconnect clears `gauge.window` (Task 5, line 98). If the next dispatch fails before its window read (Task 15, line 196), the block reports `window_tokens: null` although the step read the window earlier. Copy only non-`None` values.

### [NOTE] `ContextCeilingError` is placed in a module the failure-kind enum would import

`failure_kind.py` imports `BudgetExhaustedError` from `providers/errors.py` (line 13, defined at `errors.py:73`). Task 7 (line 112) and design line 100 put `ContextCeilingError` in `pipeline/context_ceiling.py`, so the enum module would depend on the gauge module, which pulls in `head_stamp` and `pipeline.actions`. Put it in `providers/errors.py` beside `BudgetExhaustedError`. I did not find an actual import cycle; this is about dependency direction.

### [NOTE] Test fixtures need setup the task does not state

`scripted_session` returns `object`, so `session.context_gauge` is untyped for Task 16. Task 12 (line 165) gives no default `rawMaxTokens`. Without one, every `ScriptedClient` dispatch fails the window read, including the inherited `_BudgetedClient` in `tests/load/test_sdk_budget_bound.py`. Name a positive default. Task 16 also needs the `ToolCall` hooks attached after the session exists, because the gauge is created inside the session. Say so.

### [NOTE] No session-level test for a commit-triggered stop

Design line 354 (rotate at the first commit after the rotate line) is covered by hook unit tests (Task 10) and by Task 22, which uses a double that sets `stop_cause`. Task 16 exercises the session only for the ceiling. Add one Task 16 case: a stream over the rotate line, then a Bash `ToolCall` whose hook input moves HEAD (with `read_head` patched), giving `ceiling_reached=True` and `stop_cause == COMMIT`.

### [NOTE] Task 26 bundles documentation with live runs

Task 26 (Effort 2) covers docs, the changelog, the full suite, two probe re-runs, a scratch project, three live walkthrough steps with recorded output, and a design rewrite. If the live part fails, the docs and changelog cannot land. Split the live walkthrough into its own task with its own commit.

### [NOTE] A second pipeline-keys table in `docs/COMMANDS.md` is not in Task 26

Task 26 names only `docs/PIPELINES.md`, which does hold the pipeline-key tables (verified). `docs/COMMANDS.md:784-789` has a separate "Pipeline run config keys" table that lists two keys and already omits `pipeline.max_cost_usd` and `pipeline.background_idle_timeout_s`. Add the new keys there too, or leave the table as is and note it.

### [NOTE] Template load-and-render is repeated a fifth time

`rotation_instructions` (Task 19) repeats the load-then-render pattern already at `summary_render.py:39-45`, `pipeline/actions/summary.py:105-119`, `pipeline/prompt_renderer.py:494-495` and `cli/commands/summary_run.py:57-62`. The params and error handling differ, so a shared helper taking the name and params would avoid the fifth copy. Low priority next to the findings above.

### [PASS] Success criteria map to tasks, apart from the multi-call counter gap

Every functional, technical and integration criterion (design lines 352-396) maps to a task except the multi-call part of line 364 (the FAIL above). Walkthrough steps 2-5 map to Task 26 and step 6 to Task 27. The parent entry (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md`, item 44) restates no performance NFR, so no load-test task or CI gate is needed. I searched for every test-double form (`AsyncMock(spec=…)`, `MagicMock(spec=…)`, `create_autospec`), and Task 13's file list is complete; Task 23 covers `test_implement_progress.py`.

### [PASS] Existing-code claims that check out

The SDK floor is `>=0.2.162` (line 29), and `uv.lock` already resolves 0.2.179 (line 118). `_strict_int` and `_usage_int` exist (`usage.py:84-99`). `pipeline_hooks()` takes no arguments (`background_shell_guard.py:43`), and the assertions at `test_background_shell_guard.py:54` and `:81` match the task's description. `BudgetExhaustedError` subclasses `ProviderError`. `minimal.yaml` has no `{keep_section}` slot. `FailureClass`, `_CLASS_OF_KIND` and `cost_cap_stamp` exist, and `_CLASS_OF_KIND[kind]` (`replay/outcome.py:144`) would raise `KeyError` for the new kind as the design says. The probe's `serial` and `parallel` experiments and its `--model` flag exist. `sq run --validate`, `--model`, `-v` and `sq config unset` exist. The `.venv` SDK 0.2.179 has `AssistantMessage.usage` and `message_id` (`types.py:1396-1397`), `get_context_usage` (`client.py:504`) and `rawMaxTokens` (`types.py:1051`). `read_head` never raises, because `run_git` maps OSError and timeouts to `None`. The walkthrough's `jq` path matches the run state (`state.py:604`).

### [PASS] Commit markers and test-with ordering

Each `**Commit**:` marker follows a tested working point, and no marker is a checkbox. Each test task follows the task it tests. The Part D commit spans Tasks 23-25, which is acceptable.

### Run Digest

- Response length: 28935 chars
- Response is newline-free: no
- Tool calls made: 87
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 88
- Tokens — prompt / cached / cache write / completion / reasoning: 7163835 / 6860682 / 303071 / 168798 / not computed
- Duration: 1190.3 s
- Cost: $0.90 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
