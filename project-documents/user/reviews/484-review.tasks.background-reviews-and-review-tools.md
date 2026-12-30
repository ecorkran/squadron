---
docType: review
layer: project
reviewType: tasks
slice: background-reviews-and-review-tools
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 96924a135da2bab8b3aeb09eec092d225e999289
reviewedBlob: c87f0b2491c00c58dd98c42748465e242a36d668
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 82
injected:
  - key: input
    path: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md"
    chars: 44614
    sha256: f41536a1cb1db840f14452f43d1557a9a87c856d37aca720f040dd20d33b9dab
    whole: true
  - key: against
    path: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md"
    chars: 42268
    sha256: a9e9ae6f4ff69f38eb9418d4e95fcfc7716b8fc8e015e318055c53fab3b04f13
    whole: true
filesRead:
  - "src/squadron/pipeline/state.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/save_target.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/runs.py"
  - "project-documents/user/tasks/482-tasks.background-runs.md"
  - "src/squadron/core/process_runner.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/codehost/errors.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/cli/commands/refusal.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "tests/recipes/test_model_ref.py"
  - "tests/cli/test_review_pr.py"
  - "src/squadron/codehost/github_cli.py"
  - "tests/recipes/test_import_boundary.py"
  - "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
searches:
  - "grep class RunOwner|RUNNING_STATUS|class RunState|class StateManager|STATE_READ_ERRORS|class SchemaVersionError|def check_run_id|def assess_liveness|def is_live|def wait_for_run|def plan_prune|def apply_prune|class UnreadableRun|class CliPersist|class SaveTarget|class TargetKind|def run_outcome|def list_\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/tasks/48*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/commands/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/background/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/review/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def (_resolve_slice_number|_resolve_arch_file|_exit_on_missing_inputs|_resolve_rules_content|load_review_rules_or_exit|_reject_unknown_alias|_classify_or_exit|_require_persist|_exit_on|_run_review_command|_save_and_report|_slice_for_path|review_slice|review_tasks|review_arch|review_code|review_pr|re\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep GIT_FETCH_TIMEOUT_SECONDS|run_heartbeat_interval_s|class RunHeartbeat|class ProcessTimedOutError|class ProcessRunner|class HostRequestRejectedError|class GitHubCliMissingError|class HostUnauthenticatedError|class TargetSyntaxError|class PullRequestNotFoundError|class NoOpenPullRequestForBranchError|\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep run_background|reports_start_failure|StartFailure|start_worker|check_credentials|run_log in /Users/manta/source/repos/manta/squadron"
  - "grep def (read_saved_review|read_review|save_review_result|read_review_record|_read_review_type)\\b|^REVIEWS_DIR|reviews_dir: |def slice_review_stem|def resolve_reviewed_sha|archive in /Users/manta/source/repos/manta/squadron/src"
  - "grep def assert_reviewable_scope|UNCOMPUTABLE|def changed_paths in /Users/manta/source/repos/manta/squadron/src"
  - "grep read_saved_review|def read_review\\b|read_review\\( in /Users/manta/source/repos/manta/squadron"
  - "grep --project|project_root|project_filter|def listing_document|key|\"review\"|\"kind\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_listing.py"
  - "grep --project|project_root|kind|checkout_root|listing_document|run_outcome in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - "grep ^- \\[ \\] \\*\\*1[5-9]\\.|^## Task|start_worker|StartHook|start\\.py|run_background|reports_start_failure|StartFailure|StartFailureKind|check_credentials|run_log|support\\.py|run_sq|lock_exclusive|log_path|heartbeat in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/482-tasks.background-runs.md"
  - "grep lock_exclusive_within|ToolSpec|run_start|run_tools\\.py|start_tools\\.py|instructions\\.py|sq_command\\.py|capabilities\\.toml|review-work|no_answer|run_unreadable|decoy|def call\\b|output schema|top-level key|lock_exclusive_nowait|file_lock in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md"
  - "list_files src/squadron/{core/file_lock.py,mcp_server/*.py,mcp_server/**/*.toml,mcp_server/*.toml} in /Users/manta/source/repos/manta/squadron"
  - "grep def lock_exclusive|def lock_|^def |class  in /Users/manta/source/repos/manta/squadron/src/squadron/core/file_lock.py"
  - "grep def post_review|raise typer\\.Exit|except |render_code_host_error|def check_from_options|def post_saved_review in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_post.py"
  - "grep def check_from_options|raise typer|refuse\\(|BadParameter|typer\\.Exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_from.py"
  - "grep unusable_alias_reason|_refuse_verifiers|missing_key|ReviewModelError|MissingKey in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{test_run_liveness,test_run_wait,test_run_heartbeat,test_state,test_run_outcome,test_runs_command,test_run_listing,test_run_prune,test_save_target,test_review_profile,test_review_command_recipe,test_review_profile_parity,test_pr_show,test_pr_resolve_locator,test_model_ref,test_review_pr*,te\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep test_a_judge_without_its_key_is_told_the_variable|will not be saved|not be saved|resolve_and_fetch_pull_request|resolve_locator|TargetKind|_slice_for_path|unusable_alias_reason\\(\"judge\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep set\\(.*keys|\\.keys\\(\\)|== \\{$|expected_keys|KEYS|sorted\\(.*\\)\\s*== in /Users/manta/source/repos/manta/squadron/tests/cli/test_runs_command.py"
  - "grep monkeypatch\\.setattr\\(|patch\\(|mock\\.patch|\\.setattr\\(\\s*[\"']|squadron\\.cli\\.commands\\.(review_pr|pr)\\. in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr.py"
  - "grep pytest|tests/load|load|test-hostile-env|ruff|pyright in /Users/manta/source/repos/manta/squadron/.github/workflows"
  - "grep ProcessTimedOutError|HostUnauthenticatedError|returncode == 4|== 4|exit.*4|HostCommandTimeoutError in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "list_files {tests/load/*.py,tests/cli/commands/*.py,scripts/test-hostile-env,docs/COMMANDS.md,docs/MCP.md,docs/AGENT-OVERVIEW.md,CHANGELOG.md,tests/core/test_limited_runner.py,tests/core/*.py} in /Users/manta/source/repos/manta/squadron"
  - "grep testpaths|addopts|tests/load|ignore|markers|--ignore|norecurse in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep docs/MCP\\.md|docs/AGENT-OVERVIEW\\.md|AGENT-OVERVIEW|MCP\\.md in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks"
  - "grep NOT_FOUND|status == 404|404 in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep class IssueNotFoundError|IssueNotFoundError\\b|def resolve_pull_request|def list_unresolved_discussions|def fetch_pull_request_refs|def _resolve_pr|def _pull_request_node in /Users/manta/source/repos/manta/squadron/src"
  - "grep def display_result|OutputMode\\.FILE|output_path is None|--output-path|Unknown output|OutputMode\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _write_file in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep remove_stray|stray|severity_counts|start_timeout|unsupported_platform in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks"
  - "grep def severity_counts|HOME|setenv\\(\"HOME\"|Path\\.home in /Users/manta/source/repos/manta/squadron"
  - "grep (setattr|patch)\\(\\s*[\"'](squadron\\.cli\\.commands\\.review|squadron\\.cli\\.commands\\.review_recipe|squadron\\.pipeline\\.run_wait|squadron\\.pipeline\\.run_prune|squadron\\.pipeline\\.run_outcome|squadron\\.pipeline\\.run_listing|squadron\\.pipeline\\.state|squadron\\.cli\\.commands\\.runs|squadron\\.cli\\.run_views)\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/test_import_boundar*.py in /Users/manta/source/repos/manta/squadron"
  - "grep forbid|must not|FORBIDDEN|_RULES|squadron\\.(cli|pipeline|codehost|review|core|recipes)\\b.*(=|\\[)|def test_ in /Users/manta/source/repos/manta/squadron/tests/codehost/test_import_boundaries.py"
  - "grep forbid|must not|FORBIDDEN|def test_|squadron\\. in /Users/manta/source/repos/manta/squadron/tests/recipes/test_import_boundary.py"
  - "grep BELOW_RECIPES\\s*=|BELOW_RECIPES in /Users/manta/source/repos/manta/squadron/tests/recipes/test_import_boundary.py"
  - "grep capabilities\\.toml|catalog|compares|comparison|sentence in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/480-tasks.agent-overview.md"
  - "grep capabilities\\.toml|tool sentence|sentence in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md"
  - "grep git_failed|git_missing|cf_missing|cf_failed|classification_failed|missing_parameter|invalid_parameter|nothing_to_review|log_failed|start_timeout|missing_credential|unsupported_platform in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep git_failed|git_missing|cf_missing|cf_failed|classification_failed|missing_parameter|invalid_parameter|StartFailureKind in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/482-tasks.background-runs.md"
  - "grep nine|eight|ten|tools?\\b.*\\b(count|nine|eight|published)|published tools|record_finding_outcome|set_finding_outcome|read_review\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md"
  - "grep nine|record_finding_outcome|set_finding_outcome|read_review in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "grep ^## \\[Unreleased\\]|^## `?sq runs|^### `?sq runs|^## runs|^## review in /Users/manta/source/repos/manta/squadron"
sectionsInDocument: 29
sectionsCovered: 29
effort: xhigh
turns: 83
promptTokens: 8044118
cachedTokens: 7662745
cacheWriteTokens: 381293
completionTokens: 209275
durationSeconds: 830.0
costUsd: 1.186373
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: commit-markers
    summary: "Commit markers sit after all 28 tasks"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:69"
  - id: F002
    severity: concern
    category: incomplete-change
    summary: "Task 1.3 leaves `run_wait.py` naming StateManager and RunState"
    location: "src/squadron/pipeline/run_wait.py:124"
  - id: F003
    severity: concern
    category: contract-gap
    summary: "A review's entry and document leave out the keys that 481 and 482 add"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:116"
  - id: F004
    severity: concern
    category: existing-code
    summary: "`RunSummary.pipeline` and `params` are not optional"
    location: "src/squadron/pipeline/run_listing.py:87"
  - id: F005
    severity: concern
    category: foreground-behavior
    summary: "Task 16.2 changes a warning that foreground reviews also print"
    location: "src/squadron/cli/commands/review.py:650"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "The foreground \"no record, no records directory\" case is tested for one type only"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:296"
  - id: F007
    severity: concern
    category: structure
    summary: "Task 9.1 puts the reviewer function in `review.py`, against the design"
    location: "src/squadron/cli/commands/review.py:853"
  - id: F008
    severity: concern
    category: task-size
    summary: "Task 15 bundles three components and two test files"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:268"
  - id: F009
    severity: concern
    category: test-coverage
    summary: "Two of the D3 start kinds have no stated cause for a review"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:365"
  - id: F010
    severity: note
    category: task-size
    summary: "Task 2 is large but coherent"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:71"
  - id: F011
    severity: note
    category: task-size
    summary: "Tasks 8 and 10 are small enough to fold into neighbours"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:186"
  - id: F012
    severity: note
    category: test-placement
    summary: "Task 22 is test-only and sits after the code it depends on"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:352"
  - id: F013
    severity: note
    category: names
    summary: "`read_saved_review()` is missing from the names list"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:37"
  - id: F014
    severity: note
    category: test-isolation
    summary: "Tests must redirect HOME for the new default directories"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:208"
  - id: F015
    severity: note
    category: names
    summary: "`refuse()` is defined in `refusal.py`, not in `review_pr.py`"
    location: "src/squadron/cli/commands/refusal.py:14"
  - id: F016
    severity: note
    category: names
    summary: "Task 3.1 names no check for the run store"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:100"
  - id: F017
    severity: note
    category: test-coverage
    summary: "Background `--json` reviews are not tested"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:239"
  - id: F018
    severity: pass
    category: ci-gating
    summary: "The load test runs in CI"
    location: ".github/workflows/ci.yml:38"
  - id: F019
    severity: pass
    category: existing-code
    summary: "A PR number that does not exist maps to `target_not_found`"
    location: "src/squadron/codehost/github_cli.py:734"
  - id: F020
    severity: pass
    category: contract
    summary: "`git_failed` already exists in 482's kinds"
    location: "project-documents/user/slices/482-slice.background-runs.md:263"
  - id: F021
    severity: pass
    category: existing-tests
    summary: "Existing test pins and patch seams are named or unaffected"
    location: "tests/cli/test_runs_command.py:128"
  - id: F022
    severity: pass
    category: architecture
    summary: "Import boundaries hold, and the tool count is right"
    location: "tests/codehost/test_import_boundaries.py:29"
---

# Review: tasks — slice 484

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Commit markers sit after all 28 tasks

There is a `**Commit**:` marker at the end of every task: lines 69, 96, 111, 128, 144, 162, 184, 191, 201, 210, 225, 244, 253, 266, 284, 299, 306, 313, 325, 339, 350, 361, 370, 380, 398, 410, 420 and 431. The rule asks for markers at working, tested points, not after every task. Several of these points are not useful stopping places. Tasks 8 and 9 are one extraction each. Tasks 14 and 23 are support or tests with no new behavior. Task 20 commits a PR start whose failure kinds only come in Task 21. Put the markers at five to seven points, for example after 5, 13, 19, 21, 24, 26 and 28.

### [CONCERN] Task 1.3 leaves `run_wait.py` naming StateManager and RunState

Task 1.3 (task line 64) says `wait_for_run()` takes any store with `load(run_id)` and that the module "no longer names `StateManager` or `RunState`". `_poll()` still takes `StateManager` (run_wait.py:124–136). `orphaned_message()` still takes `RunState | None` (run_wait.py:168–171), and the import at run_wait.py:29 names both. Neither function is named in the task, so the criterion cannot be checked as written. `runs.py:111–117` calls `orphaned_message` with the result's state. Name both functions in 1.3 and give `_poll` a protocol parameter.

### [CONCERN] A review's entry and document leave out the keys that 481 and 482 add

Task 4.1 (line 116) gives a review's listing entry D8's null keys, an empty `untrusted_text` and `review`. Task 3.2 (line 102) gives the document its `review` key. Neither says what a review gets for `kind`, `log_path`, `project_root` or `unfinished_pause`. 481 adds `kind` and `unfinished_pause` to each entry (481 task line 226) and `project_root` to each entry (481 task line 330). 482 adds `log_path` to the document and each entry (482 task line 82). Without a stated value, a review's `kind` has no defined value. Say that `kind` is `review`, `log_path` is the review's log, `project_root` is the record's, and `unfinished_pause` is `null`. Apply the same values to the document.

### [CONCERN] `RunSummary.pipeline` and `params` are not optional

`RunSummary.pipeline: str` (run_listing.py:89) and `params: dict[str, object]` (run_listing.py:90) are required fields. D8 (design lines 350–351) needs both to be `null` for a review. Task 4.1 (line 116) makes only `pipeline` optional. `listing_document()` (run_listing.py:184–199) passes `row.params` straight through, so the review path needs `params` typed as optional too.

### [CONCERN] Task 16.2 changes a warning that foreground reviews also print

Task 16.2 (task line 289) changes the `_slice_for_path()` warning to say the review is saved without a name. That function also serves foreground `sq review slice <path>` (review.py:1112) and `sq review tasks <path>` (review.py:1349). The design excludes foreground changes to what a review prints (design line 58), and says foreground reviews never save unnamed (design lines 275–277). The current text, "so the review will not be saved", is still true in the foreground. No test pins it (a search of `tests/` for "will not be saved" found nothing), so the change would not be caught. Keep the foreground text and give the background path its own message.

### [CONCERN] The foreground "no record, no records directory" case is tested for one type only

Design Test Cases line 603 says "A foreground review of each type: no record, and no records directory is created." Task 16.3 (line 296) checks it for one foreground slice review. Task 14.3 (line 264) smoke-tests each type's saved file but does not check the records directory or the absence of a record. Add that check for all five types to 14.3.

### [CONCERN] Task 9.1 puts the reviewer function in `review.py`, against the design

Task 9.1 (task line 195) puts `resolve_reviewer(...)` in `review.py`, which is already 1,662 lines (design line 683). The design says review.py "gets the option, the decorator and the converted exits; everything new is in its own module" (design lines 683–684). The reviewer logic is currently inside `_run_review_command()` (review.py:853). Move `resolve_reviewer()` into a new module and have review.py import it.

### [CONCERN] Task 15 bundles three components and two test files

Task 15 adds the launcher checks (15.1), the decorator (15.2), `ReviewStart` with its six-step `mark_started()` (15.3), changes `_run_review_command()` (15.4), and needs two test files (15.5, 15.6). Each is a separate component with its own contract. Split it into 15a (the launcher, 15.1 and 15.5) and 15b (the decorator and `ReviewStart`, 15.2–15.4 and 15.6). That also gives the commit point the markers need.

### [CONCERN] Two of the D3 start kinds have no stated cause for a review

The design's criterion (design line 478) says "Each kind in D3 comes back for its cause, with no record, log or worker left." Task 23.1 (line 365) says the table has "each kind in D3", but it gives no cause for `start_timeout` (a worker that sends no `ready`) or `unsupported_platform`. Task 15.1 (line 270) checks the platform first, and Task 15.5 (line 281) has no platform case. Task 24.1 (line 376) times a silent stand-in worker but does not assert the kind. Name the stand-in worker for `start_timeout` and the patched platform for `unsupported_platform` in 23.1.

### [NOTE] Task 2 is large but coherent

Lines 73–96 cover the model and enum (2.1), the store with its create lock, same-target check, scan and stray-file cleanup (2.2), and the writer with atomic writes (2.3). That is nine test bullets. It can stay as one task, but the store and the writer are two commit points.

### [NOTE] Tasks 8 and 10 are small enough to fold into neighbours

Task 8 is one function extraction and one test bullet. Task 10 is four small items and one test. Folding 8 into 9 and 10 into 16, which first needs it, removes two commit points.

### [NOTE] Task 22 is test-only and sits after the code it depends on

The cases in 22.1 depend on Tasks 2, 3, 5, 11, 12 and 16, but the task comes after 21. Its `not_saved` and `no_verdict` rows repeat the unit cases in 11.3 and 12.5 at process level. The process-level cases are needed, so keep them, but attach them to Task 16 (the first real end-to-end path) or to 21.

### [NOTE] `read_saved_review()` is missing from the names list

Task 10.4 (line 208) uses `read_saved_review()`, which 483 creates (483 task line 146, `review/saved_review.py`). The context summary's list of names from other task files does not include it. Add it there.

### [NOTE] Tests must redirect HOME for the new default directories

`unnamed_reviews_dir()` (Task 10.2) and `BackgroundReviewStore()`'s default (Task 2.2) sit under `Path.home()` (review/reviews_dir.py:65). Neither 10.4 nor 2.4 says to pass a directory or patch HOME. The design requires a temporary HOME (design line 493), and existing tests patch `Path.home` per test (tests/cli/test_review_pr.py:586). Say which approach 2.4 and 10.4 use.

### [NOTE] `refuse()` is defined in `refusal.py`, not in `review_pr.py`

Task 6.3 (line 155) lists "`refuse()` gets an optional kind" under the option checks of `review_pr.py`. The function is in refusal.py:14 and is used by `review_pr_from.py` and `review_pr_judge.py`. Name the file.

### [NOTE] Task 3.1 names no check for the run store

`find_store()` returns the run store "when it has the id". The review store's `has_record()` is named in Task 2.2, but Task 3.1 names no method for the run store. Name the check.

### [NOTE] Background `--json` reviews are not tested

Design lines 239–240 say every other option works as it does now, and that a `--json` review saves JSON, which `read_review` cannot read. No task has a background `--json` case; Tasks 16–19 use markdown. Add one case to 16.3, or state that the option is out of scope.

### [PASS] The load test runs in CI

The `test` job runs `uv run pytest` (ci.yml:38). pyproject.toml:97–99 sets `testpaths = ["tests"]` and excludes only `live_docker`, so `tests/load/` runs. Task 24.3 (line 378) is correct that no CI change is needed.

### [PASS] A PR number that does not exist maps to `target_not_found`

GraphQL `NOT_FOUND` becomes `HostRequestRejectedError(404)` (github_cli.py:733–734), and REST 404 does the same (github_cli.py:720). `_pull_request_node` (github_cli.py:241–249) raises through `_graphql`. The design's D3 claim and Task 7.3's table row both hold.

### [PASS] `git_failed` already exists in 482's kinds

482's table already has `git_failed`, `git_missing`, `cf_missing`, `cf_failed`, `classification_failed` and `invalid_parameter`. Task 6.1 (line 148) adds only the five kinds marked new in D3, which is consistent.

### [PASS] Existing test pins and patch seams are named or unaffected

The exact key set is pinned at test_runs_command.py:128, and Task 4.3 (line 124) names it. `test_a_judge_without_its_key_is_told_the_variable` (tests/recipes/test_model_ref.py:317) is named in Task 6.5 (line 160). The seams that `tests/cli/test_review_pr.py` patches (`save_review_result`, `assert_reviewable_scope`, `_run_review_command`, `build_github_host`) all stay in place.

### [PASS] Import boundaries hold, and the tool count is right

The new modules keep the boundaries that `tests/codehost/test_import_boundaries.py:29` and `tests/recipes/test_import_boundary.py:16` enforce. Task 26.3's "nine tools" (line 408) matches 483's eight (483 slice lines 51–52) plus `start_review`.

### Run Digest

- Response length: 26329 chars
- Response is newline-free: no
- Tool calls made: 82
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 83
- Tokens — prompt / cached / cache write / completion / reasoning: 8044118 / 7662745 / 381293 / 209275 / not computed
- Duration: 830.0 s
- Cost: $1.19 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22

## Resolution

- Finding 1: rejected. The task breakdown guide's default is one marker after each task or group of closely related tasks (Commit Strategy). Each marker is at a working, tested point.
- Finding 2: fixed. Task 1.3 names `_poll()`, `_already_seen()` and `orphaned_message()` and the types they take.
- Finding 3: fixed. Tasks 3.2 and 4.1 give a review's `kind`, `log_path`, `project_root`, `working_directory` and `unfinished_pause`. D7 and D8 of the design list `unfinished_pause` among the `null` keys.
- Finding 4: fixed. Task 4.1 makes `RunSummary.params` optional too.
- Finding 5: fixed. Task 16.2 changes the warning only with a hook and says that the foreground text stays.
- Finding 6: fixed. Task 14.3 checks for each of the five types that a foreground review leaves no records directory.
- Finding 7: rejected. D2 has a part of `_run_review_command()` become a function, which is not new logic. The helpers it calls are in `review.py`, and the existing tests replace `get_config` and others there, so a new module would import `review.py` in a circle or break those tests.
- Finding 8: fixed. Task 15 has the launcher with its test first, then a commit marker, then the decorator and `ReviewStart` with theirs. The numbers of the other tasks stay.
- Finding 9: fixed. Task 23.1 names the cause of `start_timeout` and of `unsupported_platform`.
- Finding 10: no change (note). The task stays as one, as the finding says it can.
- Finding 11: rejected (note). Each is a tested point of its own, and folding them would renumber the tasks that others refer to.
- Finding 12: no change (note). The cases need the pull request post and the shared test support, so they come after Task 21.
- Finding 13: no change (note). Task 10.4 names the function, and 483's task file has its module.
- Finding 14: no change (note). The autouse fixture `hermetic_environment` in `tests/conftest.py` already gives every test a temporary `HOME`.
- Finding 15: fixed. Task 6.3 names `refusal.py`.
- Finding 16: no change (note). 482 gives `StateManager` the method `has_record()`.
- Finding 17: no change (note). Task 10.4 covers the JSON file of an unnamed review, and the option itself does not change.
- Finding 18: no change (pass).
- Finding 19: no change (pass).
- Finding 20: no change (pass).
- Finding 21: no change (pass).
- Finding 22: no change (pass).
