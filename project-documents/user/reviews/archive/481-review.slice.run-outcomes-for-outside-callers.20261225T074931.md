---
docType: review
layer: project
reviewType: slice
slice: run-outcomes-for-outside-callers
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 603ff387c75cb71edb773edd64cca4e3069dfa28
reviewedBlob: 85739e2aa17da6d09acf66bb0a1569425167885d
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 52
injected:
  - key: input
    path: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
    chars: 28726
    sha256: 7cb7d5cf98a04056420682502077ba0aa496f2ca2b7750896341c7a8799911b8
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20006
    sha256: b80e5c5a7d231ea236ba99af039fd5e2606d1d5265a6b5940bf659b9487c0e56
    whole: true
filesRead:
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/run_observer.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "tests/pipeline/test_blocked_pause.py"
  - "src/squadron/pipeline/executor.py"
  - "tests/pipeline/test_run_prune.py"
  - "tests/cli/test_run_views.py"
  - "src/squadron/cli/commands/review_revise.py"
searches:
  - "list_files project-documents/user/slices/480-* in /Users/manta/source/repos/manta/squadron"
  - "list_files src/**/pipeline/{state,pause_hook,run_outcome,run_listing,loader,pause_kind,run_resume,pipeline_listing}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/**/{review/git_utils.py,cli/run.py,cli/run_recovery.py,cli/pipelines.py,cli/runs.py} in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{test_run_outcome,test_run_resume,test_run_recovery,test_run,test_run_pause_hook,test_runs_command,test_pipeline_listing}.py in /Users/manta/source/repos/manta/squadron"
  - "grep 481|run-outcomes-for-outside-callers|agent-facing-interface in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep def |pause_hook|no.pause.hook|start_pause_command|_finish_run|on_pause|find_matching_run|checkpoint_kind|run_outcome|run_listing|loader import|load_pipeline\\(|discover_pipelines|resolve_pipeline|_project_dir|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep _finish_run\\(|_display_result\\(|_display_recovery\\(|_load_run_definition\\(|_run_pipeline_sdk\\(|_run_pipeline\\(|observer\\(|record_step_completed\\(|start_pause_command|--resume|Resume with|Answer with in /Users/manta/source/repos/manta/squadron/src"
  - "grep def find_git_root|def run_git|def checkout_root|rev-parse|return None|git_utils|OSError|subprocess in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep def get_config|raise|except|def _load|tomllib|UnicodeDecodeError|OSError in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep def |load_pipeline|list_run_summaries|run_outcome\\(|listing_document|unavailable|prune|cwd|getcwd|--json|--all|--pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep unavailable|pipeline_unavailable|load_pipeline|PIPELINE_UNAVAILABLE|def |DEFAULT|removed|default in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_prune.py"
  - "grep set\\(|keys\\(\\)|== \\{|\\.keys\\(|checkpoint\"\\]|\"checkpoint\":|\"failure\":|\"reviews\":|run_outcome\\(|checkpoint_kind|list_run_summaries\\(|run_id\\\", \\\"pipeline|working_directory in /Users/manta/source/repos/manta/squadron/tests"
  - "grep checkpoint_kind|run_outcome\\(|list_run_summaries|listing_document|load_pipeline|DefinitionLoader|run_listing|run_outcome import|pause_kind in /Users/manta/source/repos/manta/squadron"
  - "grep from squadron\\.pipeline\\.(run_outcome|run_listing) import|import squadron\\.pipeline\\.(run_outcome|run_listing)|checkpoint_kind\\(|CheckpointKind|ResumeKind|ResumePoint|ResumeProblem|DefinitionCache|DefinitionLoader|list_run_summaries\\(|run_outcome\\( in /Users/manta/source/repos/manta/squadron"
  - "grep COST_CAP|cost_cap|class FailureKind|USAGE_LIMIT =|AWAITS_ANSWER_KINDS = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/failure_kind.py"
  - "grep ^from squadron|^import squadron|^    from squadron|^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \"required\"|'required' in /Users/manta/source/repos/manta/squadron/src"
  - "grep until|on_exhaust in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep required|^params|^  [a-z_]+: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/p4.yaml"
  - "grep Answer with|Resume with|Run one more round|Accept the document as is|Accept the last result|Run the last round|Retry flagged|Start a new run instead|Found a paused run|Agent is waiting|--resume in /Users/manta/source/repos/manta/squadron/tests"
  - "grep awaits_human|BLOCKED|error=|error =|checkpoint_reason|CHECKPOINT_REASON|PauseReason in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep @.*command|def |--json|--cwd|--path|typer.Option|get_config|discover_pipelines|load_pipeline|resolve_pipeline|project_dir|required|default in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/pipelines.py"
  - "list_files {docs/COMMANDS.md,CHANGELOG.md,DEVLOG.md,src/squadron/data/pipelines/*.yaml} in /Users/manta/source/repos/manta/squadron"
  - "grep \\.init_run\\(|init_run\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^async def execute_pipeline|^    cwd:|cwd: str|cwd=os\\.getcwd|cwd = os\\.getcwd|os\\.getcwd\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def item_decisions|RETRY|ACCEPT|NOT_RUN|return \\(|return \\[|frozenset\\(|def  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/item_eligibility.py"
  - "grep until.*(no|requires|needs|must)|(no|requires|needs|must).*until|verdict-bearing|does not produce|no review|no verdict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
sectionsInDocument: 34
sectionsCovered: 34
effort: xhigh
turns: 53
promptTokens: 4312265
cachedTokens: 4050798
cacheWriteTokens: 261411
completionTokens: 132526
durationSeconds: 538.2
costUsd: 0.685523
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Resume ignores the recorded directory; verification step 7 fails as written"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:282-294"
  - id: F002
    severity: concern
    category: wrong-claim
    summary: "D4's claim that `reason` is only the word `checkpoint` is wrong for most pause kinds"
    location: "src/squadron/pipeline/executor.py:1454-1464"
  - id: F003
    severity: concern
    category: silent-fallback
    summary: "A record without a directory falls back to the shell's directory on the read commands"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:296-299"
  - id: F004
    severity: concern
    category: under-specification
    summary: "The resume-command builder has no named module, and the messages it must reach are not listed"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:209-210"
  - id: F005
    severity: concern
    category: under-specification
    summary: "The component table omits files the design changes"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:93-104"
  - id: F006
    severity: concern
    category: test-impact
    summary: "The test-change list omits tests the new enum member breaks"
    location: "tests/pipeline/test_run_listing.py:133"
  - id: F007
    severity: concern
    category: integration
    summary: "The integration contract for 482 and 483 names functions that do not take the directory"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:342-346"
  - id: F008
    severity: concern
    category: scope
    summary: "The `required` constant refactor is outside this slice"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:326-329"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Proportionality: the walkthrough, diagram and development approach restate other sections"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:392-394"
  - id: F010
    severity: note
    category: clarity
    summary: "The document has two `kind` keys with different meanings"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:226-231"
  - id: F011
    severity: note
    category: compatibility
    summary: "Existing values change from null to a number under D8"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:369-371"
  - id: F012
    severity: note
    category: test-impact
    summary: "Some failure modes are decided in prose only"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:207-208"
  - id: F013
    severity: pass
    category: alignment
    summary: "The decided items match the 481 plan entry and the architecture"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md#technical-decisions"
---

# Review: slice — slice 481

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Resume ignores the recorded directory; verification step 7 fails as written

Description: D8 moves only `sq runs wait`, `sq runs list` and prune to the run's recorded directory. Resume is not designed, but every `command` in `resume_options` is a resume, and the architecture requires one: "A resumed run uses the directory it recorded" (480-arch line 42).

The code still resolves resume from the current directory:
- `_load_run_definition` calls `load_pipeline(target)` with no project directory (`src/squadron/cli/commands/run.py:253-280`). It serves `--resume` (`run.py:1668`) and the prompt-only resume paths (`run.py:1105`, `run.py:1242`).
- `_run_pipeline` and `_run_pipeline_sdk` load by name again (`run.py:391`, `run.py:517`).
- `execute_pipeline` gets no `cwd` (`run.py:452-466`), so actions run in `os.getcwd()` (`src/squadron/pipeline/executor.py:601`). The run lock is taken on `os.getcwd()` (`run.py:1288`).
- `_finish_run` starts the pause command with `os.getcwd()` (`run.py:793`), so a resumed run's pause handler comes from the wrong project.

Effects: from another directory, the resume fails with "Error: Pipeline 'pause-demo' not found." when the project pipeline is absent. When a same-named pipeline exists there, it resumes that pipeline in the caller's checkout.

Walkthrough step 7 (lines 476-483) runs the printed `accept` command after `cd /` on line 469. As written it exits 1 at `_load_run_definition`. The Test Cases list (lines 494-526) has no line for resuming from another directory.

Fix: extend D8 to resume. Load the pipeline from `project_pipelines_dir(recorded working_directory)`, use the recorded directory as the execution cwd, the lock directory and the pause-command directory. Refuse a record without a directory and name the directory the caller must give. Add the Test Case line and fix step 7.

### [CONCERN] D4's claim that `reason` is only the word `checkpoint` is wrong for most pause kinds

Description: Line 216 says "`reason` is only the word `checkpoint`." `CheckpointState.reason` is `step_result.error or "checkpoint"` (`src/squadron/pipeline/state.py:705`). Loop exhaustion sets `error` to "loop exhausted at <verdict>" (`executor.py:1454-1464`). Parent-conflict and not-converging pauses set sentences (`executor.py:1480`, `1524-1533`). The `pauses_run` kinds (agent question, usage limit) carry `result.error` (`executor.py:1358`). Only BLOCKED/awaits_human (`executor.py:1348-1359`, `error` is None) and interactive checkpoint (`executor.py:1317-1340`) leave "checkpoint". The BLOCKED motivation holds: the blocker lives on the action's error (`tests/pipeline/test_blocked_pause.py:122-124`).
Fix: narrow the claim to BLOCKED and interactive pauses, and state that `reason` already says what the other pauses need.

### [CONCERN] A record without a directory falls back to the shell's directory on the read commands

Description: D8 passes the shell's directory as `unrecorded_directory` for every `sq` read command. Success criterion line 360-361 keeps this "as today." Records without a directory are pre-#303 or scratch runs (`src/squadron/pipeline/state.py:303-305`). For those, a listing or wait from a project with a same-named pipeline (a project override of a built-in, for example) computes `resume_options`, `max_rounds` and the resume point from the wrong definition, with no warning. The project rule forbids silent fallback values, and 480-arch line 42 refuses such records on resume.
Fix: pass `None` from the CLI too, so these runs report `directory_unknown` (the problem D8 already defines). Add a Test Case line for it.

### [CONCERN] The resume-command builder has no named module, and the messages it must reach are not listed

Description: D3 says the resume command "is built in one function. Every other message that contains it uses that function too." No module is named, and the component table (lines 93-104) names none. Messages that print the command: `src/squadron/pipeline/executor.py:476`, `prompt_renderer.py:344` and `354`, `events/builtin/blocked_tasks.py:91`, `pipeline/actions/cf_op.py:185`, `pipeline/control_params.py:46`, `run.py:585`, `1710`, `1780`, `1810`, and the help text at `cli/run_views.py:53-54`.

Import cycle: `state.py` imports `executor` at module level (`state.py:29`). `executor.py` defers its state imports into functions (`executor.py:920`, `960`, `1000`, `1024`), with the comment at `executor.py:2495`: "state imports this module." A builder in `run_resume.py`, which imports state, cannot be imported by `executor.py` at module level.
Fix: name a leaf module that imports only plain data, and list each message to change.

### [CONCERN] The component table omits files the design changes

Description: Missing from the table:
- `cli/commands/run.py`: pause-hook plumbing in `_run_pipeline` and `_run_pipeline_sdk`, `_finish_run` reading saved state, and root recording at `init_run` (`run.py:420`) and in the prompt-only init (`run.py:1053`).
- `cli/commands/runs.py`: `--project`, and the `list_run_summaries` and `run_outcome` calls (`runs.py:58`, `111`).
- `cli/commands/pipelines.py`: `list` and `show` (`pipelines.py:29-46`).
- `cli/run_views.py`: `RESUME_PROBLEM_MARKERS` (`run_views.py:44-48`) needs `directory_unknown`.
- `pipeline/run_observer.py`: `RunStateRecorder` (`run_observer.py:33-50`) carries the check.
- `pipeline/run_prune.py`: imports `DefinitionLoader` from `run_listing` (`run_prune.py:20`).
- `benchmark/pause_answer.py:10`, `replay_one.py:56`, `replay_outcome.py:23`: imports of moved names.

Also unclear: the state.py row's "the correction in D6" (line 102) does not say where the flag rewrite lives. The check's type differs between `pause_hook` (a bool, line 242) and "the check" passed to `observer()` (lines 247-249).

### [CONCERN] The test-change list omits tests the new enum member breaks

Description: Lines 372-377 say existing tests change only for imports, loaders and four named tests. D8 adds `ResumeProblem.directory_unknown` (line 300-301). That breaks `tests/pipeline/test_run_listing.py:133`, which asserts the exact member set, and `tests/cli/test_run_views.py:119-120`, which requires a marker for every member. Add both to the list, and add the marker in `cli/run_views.py`.

### [CONCERN] The integration contract for 482 and 483 names functions that do not take the directory

Description: Line 344-345 says 483 gets the outcome document, the listing with its filter and the pipeline JSON, "each from a function that takes the directory." But `run_outcome()` takes `load_definition` (`src/squadron/pipeline/run_outcome.py:59-63`), and `list_run_summaries()` takes no directory (`run_listing.py:149-159`). The project filter's signature is not given, and neither is `resume_options()`'s. D8 says 483 passes `None` into `load_run_definition(state, unrecorded_directory)` but does not say how that reaches `run_outcome`. Line 390 says 482 and 483 "need no other source," which these gaps contradict. Name the signatures and defaults for CLI and library callers.

### [CONCERN] The `required` constant refactor is outside this slice

Description: Neither the architecture nor the 481 plan entry asks for it. It touches `run.py:146`, `206`, `707`, `classification.py:711`, `executor.py:607` and `review_revise.py:227`. The JSON needs the constant only where it reads params. Limit it to the new code, or move the four-module cleanup to a fix.

### [CONCERN] Proportionality: the walkthrough, diagram and development approach restate other sections

Description: The verification walkthrough (lines 392-492, about 100 lines) is described as a draft "to be refined with real output in Phase 6." Step 8 repeats the agreement test, and steps 2-7 are the end-to-end cases that Test Cases already lists. The Data Flow diagram (lines 109-118) restates D1 and D2. Development Approach (lines 530-542) restates the component table and Test Cases.
Cut: defer the walkthrough to Phase 6, keep only the steps the unit tests do not cover, and delete the diagram and Development Approach. Add the resume-from-another-directory case (see the first finding) to the Test Cases.

### [NOTE] The document has two `kind` keys with different meanings

Description: The top-level `kind` is `"run"` (D5). `checkpoint.kind` is the pause kind (`run_outcome.py:194`). Say which is which in `docs/COMMANDS.md`. Review's value (484) goes in the top-level one.

### [NOTE] Existing values change from null to a number under D8

Description: 480-arch line 97 says "Existing fields do not change," and the plan's line 49 says "keep their names and meaning." Names and meanings hold, and this is a value fix. The CHANGELOG line (386) covers it. Amoeba consumers that branch on `null` should be told; the DEVLOG entry (347-348) is the vehicle.

### [NOTE] Some failure modes are decided in prose only

Description: The state read-back failure in `_finish_run` (lines 207-208) gives no exit code. The git-unavailable-at-start root (lines 268-269) and a kill between pause and start (lines 258-260) have no Test Case line. Each is rare. Add one line each, with the exit code.

### [PASS] The decided items match the 481 plan entry and the architecture

Description: Each 481 plan item has a decision (480-slices.agent-facing-interface.md lines 39-45). The same-write rule (480-arch line 101) is met, and the pause time already exists as `paused_at` (`state.py:176`). The checkout-root rule for older records (480-arch line 107) and the `kind` marker (480-arch line 103) match. Verified: `run.py` is 1,813 lines; `DefinitionLoader` is defined twice (`run_listing.py:56`, `run_outcome.py:41`); `max_rounds` loads by name from the cwd (`run_outcome.py:286-289`); `--no-pause-hook` exists (`run.py:1401-1404`); `FailureKind.COST_CAP` exists; the loader functions take `project_dir` as the pipelines directory; `"required"` appears in the four modules named.

### Run Digest

- Response length: 21686 chars
- Response is newline-free: no
- Tool calls made: 52
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 53
- Tokens — prompt / cached / cache write / completion / reasoning: 4312265 / 4050798 / 261411 / 132526 / not computed
- Duration: 538.2 s
- Cost: $0.69 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 13
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 13
- Finding-shaped matches — surviving validation: 13
