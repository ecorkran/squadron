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
reviewedSha: fb8944ec78db63a6358b954e6c66f91fd763d741
reviewedBlob: 4d78bbe5c769584c1d05317799b68ef3924ad7dd
reviewedBlobCurrent: false
parentBlob: 9617671b21caa416b9f4d4a8b8d8aa60bf1a977f
parentBlobCurrent: true
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 74
injected:
  - key: input
    path: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
    chars: 27787
    sha256: b333c7cd070b0bb091a3cc07a7df7c05643bfcdfcfedee1b42870cedbdc24ae4
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/pipeline/background_shell_guard.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "tests/pipeline/conftest.py"
  - "tests/pipeline/test_sdk_session.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/data/compaction/minimal-sdk.yaml"
  - "src/squadron/pipeline/compaction_templates.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "tests/providers/test_effort_inventory.py"
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/config/manager.py"
  - "tests/pipeline/actions/test_dispatch_session.py"
  - "src/squadron/pipeline/run_session.py"
  - "src/squadron/pipeline/executor.py"
searches:
  - "list_files **/{sdk_session,sdk_turns,usage,background_shell_guard,implement_progress,failure_kind,outcome,keys,compaction_templates,dispatch}.py in ."
  - "list_files **/tests/pipeline/{conftest,test_sdk_session,test_background_shell_guard,test_implement_progress}.py in ."
  - "list_files project-documents/user/slices/*{158,932,175,950,951,44}*.md in ."
  - "grep 951 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep claude-agent-sdk in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep (?i)(context.?ceiling|rotate the session|951) in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep ^status:|^dateUpdated: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/158-slice.sdk-session-management-and-compaction.md"
  - "grep ^status:|^dateUpdated: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/932-slice.pipeline-sdk-session-control-seeding-without-a-turn-dispatch-that-waits-for-background-work-and-explicit-prompt-and-settings.md"
  - "grep def (get_positive_int_config|get_open_unit_interval_config|get_\\w+_config)\\b|^\\s*\\\"pipeline\\.|background_idle_timeout_s|context_ceiling|context_warn in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep background_idle_timeout_s in /Users/manta/source/repos/manta/squadron/src"
  - "grep (?i)(ceiling|951|rotat) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^#{1,3} |^\\| ?4[34] |^- ?4[34]\\b|^\\s*4[34][\\.\\)] in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^\\s*(async )?def |^class |except |seeded fresh|get_context_usage|pipeline_hooks|DispatchTurns\\(|_reconnect\\(|cost_meter in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep pipeline_hooks\\(|DispatchTurns\\(|SDKExecutionSession\\(|continue_until_finished\\(|_finish_implementation\\(|_provider_failure\\(|capture_summary\\(|\\.compact\\(|open_pipeline_session\\(|cost_cap_stamp|read_result_usage\\( in /Users/manta/source/repos/manta/squadron"
  - "grep FailureClass|_CLASS_OF_KIND|FailureKind|KeyError|\\[kind\\]|\\.get\\(kind|class_of|def \\w+ in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep def _with_reply_contract|def _stamped|def _check_cli_error|def _dispatch\\b|def _dispatch_via|_dispatch_via_session\\(|return ActionResult\\(|return self\\._|return _stamped|return await self\\._with in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "list_files **/claude_agent_sdk/types.py in ."
  - "grep FailureClass\\.|FailureKind\\.|class FailureClass in /Users/manta/source/repos/manta/squadron/src"
  - "grep (?i)(^version|__version__\\s*=|def get_context_usage|continue_|message_id|parent_tool_use_id|agent_id|class AssistantMessage|class HookMatcher|class ProcessError|class ClaudeSDKError) in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep FailureKind|failure_kind|_KIND|FailureClass in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ContextUsageResponse|rawMaxTokens|isAutoCompactEnabled|maxTokens|class SDKControlGetContextUsageResponse in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep raise Exception|Control request timeout|timed out|async with asyncio.timeout|control_request.*timeout|_send_control_request in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep def _make_client|class ScriptedClient|def set_model|def interrupt|def stop_task|def query|def receive_response|def get_context_usage|def connect|def disconnect|_make_options|def _make in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep ContextUsageResponse\\b|rawMaxTokens|isAutoCompactEnabled|maxTokens in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep raise Exception\\(|Control request|timeout in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_internal"
  - "grep minimal-sdk|def load_compaction_template|def render_instructions|suffix|instructions: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep pipeline\\.max_cost_usd|\"pipeline\\.[a-z_]+\"|P456|\"P56\"|\"P6\"|\\bP6\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def get_positive_int_config|def get_open_unit_interval_config|def get_typed_config|def set_config|def unset_config|def list_config|unset|\"list\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |^    def |^class  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/compaction_templates.py"
  - "grep autoCompact|autocompact|auto-compact|auto_compact|20261124|rawMaxTokens in /Users/manta/source/repos/manta/squadron/DEVLOG.md"
  - "grep runs_dir|def runs_root|\\.config/squadron|completed_steps|action_results|\"--model\"|\"-v\"|slice_index|def run_command|def run\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\.metadata == \\{|metadata == \\{|assert_awaited_once_with\\(|assert_called_once_with\\(|\\\"background_shells_running\\\"|\\\"system_prompt_mode\\\"|\\\"project_rules\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def apply_reply_contract|metadata=|\\.metadata|dataclasses\\.replace|ActionResult\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep def runs_dir_under|return home|\\.config|squadron\" / \"runs\"|\"runs\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def apply_reply_contract|telemetry: |class ProviderError|class BudgetExhaustedError|0\\.2\\.162|config_keys|len\\(CONFIG_KEYS|KEYS\\)\\s*== in /Users/manta/source/repos/manta/squadron"
  - "list_files CHANGELOG*.md in ."
  - "grep ca3ac353|497 requests|976,721|976721 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep spec=SDKExecutionSession|spec=sdk_session|spec_set=SDKExecutionSession|create_autospec\\(SDKExecutionSession in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def read_cost_cap|def remaining|max_budget|remaining_budget|def check_cost|cost_cap_remaining|def .*budget in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files {uv.lock,poetry.lock,requirements*.txt} in ."
  - "grep config_app\\.command\\(|@stats|stats_app|command\\(\\\"stats\\\"|name=\\\"stats\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep name = \"claude-agent-sdk\"|^version =  in /Users/manta/source/repos/manta/squadron/uv.lock"
  - "grep claude-agent-sdk in /Users/manta/source/repos/manta/squadron/uv.lock"
sectionsInDocument: 38
sectionsCovered: 29
sectionsNotCovered:
  - "D1 \u2014 Automatic compaction is left as the operator set it"
  - "D2 \u2014 The trigger is a token ceiling, not `**Commit**:` markers"
  - "D3 \u2014 Context size comes from per-request usage; the window comes from the CLI"
  - "D4 \u2014 The dispatch is stopped by a `PostToolUse` hook, not an interrupt"
  - "D5 \u2014 The summary is captured on the step's own model"
  - "D6 \u2014 The fresh session gets the step's prompt again, behind a rotation notice"
  - "D7 \u2014 Uncommitted work stays in the tree"
  - "D8 \u2014 Rotations per dispatch are bounded"
  - "D9 \u2014 Configuration"
effort: xhigh
turns: 75
promptTokens: 4608736
cachedTokens: 4367316
cacheWriteTokens: 241358
completionTokens: 155022
durationSeconds: 800.4
costUsd: 0.672356
costBasis: provider
runId: run-20261124-p4-541eb8c1
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: cost-cap
    summary: "Rotated sessions re-grant the run's cost cap"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:100-105"
  - id: F002
    severity: concern
    category: correctness
    summary: "Pre-check path double-counts requests in the context block"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:122-123"
  - id: F003
    severity: concern
    category: error-handling
    summary: "Reconnect failure during rotation is not a provider failure"
    location: "src/squadron/pipeline/sdk_session.py:655-662"
  - id: F004
    severity: concern
    category: testing
    summary: "Existing spec'd session doubles break when the gauge is read"
    location: "tests/pipeline/actions/test_dispatch_session.py:28"
  - id: F005
    severity: concern
    category: scope
    summary: "Scope dropped against the plan: one-shot SDK dispatch"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:56-57"
  - id: F006
    severity: concern
    category: proportionality
    summary: "Overweight for a maintenance slice; named cuts"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:78-111"
  - id: F007
    severity: concern
    category: duplication
    summary: "Rotation re-implements `compact()` instead of extending it"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:182"
  - id: F008
    severity: concern
    category: error-handling
    summary: "Window read catches every `Exception` and continues"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:169"
  - id: F009
    severity: concern
    category: hidden-dependency
    summary: "Gauge and signal defaults silently disconnect the ceiling"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:101-105"
  - id: F010
    severity: concern
    category: under-specification
    summary: "Token and window readers under-specified"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:166"
  - id: F011
    severity: concern
    category: under-specification
    summary: "Threading of the step's report into `_provider_failure` is unspecified"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:108"
  - id: F012
    severity: concern
    category: state
    summary: "Failure-path and aggregation bookkeeping in the rotation loop"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:136-140"
  - id: F013
    severity: concern
    category: prompt-accuracy
    summary: "Rotation notice asserts ownership of the working tree"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:190"
  - id: F014
    severity: concern
    category: prompt-accuracy
    summary: "Unfilled `{slice}` placeholder reaches the summarizer"
    location: "src/squadron/pipeline/compaction_templates.py:94-96"
  - id: F015
    severity: concern
    category: dependencies
    summary: "SDK floor change omits the lock and the existing-install upgrade"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:69"
  - id: F016
    severity: note
    category: integration
    summary: "Built-in template can be shadowed by a user file"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:76"
  - id: F017
    severity: note
    category: traceability
    summary: "Decision probes are not kept in the repo"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:313"
  - id: F018
    severity: note
    category: consistency
    summary: "D1 conflicts with DEVLOG, and the plan's smaller-fix question is not assessed"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:155"
  - id: F019
    severity: note
    category: measurement
    summary: "Baseline counting method is not stated"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:292"
  - id: F020
    severity: note
    category: failure-modes
    summary: "Hook failure behaviour is unspecified"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:87"
  - id: F021
    severity: pass
    category: layering
    summary: "Layering and dependency direction hold"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:82-111"
  - id: F022
    severity: pass
    category: integration
    summary: "SDK surface and existing-code claims verified"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:71-76"
  - id: F023
    severity: pass
    category: integration
    summary: "Walkthrough commands and paths exist"
    location: "project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:332-347"
---

# Review: slice — slice 951

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Rotated sessions re-grant the run's cost cap

`open_pipeline_session` passes the run's remaining cap as `max_budget_usd` into `base_options` (`src/squadron/pipeline/sdk_session.py:706`). `_reconnect` builds every fresh client from `base_options` (`sdk_session.py:650`), so each rotation carries the same budget. The executor computes that remaining budget once, when the lazy session connects (`src/squadron/pipeline/executor.py:689-699`). The repo's own `SessionCostMeter` treats the CLI total as per connection, and `_reconnect` resets it (`src/squadron/providers/sdk/usage.py:62-69`, `sdk_session.py:651`). I could not confirm from the repo how the CLI accounts budget across a reconnect. If it restarts per connection, a long step can spend the cap once per session, and the 947 check runs after each dispatch (plan line 506), so overshoot goes uncaught. The design never mentions the budget. It must say how each rotated session's budget is set (for example, remaining cap minus spend so far, applied in `_reconnect`), or accept the overshoot explicitly.

### [CONCERN] Pre-check path double-counts requests in the context block

Step 3 returns from the pre-check before step 4's `begin_dispatch`. Step 9 then absorbs the gauge in a `finally`, which re-adds the previous dispatch's `requests`. `requests` is additive in `absorb`. The gauge persists across steps, so the leak also reaches the next step's report. In a `continue_until_finished` loop, every pre-check hit overcounts. The mean context (recorded prompt tokens divided by `requests`, line 259) is then understated, which the measurement criterion depends on. Call `begin_dispatch` before the pre-check, or count only dispatches that actually began.

### [CONCERN] Reconnect failure during rotation is not a provider failure

The design says a failed reconnect "propagates as a provider failure for the step" (line 275). In the code, `_reconnect` re-raises the SDK's own error, which is not a `ProviderError`. `_dispatch_via_session` catches only `ProviderError` (`src/squadron/pipeline/actions/dispatch.py:726`). The error falls into `execute`'s catch-all (`dispatch.py:521-529`), which logs a traceback and returns a result with no metadata. That result has no `context` block, no `failure_kind`, and no spend, because `exc.telemetry` is never set. Wrap connect failures in `ProviderError` inside the rotation path, and carry the spend of the stopped dispatch and the capture.

### [CONCERN] Existing spec'd session doubles break when the gauge is read

`_make_session` builds `AsyncMock(spec=SDKExecutionSession)`. `context_gauge` is a `default_factory` field, and dataclasses do not leave those as class attributes, so the name is not in `dir(SDKExecutionSession)`. The new `report.absorb(session.context_gauge)` (line 133) would raise `AttributeError` in every test that dispatches through this fixture. The same pattern appears in `tests/pipeline/actions/test_dispatch_usage.py:121`, `tests/pipeline/test_sdk_integration.py:43`, `tests/pipeline/test_sdk_budget.py:104,117,238`, `tests/pipeline/test_sdk_wiring.py:56,138,176` and `tests/pipeline/test_implement_progress.py:70,205`. The Technical Requirements (lines 296-304) name only some of these files. The fixtures must set the gauge, or `absorb` must tolerate its absence.

### [CONCERN] Scope dropped against the plan: one-shot SDK dispatch

Plan entry 44 (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:516`) excludes "non-SDK dispatch paths" and usage limits. It does not exclude SDK dispatch in general. Its capabilities are stated for "a dispatch", and the failure it fixes is one long implement step. The design defers `providers/sdk/agent.py` to #400, which the plan does not authorize. Either keep it in scope, or get the plan changed before the design is approved.

### [CONCERN] Overweight for a maintenance slice; named cuts

The design runs to about 370 lines with nine decisions, two new modules, four new classes and about a dozen changed signatures. The architecture doc asks for "lighter-weight" slice design on maintenance work (line 41). The slice's scope is an operational fix, so the boundary is correct; the weight is not. Cuts:
- The "ceiling at or above the warn line" advisory (lines 222, 265). It has no consumer, and with the defaults it never fires.
- `auto_compact_enabled` in the metadata (lines 155, 249). The cause is already in DEVLOG.
- `ContextLimits` and `read_context_limits`. Two config reads inline in `dispatch` would do.
- `CeilingSignal` as its own class. Only the gauge is replaced on reconnect, so the session object itself can hold the two flags and the hook can close over it. That removes the class and the invariant in the next-but-one finding.
- The probe transcripts (lines 313-330). Commit the probe script (as `scripts/probes/background_shell.py` does) and reference it.
- Patterns and Conventions (lines 225-228). It restates rules that already exist.
- "Provides: `sq stats`" (line 271). Nothing in this slice reads the block.

### [CONCERN] Rotation re-implements `compact()` instead of extending it

Plan entry 44 says rotation uses "the existing rotate flow (`SDKExecutionSession.compact`)" (plan line 516). `compact()` already does capture, then `_reconnect(seed)`, then restore model (`src/squadron/pipeline/sdk_session.py:579-619`). Data-flow steps 12-13 copy that sequence with a blank check and a gauge absorb added. The design's reason for not calling `compact()` is valid: the check and the absorb need a seam between capture and reconnect. That seam belongs in `compact()`, as a callback or a split into capture and rotate. Otherwise there are three rotation flows: the design's, the compact action (`src/squadron/pipeline/actions/compact.py:73-106`) and `emit.py:155`.

### [CONCERN] Window read catches every `Exception` and continues

The project's exception rule allows a broad catch only if it re-raises after an ERROR log, or handles a specific exception with a comment. This catch does neither: it logs a WARNING, records `null` and continues. It also catches `AttributeError` and `TypeError`. A fake without `get_context_usage` (`tests/pipeline/conftest.py:240-258`) therefore takes the null path silently, and so would a real regression in the window read. The design's comparison to `set_model` and `interrupt` is accurate about the SDK's bare `Exception`, but both of those precedents re-raise or log at ERROR. Narrow the catch to the SDK's control-request failure, or fail the dispatch explicitly, and keep the null path only for that case.

### [CONCERN] Gauge and signal defaults silently disconnect the ceiling

`ceiling_signal` defaults to a fresh `CeilingSignal`. A session built any way other than `open_pipeline_session` then has a signal that no installed hook reads, and the ceiling is silently off. Today `open_pipeline_session` is the only construction in `src/` (`sdk_session.py:710`), and the docstring says so. Nothing enforces it, so a future caller or a test would fail silently. Make `ceiling_signal` a required field and have tests pass one, or drop the separate signal (see the proportionality finding).

### [CONCERN] Token and window readers under-specified

`read_context_tokens` returns `None` only when `usage` or `input_tokens` is missing (line 166). The design is silent when `cache_read_input_tokens` or `cache_creation_input_tokens` is missing. An implementer could treat them as zero, which undercounts and delays the ceiling. The existing `_usage_int` helper already returns `None` for missing keys and warns on malformed ones (`src/squadron/providers/sdk/usage.py:84-92`, with key constants at lines 21-23). Reuse it and say so. Line 98 says `read_context_window` returns "the window and `isAutoCompactEnabled`, or `None`". Give that return type explicitly, for example `tuple[int, bool] | None`.

### [CONCERN] Threading of the step's report into `_provider_failure` is unspecified

Line 108 says `_provider_failure` applies `context_ceiling_stamp`, and line 239 says provider failures are stamped with the `context` block. `_provider_failure` takes `(context, exc, usage, prompt)` (`src/squadron/pipeline/actions/dispatch.py:531-537`), and it has four call sites (lines 493, 720, 740, 1074). The report is a local of `_dispatch_via_session`, so the design must either add a report parameter or stamp at the call site (line 741, via `_stamped`). It must also say that the set_model failure (line 720) gets no block.

### [CONCERN] Failure-path and aggregation bookkeeping in the rotation loop

(a) Step 12 absorbs the summary capture's gauge after `capture_summary` returns, not in a `finally` as step 9 does. If the capture raises (a stall, a usage limit, the budget), its requests are missing from the `context` block, though line 140 says the spend rides the error.

(b) `dispatch()` resets `background_tasks_stopped` and `background_shells_running` at its start (`sdk_session.py:280-281`), and sets `background_tasks_waited` in its `finally` (line 289). The summary capture is itself a dispatch. The success metadata reads those attributes (`dispatch.py:760-762`), so after a rotation it reports only the final dispatch's background work, and the stopped dispatch's counts are overwritten. Line 140 combines replies and telemetry but not these counters.

### [CONCERN] Rotation notice asserts ownership of the working tree

The notice tells the fresh session that "uncommitted changes in the working tree are this step's own in-progress work". Nothing guarantees that. The tree can hold the user's edits, another step's output, or changes the pipeline did not make. The repo's git status at session start already shows two modified files that no step produced (DEVLOG.md and this slice doc). An agent told the changes are its own may finish, revert or commit them. Reword the notice so it says the tree may hold changes the agent did not make, and tells it to inspect `git status` and `git diff` before touching anything.

### [CONCERN] Unfilled `{slice}` placeholder reaches the summarizer

`render_instructions` leaves unknown placeholders as literal text. The `minimal-sdk` template contains "Current slice ({slice})" (`src/squadron/data/compaction/minimal-sdk.yaml:9`). Line 51 says rotation applies to every session dispatch, so a step without a `slice` param (any non-phase dispatch) sends the literal `{slice}` to the summarizer, which invites a plausible invented slice. This is the hallucination-trap shape. The design should name the params rotation requires, and fail or drop the line when a placeholder stays unfilled.

### [CONCERN] SDK floor change omits the lock and the existing-install upgrade

The floor is raised to 0.2.179 (line 69). `uv.lock` already resolves claude-agent-sdk 0.2.179 (`uv.lock:117-118`) but records the old specifier `>=0.2.162` (`uv.lock:1107`), so the pyproject change needs a lock regeneration the design does not mention. The walkthrough (lines 332-347) has no SDK upgrade step for an existing installation. An install on an SDK that predates `AssistantMessage.message_id` or `get_context_usage` would fail inside the first dispatch, not at install. Add the lock regeneration and an upgrade step to the walkthrough.

### [NOTE] Built-in template can be shadowed by a user file

Line 76 says "the built-in `minimal-sdk` template", but `load_compaction_template` checks `~/.config/squadron/compaction/` before the built-in directory (`src/squadron/pipeline/compaction_templates.py:50-60`). A user copy named `minimal-sdk.yaml` would change rotation behaviour silently. Either load the built-in directly, or state that overrides apply.

### [NOTE] Decision probes are not kept in the repo

D3, D4 and the SDK floor rest on probe results (lines 313-330) whose script is not in the repo. The precedent is `scripts/probes/background_shell.py`, referenced at `src/squadron/pipeline/sdk_turns.py:70`. Commit the probe so the decisions can be re-run when the SDK moves.

### [NOTE] D1 conflicts with DEVLOG, and the plan's smaller-fix question is not assessed

DEVLOG.md:20 says the shape uses `session.compact`, which D5 (line 182) drops. The two documents disagree. Plan entry 44 asks the design to decide first whether fixing automatic compaction is the smaller change (plan line 516). D1 rules it out in one sentence and does not assess the setting's effect on the 200k ceiling.

### [NOTE] Baseline counting method is not stated

The comparison uses 497 requests and a 976,721 peak for run-20261123-p6-ca3ac353. That run predates the `context` block, so its figures came from another count. The design does not say whether it counted raw assistant messages or distinct message ids, or whether summary captures were included. The comparison holds only if both counts are done the same way.

### [NOTE] Hook failure behaviour is unspecified

The `PostToolUse` hook is described as reading two fields and returning (line 372), but the design does not say what happens if it raises. The hook should be specified as non-raising, with `stopped` set only after it returns.

### [PASS] Layering and dependency direction hold

The new `pipeline/context_ceiling.py` imports `ProviderError` from `providers/errors.py`, which `sdk_session.py` already does. `providers/sdk/usage.py` gains readers that import nothing from pipeline. `DispatchTurns` (pipeline) takes the gauge from pipeline. `replay/outcome.py` already imports `failure_kind`. No provider-to-pipeline import is introduced.

### [PASS] SDK surface and existing-code claims verified

`ContextUsageResponse` declares `rawMaxTokens` and `isAutoCompactEnabled` (`.venv/.../claude_agent_sdk/types.py:1035-1060`). `AssistantMessage` has `usage`, `message_id` and `parent_tool_use_id` (`types.py:1389-1397`). The hook output has `continue_` (`types.py:798`). Control-request timeouts raise a bare `Exception` (`_internal/query.py:780`). `_CLASS_OF_KIND[kind]` is a direct index (`src/squadron/replay/outcome.py:144`), so the KeyError claim holds. The set_model and interrupt catches carry the comments the design cites (`sdk_session.py:241-244`, `497-501`). Five result paths exist in `_dispatch_via_session` (`dispatch.py:720,741,751,754,779`). The reply-contract path keeps metadata (`src/squadron/pipeline/actions/dispatch_io.py:289`).

### [PASS] Walkthrough commands and paths exist

`sq config set`, `unset` and `list` exist (`src/squadron/cli/commands/config.py:35,53,89`). `sq run` takes `--model`/`-m` and `-v` (`src/squadron/cli/commands/run.py:1184,1221`). Run state lives under `~/.config/squadron/runs` (`src/squadron/pipeline/state.py:349`). The `completed_steps` and `action_results` shape matches the jq path. The log text "seeded fresh session via system prompt (... source: compact)" is produced by `sdk_session.py:663-667`. `P6`, `P56` and `P456` exist under `src/squadron/data/pipelines/`.

### Run Digest

- Response length: 28341 chars
- Response is newline-free: no
- Tool calls made: 74
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 75
- Tokens — prompt / cached / cache write / completion / reasoning: 4608736 / 4367316 / 241358 / 155022 / not computed
- Duration: 800.4 s
- Cost: $0.67 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 23
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 23
- Finding-shaped matches — surviving validation: 23
