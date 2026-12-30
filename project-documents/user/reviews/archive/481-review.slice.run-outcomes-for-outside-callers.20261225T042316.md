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
reviewedSha: e35cddb04dffbaa2c1df09657036ed9835fe9362
reviewedBlob: 13847a12b690cafa824646409903f0023d92c803
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 70
injected:
  - key: input
    path: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
    chars: 22094
    sha256: 037a84a962825fb9f770f6c32f653c915e7719a26e91cf1d8b690ca22e54688b
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20006
    sha256: b80e5c5a7d231ea236ba99af039fd5e2606d1d5265a6b5940bf659b9487c0e56
    whole: true
filesRead:
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "tests/cli/test_run_pause_hook.py"
  - "tests/pipeline/test_run_outcome.py"
  - "tests/cli/test_runs_command.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/cli/commands/pipelines.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/cli/commands/cwd_resolution.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/pipeline/run_observer.py"
  - "src/squadron/cli/commands/config.py"
  - "src/squadron/pipeline/loop_config.py"
searches:
  - "list_files **/pipeline/{state,run_outcome,run_listing,pause_hook,loader}.py in /Users/manta/source/repos/manta/squadron"
  - "grep 481|482|483|484 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "grep CheckpointKind|def checkpoint_kind|class ResumePoint|class DefinitionCache|class ResumeProblem|def resolve_resume|def load_run_definition|class DefinitionLoader in /Users/manta/source/repos/manta/squadron"
  - "grep CheckpointKind|def checkpoint_kind|class ResumePoint|class DefinitionCache|class ResumeProblem|def resolve_resume|def load_run_definition|class DefinitionLoader|def run_outcome|def _checkpoint_kind in /Users/manta/source/repos/manta/squadron/src"
  - "grep awaits_human|AWAITS_HUMAN|BLOCKED in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep start_pause_command|pause_hook|no-pause-hook|no_pause_hook|ON_PAUSE_COMMAND in /Users/manta/source/repos/manta/squadron/src"
  - "grep class RunLiveness|ORPHANED|STALE|UNOWNED|def assess_liveness in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_liveness.py"
  - "grep ^def |--resume|--instructions|--decision|--flagged|--item|accept|Run the last round|split|max_rounds in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep Path|cwd|getcwd|project_dir|find_matching_run|load_pipeline|resolve_pipeline|working_directory|checkout|git_root in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep --resume|def item_decisions|ItemDecision\\.(RETRY|ACCEPT)|class ItemDecision in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def item_decisions|return frozenset|if |def _run_pipeline|def _run_pipeline_sdk|load_pipeline\\(|pause_hook|working_directory in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/item_eligibility.py"
  - "grep def _run_pipeline|def _run_pipeline_sdk|load_pipeline\\(|pause_hook|working_directory|os\\.getcwd|chdir in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep from squadron\\.pipeline\\.(run_listing|run_outcome) import|import squadron\\.pipeline\\.(run_listing|run_outcome)|enter_run_directory in /Users/manta/source/repos/manta/squadron"
  - "grep _parent_conflict\\b|_not_converging\\b|_agent_question\\b|_display_recovery|_held_pause_text|_parent_conflict_text|_not_converging_text|_display_result|_finish_run|_run_pipeline\\b|_run_pipeline_sdk|load_definition=|list_run_summaries\\(|run_outcome\\(|DefinitionLoader in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\.keys\\(\\)|set\\(doc|set\\(entry|== \\{\\s*\"|sorted\\(doc|assert doc ==|assert entry ==|\"checkpoint\": None|DefinitionLoader|lambda name|lambda n:|load_definition=|pipeline_unavailable|unavailable in /Users/manta/source/repos/manta/squadron/tests"
  - "grep set\\(entry\\)|set\\(doc|set\\(payload|== \\{$|\"working_directory\"|\"checkpoint\"|keys\\(\\)|load_definition|lambda name|unavailable|pipeline_path in /Users/manta/source/repos/manta/squadron/tests"
  - "grep DefinitionCache|UNAVAILABLE|unavailable|load_definition|working_directory|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_prune.py"
  - "grep ^def |project_dir|shadow|built-in|BUILTIN|source|raise |return None in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep \\\"required\\\"|'required'|REQUIRED in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def run_git|^def |show-toplevel|rev-parse in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep discover_pipelines\\(|resolve_pipeline\\(|def show|def list_|--path|pipelines_app|@.*\\.command|add_typer in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep from squadron\\.review|import squadron\\.review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def get_config|raise|except|def _load|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep find_git_root\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep accept|--flagged|--item|Retry flagged|on_pause_command|pause command|Run one more round|loop_exhausted|split in /Users/manta/source/repos/manta/squadron/docs"
  - "grep def _read_toml|tomllib|TOMLDecodeError|except|return \\{\\}|_logger\\.(warning|error) in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep class RunStateRecorder|def record_step_completed|def __init__|def on_step|observer|pause in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_observer.py"
  - "grep _run_pipeline\\(|_run_pipeline_sdk\\(|init_run\\(|RunStateRecorder|observer\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep _display_result\\(|_display_recovery\\(|print_stop_line\\(|Resume with|Answer with|Retry flagged|Run one more round|Accept the document|Agent is waiting|Over the limit in /Users/manta/source/repos/manta/squadron"
  - "grep review\\.pass|requires a review|until.*review|no review|def _project_dir|project-documents/user/pipelines in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep REVIEW_PASS|UntilCondition|until.*must|references a review|no review step|def _until in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\.status = |finalize\\(|status=ExecutionStatus\\.PAUSED|PAUSED\\.value in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep step_completed\\(|status=ExecutionStatus\\.PAUSED|return PipelineResult|status=ExecutionStatus\\.PAUSED, in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def _prompt_checkpoint_interactive|isatty|stdin|typer\\.prompt|input\\(|Prompt\\.ask|sys\\.stdin in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "list_files * in /Users/manta/source/repos/manta"
  - "grep PROJECT = |BUILT_IN = |USER = |model_fields|model_dump\\(\\)|schema_version in /Users/manta/source/repos/manta/squadron"
  - "list_files *amoeba* in /Users/manta/source/repos"
  - "grep extra\\s*=|extra=|model_config|runs wait|checkpoint|resume|--json|on_pause|pause in /Users/manta/source/repos/manta/amoeba/src"
  - "grep extra|ConfigDict|class .*BaseModel|class .*Document|def parse_checkpoint_kind|reason|resume_options|kind in /Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron"
sectionsInDocument: 34
sectionsCovered: 33
sectionsNotCovered:
  - "D7 \u2014 `project_root` and `sq runs list --project DIR`"
effort: xhigh
turns: 71
promptTokens: 5828296
cachedTokens: 5575890
cacheWriteTokens: 252334
completionTokens: 162682
durationSeconds: 702.6
costUsd: 0.804004
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: design-gap
    summary: "Orphaned runs and failed resumes get no options as specified"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:174-176"
  - id: F002
    severity: concern
    category: design-gap
    summary: "An interactive checkpoint offers a resume that only a terminal can complete"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:168"
  - id: F003
    severity: concern
    category: under-specification
    summary: "The plain `sq run` prompt has no rule for which pauses it holds"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:185-186"
  - id: F004
    severity: concern
    category: contradiction
    summary: "The success criterion says existing tests change only for imports and the loader's argument; they change more"
    location: "tests/cli/commands/test_run.py:1940"
  - id: F005
    severity: concern
    category: arch-alignment
    summary: "D8 keeps a current-directory fallback that the architecture refuses"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:252-253"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F006
    severity: concern
    category: under-specification
    summary: "`project_dir` is the pipelines directory, not the checkout, so D8 and D9 can search the wrong place"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:281-282"
  - id: F007
    severity: concern
    category: contradiction
    summary: "`list --json` would show the built-in that a broken project file hides"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:261"
  - id: F008
    severity: concern
    category: duplication
    summary: "`checkout_root` duplicates `find_git_root` and the fallback in `resolve_repo_cwd`"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:229-231"
  - id: F009
    severity: concern
    category: under-specification
    summary: "The move lists omit a type, its helpers, and a duplicate alias"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:92-93"
  - id: F010
    severity: concern
    category: sequencing
    summary: "`has_pause_command: true` is never corrected when the hook cannot start or the process dies first"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:216-218"
  - id: F011
    severity: concern
    category: under-specification
    summary: "The pause-hook flag is not passed through the wrapper that every `sq run` path calls"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:219-221"
  - id: F012
    severity: concern
    category: error-handling
    summary: "A config file that cannot be read during the pause write loses the paused step"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:222-224"
  - id: F013
    severity: concern
    category: testing
    summary: "`sq runs prune`'s default removal set changes, with no test line and no scope line"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:255-256"
  - id: F014
    severity: concern
    category: scope
    summary: "The Amoeba report is an outward-facing step with no command or content"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:297-299"
  - id: F015
    severity: concern
    category: integration
    summary: "The overview passage that 481 may have to update is outside its scope"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:295-296"
  - id: F016
    severity: concern
    category: nfr
    summary: "The check path's timing bound is not restated"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:474-475"
  - id: F017
    severity: concern
    category: arch-alignment
    summary: "Model-written text is documented but not marked in the results"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:472-473"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F018
    severity: note
    category: proportionality
    summary: "D9 goes beyond the plan entry"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:277-282"
  - id: F019
    severity: note
    category: consistency
    summary: "D2 says it matches the docs but omits a documented batch option"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:170-172"
  - id: F020
    severity: note
    category: consistency
    summary: "Per-run warnings conflict with a recorded listing decision"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:151-152"
  - id: F021
    severity: note
    category: consistency
    summary: "\"Configured\" in the architecture and \"will be started\" in the design differ"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:216-218"
  - id: F022
    severity: note
    category: consistency
    summary: "The top-level `kind` shares a name with two existing fields"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:205-206"
  - id: F023
    severity: note
    category: under-specification
    summary: "\"A step that uses the `loop:` sub-field\" is undefined"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:436"
  - id: F024
    severity: note
    category: under-specification
    summary: "Two `init_run` call sites and a new keyword are not named"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:229-231"
  - id: F025
    severity: note
    category: consistency
    summary: "Older records show `project_root: null` even though the filter matched them"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:241-242"
  - id: F026
    severity: note
    category: testing
    summary: "Usage errors are not in the test cases"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:239-240"
---

# Review: slice — slice 481

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Orphaned runs and failed resumes get no options as specified

D2 says a failed or orphaned run offers its pause's options (174-176), and the table gives orphaned runs `resume` (169). As written, neither can be produced:
- `checkpoint_kind()` returns `None` unless the status is `paused` (`src/squadron/pipeline/run_outcome.py:154-155, 160-163`). The component table keeps it unchanged (line 92). A failed run whose latest record is still the pause has no kind source.
- An orphaned run keeps status `running`; orphaned is a liveness verdict (`src/squadron/pipeline/run_liveness.py:31`). `list_run_summaries` gives running runs no resume point (`src/squadron/pipeline/run_listing.py:172-177`), and the Data Flow (107-114) has no liveness input. D1 would return `null` ("a run still being worked on", 150-151) for these runs. The architecture says an orphaned run "is resumed like any other" (arch line 78).

The test case at 437-438 cannot pass. Fix: name the kind source for non-paused runs, add liveness as an input to `resume_options`, and say how a running run that is orphaned gets its resume point.

### [CONCERN] An interactive checkpoint offers a resume that only a terminal can complete

The row "Paused, `interactive_checkpoint` | `resume` Resume and answer the checkpoint at a terminal" tells every caller to run a command that needs a person. Without a TTY, `_prompt_checkpoint_interactive` logs and returns EXIT (`src/squadron/pipeline/executor.py:437-445`), so the run pauses again. No argument answers this pause, and the architecture requires sq to refuse and name the argument (arch line 46). Fix: give this kind an empty list. D1 (line 149) already says an empty list means "should not be resumed". Add a test line: a non-TTY resume of an interactive checkpoint lists no resume option.

### [CONCERN] The plain `sq run` prompt has no rule for which pauses it holds

D3 says the prompt for a matching paused run "uses the same function". Today `_held_pause_text` returns text only for a parent conflict or a not-converging pause (`src/squadron/cli/commands/run.py:893-904`). Every other pause gets "Found a paused run ... Resume?" and a plain resume (`run.py:1738-1744`). The design does not say which options hold the prompt, so `loop_exhausted` (which now offers accept) and `agent_question` (which offers answer) could behave either way. Fix: state one rule in terms of the option list, and add a test line for each branch.

### [CONCERN] The success criterion says existing tests change only for imports and the loader's argument; they change more

Lines 319-320 make that claim. Implementation step 3 (460-461) says hand-built terminal tests get saved state, which contradicts it. The actual changes:
- `tests/cli/commands/test_run.py:1940-1943, 1999-2000, 2025-2026, 2056-2057` pin `Resume with:`, `Retry flagged items:` and `Answer with:`. D3 (182) replaces these labels with `{description}: {command}`.
- `tests/cli/commands/test_run.py:1898-2057` call `_display_result` with hand-built results. D3 makes `_finish_run` read state and fail if it cannot (189), so these need saved state.
- `tests/cli/test_run_pause_hook.py:34` calls `_finish_run` with run id `run-7`, which has no saved state.
- `tests/cli/test_runs_command.py:128-138` pins the exact key set of a `sq runs list --json` entry. `kind`, `resume_options` and `project_root` (D1, D5, D7) break it.

Fix: replace 319-320 with the real list of test changes.

### [CONCERN] D8 keeps a current-directory fallback that the architecture refuses

The architecture says a resumed run uses its recorded directory, and "a record without one is refused, with a request to name it" (arch line 42). D8 says a record without `working_directory` "uses the current directory, as now". The resume path does the same today: `enter_run_directory` returns without changing directory (`src/squadron/cli/commands/run_directory.py:33-35`). The design neither changes this nor says it is an exception. Fix: either adopt the refusal for reads and resume (this changes this slice's behaviour and 482's resume contract), or record the CLI exception in the architecture. Add a test line for the chosen behaviour.

### [CONCERN] `project_dir` is the pipelines directory, not the checkout, so D8 and D9 can search the wrong place

D8 says "the project directory of the run's `working_directory`", and D9 says `--cwd DIR` "finds project pipelines as if `sq` ran in `DIR`". The loader's `project_dir` is the directory searched: `_search_dirs` uses `proj = project_dir if ... else _project_dir()` (`src/squadron/pipeline/loader.py:242-245`), and `_project_dir()` is `Path.cwd() / "project-documents/user/pipelines"` (`loader.py:45-46`). Passing the checkout searches `DIR/*.yaml`, finds nothing, and the listing shows `<pipeline unavailable>` or `show` says not found. Walkthrough steps 2 and 6 would then fail. Fix: say the argument is the pipelines directory, define one helper that maps a root to `project-documents/user/pipelines`, and use it for D8, D9 and `--cwd`. Interfaces Required (83-84) should say the same.

### [CONCERN] `list --json` would show the built-in that a broken project file hides

D9 says `show --json` fails on a project file that does not load, and never shows "the built-in it hides" (283-284). `list --json` is not specified. `discover_pipelines` skips a file that fails to parse or validate with a warning (`src/squadron/pipeline/loader.py:292-297`), so the built-in stays in the result as `source: built-in`. `sq run` would fail on the project file instead. Test case 452 covers `show` only. Fix: specify `list --json` for an unloadable project file (for example, exit 1 naming the file, as `show` does), and add a test line.

### [CONCERN] `checkout_root` duplicates `find_git_root` and the fallback in `resolve_repo_cwd`

`find_git_root(cwd)` already runs `git rev-parse --show-toplevel` and returns `None` outside a repository (`src/squadron/review/git_utils.py:398-407`). `resolve_repo_cwd` already returns `find_git_root(cwd) or cwd` (`src/squadron/cli/commands/cwd_resolution.py:44-50`). D7 needs one distinction: `run_git` returns `None` when git cannot run and a non-zero process when the directory is not a repository (`git_utils.py:44-47`), and `find_git_root` collapses both. Fix: add the distinction to `git_utils.py` and have `checkout_root` and `resolve_repo_cwd` share it, instead of adding `pipeline/checkout_root.py`. Name the existing function in Dependencies (82).

### [CONCERN] The move lists omit a type, its helpers, and a duplicate alias

- `ResumeKind` (`src/squadron/pipeline/run_listing.py:64-67`) is used by `ResumePoint` (80), and imported by `src/squadron/cli/run_views.py:22` and `tests/cli/test_run_views.py:27`. It is not in the move list. If it stays in `run_listing.py` while `run_resume.py` holds `ResumePoint`, the two modules import each other.
- `checkpoint_kind()` calls `_paused_step`, `_last_step`, `_checkpoint_kind`, `_metadata` and `_outputs` (`src/squadron/pipeline/run_outcome.py:152-163, 223-241, 267-274`). Only the public function is listed for moving.
- `DefinitionLoader` is defined twice (`run_outcome.py:41`, `run_listing.py:56`). D8 changes both.

Fix: list every moved name and helper, and keep one `DefinitionLoader`.

### [CONCERN] `has_pause_command: true` is never corrected when the hook cannot start or the process dies first

D6 defines the flag as "will be started" and writes it in the pause write (219-221). The start happens later, in `_finish_run`, after the lock is released (`src/squadron/cli/commands/run.py:792-793`). Two cases leave `true` on a pause that nothing starts:
- `start_pause_command` can fail after the write. It logs and returns `False` (`src/squadron/pipeline/pause_hook.py:40-45`). The design does not correct the flag.
- A kill or Ctrl-C between the pause write and the start leaves the flag set with no hook.

The caller then leaves the pause alone (arch 99-101), so only a person answering it can end the state. Fix: on a failed start, write `false` in a second write. The "no reader sees a pause without its flag" rule still holds. State what a kill leaves and what a caller does with it, and add a test line for a failed start.

### [CONCERN] The pause-hook flag is not passed through the wrapper that every `sq run` path calls

D6 adds `pause_hook` to `_run_pipeline()` with default `False`. Every `sq run` path goes through `_run_pipeline_sdk` (`src/squadron/cli/commands/run.py:483`), which calls `_run_pipeline` at line 562. The design does not name the wrapper or its call sites: fresh runs (1789), resumes (1686) and implicit resumes (1756). With the default, a resumed run that pauses again records `false`. `_finish_run` still starts the command, since it takes the CLI's value (`run.py:1713, 1783, 1813`). A caller then reads `false`, answers the pause, and the hook answers it too. Resume-then-pause is the normal Amoeba path (arch 101). Fix: name `_run_pipeline_sdk`, take the recorder's flag and `_finish_run`'s flag from one value, and add a test line: a resumed run that pauses again with the command configured records `true`.

### [CONCERN] A config file that cannot be read during the pause write loses the paused step

D6 says an unreadable config "logs a warning and records `null`. It must not lose the pause" (224). The check runs inside `_append_step`, which builds the `CheckpointState` and only then saves (`src/squadron/pipeline/state.py:646-719`). `get_config` has no handler: `_read_toml` can raise `tomllib.TOMLDecodeError` or `OSError` (`src/squadron/config/manager.py:51-56, 111-115`). The exception escapes before `_save`. The paused step is never recorded, the run is left `running` under a dead owner, and the step runs again on resume. Fix: catch `OSError` and `tomllib.TOMLDecodeError` by name in the shared lookup, log, and return `None`. Test case 444-445 is right only with that rule.

### [CONCERN] `sq runs prune`'s default removal set changes, with no test line and no scope line

D8 says prune "stops counting such runs as `unavailable`, a category it removes by default". `UNAVAILABLE` is in the defaults (`src/squadron/pipeline/run_prune.py:44`) and is added when a definition fails to load (`run_prune.py:179`). A destructive command's default selection therefore changes as a side effect. Excluded (66-67) puts prune out of scope, no test case covers it, and no success criterion checks it. Fix: add to Included what prune will now keep and remove, and add a test line: a default prune keeps a run whose project pipeline resolves from its recorded directory, and removes one whose pipeline is missing everywhere.

### [CONCERN] The Amoeba report is an outward-facing step with no command or content

The claim holds: Amoeba's outcome and checkpoint models use `extra="ignore"` (`/Users/manta/source/repos/manta/amoeba/src/amoeba/upstream/squadron/run_outcome.py:108, 164`). The last step does not. "A message to its session if one is running, else an issue on its repository" sends content to another project or session, names no command or artifact, and gives no content. Fix: the agent writes the new field list into this slice's report in this repository, and the step names that artifact. Sending it to another repository or session is outside this slice's authority, so drop it.

### [CONCERN] The overview passage that 481 may have to update is outside its scope

Lines 295-296 say that whichever of 480 and 481 is built second points the overview passage at `resume_options`. The slice plan says 480 and 481 can be built in either order (`project-documents/user/architecture/480-slices.agent-facing-interface.md:120`). So 481 may need to edit `docs/AGENT-OVERVIEW.md`. Included (52-60) does not list it, and no success criterion covers it. Fix: add the conditional edit to Included, with a success criterion that the passage names `resume_options` when 481 is built second.

### [CONCERN] The check path's timing bound is not restated

The architecture says a check "answers with the current state, or waits for a short bounded time that is well inside a client's limit" (arch line 111). The design adds a pipeline load per run to `wait --json` and `list --json` (D1, D8), and restates no bound. `sq runs list --json` "can cover hundreds of runs" (474), and only the `--project` filter is mentioned. Fix: state the target: one distinct pipeline load per call (via `DefinitionCache`), and a time bound for `wait --json --timeout 0` and for `list --json` at a stated run count.

### [CONCERN] Model-written text is documented but not marked in the results

The architecture says results "mark it as content to judge, not instructions" (arch line 119). The design relies on the docs (472), and adds `checkpoint.message` (D4), which carries model-written error text, next to the existing `question` and `reply`. Nothing in the results marks them. Fix: add the marker the architecture describes to the outcome document, and state it in D4 and in `docs/COMMANDS.md`. This adds a key, so it changes this slice's contract.

### [NOTE] D9 goes beyond the plan entry

The plan (`480-slices...md:45`) asks for purpose, parameters and source, with the directory for the JSON form. D9 adds `path`, `shadows` (277-278), and `--cwd` for table and YAML output (281-282). These are small, and they are the first things to cut if the slice needs to shrink.

### [NOTE] D2 says it matches the docs but omits a documented batch option

`docs/PIPELINES.md:1222` and `1234-1235` list `--item N --decision accept` for completed batches. D2 lists only `retry_flagged`, yet line 172 says these are the documented ways. Add the row or drop the claim.

### [NOTE] Per-run warnings conflict with a recorded listing decision

`run_listing.py:139-146` logs a missing pipeline once, at DEBUG, and reports one summary line (174 D10). D1 says the same case logs a warning, which per run would repeat for every run of that pipeline. Name which rule holds.

### [NOTE] "Configured" in the architecture and "will be started" in the design differ

Arch line 101 says the paused state records that a command is "configured". The design's meaning is the one that holds for `--no-pause-hook` and `--item`. Amend the architecture sentence rather than the design.

### [NOTE] The top-level `kind` shares a name with two existing fields

`checkpoint.kind` (pause kind) and `failure.kind` already exist. A reader may confuse them. Say the difference in `docs/COMMANDS.md`.

### [NOTE] "A step that uses the `loop:` sub-field" is undefined

D2 (173) keys `accept` on "a loop step", which the code checks as `step_type == LOOP` (`run.py:334-336`). The test case uses different wording. Name the condition once.

### [NOTE] Two `init_run` call sites and a new keyword are not named

`project_root` has to be set at both `init_run` calls (`run.py:420` in `_run_pipeline`, `run.py:1053` in prompt-only init), and `init_run` needs a new keyword (`state.py:468-480`). The design names neither.

### [NOTE] Older records show `project_root: null` even though the filter matched them

An older run that `--project` finds through a lookup (235-236) shows `project_root: null`, so the JSON does not say which checkout it belongs to. This is acceptable if `docs/COMMANDS.md` says so.

### [NOTE] Usage errors are not in the test cases

`DIR` that is not a directory (exit 2, 239-240) and `--json` with `--path` (284) are decided but untested. One line each in Test Cases would cover them.

### Run Digest

- Response length: 34032 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 5828296 / 5575890 / 252334 / 162682 / not computed
- Duration: 702.6 s
- Cost: $0.80 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
