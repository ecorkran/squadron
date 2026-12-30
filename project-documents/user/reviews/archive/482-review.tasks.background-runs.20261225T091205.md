---
docType: review
layer: project
reviewType: tasks
slice: background-runs
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/482-tasks.background-runs.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 230ff14df4e95d98d747654242cf6041b385da28
reviewedBlob: da94a63c0d8d61186860552c0bc78dbda4744ec0
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 74
injected:
  - key: input
    path: "project-documents/user/tasks/482-tasks.background-runs.md"
    chars: 36225
    sha256: 4d39c6ce5216ceec005768cde60e53b8db536893c1a48929bc1f9d7c859d558f
    whole: true
  - key: against
    path: "project-documents/user/slices/482-slice.background-runs.md"
    chars: 36027
    sha256: ffe2e707d1a4b5da612a5101745c1906b207442ac1f7addf939742d47e266b18
    whole: true
filesRead:
  - "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_lock.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_heartbeat.py"
  - "src/squadron/pipeline/run_prune.py"
  - ".github/workflows/ci.yml"
  - "scripts/test-hostile-env"
  - "pyproject.toml"
  - "tests/_hermetic.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/cli/app.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/core/file_lock.py"
searches:
  - "list_files src/squadron/pipeline/run_*.py in ."
  - "list_files src/squadron/cli/commands/run*.py in ."
  - "list_files project-documents/user/**/481* in ."
  - "grep def lock_exclusive_nowait|def process_alive|def check_run_id|def assess_liveness|def is_live|def resolve_auth_strategy_for_profile|def resolve_review_profile|class PipelineInvalidError|class ClassificationError|class ContextForgeNotAvailable|class ContextForgeError|class GitEnvironmentError|class Ru\u2026 in src"
  - "grep checkout_root|run_checkout_root|resume_options|ResumePoint|unrecorded_directory|pause_support|paused_run\\(|project_root|def claim|def prune|needs_terminal|check_run_id in src"
  - "grep ^- \\[[ x]\\] \\*\\*|^## Task|Status|BLOCKED in project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - "grep run_checkout_root|checkout_root|resume_options|paused_run|pause_support|ResumePoint|unrecorded_directory|needs_terminal|project_root in project-documents/user"
  - "grep ^def |^async def |^    def |@app|max_cost|--background|--new|typer.Option\\(\\s*$|\\\"--(producer-only|until|from|verbose|no-pause-hook|strict|item|flagged)\\\" in src/squadron/cli/commands/run.py"
  - "grep ^class |^def |^    def |SCHEMA_VERSION|_VERSION\\s*=|^[A-Z_]+\\s*(:\\s*\\w+)?\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep unlink|def |class |PruneResult|failed|errors|glob|suffix|\\.name|reports_for|report in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_prune.py"
  - "grep ^def |^class |^    [a-z_]+: |log_path|\"pipeline\"|\"resumed\"|\"working_directory\"|\"run_id\"|extra in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep ^def |^class |^    [a-z_]+: |\\\"[a-z_]+\\\":|_key|KEYS|keys in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_listing.py"
  - "grep def report_sibling_paths|def .*sibling|glob|REPORT_JSON_SUFFIX\\s*=|REPORT_.*= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/batch_report.py"
  - "grep \"working_directory\"|\"checkpoint\"|\"active_step\"|\\.keys\\(\\)|set\\(|== \\{|sorted\\( in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_runs_command.py"
  - "list_files tests/**/test_{runs_command,run_outcome,run_listing,run_prune,state,run_heartbeat,run_resume_live,run_lock,classification,loader,run_producer_only,run_item,run_directory}.py in ."
  - "list_files tests/{load,cli/background,pipeline/pause_support.py,cli/test_run_background*.py} in ."
  - "list_files .github/workflows/*.yml in ."
  - "grep requires-python|\\[project.scripts\\]|^sq |squadron\\.cli|testpaths|addopts|markers|norecursedirs|ignore|timeout|\\[tool\\.pytest in pyproject.toml"
  - "list_files tests/load/*.py in ."
  - "grep CLAUDECODE|FORCE_COLOR|COLUMNS|def _hermetic|autouse|monkeypatch\\.setenv\\(\"(HOME|PATH)\"|setenv\\(\"PATH\"|environ\\[\"PATH\"\\] in /Users/manta/source/repos/manta/squadron"
  - "grep ContextForge|cf|\\\"cf\\\"|shutil\\.which|def run_git|return None|TimeoutExpired|FileNotFoundError in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep ProducerOnlyError|UntilError|def check_producer_only_flags|def check_until_flags|def check_item_flags|def enter_run_directory|def _error_exit|typer\\.BadParameter|typer\\.Exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def _alias_model|def _agent_profile_name|def resolve_review_profile|fan_out|profile=|\\.profile\\b|resolve_review_profile\\(|_agent_profile_name\\(|_alias_model\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _alias_model|def _agent_profile_name|def resolve_review_profile|def resolve_auth_strategy_for_profile|def classify_for_run in src/squadron"
  - "grep resolve_auth_strategy_for_profile|def get_profile|def load_profile|class .*ProfileError|class .*Unknown.*Error|class ProfileNotFound|raise .*Profile.*Error|raise KeyError|def .*profile.*\\( in src/squadron/providers"
  - "grep resolve_auth_strategy_for_profile|auth_status|def auth_status|profiles\\[|get_profile|resolve_profile in src/squadron/cli"
  - "grep fan_out in src/squadron"
  - "grep ^#{1,3} |^## \\[Unreleased\\]|^\\[Unreleased\\] in docs/COMMANDS.md"
  - "grep ^#{1,3} .*(Run lock|Launching|lock)|^#{1,3} |Following a run in docs"
  - "grep ^## |Unreleased in CHANGELOG.md"
  - "grep \\\"--(after|timeout|yes|json|all|older-than|dry-run)\\\"|project_run_lock|def wait|def prune in src/squadron/cli"
  - "grep project_run_lock|RunLockHeldError|_take_run_lock|lock_exclusive_nowait in src/squadron"
  - "grep patch\\(.*(_run_pipeline_sdk|_run_pipeline|find_matching_run|project_run_lock|RunHeartbeat|init_run|\\.claim|start_worker|_refuse_live_run)|assert_called_once_with|assert_awaited_once_with|mock_run_pipeline|\\.keys\\(\\)\\) ==|set\\(\\w+\\.keys\\(\\)\\)|== \\{\\s*$|sorted\\(.*keys in tests"
  - "grep patch\\(.*_run_pipeline|patch\\.object\\(.*_run_pipeline|monkeypatch\\.setattr\\(.*_run_pipeline|_run_pipeline_sdk\\b.*(assert|call_args)|call_args.*_run_pipeline in tests"
  - "grep keys\\(\\)|set\\(.*\\)\\s*==\\s*\\{|\"checkpoint\"|\"working_directory\" in tests/cli/test_runs_command.py"
  - "grep call_args|assert_called_once_with|assert_called_with|assert_awaited|set\\(\\w*\\)\\s*==|\\.keys\\(\\)|== \\{$|sorted\\(\\w+\\) == in tests"
  - "grep call_args|assert_called_once_with|assert_called_with|assert_awaited|set\\(\\w*\\)\\s*==|\\.keys\\(\\)\\s*==|sorted\\(\\w+\\)\\s*== in tests"
  - "grep already running under|is still running under|RuntimeError|claim\\(|RunHeartbeat\\(|project_run_lock\\(|squadron-run\\.flock|holds the project lock in tests"
  - "grep autouse|setenv|delenv|environ\\[|HOME|PATH in tests/conftest.py"
  - "grep ctx\\.obj|obj=|@app\\.callback|def main_callback|def _root|invoke_without_command|prog_name in src/squadron/cli"
  - "list_files docs/{AGENT-OVERVIEW,PIPELINES,COMMANDS}.md in ."
  - "grep needs_terminal|unrecorded_directory|runs_dir|has_pause_command|project_root in project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep profile=|profile: str \\| None|review_recipe|REVIEW_RECIPE|fan_out|members in src/squadron/pipeline/classification.py"
  - "grep mcp in pyproject.toml"
  - "grep StepClassification\\(|== \\(\\s*$|assert .* == \\{|assert .*\\.steps ==  in tests/pipeline/test_classification.py"
  - "grep assert .* == \\{|assert \\w+ == \\{|keys\\(\\)|set\\(doc|set\\(entry|set\\(row|\\bdoc\\.keys|== \\[\\s*$ in tests"
  - "grep localhost|127\\.0\\.0\\.1|api_key_env is None|no key|text/event-stream|data: |chat/completions|stream in src/squadron/providers"
  - "list_files src/squadron/providers/openai/*.py in ."
  - "grep timeout|TIMEOUT|subprocess\\.run|def get_project|def _run|def _cf in src/squadron/integrations/context_forge.py"
  - "grep Launching from another program|Following a run|AGENT-OVERVIEW in project-documents/user"
  - "grep Launching from another program|Following a run|word limit|examples parse in project-documents/user/tasks/480-tasks.agent-overview.md"
sectionsInDocument: 22
sectionsCovered: 1
sectionsNotCovered:
  - "Task 1 \u2014 The log file (`src/squadron/pipeline/run_log.py`)"
  - "Task 2 \u2014 The log and the id in the run record"
  - "Task 3 \u2014 Prunes remove the log (D9)"
  - "Task 4 \u2014 One claim at a time (D8)"
  - "Task 5 \u2014 Who holds the checkout (D7)"
  - "Task 6 \u2014 A paused run of the same project (D5)"
  - "Task 7 \u2014 Failure kinds and the hook"
  - "Task 8 \u2014 The exits before the start raise `StartFailure` (D4)"
  - "Task 9 \u2014 Test support: real processes without a real model"
  - "Task 10 \u2014 Messages, and the worker (`cli/background/`)"
  - "Task 11 \u2014 The launcher (`cli/background/launcher.py`)"
  - "Task 12 \u2014 `sq run` calls the hook (D3)"
  - "Task 13 \u2014 Credentials (D6)"
  - "Task 14 \u2014 A pause that needs a terminal (D8)"
  - "Task 15 \u2014 What every background command shares (`cli/background/start.py`)"
  - "Task 16 \u2014 `sq run --background` (`cli/commands/run_background.py`)"
  - "Task 17 \u2014 Resuming in the background"
  - "Task 18 \u2014 A paused run of the same work (D5)"
  - "Task 19 \u2014 Load test"
  - "Task 20 \u2014 Documentation"
  - "Task 21 \u2014 Validation"
effort: xhigh
turns: 75
promptTokens: 5958057
cachedTokens: 5710785
cacheWriteTokens: 247198
completionTokens: 185937
durationSeconds: 751.9
costUsd: 0.845954
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: fail
    category: sequencing
    summary: "The paused-run check sits where the worker never runs"
    location: "src/squadron/cli/commands/run.py:1737"
  - id: F002
    severity: fail
    category: process-lifecycle
    summary: "A hung `cf` before `ready()` keeps the worker alive when the launcher is SIGKILLed"
    location: "src/squadron/cli/commands/run.py:405"
  - id: F003
    severity: concern
    category: error-handling
    summary: "Converted raise sites leave their printed text unspecified"
    location: "src/squadron/cli/commands/run.py:1799"
  - id: F004
    severity: concern
    category: spec-consistency
    summary: "The decorator's exact-type rule is stated two ways"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:157"
  - id: F005
    severity: concern
    category: design-gap
    summary: "The new-run log lock must not share a handle with the worker's output"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:290"
  - id: F006
    severity: concern
    category: state-lifecycle
    summary: "A log whose record was never written is removed by nothing"
    location: "src/squadron/pipeline/state.py:926"
  - id: F007
    severity: concern
    category: code-accuracy
    summary: "Task 13.2 misdescribes the profile check's signature and its error"
    location: "src/squadron/providers/auth.py:256"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Task 16 is overweight, and one commit covers it"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:281"
  - id: F009
    severity: concern
    category: scope
    summary: "Task 17 is test-only and carries an open fix clause"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:322"
  - id: F010
    severity: concern
    category: test-coverage
    summary: "The 35-second bound is never measured on a failure path"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:223"
  - id: F011
    severity: concern
    category: test-coverage
    summary: "A listed test case has no task test: background `--from` with an unknown step"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:262"
  - id: F012
    severity: concern
    category: test-flakiness
    summary: "The \"same moment\" lock test can see `run_id: null`"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:310"
  - id: F013
    severity: concern
    category: ci
    summary: "Load-test gating is implicit, and the hermetic CI job is not named"
    location: ".github/workflows/ci.yml:55"
  - id: F014
    severity: note
    category: naming
    summary: "`new_run_id()` has the name of the `run()` parameter"
    location: "src/squadron/cli/commands/run.py:1389"
  - id: F015
    severity: note
    category: spec-consistency
    summary: "\"No new package\" conflicts with the new subpackages"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:36"
  - id: F016
    severity: note
    category: scope
    summary: "An unrelated `mcp` item in the Context Summary"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:54"
  - id: F017
    severity: note
    category: spec-consistency
    summary: "The Development Approach order differs from the task order"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:37"
  - id: F018
    severity: note
    category: test-coverage
    summary: "Several assertions the design lists are missing from the tasks"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:301"
  - id: F019
    severity: note
    category: edge-case
    summary: "`process_alive()` can return `None`, and the holder for that case is unspecified"
    location: "src/squadron/pipeline/run_liveness.py:48"
  - id: F020
    severity: note
    category: sequencing
    summary: "`started()` must follow the claim, which runs in `RunHeartbeat.__aenter__`"
    location: "src/squadron/pipeline/run_heartbeat.py:42"
  - id: F021
    severity: note
    category: test-coverage
    summary: "The unknown-profile rule has no test"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:254"
  - id: F022
    severity: note
    category: spec-consistency
    summary: "The null rule for `run_id` and `log_path` does not fit `run_exists`"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:295"
  - id: F023
    severity: note
    category: test-coverage
    summary: "The integration requirement \"no text from the terminal\" has no test"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:303"
  - id: F024
    severity: note
    category: error-handling
    summary: "The cleanup of a failed start's log can itself fail"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:294"
  - id: F025
    severity: note
    category: testability
    summary: "`sys.argv[1:]` is process-global"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:292"
  - id: F026
    severity: note
    category: commit-cadence
    summary: "Four tasks have no commit marker, and Task 10 is a working point without one"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:196"
  - id: F027
    severity: pass
    category: dependency
    summary: "Names and dependencies match 481 and the code"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:36"
---

# Review: tasks — slice 482

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The paused-run check sits where the worker never runs

Task 18.3 (line 343) puts the D5 check "where the question at a terminal is asked". In `run()` that question is inside `if sys.stdin.isatty():` (run.py:1737-1738). The worker's stdin is `/dev/null` (task line 214; design line 167), so `isatty()` is false and the check never runs. A background start over a paused run would then start a second run, which D5 forbids and which Task 18.4 (line 346) tests. The task must say the check runs before that guard and before the lock taken at run.py:1787.

### [FAIL] A hung `cf` before `ready()` keeps the worker alive when the launcher is SIGKILLed

`_run_pipeline()` creates `ContextForgeClient()` with no timeout (run.py:405). `ContextForgeClient.__init__` defaults `timeout_s` to `None` (src/squadron/integrations/context_forge.py:161-166), so a `cf` call is unbounded. `_check_cf()` (run.py:409) and the Claude session (run.py:560) both run before `ready()`. The worker notices a closed socket only inside `ready()` (task line 153; design lines 190-191). The launcher's bound (task line 215) and its group kill (line 216) run only while the launcher is alive. Task 16.6 line 308 ("the launcher is killed, and the worker ends without a record") cannot pass, and "no worker process is left" (design line 411) fails. The plan needs a task that bounds pre-ready work, or a worker thread that exits on EOF before `go`, with a test.

### [CONCERN] Converted raise sites leave their printed text unspecified

`run()` prints `Error: ...` for `FileExistsError` and `ValueError` (run.py:1802-1807) and for a missing pipeline (run.py:1720-1723). Tasks 8.2 (lines 172-173) and 8.3 (line 174) say only "raises `StartFailure`". Design line 268 says a plain run "prints and exits as it does now", which holds only if each site prints before it raises. Task 8.1 (line 167) states this for its items, but 8.2 and 8.3 do not. An implementer who drops the print changes plain output, which the Technical Requirements forbid (design line 422).

### [CONCERN] The decorator's exact-type rule is stated two ways

Task 7.3 (line 157) says the decorator maps "the failure of the exception's exact type from D4's second table". That table includes `OSError`, `ValidationError`, `YAMLError` and `UnicodeDecodeError` (design lines 274-275). D4 (design lines 267-270) limits the decorator to `BadParameter`, `MissingTargetError` and `PipelineInvalidError`, and has `run()` report the rest where they are raised, "since an `OSError` could come from anywhere". Read literally, a bare `OSError` from a state write in `_run_pipeline_sdk` would be reported as `invalid_pipeline`, even after `ready()`. Restrict 7.3 to the three exact types.

### [CONCERN] The new-run log lock must not share a handle with the worker's output

D9 (design lines 374-375) requires the lock to be held "through an open of its own that the worker does not inherit". Task 1.1 (line 60) yields the locked file. Task 11.1 (line 214) passes `log_file` as the worker's output. Task 16.2 (line 290) says "lock the log" without saying these are separate opens. If the locked handle is also passed as `log_file`, `Popen` gives the worker the same open file description, so the worker keeps the flock after the launcher exits. Task 16.2 should say the lock has its own handle and `start_worker()` gets another.

### [CONCERN] A log whose record was never written is removed by nothing

A launcher killed before `go` leaves `<id>.log` with no record (design line 381; task line 308 accepts it). Only a new start with the same id clears it. `StateManager.prune()` (state.py:926-950) and `apply_prune()` (run_prune.py:211-227) work from state-file candidates, and Tasks 3.1-3.3 (lines 86-88) add logs only for candidates that have records. Nothing a command does ends that state. Have the prune plan also list logs with no matching `.json` (never `claim.flock`), or add a task that does.

### [CONCERN] Task 13.2 misdescribes the profile check's signature and its error

Task 13.2 (line 254) calls `resolve_auth_strategy_for_profile()` "for each profile" and says an unknown profile is `missing_credential` "with that error". The function takes a `ProviderProfile` object (auth.py:256), not a name. A name goes through `get_profile(name)` (src/squadron/providers/profiles.py:171-179), which raises `KeyError`. `sq auth status` uses the same lookup (src/squadron/cli/commands/auth.py:91, 116-127). Task 13.2 should name `get_profile()` and its `KeyError`.

### [CONCERN] Task 16 is overweight, and one commit covers it

Task 16 holds the checks, the log, the start and the option (16.1-16.4), five test bullets (16.5), ten real-process bullets (16.6), and two more bullets plus a 27-row kind table (16.7). Task 15's uncommitted work also lands in its commit (line 318). Split it into three tasks with their own markers: 16a for 16.1-16.4, 16b for 16.5, 16c for 16.6-16.7.

### [CONCERN] Task 17 is test-only and carries an open fix clause

"A defect they find is fixed here" (line 322) puts unnamed implementation changes into a commit titled `test:` (line 336). The fixes could touch `claim()`, `_run_pipeline()` or the launcher. Name the files they may touch, or give fixes a step of their own with a marker.

### [CONCERN] The 35-second bound is never measured on a failure path

The design requires the command to return "within 35 seconds in every case" (design line 425). Task 11.3 (line 223) checks that "the longest case, computed from the constants, is at most 30 seconds". That is arithmetic, not a measurement. The 16.7 cases shorten the constants (line 315), so they cannot show the real bound. Task 19.1 (line 357) times five receipts only. Add timed cases with the real constants, in `tests/load/`, for a `ready` that never arrives and for a worker that ignores SIGTERM.

### [CONCERN] A listed test case has no task test: background `--from` with an unknown step

Design Test Cases line 564 requires a background `--from` with a step the pipeline lacks to return `invalid_parameter`, with no record. Task 13.5 (line 262) tests only the plain run. Task 16.7 has one case per kind and does not name `--from`. Add the background case and assert that no record exists.

### [CONCERN] The "same moment" lock test can see `run_id: null`

Task 16.6 (line 310) expects the refused start to report "the other's process and run id" for two starts at the same moment. D7 (design line 328) keeps `holder.run_id` null until the holder records its run. The winner records only after `go` (D3), so the refused start can read null. Assert the pid always, and the run id only once the winner's receipt has arrived.

### [CONCERN] Load-test gating is implicit, and the hermetic CI job is not named

Task 19.2 (line 358) says "CI needs no change: it runs the whole suite on Linux". That is true of the `test` job (ci.yml:38). The `hermetic` job runs `scripts/test-hostile-env` (ci.yml:55), which runs the suite under `env -i`, with a PATH that has no `cf`, `CLAUDECODE=1`, `FORCE_COLOR=1` and `COLUMNS=20` (scripts/test-hostile-env:67, 79-84, 108). The new process and load tests run there too. Task 19.2 should name both jobs. Task 9.1 should say the process tests build on the autouse pins in `tests/conftest.py` (lines 30-60) and `tests/_hermetic.py:24`, and set their own PATH for the stand-in `cf`.

### [NOTE] `new_run_id()` has the name of the `run()` parameter

The `--run-id` option is the `new_run_id` parameter at run.py:1389. `_run_pipeline()` and `_run_pipeline_sdk()` take the same name (run.py:370, 493). Task 2.1 adds a module-level `new_run_id(pipeline_name)`. It is safe while run.py does not import it. Rename the function, or note the shadowing risk in 2.1.

### [NOTE] "No new package" conflicts with the new subpackages

The Context Summary says "No new package". Tasks 7.2, 9.1, 10 and 11 create `cli/background/` and `tests/cli/background/`, as the design's component table does (design lines 88-96). If "package" means a distribution, this is fine. Otherwise reword it.

### [NOTE] An unrelated `mcp` item in the Context Summary

"Next: #74 (`mcp` 2.x)" has no task and no dependency in this file. `pyproject.toml:25` already pins `mcp>=1.0.0,<3.0.0`. Remove the line, or list it under Dependencies if it is a prerequisite.

### [NOTE] The Development Approach order differs from the task order

The design's steps (design lines 590-595) put D5 and D6 at step 5, after resume. The task order puts D6 at Task 13, before the command, and D5 at Task 18, after resume. The task order is the better one. Update the design to match.

### [NOTE] Several assertions the design lists are missing from the tasks

Design test lines 555-556 require `holder` to carry the owner for a stale resume. Line 535 requires `sq runs list` to show a run after its launcher is killed. Line 530 requires a `start_timeout` stand-in that ignores SIGTERM. Tasks 16.5 (line 301) and 16.6 (line 305) assert none of these.

### [NOTE] `process_alive()` can return `None`, and the holder for that case is unspecified

`process_alive()` returns `bool | None`, where `None` means "cannot tell" (run_liveness.py:48-65). Task 5.2 (line 126) returns `None` "when `process_alive()` says the process is gone". The unknown case is not covered. Say what `lock_holder()` returns then, and test it.

### [NOTE] `started()` must follow the claim, which runs in `RunHeartbeat.__aenter__`

Task 12.2 (line 234) says `started()` is "the first call inside the heartbeat". The claim for a resume runs in `__aenter__` (run_heartbeat.py:42-46), before the `async with` body. `started()` must come in the body, after the claim, or a claim refused after `go` would be reported as started. Say so.

### [NOTE] The unknown-profile rule has no test

Task 13.2 (line 254) makes an unknown profile `missing_credential`. Neither 13.4 nor 13.5 tests it.

### [NOTE] The null rule for `run_id` and `log_path` does not fit `run_exists`

Design lines 228-229 make both null for a run "that was to be new, since neither exists". For `run_exists` the id does exist. Decide what the document carries there and state it in 16.3 (line 295).

### [NOTE] The integration requirement "no text from the terminal" has no test

Design line 434 requires that 483 can start and resume with no terminal text. The worker's stdin is `/dev/null`, so the terminal question is skipped, but no test asserts it. Add a check to 16.6.

### [NOTE] The cleanup of a failed start's log can itself fail

Task 16.3 (line 294) removes the log of a failed new run. `remove_run_log()` lets any `OSError` except a missing file propagate (line 62). The task does not say whether the launcher reports that, or how the document reads.

### [NOTE] `sys.argv[1:]` is process-global

The launcher takes `sys.argv[1:]` (line 292). Under `CliRunner` or a programmatic `app(args)`, `sys.argv` is not the command line. Task 16.7 (line 315) sets `sys.argv`, but 16.5 (line 297) does not. Say that the tests set it.

### [NOTE] Four tasks have no commit marker, and Task 10 is a working point without one

Tasks 2, 7, 10 and 15 have no `**Commit**:` line. Task 10 (messages and worker) has tests 10.3-10.4 and is a working point, but it is committed only with Task 11. Task 7 going in with Task 8's refactor is acceptable.

### [PASS] Names and dependencies match 481 and the code

`checkout_root()`, `run_checkout_root()`, `resume_options()`, `ResumePoint`, `paused_run()` in `tests/pipeline/pause_support.py`, `needs_terminal`, `unrecorded_directory` and `run_outcome(..., runs_dir)` all appear in 481's task file (4.1, 9.2, 15.1-15.3) and design (lines 149-161, 319-341). 481 is not built yet, so the dependency is real. The existing symbols the tasks cite (`lock_exclusive_nowait`, `StateManager.claim()`, `RunHeartbeat`, `project_run_lock`, `_take_run_lock`, `_refuse_live_run`, `apply_prune`, `listing_document`, `tests/load/`) all exist where the task says.

### Run Digest

- Response length: 26223 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 5958057 / 5710785 / 247198 / 185937 / not computed
- Duration: 751.9 s
- Cost: $0.85 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 27
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 27
- Finding-shaped matches — surviving validation: 27
