---
docType: review
layer: project
reviewType: slice
slice: run-outcomes-for-outside-callers
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: c48b89582194c8467709be165b8f19c611872e49
reviewedBlob: eb7f5ea3506b8469203427d34ab39453461849fe
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 80
injected:
  - key: input
    path: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
    chars: 30166
    sha256: 3180cb664aead13c7f487b539b49de65a93f9ddbe7cad179af8fa4ac054c4561
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20305
    sha256: 67b8a28bffc2c941f68dbef015747eee70766c7c5fe33dbd4ae5eef8de5e8137
    whole: true
filesRead:
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/run_observer.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/cli/commands/run_item.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/cli/run_views.py"
  - "src/squadron/events/builtin/blocked_tasks.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/item_eligibility.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "tests/pipeline/test_state.py"
  - "tests/pipeline/test_pause_hook.py"
  - "tests/pipeline/test_run_outcome.py"
  - "src/squadron/cli/commands/pipelines.py"
  - "src/squadron/config/manager.py"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "tests/cli/test_runs_command.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "src/squadron/cli/commands/cwd_resolution.py"
searches:
  - "list_files src/squadron/pipeline/{state,run_outcome,run_listing,pause_hook,loader,run_observer,executor,prompt_renderer,pipeline_listing,pause_kind,run_resume,resume_command,run_recovery}.py in ."
  - "list_files src/squadron/**/{git_utils,run,runs,pipelines,run_views,run_recovery,run_directory,pipelines}.py in ."
  - "grep run_outcome|run_listing|pause_hook|checkout_root|find_git_root|DefinitionLoader|_finish_run|checkpoint_kind in /Users/manta/source/repos/manta/squadron"
  - "grep def |start_pause_command|pause_hook|no_pause_hook|working_directory|init_run\\(|claim\\(|find_matching_run|finalize\\(|record_step_completed|observer\\(|checkpoint_kind|checkpoint_document|run_outcome\\(|accept|--decision|--instructions in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def handle_flagged_resume|def handle_item_resume|def enter_run_directory|pause_hook|_finish_run|sq run --resume|--resume \\{|Resume with|resume  in /Users/manta/source/repos/manta/squadron/src"
  - "grep from squadron\\.pipeline\\.(run_outcome|run_listing|pause_hook|loader|run_observer|state) import|import squadron\\.pipeline\\.(run_outcome|run_listing) in /Users/manta/source/repos/manta/squadron"
  - "grep ^def |^class |_logger|return None|except in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep resume|load_definition|unavailable|def |import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_prune.py"
  - "grep resume|sq run|def |class |import|WaitOutcome\\.|_logger in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_wait.py"
  - "grep awaits_human|BLOCKED:|DEFAULT_CATEGORIES =|UNAVAILABLE|PauseReason|design decision|Status: decided in /Users/manta/source/repos/manta/squadron/src"
  - "grep def pauses_run|AWAITS_ANSWER_KINDS|class FailureKind|USAGE_LIMIT =|AGENT_QUESTION|COST_CAP|AGENT_TEXT_KEY =|FAILURE_KIND_KEY = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/failure_kind.py"
  - "grep ExecutionStatus\\.PAUSED|checkpoint == \"paused\"|\"checkpoint\"|\\.error in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep set\\(doc\\)|doc\\.keys\\(\\)|\\.keys\\(\\) ==|== \\{\\s*$|\"run_id\", \"outcome\"|\"working_directory\", \"checkpoint\"|DIRECTORY|ResumeProblem\\)|list\\(ResumeProblem|_display_recovery|_parent_conflict_text|_not_converging_text|_held_pause_text|from squadron\\.cli\\.commands\\.run import|_agent_question\\b|_parent_confli\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep assert doc ==|assert doc\\[|== \\{$|load_definition=|lambda name|lambda _|def _load|start_pause_command|pause_hook|on_pause_command in /Users/manta/source/repos/manta/squadron/tests"
  - "grep reason|awaits_human|BLOCKED|\"message\"|\\.message in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep \"required\"|== \"required\"|REQUIRED in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^params:|^  [a-z_]+:|^description in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/p4.yaml"
  - "grep def get_config|def set_config|TOMLDecodeError|UnicodeDecodeError|OSError|tomllib|--project|ON_PAUSE_COMMAND_KEY =|def _read|project: bool in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep \"--project\"|project: bool|def set_cmd|def config_set|@config_app\\.command|\"set\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "list_files project-documents/user/**/480-* in ."
  - "list_files project-documents/user/**/*agent-facing-interface* in ."
  - "grep 481|482|483|484|run outcome|outcome|project filter|pipelines in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "grep working_directory|init_run\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep working_directory in /Users/manta/source/repos/manta/squadron/tests"
  - "grep observer\\(|record_step_completed\\(|step_completed\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep init_run\\(|working_directory|def _run|def _list|def _listing|run_outcome\\(|list_run_summaries\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep def test_|reason|checkpoint\\\"\\]|keys|== \\{ in /Users/manta/source/repos/manta/squadron/tests/cli/test_runs_command.py"
  - "grep monkeypatch\\.setattr\\(|patch\\(\\s*\"squadron\\.(cli\\.commands\\.(runs|pipelines|run)|pipeline\\.(run_outcome|run_listing|run_prune|loader|state|pause_hook))\\.[a-z_]+|\"squadron\\.(pipeline|cli)\\.[a-z_.]*(load_pipeline|discover_pipelines|resolve_pipeline|start_pause_command|find_git_root|run_outcome|list_ru\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Resume with|Answer with|--resume|Run one more round|Accept the|Retry flagged|Start a new run|Agent is waiting in /Users/manta/source/repos/manta/squadron/tests"
  - "grep checkpoint_kind\\(|CheckpointKind\\.|usage_limit_resets_at\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^class RunLiveness|^    [A-Z_]+ = \"|def assess_liveness|def is_live|def process_alive in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_liveness.py"
  - "grep ^from squadron|^import squadron|^    from squadron in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \\.init_run\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep until|on_exhaust|known_keys|def validate|review\\.pass|no review|needs a review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep def _validate_verdict_count in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep 481|resume_options|has_pause_command|project_root|untrusted|kind|pipelines_dir|checkout|run_outcome|list_run_summaries|resume_command|pause_hook|unrecorded|directory in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep 481|resume_options|has_pause_command|project_root|untrusted|kind|pipelines_dir|run_outcome|list_run_summaries|resume_command|unrecorded|directory|pipeline_listing|pipelines list|pipelines show in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "list_files {docs/COMMANDS.md,CHANGELOG.md,project-documents/user/archive/devlog/DEVLOG-2026-Q4.md,project-documents/user/devlog/*.md,DEVLOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep run_resume|pause_kind|resume_command|pipeline_listing|run_recovery|RunDirectoryUnknownError|load_run_definition|project_pipelines_dir in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep checkpoint_document\\(|list_run_summaries\\(|run_outcome\\(|plan_prune\\(|DefinitionCache\\(|listing_document\\(|find_git_root\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def (checkout_root|project_root|project_pipelines_dir|pause_command_configured|resume_options|unfinished_pause_kind|load_run_definition|resume_command)\\b|class RunDirectoryUnknownError|DIRECTORY_UNKNOWN|has_pause_command|untrusted_text in /Users/manta/source/repos/manta/squadron"
  - "grep def _prompt_checkpoint_interactive|input\\(|typer\\.prompt|Prompt\\.ask|isatty in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
sectionsInDocument: 34
sectionsCovered: 34
effort: xhigh
turns: 81
promptTokens: 9495745
cachedTokens: 9155112
cacheWriteTokens: 340537
completionTokens: 180520
durationSeconds: 733.9
costUsd: 1.124095
costBasis: provider
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: fail
    category: testing
    summary: "Default `None` for `unrecorded_directory` breaks existing `run_outcome` tests the allow-list does not cover"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:303-311"
  - id: F002
    severity: concern
    category: correctness
    summary: "The unrecorded-directory error has no defined outcome on the `run_outcome` and listing paths"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:305-308"
  - id: F003
    severity: concern
    category: integration
    summary: "Interfaces that 482, 483 and 484 import are not placed in any module"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:93-109"
  - id: F004
    severity: concern
    category: integration
    summary: "Callers of the changed signatures are not all named"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:309-318"
  - id: F005
    severity: concern
    category: state
    summary: "The pause-flag rewrite is a check-then-save outside the claim lock"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:263-265"
  - id: F006
    severity: concern
    category: testing
    summary: "Existing end-of-run tests patch a loader that the new end-of-run text does not use"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:384-390"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Proportionality: the command rewrite in five other modules is beyond what the slice needs"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:214-217"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Proportionality: unifying the `\"required\"` literal is a refactor the slice does not need"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:338-341"
  - id: F009
    severity: note
    category: correctness
    summary: "D4 presents `reason` as changing, but for BLOCKED pauses it already reads `checkpoint`"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:222-225"
  - id: F010
    severity: note
    category: architecture
    summary: "`has_pause_command` departs from the architecture's wording"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:243-248"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F011
    severity: note
    category: correctness
    summary: "The D1 example shows a literal `<run id>` in `command`"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:138-149"
  - id: F012
    severity: note
    category: correctness
    summary: "The null rules do not cover every listing problem, or a paused run whose options cannot load at finish"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:161-164"
  - id: F013
    severity: note
    category: correctness
    summary: "`--cwd DIR` has no existence check"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:342-344"
  - id: F014
    severity: note
    category: error-handling
    summary: "Old runs that cannot be placed because git failed are reported as having no directory"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:282-285"
  - id: F015
    severity: note
    category: correctness
    summary: "A fresh run's SDK interrupt message prints `unknown` as its run id"
    location: "src/squadron/cli/commands/run.py:581-585"
  - id: F016
    severity: note
    category: docs
    summary: "Component Structure omits two changes the text relies on"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:98-105"
  - id: F017
    severity: note
    category: integration
    summary: "`kind` is absent on `not_found` and `unreadable` documents, and 484 needs it"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:236-238"
  - id: F018
    severity: note
    category: testing
    summary: "The interactive-checkpoint agreement case needs its prompt driven"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:553-555"
  - id: F019
    severity: note
    category: docs
    summary: "Development Approach step 1 mixes a pure move with a behavior change"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:545"
  - id: F020
    severity: pass
    category: testing
    summary: "Verification walkthrough runs as written from a clean start"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:405-505"
  - id: F021
    severity: pass
    category: correctness
    summary: "Existing-code claims the design relies on hold"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:81-87"
---

# Review: slice — slice 481

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Default `None` for `unrecorded_directory` breaks existing `run_outcome` tests the allow-list does not cover

D8 gives `run_outcome()` and `list_run_summaries()` a default of `None` and passes it to `load_run_definition()`, which raises `RunDirectoryUnknownError` for a record with no directory (lines 305-306). D1 needs the pipeline for every paused, failed and orphaned run (lines 161-164; Data Flow, lines 117-118). `tests/pipeline/test_run_outcome.py` builds its runs with `sm.init_run("outcome", {})` and no `working_directory` (lines 82, 200, 336, 365, 476, 525, 551). Seven calls use the default loader on unrecorded paused or failed runs and would raise: lines 135, 156, 181, 223, 288, 319 and 373. The allow-list (lines 384-390) covers only imports and loaders that take a `RunState`, and Success Criteria line 397 requires a clean suite. Fix in the design: either default the argument to the shell directory at the CLI call sites, or list these tests and their change. Also state which calls bypass `load_run_definition()`. The injected-loader calls at lines 101, 236, 352 and 478 only keep working if they do.

### [CONCERN] The unrecorded-directory error has no defined outcome on the `run_outcome` and listing paths

Three gaps:
- D8 says the outcome "lets it through" but not whether `run_outcome()` raises, which drops `kind`, `status`, `reviews` and the rest of the document, or returns a document with `checkpoint` and `resume_options` absent. 483 needs one of these, since it refuses `check_run` with `directory_unknown` (483 slice lines 174-175, 490).
- The listing's `directory_unknown` row needs `DefinitionCache.get()` to catch the new error, but it catches only `_DEFINITION_ERRORS` (run_listing.py:61, 142). The design does not add it.
- `checkpoint_document()` reaches the loader through `_max_rounds()`, which catches a different set (run_outcome.py:286-295). `checkpoint_document()` is called from both `run_outcome()` (run_outcome.py:85) and the listing (run_listing.py:220). Unless the design says how `_max_rounds()` reaches the cache, the two paths can disagree for a paused loop run. The Test Case "In a listing, the other runs are still returned" (lines 534-535) then cannot pass as written.

### [CONCERN] Interfaces that 482, 483 and 484 import are not placed in any module

483 imports `RunDirectoryUnknownError`, `project_pipelines_dir()` and the pipeline JSON from 481 (483 slice lines 79-80). The design names the error (line 305), but no Component Structure row places it, and `load_run_definition()` (line 297) is not placed either. 482 expects "the rule that places an older run in a project" (482 slice line 76). D7 describes that rule (lines 280-282) with no function name. `pipeline/pipeline_listing.py` (line 104) and `pipeline/resume_command.py` (line 97) name no function, though D3 (line 214) calls the command builder "one function". Name each function and its module so 482 and 483 can import them.

### [CONCERN] Callers of the changed signatures are not all named

D8 names the new parameter for `run_outcome()` and `list_run_summaries()`, and says prune "shares the cache" (line 314). `plan_prune()` (run_prune.py:104-121) takes its own `DefinitionLoader` and builds its own `DefinitionCache`, and its change is not named. `runs.py` passes the name-based `load_pipeline` to all three: runs.py:58 (`list_run_summaries`), runs.py:111 (`run_outcome`) and runs.py:182 (`plan_prune`). `run_prune.py:20` and `run_views.py:22` import moved names from `run_listing`. Name these in the "importers are updated" note (lines 111-112).

### [CONCERN] The pause-flag rewrite is a check-then-save outside the claim lock

`_finish_run()` rewrites the flag to `false` "if the run is still paused" (lines 263-264). That is a read, a check and a whole-file save (`StateManager._save`, state.py:606-610) with no lock. It runs after the run lock is released (run.py:787). If a resume claims the run in between, the save writes the old paused record over the claim: `status` reverts to `paused` and `owner` is dropped, so a live resume looks paused and can be resumed a second time. The architecture requires the claim's check and write under one lock (480-arch line 101). `claim()` takes no lock today (state.py:541-561), so the rewrite needs the same lock, or a write conditioned on the pause still being the same (`paused_at`). None of the Test Cases (lines 521-529) covers this.

### [CONCERN] Existing end-of-run tests patch a loader that the new end-of-run text does not use

`tests/cli/commands/test_run.py` patches `squadron.cli.commands.run.load_pipeline` in dozens of places (for example lines 216, 408, 645, 691). Its end-of-run assertions run through `run()`: lines 763, 814 and 899 assert `sq run --resume ... --instructions`, `--decision accept` and `sq run --resume`. After D3 the options' definition comes from the D8 loader, which lives outside `run.py`, so those patches do not reach it and the lines fail. The allow-list says only "get a saved state and the new labels". Name the seam the tests use for the definition: write the pipeline into the scratch project, or patch the new loader.

### [CONCERN] Proportionality: the command rewrite in five other modules is beyond what the slice needs

The plan asks only that the terminal text come from the same data as the JSON (480-slices lines 40, 48). D3 also rewrites the command text in `executor.py`, `prompt_renderer.py`, `actions/cf_op.py`, `events/builtin/blocked_tasks.py` and the `run.py` interrupts, "with its wording unchanged". Those messages are not part of the JSON/terminal agreement. Cut them: keep `resume_command.py` for `run_recovery.py`, `_finish_run()` and the listing, and leave the other messages alone. That also removes the import-leaf constraint in line 97, which exists only because `executor.py` would import the builder. Nothing else needs to change: tests/events/builtin/test_blocked_tasks.py:99 and tests/pipeline/actions/test_cf_op.py:428 pass as they are.

### [CONCERN] Proportionality: unifying the `"required"` literal is a refactor the slice does not need

The sentinel is compared in four modules: review_revise.py:227, run.py:146, 206 and 707, executor.py:607, and classification.py:711. None of them is on the JSON or agreement path, and `pipeline_listing.py` can use the literal that `loader.py:101` already documents. Cut the constant from this slice. If it is wanted, make it a separate change.

### [NOTE] D4 presents `reason` as changing, but for BLOCKED pauses it already reads `checkpoint`

For `awaits_human` pauses, `executor.py:1350-1359` passes `error` into the step result only when `waiting` is true, so `_append_step` stores `reason = step_result.error or "checkpoint"` (state.py:705), which is `checkpoint`. The blocker text sits on the failed action (blocked_tasks.py:94-95, cf_op.py:189). D4 therefore needs only `message`, and it should say `reason` is unchanged. Otherwise an implementer may change `reason`, which the plan (480-slices line 49) and the architecture (480-arch line 97) forbid.

### [NOTE] `has_pause_command` departs from the architecture's wording

The architecture says the paused state records that a command "is configured" (480-arch line 101). The design, and the plan (480-slices line 42), record whether the pause "will be started", which is false for `--no-pause-hook`, `--item` and `--flagged`. The design's meaning is the right one: an agent that left such a pause alone would wait for nobody, and 483 relies on the flag (483 slice lines 307-310). The architecture's wording should be amended to match.

### [NOTE] The D1 example shows a literal `<run id>` in `command`

The example (line 146) has `sq run --resume <run id>`. The table (line 158) says `command` is "exactly as the terminal prints it", and the walkthrough expects the real id (lines 443-445). Show a real id in the example, or say the placeholder is replaced. An agent that runs the example literally runs a bad command.

### [NOTE] The null rules do not cover every listing problem, or a paused run whose options cannot load at finish

The null list names a pipeline that no longer loads and an unreadable batch report. The listing also has `NO_UNFINISHED_STEP` (run_listing.py:245) and `ITEM_RESUME_UNSUPPORTED` (run_listing.py:267), and D8 adds `directory_unknown`. D3 gives rules only for an unreadable state and an over-size pause, so a paused run whose options come back null prints nothing. A batch with two `each` steps and flagged items is a case where today's terminal prints the retry line (run.py:815-821), and the design would print nothing. Say what null means for each problem, and add the case to Test Cases.

### [NOTE] `--cwd DIR` has no existence check

`--project` must name an existing directory and exits 2 otherwise (line 284). `--cwd` says nothing, so a mistyped directory silently gives only the built-in and user pipelines. Specify the same rule and add a Test Case line.

### [NOTE] Old runs that cannot be placed because git failed are reported as having no directory

For `DIR`, a git failure exits 1 (line 285). For an old run, a git failure gives `checkout_root()` = None, and the run is counted with the "no directory" stderr line. That line names the wrong cause. Use the same exit or a distinct stderr line.

### [NOTE] A fresh run's SDK interrupt message prints `unknown` as its run id

For a fresh run `run_id` is None, so `_run_id` becomes "unknown" and the message reads `Resume with: sq run --resume unknown`. D3's list of messages (lines 214-217) does not mention it. Either pass the id from `init_run` or list it as a known gap.

### [NOTE] Component Structure omits two changes the text relies on

`checkpoint.has_pause_command` is added in `checkpoint_document()` (run_outcome.py:172-210), which the `run_outcome.py` row (line 98) does not list. `StateManager.observer()` (state.py:530) and `RunStateRecorder` (run_observer.py:36) need a new parameter, and the design does not say how `_run_pipeline()` withholds the check when `--no-pause-hook` is set (lines 253-256 imply it). Line 103 refers to "the correction in D6", which D6 does not describe.

### [NOTE] `kind` is absent on `not_found` and `unreadable` documents, and 484 needs it

Keeping two keys is right: `tests/pipeline/test_run_outcome.py:192` pins that exact dict. But a review id that is not found also gets no `kind`, so 484 must tell a missing run from a missing review without that key. Say so in the 484 slice, or give 484 an id-kind rule.

### [NOTE] The interactive-checkpoint agreement case needs its prompt driven

The agreement test runs fake actions for each kind (lines 553-555). An `interactive_checkpoint` pause is reached only by answering `input()` (executor.py:481, 489), and only when the terminal check passes (executor.py:404). The design should say how the test drives the prompt, for example by patching `input` and `SQUADRON_NO_INTERACTIVE`.

### [NOTE] Development Approach step 1 mixes a pure move with a behavior change

Step 1 says "The two moves ... with no change in behavior, and D8." D8 changes behavior: listings and prune resolve a run's pipeline from its own directory. Split it so the moves can be reviewed as moves.

### [PASS] Verification walkthrough runs as written from a clean start

Each command traced exists as written: `sq config set ... --project` (config.py:35-39), `--no-pause-hook` (run.py:1401-1405), `sq runs prune <ids> --yes` (runs.py:148-152), `runs wait --timeout` (runs.py:84-91), and `enter_run_directory` for the `eval` in step 7 (run_directory.py:43-45). The demo loop validates, since the verdict-count check rejects more than one verdict action and allows zero (loop.py:537-559). `max` is null from `/` (run_outcome.py:286-295), as step 2 says.

### [PASS] Existing-code claims the design relies on hold

Checked against the code: `DefinitionLoader` is defined twice (run_outcome.py:41, run_listing.py:56); the `project_dir` arguments name the pipelines directory, not the checkout (loader.py:163-233); `checkpoint_kind()` is None for a non-paused run, and the benchmark relies on it (replay_one.py:150); `accept` is valid only on loop steps (run.py:334-343); item and flagged resumes call the SDK runner with no hook and never reach `_finish_run()` (run_item.py:144-153); `sq run --resume` moves to the recorded directory first (run_directory.py:43-45); the schema is 5 and reads versions 3 to 5 (state.py:49-50); the two `init_run` callers in run.py record the root, and the third (review_revise.py:254) is a scratch run that `sq runs` never lists.

### Run Digest

- Response length: 29285 chars
- Response is newline-free: no
- Tool calls made: 80
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 81
- Tokens — prompt / cached / cache write / completion / reasoning: 9495745 / 9155112 / 340537 / 180520 / not computed
- Duration: 733.9 s
- Cost: $1.12 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
