---
docType: review
layer: project
reviewType: tasks
slice: background-runs
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/482-tasks.background-runs.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 4e3ce7fd12a4d7d1ed440827074f87cd5e52458e
reviewedBlob: 342216d94de2fc265d628509a241af4531ed409d
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 66
injected:
  - key: input
    path: "project-documents/user/tasks/482-tasks.background-runs.md"
    chars: 39916
    sha256: d0a057d3a2387d202a28606af2926c66b964af5116cd7f6526efa9d48fab1601
    whole: true
  - key: against
    path: "project-documents/user/slices/482-slice.background-runs.md"
    chars: 36671
    sha256: 8655d292e017ed2e8f33cb162ad8357d08613deff4ebe8ecaf5cb9429a92109e
    whole: true
filesRead:
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_heartbeat.py"
  - "src/squadron/pipeline/run_lock.py"
  - "src/squadron/core/file_lock.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/run_until.py"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "src/squadron/cli/commands/run_directory.py"
  - ".github/workflows/ci.yml"
  - "scripts/test-hostile-env"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/review/profile_resolution.py"
  - "tests/cli/commands/test_run_resume_live.py"
  - "src/squadron/providers/auth.py"
  - "src/squadron/cli/commands/run_item.py"
  - "tests/conftest.py"
  - "src/squadron/pipeline/steps/loop.py"
searches:
  - "grep def lock_exclusive_nowait|def run_outcome|def resume_options|class ResumePoint|def checkout_root|def run_checkout_root|def find_matching_run|def paused_run|def new_run_id|def check_run_id|def has_record|def init_run|def apply_prune|class RunLockHeldError|def project_run_lock|class GitEnvironmentErro\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/**/run_*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files {tests/load,tests/cli/background,scripts,.github/workflows}/** in /Users/manta/source/repos/manta/squadron"
  - "grep def report_sibling_paths|REPORT_JSON_SUFFIX =|def _report_siblings|glob\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep raise typer\\.|typer\\.Exit|except |raise ValueError|BadParameter|isatty|apply_until|_take_run_lock\\(|_check_cf\\(|_refuse_live_run\\(|_resume_params\\(|_load_run_definition\\(|_resolve_target\\(|enter_run_directory|check_item_flags|_error_exit\\(|init_run\\(|RunHeartbeat\\(|claim\\(|record_first_head|classif|\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep hermetic_environment|CLAUDECODE|FORCE_COLOR|COLUMNS in /Users/manta/source/repos/manta/squadron/tests/conftest.py"
  - "grep \\[tool\\.pytest|addopts|testpaths|markers|requires-python|\\[project\\.scripts\\]|^sq ?=|squadron\\.cli\\.[a-z_.]*:app|norecursedirs|--ignore|load in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep def is_valid|class .*Strategy|class AuthStrategy|def get_project|\\\"get\\\", \\\"--json\\\"|'get', '--json'|KeyError|raise KeyError|def resolve_review_profile|def _agent_profile_name|def _alias_model|chat/completions|stream in /Users/manta/source/repos/manta/squadron/src"
  - "grep def is_valid|def get_project|chat/completions|stream=True|raise KeyError|raise ProviderAuthError|class ProviderAuthError|def credential_env_vars|SCRUBBED_ENV_VARS in /Users/manta/source/repos/manta/squadron/src"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,docs/AGENT-OVERVIEW.md,CHANGELOG.md,tests/pipeline/pause_support.py,tests/cli/commands/test_run_resume_live.py,tests/pipeline/test_run_heartbeat.py,tests/pipeline/test_run_lock.py,tests/pipeline/test_run_prune.py,tests/pipeline/test_run_outcome.py,tests/pipeline/t\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^#+ .*(run --background|runs list|runs wait|Launching from another program|Run lock|What a prune removes|Following a run|\\[Unreleased\\]|Unreleased|## run\\b|## runs\\b) in /Users/manta/source/repos/manta/squadron"
  - "grep --after|log_path|working_directory|holder|Run lock|flock|prune removes|removes in /Users/manta/source/repos/manta/squadron/docs"
  - "grep test_runs_command|another program|What a prune|prune removes|Launching from in /Users/manta/source/repos/manta/squadron"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "list_files **/DEVLOG* in /Users/manta/source/repos/manta/squadron"
  - "grep listing_document|\"checkpoint\", \"liveness\"|set\\(row\\)|keys\\(\\) ==|sorted\\(.*keys|\\.keys\\(\\)\\) == in /Users/manta/source/repos/manta/squadron/tests"
  - "grep already running under|still running under|is still running|run_id=|RuntimeError in /Users/manta/source/repos/manta/squadron/tests"
  - "grep already running under|is still running under|holds the project lock|one mutating run per project|cannot be used together|FileExistsError|run state for in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"--json\"|working_directory in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep listdir|iterdir\\(\\)|\\.glob\\(\"\\*\"\\)|sorted\\(.*runs_dir|set\\(.*runs_dir in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _run_files|def _files|runs_dir_files|\\{p\\.name for p in sm\\.runs_dir|_listing\\(|claim\\(|RuntimeError in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _files\\( in /Users/manta/source/repos/manta/squadron/tests/cli/test_runs_command.py"
  - "grep providers\\.toml|models\\.toml|def user_config_path|def config_dir|localhost|127\\.0\\.0\\.1|auth_type in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep def run_git|except .*(FileNotFoundError|TimeoutExpired|OSError)|return None in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep \\\"--timeout\\\"|\\\"--after\\\"|\\\"--json\\\"|timeout:|after: in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep read_text\\(\\)\\s*==\\s*\"\"|st_size|lock_path\\.read|flock.*read|assert_called_once_with\\(|assert_awaited_once_with\\(|_run_pipeline_sdk\"|_run_pipeline\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep StepClassification\\(|== StepClassification|assert .*classification.*==|run_profiles in /Users/manta/source/repos/manta/squadron/tests"
  - "grep result\\.failed|\\.failed\\b.*exit|Exit\\(1\\)|removed in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep CLAUDECODE|FORCE_COLOR|SCRUBBED_ENV_VARS|PINNED_COLUMNS =|def credential_env_vars in /Users/manta/source/repos/manta/squadron/tests/_hermetic.py"
  - "grep load_dotenv|dotenv|\\.env\\b in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^\\s+\"--[a-z-]+\"|typer\\.Option\\(\\s*$|: bool = typer\\.Option|: str \\| None = typer\\.Option in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ^_SCHEMA_VERSION|^_SUPPORTED_SCHEMA_VERSIONS|_SCHEMA_VERSION = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep Amoeba in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep report|Report in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "grep review\\.pass|until.*review|UNTIL_KEY|\"until\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
sectionsInDocument: 23
sectionsCovered: 23
effort: xhigh
turns: 67
promptTokens: 5718819
cachedTokens: 5449353
cacheWriteTokens: 269406
completionTokens: 197509
durationSeconds: 801.1
costUsd: 0.864487
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "The worker's socket has two readers, and nothing says who consumes `go`"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:209"
  - id: F002
    severity: concern
    category: sequencing
    summary: "`started()` is placed before the resume claim, which can refuse the run"
    location: "src/squadron/pipeline/run_heartbeat.py:42-49"
  - id: F003
    severity: concern
    category: sequencing
    summary: "\"After `go` only the record is written\" does not match `init_run()`"
    location: "src/squadron/pipeline/state.py:527"
  - id: F004
    severity: concern
    category: coverage
    summary: "A design test case says a later new run removes a fresh orphan log; D9 says only after an hour"
    location: "project-documents/user/slices/482-slice.background-runs.md:532"
  - id: F005
    severity: concern
    category: correctness
    summary: "The paused-run check passes the raw pipeline argument, so it never matches a file-path pipeline"
    location: "src/squadron/cli/commands/run.py:1738"
  - id: F006
    severity: concern
    category: contradiction
    summary: "The existing-test rule allows more test changes than the design's Technical Requirement"
    location: "project-documents/user/slices/482-slice.background-runs.md:426"
  - id: F007
    severity: concern
    category: scope
    summary: "Task 20.1 and Task 9.2 go beyond the criteria, and Task 14 should merge into Task 13"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:374"
  - id: F008
    severity: concern
    category: commits
    summary: "Commit markers sit after nearly every task"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:100"
  - id: F009
    severity: note
    category: coverage
    summary: "Test-case coverage is complete except design line 532 and one sub-assertion"
    location: "project-documents/user/slices/482-slice.background-runs.md:535"
  - id: F010
    severity: note
    category: coverage
    summary: "Task 8.2 and 8.3 do not name the kinds, and the `_load_run_definition` branches need per-branch kinds"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:178"
  - id: F011
    severity: note
    category: coverage
    summary: "`_error_exit` also covers git and branch failures in `check_code_branch`"
    location: "src/squadron/cli/commands/run_producer_only.py:157"
  - id: F012
    severity: note
    category: coverage
    summary: "The start document's `kind` key, and the failure's `pipeline`, `resumed` and `working_directory`, have no task"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:300"
  - id: F013
    severity: note
    category: coverage
    summary: "`process_alive()` can return `None`, and Task 5.2 specifies only the `False` case"
    location: "src/squadron/pipeline/run_liveness.py:48"
  - id: F014
    severity: note
    category: coverage
    summary: "Task 11.2's macOS-only `PermissionError` branch never runs in CI"
    location: ".github/workflows/ci.yml:12"
  - id: F015
    severity: note
    category: coverage
    summary: "Integration criterion for 483 has no named task"
    location: "project-documents/user/slices/482-slice.background-runs.md:438"
  - id: F016
    severity: note
    category: scope
    summary: "`--new` becomes an option of the plain command"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:360"
  - id: F017
    severity: note
    category: coverage
    summary: "Test pins the claim's \"already running\" text, which the task does not keep"
    location: "tests/pipeline/test_state.py:1429"
  - id: F018
    severity: note
    category: coverage
    summary: "Real-process tests need an explicit working directory"
    location: "src/squadron/cli/app.py:84-89"
  - id: F019
    severity: note
    category: dependency
    summary: "The 480 and 481 outputs that tasks name are not built yet"
    location: "src/squadron/pipeline/run_outcome.py:59"
  - id: F020
    severity: pass
    category: ci
    summary: "CI gating of the load tests needs no change"
    location: ".github/workflows/ci.yml:38"
  - id: F021
    severity: pass
    category: existing-code
    summary: "The hermetic fixture and the localhost stub work as Task 9 describes"
    location: "tests/conftest.py:30-31"
  - id: F022
    severity: pass
    category: existing-code
    summary: "The lock and git contracts that Task 5 relies on exist"
    location: "src/squadron/pipeline/run_lock.py:99-106"
  - id: F023
    severity: pass
    category: test-with
    summary: "Each implementation task carries its own tests"
    location: "project-documents/user/tasks/482-tasks.background-runs.md:66"
  - id: F024
    severity: pass
    category: coverage
    summary: "Every success criterion has a task, and all but one design test case is covered"
    location: "project-documents/user/slices/482-slice.background-runs.md:411"
---

# Review: tasks — slice 482

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The worker's socket has two readers, and nothing says who consumes `go`

Task 7.3 (line 158) says `ready()` "sends `ready` and waits for `go` in a thread", so it reads the socket. Task 10.2 (line 209) starts a daemon thread that reads the socket from the start and, "on `go`", hands it to `ready()` and stops. If that thread consumes `go`, `ready()` waits for a second `go` that never arrives, and every start ends in `start_timeout`. If the thread only hands over the socket, the file has to say so. Name one reader that owns the socket and sets an event `ready()` waits on, and say what happens to bytes already read. Task 7.3 (line 157) also relies on a protocol that Task 10.1 defines later; define the send/receive protocol in Task 7.

### [CONCERN] `started()` is placed before the resume claim, which can refuse the run

Task 12.2 (line 240) says `started()` is "the first call inside the heartbeat". `RunHeartbeat.__aenter__` runs the resume claim at lines 43-46, before the heartbeat task is created at line 47. Read literally, `started()` goes first in `__aenter__`, so a claim refused with `RunLiveError` happens after the receipt has been sent. That contradicts D8 ("The receipt follows the claim", design line 344). It also makes Task 12.3's "A refused claim after `go`: `run_live`" (line 245) impossible, because `failed()` does nothing once `started()` has been sent. Say that `started()` is the first statement inside the `async with heartbeat:` block in `_run_pipeline` (run.py:450-451), after the claim has returned.

### [CONCERN] "After `go` only the record is written" does not match `init_run()`

Task 12.2 (line 239) says only the record is written after `go`, and design line 201 says "only one file write is left" before `started` must arrive within 5 seconds. But `init_run()` calls `self.prune(pipeline_name)` after `_save` (state.py:526-527), and Task 3.3 (line 92) adds `remove_stray_logs()` after that prune. Both run after `go`. The time cost is small, but the sentence and the bound's arithmetic are wrong. Either drop the claim, or move the prune and the stray scan before `ready()`, and correct design line 201.

### [CONCERN] A design test case says a later new run removes a fresh orphan log; D9 says only after an hour

Design line 532 ends the case with "A later new run removes it." D9 (lines 384-385) says the next new run removes such a log "once it is an hour old". Task 1.1 (line 65) and Task 3.4 (line 98) follow D9 and test only the hour-old case, so the listed case cannot pass as written and no task tests it. Change design line 532 to say "an hour later", or change the age rule in D9 and Task 1.1, and make the two agree.

### [CONCERN] The paused-run check passes the raw pipeline argument, so it never matches a file-path pipeline

Task 19.1 (line 358) calls `find_matching_run()` without saying which pipeline name to pass. `list_runs` compares the stored `run.pipeline` exactly (state.py:904). For a path argument the stored name is the pipeline identity (run.py:418 and 241-250), not the raw path. A raw argument finds nothing, so D5 fails open for path pipelines with no error. The interactive check already passes `_run_record_identity(pipeline)[0]` (run.py:1738). Task 19.1 should say the same, and Task 19.4 should gain a path-pipeline case.

### [CONCERN] The existing-test rule allows more test changes than the design's Technical Requirement

Design lines 426-427 allow existing tests to change "only where they assert the exact keys of a listing entry". Task-file line 54 allows mechanical changes to "a pinned set, count or text", along with signatures and patch targets. The design does not allow those. An implementer will follow the task file, which can hide a changed count behind a "mechanical" update. Narrow the task-file rule to the design's wording, with signature and patch-target updates named explicitly, or amend the design criterion to match.

### [CONCERN] Task 20.1 and Task 9.2 go beyond the criteria, and Task 14 should merge into Task 13

- 20.1 (lines 374-375) runs five simultaneous starts. No design criterion asks for that. The load requirement is the 35-second return (design line 429), which 20.2 tests. The two-start race is already covered by 17.1 (line 321). Cut 20.1, or fold it into 17.1.
- 9.2 (line 198) tests the test support itself. Every real-process test that follows exercises it, so fold the smoke check into 9.1 (line 197).
- Task 14 (lines 272-278) is one function, one call site and one test, in the same module and the same call sites as Task 13 (`run_background_checks.py`, `run()`). Merge it into Task 13.

### [CONCERN] Commit markers sit after nearly every task

Nineteen of the 22 tasks end in a `**Commit**:` marker (lines 73, 100, 121, 140, 150, 186, 200, 232, 250, 270, 278, 287, 311, 330, 354, 370, 382, 396, 408). Each is at a working, tested point, but the rule is that markers do not follow every task. Merge the small consecutive ones: 13 with 14, and 15 with 16 (Task 16 cannot be tested without 15). The format is right: every marker is a plain line, and no marker is a checkbox.

### [NOTE] Test-case coverage is complete except design line 532 and one sub-assertion

Design line 535-536 says a new run that gets `start_unconfirmed` "reads as orphaned and resumes". Task 17.2 (lines 327-328) checks the document, the record and the log. Only the resume variant is tested (Task 18.4, line 350). Add a resume of an unconfirmed new run to Task 18.4.

### [NOTE] Task 8.2 and 8.3 do not name the kinds, and the `_load_run_definition` branches need per-branch kinds

Task 8.2 converts `FileExistsError` without naming `run_exists`. Task 8.3 converts the load errors without naming `invalid_pipeline`. D4 names both (design lines 278 and 287). `_load_run_definition` (run.py:253-280) exits from one place after four branches (`ProducerOnlyError`/`UntilError`, `FileNotFoundError`, and the load errors), so each branch needs its own kind. Name them in the task.

### [NOTE] `_error_exit` also covers git and branch failures in `check_code_branch`

D4 maps `_error_exit()` to `invalid_parameter`. But `check_code_branch` also calls it for a `GitEnvironmentError` (line 157) and a branch mismatch (line 159). Under D4 a git failure there becomes `invalid_parameter`, while a git failure in the lock becomes `git_failed`. Task 8.4 should say whether those two call sites keep the same kind.

### [NOTE] The start document's `kind` key, and the failure's `pipeline`, `resumed` and `working_directory`, have no task

The design's example (design line 219) starts with `"kind": "run"`, which 484 relies on. Task 15.3 (line 284) and Task 16.3 (lines 300-302) name only `started`, `pid` and `failure`, and no task says who sets `kind`. The failure values for `pipeline`, `resumed` and `working_directory` are also in the design only (design lines 231-236). Task 16.5's "every key of D4" test would catch a missing key, but a task should name the source of each value.

### [NOTE] `process_alive()` can return `None`, and Task 5.2 specifies only the `False` case

`process_alive()` returns `bool | None` (lines 48-66). Task 5.2 (line 131) returns `None` only "when `process_alive()` says the process is gone". The unknown case (`None`) is unspecified. Say whether an unknown holder is kept or dropped.

### [NOTE] Task 11.2's macOS-only `PermissionError` branch never runs in CI

CI runs on `ubuntu-latest` only (lines 12 and 43), and Task 11.2 (line 223) relies on a macOS `PermissionError` as a "nothing left" signal. Task 11.3 should cover that branch with a fake, or say that it is verified only on macOS.

### [NOTE] Integration criterion for 483 has no named task

Design line 438 says 483 "can start and resume with this command alone, and needs no text from the terminal." Task 22.4 (line 405) asks for each criterion to be confirmed "by the task that covers it", but names none for this one. Tasks 16.5 and 18.4 run background starts and resumes with no terminal, so they cover it. Name them in 22.4.

### [NOTE] `--new` becomes an option of the plain command

Design lines 64-65 exclude any change to what a plain `sq run` accepts. Task 19.2 makes `--new` a plain-command option that exits 2 without `--background`. The exit code matches an unknown option, but the option now appears in `--help`. Say so in the design's exclusion.

### [NOTE] Test pins the claim's "already running" text, which the task does not keep

`claim()` raises `RuntimeError` with "already running" (state.py:553), and `test_state.py:1429` matches on that text. Task 4.1 (line 105) makes `RunLiveError` a subclass but does not say to keep the wording. Keep it, or let the mechanical-update rule cover the test.

### [NOTE] Real-process tests need an explicit working directory

`sq` loads `.env` from its working directory before any command runs. The hermetic job writes a hostile `.env` into the clone (scripts/test-hostile-env:71). Task 9.1 (line 196) asks for scratch projects, but does not say `run_sq` must set `cwd`. Say so, so a test run from the repository root cannot pick up the hostile values.

### [NOTE] The 480 and 481 outputs that tasks name are not built yet

`run_outcome()` lacks the `runs_dir` and `unrecorded_directory` arguments that the Context Summary names (line 36). `checkout_root`, `run_checkout_root`, `resume_options`, `paused_run`, `run_project.py` and `docs/AGENT-OVERVIEW.md` do not exist yet. The file declares 480 and 481 as dependencies (lines 7-8), so this is expected. Task 2.2's `log_path` edit must land on 481's signature.

### [PASS] CI gating of the load tests needs no change

`uv run pytest` (line 38) runs all of `tests/`, including `tests/load/`. `pyproject.toml:99` excludes only `live_docker`. The hermetic job runs `scripts/test-hostile-env`, which excludes only `host_cf`, `real_history` and `live_docker` (test-hostile-env:108). Task 20.3's statement is accurate.

### [PASS] The hermetic fixture and the localhost stub work as Task 9 describes

The fixture is autouse. `SCRUBBED_ENV_VARS` (tests/_hermetic.py:24) includes `CLAUDECODE` and `FORCE_COLOR`. `ApiKeyStrategy` returns `"not-needed"` for a localhost base URL (providers/auth.py:124-141), and `providers.toml` lives under `HOME` (providers/profiles.py:98). The hermetic job's `PATH` has no `cf` (test-hostile-env:82), which Task 9.1 accounts for.

### [PASS] The lock and git contracts that Task 5 relies on exist

`_git_dir` raises `GitEnvironmentError` when `run_git` returns `None`, which happens on both a timeout and a missing git (review/git_utils.py:103-120). So the `GitMissingError` split in Task 5.1 (line 128) can be made by checking `shutil.which("git")` in that branch. `lock_exclusive_nowait` raises `BlockingIOError` (core/file_lock.py:32-52), as Task 1.1 (line 62) assumes.

### [PASS] Each implementation task carries its own tests

Tests sit inside the implementing task: 1.2 (line 66), 4.5-4.6 (lines 114-119), 5.3-5.4, 12.3-12.4 (lines 241-248), 18.3-18.4 and 19.4. Tasks 17 and 20 are test-only and follow the code they exercise. Every task has checkboxes at every level.

### [PASS] Every success criterion has a task, and all but one design test case is covered

The five functional criteria are covered by 17.1, 17.2, 16.5, 18.4 and 17.1's first bullet. The technical criteria are covered by 9, 20, 21.1, 22.1 and 8.5. I checked each of the 48 test cases in the design's Test Cases section (lines 530-577) against the tasks. Only line 532 has a conflict (see above), and line 535 has a sub-assertion gap.

### Run Digest

- Response length: 26860 chars
- Response is newline-free: no
- Tool calls made: 66
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 67
- Tokens — prompt / cached / cache write / completion / reasoning: 5718819 / 5449353 / 269406 / 197509 / not computed
- Duration: 801.1 s
- Cost: $0.86 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24

## Resolution

Task file and slice design revised 20261225 after this review. Task numbers below are the new ones: old Task 14 is part of Task 13, and old Tasks 15 to 22 are now 14 to 21. No further review was run.

- **Finding 1, two readers of the socket** — Applied: the worker's thread is the only reader. It sets an event that `wait_for_go()` waits on, and the protocol is defined in Task 7.3 (also 10.2 and D3).
- **Finding 2, `started()` and the resume claim** — Applied: `started()` is the first statement in the body of `async with heartbeat:`, after the claim (Task 12.2 and D3).
- **Finding 3, what is left after `go`** — Applied: Task 12.2 and D3 name the prune of old runs and logs beside the record. The prune stays where it is; listing about 100 runs took 0.03 seconds.
- **Finding 4, the age of an orphan log** — Applied: the design's test case now says that a new run more than an hour later removes the log, as D9 does. Task 3.4 tests it.
- **Finding 5, a pipeline given as a path** — Applied: Task 18.1 passes the recorded name, `_run_record_identity(pipeline)[0]`. Task 18.4 and the design's Test Cases gain the case.
- **Finding 6, the rule for existing tests** — Applied in the design: its Technical Requirement now allows mechanical updates and the exact keys of both documents. The task file points to it.
- **Finding 7, scope of Tasks 20.1, 9.2 and 14** — Applied: the test of five simultaneous starts is cut, the smoke test is part of Task 9.1, and old Task 14 is merged into Task 13.
- **Finding 8, commit markers** — Applied: old Tasks 13 and 14 share a marker, and so do old 15 and 16. 17 markers are left.
- **Finding 9, resuming an unconfirmed new run** — Rejected: a note adds no material. Task 17.4 resumes an orphaned run and an unconfirmed resume.
- **Finding 10, kinds in Tasks 8.2 and 8.3** — Rejected: Task 8.1 points to D4's second table, which has the kind for each exit and exception.
- **Finding 11, git and branch failures in `check_code_branch()`** — Rejected: D4 maps every use of `_error_exit()` to `invalid_parameter`, and that is intended.
- **Finding 12, source of `kind` and the failure keys** — Rejected: D4 gives each value, and Tasks 14.3 and 15.3 cite it.
- **Finding 13, `process_alive()` gives `None`** — Rejected: Task 5.2 drops the holder only when the process is known to be gone, so an unknown one is kept.
- **Finding 14, the macOS `PermissionError`** — Rejected: a note adds no material. The launcher tests run on macOS during development.
- **Finding 15, the criterion for 483** — Rejected: Tasks 15.5 and 17.4 start and resume without a terminal, as the finding says.
- **Finding 16, `--new` in the plain command** — Rejected: a plain run still refuses it with exit 2, so what it accepts does not change.
- **Finding 17, the "already running" text** — Rejected: the rule for mechanical updates covers the wording of that exception.
- **Finding 18, working directory of `run_sq()`** — Rejected: a note adds no material. The runs are in scratch projects, where their pipelines are found.
- **Finding 19, outputs of 480 and 481** — Rejected: both are declared dependencies and are built first.
- **Findings 20 to 24 (PASS)** — No change. The load test that finding 20 mentions is now Task 19.
