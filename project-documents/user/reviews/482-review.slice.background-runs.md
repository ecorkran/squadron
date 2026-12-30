---
docType: review
layer: project
reviewType: slice
slice: background-runs
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/482-slice.background-runs.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 665c335164a69c343f851ddbe71fc6a6bd881e38
reviewedBlob: 2046694e6f47ec4b1fd1ca80c8426c10e0f327ba
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 56
injected:
  - key: input
    path: "project-documents/user/slices/482-slice.background-runs.md"
    chars: 30976
    sha256: 6736f981161e29c59239e7afc0ca6b3f3b92bf1d7ff50641a0dc70f1d961d976
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20076
    sha256: e8baff30629753bdac89552789042f5f6c2af7943fe7a020d45a9b10ddbfc668
    whole: true
filesRead:
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_lock.py"
  - "src/squadron/pipeline/run_heartbeat.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/core/process_group.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "tests/pipeline/test_state.py"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/core/process_runner.py"
searches:
  - "list_files src/squadron/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/481* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/480* in /Users/manta/source/repos/manta/squadron"
  - "grep def run\\(|def enter_run_directory|def _resolve_target|def _run_pipeline_sdk|def _run_pipeline\\b|def _run_pipeline\\(|class BadParameter|typer\\.BadParameter|typer\\.Exit|raise typer\\.Exit|sys\\.exit|resume_options|--producer-only|--no-pause-hook|--step-done|--prompt-only|--next|--explain|--validate|--dr\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files src/squadron/{cli/background,pipeline/run_*.py,pipeline/state*.py,pipeline/state/*.py,cli/commands/run_directory.py,providers/auth.py,core/process_group.py} in /Users/manta/source/repos/manta/squadron"
  - "grep check_run_id|new_run_id|run_log_path|log_path|find_matching_run|claim\\.flock|class RunLiveError|class RunLockHeldError|class GitEnvironmentError|class GitMissingError|def claim|def init_run|def prune|def apply_prune|def is_live|def assess_liveness|def checkout_root|project_root|def run_outcome|def p\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"--(background|new|instructions|decision|model|max-cost|io-dir|from|until|strict|verbose|item|flagged|run-id|resume|pause-hook|producer-only|timeout|after|yes)\"|USAGE_EXIT\\s*=|RunLockHeldError|RunLockError|RunLiveError|project_run_lock|claim\\(|GitEnvironmentError|SchemaVersionError|enter_run_directo\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"--(background|new|instructions|decision|model|max-cost|io-dir|from|until|strict|verbose|item|flagged|run-id|resume|pause-hook|producer-only|timeout|after|yes|older-than)\"|USAGE_EXIT|RunLockHeldError|RunLockError|project_run_lock|\\.claim\\(|GitEnvironmentError|enter_run_directory|check_run_id|Runtime\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep project_run_lock|\\.claim\\(|RuntimeError|Removed \\{|Removed|\"--timeout\"|\"--after\"|\"--yes\"|\"--json\"|indent=2|start_new_session|check_run_id|_RUN_ID|\\.log\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep --max\\b|\"--max\"|project_run_lock|pipeline_mutates|lock\\.enter_context|RunLockError in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def _held_pause_text|def _confirm_new_run_over_pause|def record_first_head|def _announce_run_id|def is_live|def assess_liveness|def checkout_root|def run_outcome|resume_options|has_pause_command|needs_terminal|interactive_checkpoint|loop_exhausted|\"kind\"|def listing_document|def _run_record_identity\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep already running under|RuntimeError|\\.claim\\(|project_run_lock|squadron-run\\.flock|run_lock|set\\(entry|keys\\(\\)\\) ==|sorted\\(.*keys|model_fields|== \\{\\\"run_id\\\"|\\\"heartbeat_at\\\"|\\\"checkpoint\\\": None|listing_document|run_outcome\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/*{run_lock,run_prune,run_listing,run_outcome,run_heartbeat,run_directory,test_run,runs_cli,state}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep set\\(.*\\) == \\{|keys\\(\\)\\) == |== \\{\\s*$|\"working_directory\"|pytest\\.raises\\(RuntimeError|\\.claim\\(|squadron-run\\.flock|RunLockHeldError|checkout_root|init_run\\(.*FileExistsError in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def resolve_auth_strategy_for_profile|def lock_exclusive|def check_lock_support|LOCK_MODULE\\s*=|def .*lock.*\\(|resolve_auth_strategy_for_profile\\(|def auth_status|def status|user/pipelines|\"pipelines\"|on_exhaust|PIPELINES_DIR|def load_pipeline in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {docs/COMMANDS.md,CHANGELOG.md,docs/AGENT-OVERVIEW.md,upstream/**/run_outcome.py,tests/cli/background/**,tests/cli/test_run_background.py,project-documents/user/slices/481*.md,project-documents/user/architecture/480-slices*.md} in /Users/manta/source/repos/manta/squadron"
  - "grep 481|482|483|484|background|checkout root|project_root|pause command|resume_options|needs_terminal|log in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "grep project_root|checkout_root|resume_options|has_pause_command|needs_terminal|log_path|assess_liveness|directory_unknown|run_outcome|--new|interactive_checkpoint|exit 2|Exit 2|RunLiveError|claim in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep \\[project\\.scripts\\]|^sq\\s*=|^sq-|squadron\\.cli[:\\w.]*|requires-python|def main\\(|^app\\s*=|@app\\.callback|typer\\.Typer\\( in /Users/manta/source/repos/manta/squadron"
  - "grep review\\.pass|\"review\\.|def _check_until|until.*review|requires a review|no review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def _validate_verdict_count in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep def report_sibling_paths|REPORT_JSON_SUFFIX\\s*=|REPORT_.*SUFFIX\\s*=|def json_path|def _report_stem|glob\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/batch_report.py"
  - "grep def check_until_flags|def check_producer_only_flags|def check_item_flags|def check_code_branch|def apply_until|def apply_producer_only|def narrow_until_for_params in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep COMMANDS\\.md|CHANGELOG|--help|runs wait|ubuntu|runs-on|pyright|ruff in /Users/manta/source/repos/manta/squadron"
  - "grep _error_exit|def _error_exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_producer_only.py"
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml,tests/cli/background/**,tests/cli/commands/test_run_*.py,tests/cli/test_run_*.py} in /Users/manta/source/repos/manta/squadron"
  - "grep pyright|ruff in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep runs-on|os:|matrix|pyright|pytest|ruff in /Users/manta/source/repos/manta/squadron/.github/workflows/ci.yml"
  - "grep iterdir\\(\\)|listdir\\(|\\.glob\\(\\\"\\*\\\"\\)|os\\.scandir|== sorted\\(|assert list\\(.*runs.*\\) ==|\\.log\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _remaining|def _files|sm\\.runs_dir\\.iterdir|return \\{p\\.name for p in sm\\.runs_dir|== \\{\\s*\\\"|_names\\(|_files\\(|_leftover|\\.json\\\"\\}|assert .*== \\{\\\"run- in /Users/manta/source/repos/manta/squadron/tests/cli/test_runs_command.py"
  - "grep def any_step_needs_context_forge|def step_needs_context_forge|def needs_context_forge in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def needs_context_forge in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/dispatch.py"
  - "grep \"\\.log\"|'\\.log'|suffix=\\\"\\.log\\\"|\\.log\\b.*runs|runs.*\\.log\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 37
sectionsCovered: 37
effort: xhigh
turns: 57
promptTokens: 5314564
cachedTokens: 5077343
cacheWriteTokens: 237155
completionTokens: 168457
durationSeconds: 709.6
costUsd: 0.758829
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "An existing run's log can be emptied before the run-id collision is detected"
    location: "project-documents/user/slices/482-slice.background-runs.md:332-337"
  - id: F002
    severity: concern
    category: error-handling
    summary: "Library exceptions have no kind mapping"
    location: "project-documents/user/slices/482-slice.background-runs.md:247-254"
  - id: F003
    severity: concern
    category: error-handling
    summary: "Helper-module exits are not converted, so their causes fall through to `start_failed`"
    location: "project-documents/user/slices/482-slice.background-runs.md:247-254"
  - id: F004
    severity: concern
    category: process-lifecycle
    summary: "The launcher does not reap the worker it stops"
    location: "project-documents/user/slices/482-slice.background-runs.md:181-188"
  - id: F005
    severity: concern
    category: interface-contract
    summary: "Usage refusals exit 2 with no JSON document, against the architecture's rule"
    location: "project-documents/user/slices/482-slice.background-runs.md:218-221"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F006
    severity: concern
    category: concurrency
    summary: "The claim lock changes plain resume, and its wait error is unspecified"
    location: "project-documents/user/slices/482-slice.background-runs.md:309-312"
  - id: F007
    severity: concern
    category: structure
    summary: "state.py is already over the size limit, and the design adds to it without a split"
    location: "project-documents/user/slices/482-slice.background-runs.md:94"
  - id: F008
    severity: concern
    category: proportionality
    summary: "The orphan-log sweep is a mechanism this slice does not need"
    location: "project-documents/user/slices/482-slice.background-runs.md:335-337"
  - id: F009
    severity: note
    category: consistency
    summary: "Success criterion 370 contradicts `start_unconfirmed` for resumes"
    location: "project-documents/user/slices/482-slice.background-runs.md:368-370"
  - id: F010
    severity: note
    category: integration
    summary: "The worker's hook is run-specific, but the interface claims it works for any command"
    location: "project-documents/user/slices/482-slice.background-runs.md:349-351"
  - id: F011
    severity: note
    category: sequencing
    summary: "The launcher must exit before `run()` reaches the terminal question"
    location: "project-documents/user/slices/482-slice.background-runs.md:90-91"
  - id: F012
    severity: note
    category: dependencies
    summary: "Interfaces Required omits 481 outputs and liveness helpers the design uses"
    location: "project-documents/user/slices/482-slice.background-runs.md:76-79"
  - id: F013
    severity: note
    category: under-specification
    summary: "The launcher signature uses an undefined parameter and type"
    location: "project-documents/user/slices/482-slice.background-runs.md:87"
  - id: F014
    severity: note
    category: under-specification
    summary: "Failure document values are unspecified for resumes and for most keys"
    location: "project-documents/user/slices/482-slice.background-runs.md:197-215"
  - id: F015
    severity: note
    category: failure-modes
    summary: "Malformed or partial socket messages are not covered"
    location: "project-documents/user/slices/482-slice.background-runs.md:165-178"
  - id: F016
    severity: note
    category: nfr
    summary: "The 20 s ready bound may or may not include the Claude session connect"
    location: "project-documents/user/slices/482-slice.background-runs.md:181-183"
  - id: F017
    severity: note
    category: uncategorized
    summary: "The 60 s MCP client timeout is external and not verified here"
    location: "unverified"
  - id: F018
    severity: note
    category: integration
    summary: "Amoeba's parser claim cannot be checked in this repository"
    location: "project-documents/user/slices/482-slice.background-runs.md:352-354"
  - id: F019
    severity: note
    category: security
    summary: "Plain `--resume ../x` still reads outside the runs directory"
    location: "project-documents/user/slices/482-slice.background-runs.md:226-227"
  - id: F020
    severity: note
    category: under-specification
    summary: "`--new` with `--resume` has no stated refusal"
    location: "project-documents/user/slices/482-slice.background-runs.md:268"
  - id: F021
    severity: note
    category: architecture-alignment
    summary: "The lock-based claim corrects the architecture, and the design does not say so"
    location: "project-documents/user/slices/482-slice.background-runs.md:309-312"
  - id: F022
    severity: note
    category: documentation
    summary: "The walkthrough calls the run a short haiku call but asks for 600 words"
    location: "project-documents/user/slices/482-slice.background-runs.md:396"
  - id: F023
    severity: note
    category: under-specification
    summary: "A resume's failure message can come from an earlier start"
    location: "project-documents/user/slices/482-slice.background-runs.md:245"
  - id: F024
    severity: pass
    category: verification
    summary: "Existing-code claims that check out"
    location: "project-documents/user/slices/482-slice.background-runs.md#technical-decisions"
---

# Review: slice — slice 482

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] An existing run's log can be emptied before the run-id collision is detected

Description: D9 says a new start holds a lock on its log, and that "the next start empties and uses it" for a log with no record. A `--run-id` collision is `run_exists` (line 228), but nothing says the start reads the record before it opens and empties the log. The only collision check in the code is `init_run()`'s `FileExistsError` (src/squadron/pipeline/state.py:506-508). In D3's order that check runs after `go`, at run.py:420-430, which is after `ready()`. By then the launcher has already emptied the existing run's log. Test line 495 requires that run's record and log to stay untouched. Fix: in `run_background.py`, take the log lock with a non-truncating open, check that no state file exists, and truncate only if none does. Return `run_exists` without starting a worker. State this order in D1 and D9.

### [CONCERN] Library exceptions have no kind mapping

Description: "How a kind gets there" covers only the exits in `run()` and `enter_run_directory()`, and `BadParameter`. Other errors reach the worker unconverted, so they become `start_failed`:
- `StateManager.claim()` raises `RunLiveError` (state.py:541-561), raised from `RunHeartbeat.__aenter__` (src/squadron/pipeline/run_heartbeat.py:46) inside `async with heartbeat:` (run.py:450), outside the `try`. A claim refused after `go` would not become `run_live` (line 230).
- `init_run()` raises `FileExistsError` (state.py:508) and `ValueError` from `check_run_id` (state.py:506). The runs-directory `mkdir` at state.py:434 can raise `OSError`, which should be `log_failed`.
- Line 312 says a claim that cannot get `claim.flock` "fails" and names no exception.
- `RunLiveError` is a `RuntimeError`, and so is `typer.Exit` (src/squadron/cli/commands/setup_install.py:181 comment), so a broad `RuntimeError` catch would conflate them.

Success criterion 368-369 ("each kind comes back for its cause") is not met as written. Fix: add to D4 a table from each exception and exit site to its kind.

### [CONCERN] Helper-module exits are not converted, so their causes fall through to `start_failed`

Description: Several causes exit through `typer.Exit` in helpers outside `run()`. Lines 253-254 turn them into `start_failed`, which is the wrong kind:
- `_error_exit()` (src/squadron/cli/commands/run_producer_only.py:34-37) is used by `check_producer_only_flags` (line 61), `apply_producer_only` (line 74) and `check_code_branch` (lines 150-162). These should be `invalid_parameter`.
- `_refuse_live_run` (run.py:302-314) should be `run_live`.
- `_check_cf` (run.py:283-299) should be `cf_missing` or `cf_failed`.
- `_resume_params` (run.py:337-342) should be `invalid_parameter`.
- `_take_run_lock` (run.py:1280-1291) turns lock and git errors into exit 2. These should be `checkout_locked`, `git_missing` or `git_failed`.
- The classification exit at run.py:531-533 should be `classification_failed`.

The component table (line 91) says "error exits before the start", but line 247 limits the rule to `run()` and `enter_run_directory()`. Fix: name every site and its kind, or state the rule to cover them.

### [CONCERN] The launcher does not reap the worker it stops

Description: The launcher is the worker's parent. On the bound, or a timeout after `go`, it sends SIGTERM, then SIGKILL after 5 s (lines 182-184), and reports `start_timeout` or `start_unconfirmed`. D3 never says the launcher waits for the child. `process_alive()` (src/squadron/pipeline/run_liveness.py:48-66) uses `os.kill(pid, 0)`, which reports an unreaped zombie as alive. The architecture names this hazard (480-arch lines 86-87). Success criterion 368 ("no worker process is left") depends on the reap. Fix: the launcher waits on the child after the kill and before it reports, and D3 says so.

### [CONCERN] Usage refusals exit 2 with no JSON document, against the architecture's rule

Description: The architecture says the background form "reports its result, success or failure, as one JSON document with a kind and a message" (480-arch line 93). D4 instead sends the D8 refusals to stderr with exit 2 and nothing on stdout: `--item`, `--flagged`, `--dry-run`, `--validate`, `--explain`, `--status`, `--prompt-only`, `--next`, `--step-done`, `--resume` with `--run-id`, and neither a pipeline nor `--resume` (lines 301-321). The result is that 483 must handle two shapes for one command. Typer parse errors, which happen before `run()`, can stay exit 2. The D8 refusals can be failure documents with exit 1 and kind `invalid_parameter`, as `--producer-only` with `--until` already is (test line 522). This changes what 482 provides to 483, so it is a contract change.

### [CONCERN] The claim lock changes plain resume, and its wait error is unspecified

Description: "A claim that cannot get it within 2 seconds fails" names no exception, no kind and no text. `core/file_lock.py` has only `lock_exclusive_nowait` (line 32), so a polling loop is needed. `claim()` is called synchronously inside the async `RunHeartbeat.__aenter__` (run_heartbeat.py:43-46), so a wait of up to 2 s blocks the event loop. A plain `sq run --resume` also calls `claim()` (run.py:446), so plain resumes change in a race. That is outside the stated plain-run contract (lines 63-64 and 379-380). State the plain run's error text, the background kind (`run_live`), and that plain resumes change.

### [CONCERN] state.py is already over the size limit, and the design adds to it without a split

Description: src/squadron/pipeline/state.py is 951 lines. The design adds `log_path`, `new_run_id()`, `run_log_path()`, a project filter on `find_matching_run()`, the `claim.flock` logic, `RunLiveError` and log removal in prune. The project's file-size rule is about 300 lines. Special Considerations (lines 549-553) flags only run.py. Fix: put claim locking and the log-path helpers in new modules, and name them.

### [CONCERN] The orphan-log sweep is a mechanism this slice does not need

Description: The plan entry (480-slices line 67) asks only that pruning a run remove its log. A sweep of logs with no record is a new prune selection. `plan_prune` selects state files only (src/squadron/pipeline/run_prune.py:104-146; the candidate's path is the state file, at line 186), so the sweep needs a glob of `*.log` and a new category. It arises only when the launcher is killed before `go`, and line 337 already says the next start with that id reuses the log. Cut the sweep, the prune half of test 483-484, and line 485. Also cut the restatement in Value (lines 39-45) and the DEVLOG and Amoeba clause (lines 353-354). The slice plan already owns the Amoeba report (480-slices line 127).

### [NOTE] Success criterion 370 contradicts `start_unconfirmed` for resumes

Description: The criterion says a failed resume "leaves the record unchanged". D3 (lines 188-190) and test 488-489 cover a resume whose claim succeeded and whose worker died before `started`. That record has changed: status `running`, a new owner and a `log_path`. Reword to "a failed resume before `go` leaves the record unchanged."

### [NOTE] The worker's hook is run-specific, but the interface claims it works for any command

Description: Lines 349-351 say `start_worker`, the worker and `StartFailure` "work for any sq command". The `StartHook` calls (lines 173-176) are placed in `_run_pipeline()` and take a run id. The design does not say how `worker.py` gives a command its hook, or how it invokes `squadron.cli.app:app`, whose root callback is at app.py:98-99. 484 needs both. Name the per-command hook shape and the invocation.

### [NOTE] The launcher must exit before `run()` reaches the terminal question

Description: In the launcher, stdin is a terminal. If `run()` continues after `run_background.py` returns the receipt, the implicit-resume question at src/squadron/cli/commands/run.py:1737-1744 can run in the launcher. State that `run()` exits with the receipt before `enter_run_directory` (run.py:1517) and before `_locked`.

### [NOTE] Interfaces Required omits 481 outputs and liveness helpers the design uses

Description: The design uses `checkpoint.has_pause_command` (line 266), `needs_terminal` (lines 313-315), `assess_liveness()` (line 307; src/squadron/pipeline/run_liveness.py:69-96), `is_live()` (run_liveness.py:99-112) and `check_run_id()` (src/squadron/pipeline/state.py:403). Interfaces Required lists none of them. Two of them are 481 outputs. List them.

### [NOTE] The launcher signature uses an undefined parameter and type

Description: `start_worker(argv, settings) -> StartReport`: `settings` and `StartReport` are not defined anywhere. D3 says the three bounds are constants in the launcher, so `settings` may not be needed. Drop it or define it.

### [NOTE] Failure document values are unspecified for resumes and for most keys

Description: The document has "always these keys", but the values on a failed resume are not stated. Lines 214-215 null `run_id` and `log_path` only "for a run that was to be new". `pipeline`, `resumed` and `working_directory` on a failure are not stated. For a failed resume the run id and the existing log path are known, so say they are filled.

### [NOTE] Malformed or partial socket messages are not covered

Description: Closed and failing sockets are handled (lines 177-178). A partial, malformed or unexpected line is not. Name the handling, for example treating it as `start_failed` before `go`.

### [NOTE] The 20 s ready bound may or may not include the Claude session connect

Description: `ready()` runs after the model session opens (lines 174-176). The 1.3 s figure is for "a small pipeline". A Claude-required persistent pipeline connects its session before `ready()`, and that connect could exceed 20 s, which would be a spurious `start_timeout` in normal use. State whether the session connect counts, and measure a persistent pipeline.

### [NOTE] The 60 s MCP client timeout is external and not verified here

Description: `DEFAULT_REQUEST_TIMEOUT_MSEC` (design lines 185-186) is in the MCP TypeScript SDK, which is not in this repository, so the claim is unverified. The 35 s bound matches the arithmetic at lines 181-185.

### [NOTE] Amoeba's parser claim cannot be checked in this repository

Description: The claim that Amoeba's parsers set `extra="ignore"` cites `upstream/squadron/run_outcome.py` and `run_list.py`. Neither file is in this repository, so it is unverified. The additive change is safe for this repository's readers: `RunState` and the outcome readers ignore unknown keys under pydantic's default.

### [NOTE] Plain `--resume ../x` still reads outside the runs directory

Description: The design says `invalid_run_id` runs "before any path is built from it" (line 227). That holds only for the background form. Plain `--resume` reaches `StateManager.load()` unchecked: `enter_run_directory` loads the id first (src/squadron/cli/commands/run_directory.py:29), and `_state_path` builds the path from it (src/squadron/pipeline/state.py:445-446). This is pre-existing and outside the plain-run scope, so it is a note. A `check_run_id` call in `_state_path` would close it for both paths.

### [NOTE] `--new` with `--resume` has no stated refusal

Description: D5 says `--new` is not allowed with `--resume`. D8's refusal list (lines 319-321) and test 521 do not include it. Add it, with its exit code.

### [NOTE] The lock-based claim corrects the architecture, and the design does not say so

Description: The architecture says "the run lock and the liveness check stop two resumes at once" (480-arch line 101). The run lock is taken only for mutating pipelines (run.py:1285-1288), and the `claim()` docstring says the check and write are not atomic (state.py:544-545). So the architecture's claim does not hold for non-mutating pipelines, and `claim.flock` is the right fix. Say that it corrects the architecture, so that document is updated.

### [NOTE] The walkthrough calls the run a short haiku call but asks for 600 words

Description: Line 396 says "one short haiku call", and the pipeline at line 411 asks for 600 words. Harmless, but align the text.

### [NOTE] A resume's failure message can come from an earlier start

Description: A background resume appends to the run's log (lines 329-331). `start_failed`'s message is "the last 20 lines of what the worker wrote" (line 245). With an appended log, an early failure that writes nothing would report text from an earlier start. Say the message is read from the offset where this start began.

### [PASS] Existing-code claims that check out

Description: Verified against the code:
- `--max-cost` and `--io-dir` are Typer callbacks (run.py:1408-1416), so their errors stay parse-time usage errors, as lines 251-252 say.
- `find_matching_run()` has no project filter (state.py:912-924), so the cross-project block at lines 262-264 is real.
- `is_live()` excludes stale runs (run_liveness.py:99-112), and plain `--resume` refuses only live runs (run.py:302-314), as D8 says.
- A plain lock refusal exits 2 (run.py:1289-1291), and nothing-to-resume exits 0 (run.py:1672-1673), as D4 says.
- `sq review --max` takes the same lock when the pipeline mutates (review_revise.py:201-203).
- `runs.py` has `--timeout`, `--after` and `--yes`, and prints "Removed N run(s)." (runs.py:199).
- The listing key set is pinned by tests/cli/test_runs_command.py:128-136, which the design acknowledges.
- CI runs ruff, pyright and pytest on ubuntu-latest (.github/workflows/ci.yml:12, 34-38).
- The walkthrough's dispatch steps need no Context Forge, because they declare no `artifact` (src/squadron/pipeline/steps/dispatch.py:170-172).

### Run Digest

- Response length: 28230 chars
- Response is newline-free: no
- Tool calls made: 56
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 57
- Tokens — prompt / cached / cache write / completion / reasoning: 5314564 / 5077343 / 237155 / 168457 / not computed
- Duration: 709.6 s
- Cost: $0.76 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24

## Resolution

Changes are in the slice design, except one sentence in the architecture (finding 21). Notes were acted on only to correct a wrong fact or remove text.

- Finding 1 (concern): changed. D9 gives the order: check the record, open the log without emptying it, lock, check the record again, then empty it. A collision is `run_exists` and starts no worker. D1 and the test case say so too.
- Finding 2 (concern): changed. D4 has a second table from each exit and exception to its kind, matched by exact type, not by `RuntimeError` or `ValueError`.
- Finding 3 (concern): changed. The rule now covers helpers that `run.py` calls, the table names each one, and the component table lists `run_producer_only.py` and `run_item.py`.
- Finding 4 (concern): changed. D3 says the launcher waits on a worker it stopped before it reports.
- Finding 5 (concern): changed. Options D8 refuses now give a failure document with `invalid_parameter` and exit 1. Only a command line `sq` cannot parse exits 2 without a document.
- Finding 6 (concern): changed. A claim that cannot get the lock in 2 seconds raises `RunLiveError`, so `run_live`; it waits in a thread. D8, the exclusions and the criteria state what changes for a plain resume in that race.
- Finding 7 (concern): changed. The claim lock goes to a new `pipeline/run_claim.py` and the log helpers to a new `pipeline/run_log.py`. `state.py` keeps one field, optional arguments and the calls.
- Finding 8 (concern): changed. The sweep of logs without a record is cut, with its tests, and so is the DEVLOG clause. The Value section stays: the template requires it.
- Finding 9 (note): rejected. The criterion already starts with "Except for `start_unconfirmed`", which covers the resume.
- Finding 10 (note): deferred to 484, which adds the calls for `sq review`. The design already says 484 supplies them.
- Finding 11 (note): rejected. The data flow already ends the launcher with the receipt and exit 0.
- Finding 12 (note): rejected. The names are given where they are used; a longer list would only repeat them.
- Finding 13 (note): changed. The undefined parameter and return type are removed from the component table.
- Finding 14 (note): deferred to the task breakdown. The nulls that a caller could misread are stated.
- Finding 15 (note): deferred to the task breakdown. Both ends are the same version of squadron, so a malformed line is a defect, and "anything else" is `start_failed`.
- Finding 16 (note): rejected. The bound includes everything before `ready`, the session connect too, as D3 says.
- Finding 17 (note): no change. The value was read in the installed SDK (`@modelcontextprotocol/sdk` 1.26.0, `shared/protocol.js`): 60000.
- Finding 18 (note): no change. The setting was read in the Amoeba checkout next to this one.
- Finding 19 (note): rejected. It predates the slice and concerns the plain command, which this slice does not change.
- Finding 20 (note): changed with finding 5. `--resume` with `--new` is in D8's list.
- Finding 21 (note): changed. The architecture's sentence now says the claim stops two resumes, by checking and writing under a lock.
- Finding 22 (note): changed. "One short haiku call" is now "one haiku call".
- Finding 23 (note): rejected. The message is already defined as what the worker wrote, not what the log holds.
- Finding 24 (pass): no change needed.
