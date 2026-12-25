---
docType: review
layer: project
reviewType: slice
slice: run-outcomes-for-outside-callers
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 74cc9547210533352607234b18cfa1f5f4a2e7e0
reviewedBlob: 7915f9a0a3de0fb08d61ef581a79fc149859e86a
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 65
injected:
  - key: input
    path: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
    chars: 27777
    sha256: 55e5e4197533523729d7ad5f0628eb8dfeaa50738273cba821371c4896a50c76
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20006
    sha256: b80e5c5a7d231ea236ba99af039fd5e2606d1d5265a6b5940bf659b9487c0e56
    whole: true
filesRead:
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/pipeline/run_observer.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/cli/commands/pipelines.py"
  - "tests/pipeline/test_pause_hook.py"
  - "tests/cli/test_run_pause_hook.py"
  - "src/squadron/cli/run_views.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/cli/commands/run_producer_only.py"
searches:
  - "list_files **/{state,pause_hook,run_outcome,run_listing,loader,git_utils,run,runs,pipelines,run_recovery,run_resume,pause_kind}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/**/480-slices*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md,docs/AGENT-OVERVIEW.md,pyproject.toml} in /Users/manta/source/repos/manta/squadron"
  - "grep def _finish_run|def _run_pipeline|def _run_pipeline_sdk|start_pause_command|pause_hook|working_directory|find_matching_run|def run\\(|def _append|Run the last round again|Accept the last result|Answer the agent|Send the agent back|_recovery|def _.*question|def _.*pause|def _.*parent|def _.*not_conv|d\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"required\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ExecutionStatus\\.PAUSED|init_run\\(|finalize\\(|record_step_completed|RunStateRecorder|class .*Observer|def on_step|checkpoint\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^(def |@|class |    def |.*typer\\.Option|.*typer\\.Argument) in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep ON_PAUSE_COMMAND_KEY|def get_config|tomllib|TOMLDecodeError|def _read|def _load|OSError|UnicodeDecodeError in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep from squadron\\.pipeline\\.run_listing import|from squadron\\.pipeline\\.run_outcome import|from squadron\\.cli\\.commands\\.run import|run_listing import|run_outcome import|_display_recovery|_finish_run|_parent_conflict_text|_not_converging_text|_held_pause_text|_agent_question\\b|start_pause_command|pause\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/{test_run_outcome,test_run_pause_hook,test_runs_command,test_run,test_run_listing,test_run_prune,test_loader,test_pipelines_command,test_pipeline_list,test_state,test_git_utils,test_run_wait,test_run_recovery,test_run_resume,test_run_liveness,test_run_directory}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep \\.keys\\(\\)|set\\(doc|set\\(entry|set\\(row|== \\{\\s*$|\"working_directory\"|\"checkpoint\"\\s*:|\\bkeys\\b.*==|invalid|broken|Skipping|on_pause_command|unavailable in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Resume with|Answer with|Retry flagged|Run one more round|Accept the document|Accept the last|Run the last round|Agent is waiting|Start a new run instead|--flagged|--decision accept in /Users/manta/source/repos/manta/squadron/tests"
  - "grep CheckpointKind in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_gate_text.py"
  - "grep --resume|--flagged|--instructions|--decision in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep checkpoint_kind|checkpoint_document|usage_limit_resets_at|from squadron\\.pipeline\\.run_outcome|from squadron\\.pipeline\\.run_listing|ResumeKind|ResumePoint|ResumeProblem|DefinitionCache|CheckpointKind|_load_run_definition|list_run_summaries|plan_prune\\(|run_outcome\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep awaits_human|BLOCKED|paused_error|error=.*pause|PAUSED,\\s*$|status=ExecutionStatus\\.PAUSED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class StepResult|error: str|    error=|\\.error = |error=error|step_error|error=result\\.error|error=action|error=.*failed in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep no-pause-hook|\"--run-id\"|\"--project\"|def print_stop_line|scripts|^sq\\s*=|^sq-mcp|on_exhaust|until.*review|\"checkpoint\"\\)|ON_EXHAUST in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/data/pipelines/[pP]4*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep ^params:|^  [a-z_]+:|^description in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P4.yaml"
  - "grep def _validate_verdict_count|def _validate_round_scope_vs_gate|until in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep def _validate_verdict_count in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _display_result|_display_recovery|discover_pipelines\\(|render_pipeline_listing|print_stop_line\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^## |^### |Unreleased|\\bFixed\\b in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep runs wait|runs list|pipelines list|pipelines show|--json in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep rprint|typer\\.echo|print\\(|_finish|def handle_|finalize|return result|PipelineResult in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_item.py"
  - "list_files {DEVLOG*,project-documents/**/DEVLOG*,docs/DEVLOG*} in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/480-slice*.md in /Users/manta/source/repos/manta/squadron"
  - "grep resume_options|answering a pause|AGENT-OVERVIEW.md.*pause|pause.*AGENT-OVERVIEW in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep pause|resume|Resume in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/480-slice.agent-overview.md"
  - "grep COST_CAP|cost_cap|class Verdict|class ReviewVerdict|verdict: str = |def parse_verdict in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep max_rounds|pipeline unavailable|unavailable_runs|\\.unavailable\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\.observer\\(|record_step_completed\\(|RunStateRecorder\\( in /Users/manta/source/repos/manta/squadron"
  - "grep split_advised in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/convergence.py"
  - "grep extra\\s*=|extra=|ConfigDict|model_config|forbid in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron"
  - "grep enter_run_directory\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
sectionsInDocument: 34
sectionsCovered: 24
sectionsNotCovered:
  - "Technical Decisions"
  - "D1 \u2014 `resume_options`"
  - "D2 \u2014 What each state offers"
  - "D3 \u2014 The terminal prints the same options"
  - "D4 \u2014 `checkpoint.message`"
  - "D5 \u2014 `kind`"
  - "D6 \u2014 `checkpoint.has_pause_command`"
  - "D7 \u2014 `project_root` and `sq runs list --project DIR`"
  - "D8 \u2014 A run's pipeline is loaded from the run's directory"
  - "D9 \u2014 `sq pipelines list` and `show`"
effort: xhigh
turns: 66
promptTokens: 7072628
cachedTokens: 6766847
cacheWriteTokens: 305709
completionTokens: 151630
durationSeconds: 622.1
costUsd: 0.941922
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: contract
    summary: "Records without a directory are reported unavailable, not refused as the architecture requires"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:287-290"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F002
    severity: concern
    category: dependency
    summary: "The answering-a-pause passage in AGENT-OVERVIEW is a contract this slice imposes on 480, and neither 480's design nor its plan entry carries it"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:63-64"
    conflictsWith: "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - id: F003
    severity: concern
    category: consistency
    summary: "\"Existing keys keep their names and values\" contradicts D8, which changes values"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:361"
  - id: F004
    severity: concern
    category: contract
    summary: "The failed-run row lacks the cost-cap condition that 480 promises"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:177"
  - id: F005
    severity: concern
    category: existing-code
    summary: "D6 says the config is read at the pause \"as it is today,\" and the design keeps a second read at finish"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:245-246"
  - id: F006
    severity: concern
    category: under-specification
    summary: "The default for the pause check is unspecified, so a pause can be saved without its flag"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:241-244"
  - id: F007
    severity: concern
    category: test-impact
    summary: "The test-change list omits assertions that change when the cache key includes the directory"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:362-367"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Proportionality: cut or defer scope the plan and architecture do not need"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:296-316"
  - id: F009
    severity: concern
    category: scope
    summary: "The broken-file change in D9 is beyond the plan and changes the table output"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:324-327"
  - id: F010
    severity: note
    category: coverage
    summary: "`--item` and `--flagged` resumes print their own message and never reach `_finish_run`"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:528-530"
  - id: F011
    severity: note
    category: completeness
    summary: "The \"one function\" list for the resume command is incomplete"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:207-209"
  - id: F012
    severity: note
    category: completeness
    summary: "The component table omits changed modules and the run-creation sites"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:94-105"
  - id: F013
    severity: note
    category: naming
    summary: "`load_run_definition` is a new name beside an existing loader, and the design does not say which directory wins"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:282-285"
  - id: F014
    severity: pass
    category: dependency
    summary: "The module moves break the import cycle the design describes"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:96-108"
  - id: F015
    severity: pass
    category: existing-code
    summary: "For a BLOCKED pause, `reason` is the word `checkpoint`, as D4 says"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:214-217"
---

# Review: slice — slice 481

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Records without a directory are reported unavailable, not refused as the architecture requires

The architecture (480-arch line 42) says a resumed run whose record has no directory "is refused, with a request to name it," and that a tool never falls back to the server's own directory. D8 instead passes `None` for 483, and such a run's pipeline "counts as unavailable." That makes `resume_options` `null` (D1, lines 157-160). A deleted pipeline also gives `null`, so 483 cannot tell "name the directory" from "pipeline gone" and cannot produce the refusal the architecture requires. Line 335-336 (483's contract) and line 352 ("the same document from any directory") both need to say what happens here. For these old records the sq commands use the shell's directory (lines 288-289), so the output does vary by caller directory. Fix: give these records a distinct problem value, or a refusal marker that says to name the directory, and state the sq commands' behaviour for them in the success criterion.

### [CONCERN] The answering-a-pause passage in AGENT-OVERVIEW is a contract this slice imposes on 480, and neither 480's design nor its plan entry carries it

Lines 63-64 say that if 480 is built first the passage points at `resume_options`, and "if not, 480 writes it that way." Line 357 makes this a success criterion of 481, and line 338 lists it under "Provides to 480." The plan's 480 entry (480-slices lines 24-37) has no such requirement. The 480 slice design (480-slice.agent-overview.md, lines 229-232) describes pauses by `checkpoint.kind` and hand-written commands and never names `resume_options`. The plan says 480 and 481 "can be built in either order" (480-slices line 120), so the conditional adds nothing and leaves 480's deliverable open. The frontmatter has the same gap: `dependencies: []` (line 6) and `interfaces` (lines 7-10) omit 480, although this slice edits 480's file. Fix: remove the passage from 481 and make naming `resume_options` a requirement of 480's plan entry and design, or make 481 depend on 480 and do the edit as its own task. Drop the conditional.

### [CONCERN] "Existing keys keep their names and values" contradicts D8, which changes values

Line 361 says existing keys of `sq runs wait --json` and `sq runs list --json` "keep their names and values." D8 (lines 282-294) makes `max_rounds` non-null and makes such runs resumable in the listing. The walkthrough (line 422) expects `max` to be `1` where today it is `null`. The criterion as written would fail on D8's intended fix. Fix: say that names are kept and values change only where a null came from looking in the wrong directory, and say so in the CHANGELOG entry (line 376).

### [CONCERN] The failed-run row lacks the cost-cap condition that 480 promises

D2 offers `resume` for every failed run. A `cost_cap` failure (`FailureKind.COST_CAP`, failure_kind.py:33, set at executor.py:853 and 1302) is a stop for spending. The 480 overview design (480-slice.agent-overview.md, lines 229-230) tells agents that after a `cost_cap` failure a resume is made "only if more spending is allowed." The outcome document gives no sign of that, so a caller that follows `resume_options` gets a plain resume. The design also does not say whether a resumed run's spend counts the earlier spend. `RunSpend` is built per `execute_pipeline` call (executor.py:693), so that needs stating. Fix: give `cost_cap` its own row. Either the options say the cap must be raised (on resume `--max-cost` replaces the cap, run.py:1411), or the list is empty.

### [CONCERN] D6 says the config is read at the pause "as it is today," and the design keeps a second read at finish

Today nothing reads the config at the pause. The only read is in `start_pause_command()` (pause_hook.py:27), called from `_finish_run()` after the lock is released (run.py:792-793). The design keeps that finish-time read. If the key changes between the pause write and `_finish_run()`, the record says `false` while the command still starts, and the agent answers a pause that the command also answers. The window is short, so the likelihood is low, but it breaks the design's own meaning of the flag ("will be started," line 238). Lines 249-250 also do not say what happens if the rewrite of the flag fails. Fix: have `_finish_run()` start the command only when the recorded flag is true, using the value the observer decided, and state the failure behaviour of the rewrite.

### [CONCERN] The default for the pause check is unspecified, so a pause can be saved without its flag

D6 says `_run_pipeline()` gives the observer the check and `_append_step()` writes the answer. It does not say how the check reaches `RunStateRecorder.step_completed` (run_observer.py:48-50) and `StateManager.record_step_completed` (state.py:536-538), or what they write when no check is given. Both are public. About 25 call sites in tests pause runs through them without a flag (for example tests/pipeline/test_loop_ledger.py:44-64, parent_conflict_support.py:157, test_executor_loop_body.py:1641). A `null` default would save a pause without its flag, which the plan forbids (480-slices line 51). Fix: make the flag a required argument of `observer()` and `record_step_completed()`, or default it to `False` (the no-hook meaning). List those call sites in the test-change list (lines 362-367).

### [CONCERN] The test-change list omits assertions that change when the cache key includes the directory

D8 (line 285) keys `DefinitionCache` by directory as well as name. `RunListing.unavailable` is keyed by pipeline name (run_listing.py:108, 126), and the CLI summary counts it (runs.py:63-64; test_runs_command.py:80-93). tests/pipeline/test_run_listing.py asserts `list(listing.unavailable) == ["gone"]` (line 179), `set(listing.unavailable) == {"batch"}` (line 332) and `== {"gone-a", "gone-b"}` (line 504). The design does not say what the key becomes, and the list covers only imports, loader signatures and three test files. Fix: state the key (name, as today, or name with directory), and add these assertions and the summary-line test to the list.

### [CONCERN] Proportionality: cut or defer scope the plan and architecture do not need

- `kind` (D5, lines 228-230) is an enum with one member ("run"), with 484 to add a second. Use a constant until 484 needs the enum.
- The pipeline JSON carries `path` and `shadows` (lines 306-307, 315-316). The plan's 481 entry asks for "purpose, parameters and source" (480-slices line 45). Drop `path` and `shadows` unless 482 or 483 needs them.
- `docs/PIPELINES.md` is listed under Included (line 62), but no change is described and no criterion names it. Describe the change or drop it.

### [CONCERN] The broken-file change in D9 is beyond the plan and changes the table output

`discover_pipelines()` skips a broken project file (loader.py:292-297), so `sq run` fails on the file while the list shows the built-in it hides. That is a real defect. D9 would change the table `sq pipelines list` prints (pipelines.py:36 is the only src caller), and the plan's 481 entry (480-slices lines 39-45) asks for neither a change in listing behaviour nor this fix. `show --json` already needs the "error, never the built-in" rule (lines 322-323), and that rule does not require `discover_pipelines` to change. Fix: move this change into a separate fix with its own CHANGELOG entry, and keep the `show --json` rule in this slice.

### [NOTE] `--item` and `--flagged` resumes print their own message and never reach `_finish_run`

`_finish_run()` and `_display_recovery()` run only on the fresh, `--resume` and implicit-resume paths (run.py:1713, 1783, 1813). The item and flagged paths print `outcome.message` through run_item.py:177-183. The agreement test as described (line 528-530) and criterion lines 350-351 therefore do not cover them. After a `--flagged` retry the document can offer `retry_flagged` while the terminal prints nothing of the kind. Say in D3 that these paths keep their own message, or route them through the same function.

### [NOTE] The "one function" list for the resume command is incomplete

The list omits run.py:585 ("Run state saved. Resume with: sq run --resume {_run_id}") and `_RESUME_HINTS` in cli/run_views.py:52-56, which hard-codes `sq run --resume <run-id>`. Both build the command by hand. Add them to the list.

### [NOTE] The component table omits changed modules and the run-creation sites

Not in the table: `cli/commands/runs.py` (the `--project` option, the directory passed to `run_outcome` at line 111, and `plan_prune` at lines 174-182); `cli/commands/pipelines.py` (`--json` and `--cwd`); `cli/commands/run.py` (`_run_pipeline` and `_run_pipeline_sdk` gain `pause_hook`; `_finish_run` loads state); and `cli/run_views.py` (it imports `ResumeKind` from `run_listing`, line 22). `init_run()` (state.py:468) needs a new `project_root` argument, which the design does not name. D7's "a run records its root when it starts" must also cover the prompt-only start at run.py:1053. Without the root there, the run is still found through its working directory, so the impact is small.

### [NOTE] `load_run_definition` is a new name beside an existing loader, and the design does not say which directory wins

run.py:253 already has `_load_run_definition(state, *, file)` for resume. D8 adds `load_run_definition(state, unrecorded_directory)` and says the project's pipelines are "in `project_pipelines_dir(working_directory)`," without saying whether a recorded `working_directory` wins over the caller's directory. Walkthrough step 2 (run from `/`) and the test case at lines 508-509 depend on that rule. State the rule and fold the two loaders into one.

### [PASS] The module moves break the import cycle the design describes

run_outcome.py does not import run_listing, but run_listing imports `checkpoint_document` from run_outcome (run_listing.py:44). After the move, the edges run run_outcome → run_resume and run_listing → run_outcome/run_resume, with no reverse edge. The duplicated `DefinitionLoader` is confirmed at run_outcome.py:41 and run_listing.py:56.

### [PASS] For a BLOCKED pause, `reason` is the word `checkpoint`, as D4 says

executor.py:1358 sets the step's `error` only when the pause is "waiting" (an agent question or usage limit). A hand-off (`awaits_human`) gets `error=None`, so state.py:705 writes "checkpoint." The `untrusted_text` entry for `checkpoint.reason` is still needed for agent questions.

### Run Digest

- Response length: 24950 chars
- Response is newline-free: no
- Tool calls made: 65
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 66
- Tokens — prompt / cached / cache write / completion / reasoning: 7072628 / 6766847 / 305709 / 151630 / not computed
- Duration: 622.1 s
- Cost: $0.94 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 15
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 15
- Finding-shaped matches — surviving validation: 15
