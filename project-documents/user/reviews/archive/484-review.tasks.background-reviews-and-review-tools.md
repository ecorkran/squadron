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
reviewedSha: 9cac9a8d83d3c8404b71a613c61409f958fea1f0
reviewedBlob: 936bb01ba201bc6b1880a225d9d2abe25a41e5f8
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 77
injected:
  - key: input
    path: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md"
    chars: 41505
    sha256: d976444b57d89cea7838b532fa74b4353fc674f93fbdf923fef18efd49c3fd23
    whole: true
  - key: against
    path: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md"
    chars: 42268
    sha256: a9e9ae6f4ff69f38eb9418d4e95fcfc7716b8fc8e015e318055c53fab3b04f13
    whole: true
filesRead:
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-squadron/a28380bb-80b7-4d95-9442-5a4ec2fba8a0/tool-results/toolu_01FJ5FfjCQMMReLfVAGp2NAh.txt"
  - "src/squadron/codehost/errors.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/cli/commands/review.py"
  - ".github/workflows/ci.yml"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/cli/commands/refusal.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "tests/recipes/test_model_ref.py"
  - "src/squadron/review/save_target.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/core/process_runner.py"
  - "scripts/test-hostile-env"
  - "tests/cli/test_review_pr.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "project-documents/user/tasks/482-tasks.background-runs.md"
searches:
  - "grep start_worker|StartHook|StartFailure|reports_start_failure|lock_exclusive_within|run_start\\b|ToolSpec|checkout_root|listing_document|run_outcome|remove_stray_logs|check_run_id|current_start_hook in /Users/manta/source/repos/manta/squadron"
  - "grep class RunOwner|RUNNING_STATUS\\s*=|class RunState|class StateManager|STATE_READ_ERRORS\\s*=|class SchemaVersionError|class UnreadableRun|def run_log_path|def remove_stray_logs|def assess_liveness|def is_live|def wait_for_run|class WaitResult|def plan_prune|def apply_prune|class RunSummary|def list_run\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/{pipeline,cli/background,cli/commands,core,review,recipes,mcp_server,codehost}/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep start_worker|StartHook|StartFailure\\b|reports_start_failure|current_start_hook|check_credentials|run_log\\.py|support\\.py|run_sq|remove_stray_logs|start\\.py|run_background|Tasks? 15|lock_exclusive_within|run_start|ToolSpec|run_tools|start_tools|instructions\\.py|capabilities\\.toml|review-work|sq_comma\u2026 in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks"
  - "list_files src/squadron/{mcp_server,cli/background}/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def (_resolve_slice_number|_resolve_arch_file|_exit_on_missing_inputs|_resolve_rules_content|load_review_rules_or_exit|_reject_unknown_alias|_classify_or_exit|_require_persist|_run_review_command|_slice_for_path|_save_and_report|run_recipe_cli|review_tasks|review_slice|review_arch|review_code|_exit_\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep RateLimitError|read_saved_review|class CliRecipeReview|def run\\(self|class CliPersist|def note|ProviderError in /Users/manta/source/repos/manta/squadron/src"
  - "list_files {tests/pipeline/test_run_outcome.py,tests/pipeline/test_run_listing.py,tests/pipeline/test_run_prune.py,tests/pipeline/test_run_liveness.py,tests/pipeline/test_run_wait.py,tests/pipeline/test_run_heartbeat.py,tests/pipeline/test_state.py,tests/cli/test_runs_command.py,tests/cli/test_save_target.py,t\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml,scripts/test-hostile-env,CHANGELOG.md,DEVLOG.md,docs/COMMANDS.md,docs/MCP.md,docs/AGENT-OVERVIEW.md,pyproject.toml,conftest.py,tests/conftest.py} in /Users/manta/source/repos/manta/squadron"
  - "grep will not be saved|Could not match|targetKind.*unnamed|no_verdict|not_saved|provider_error in /Users/manta/source/repos/manta/squadron/tests"
  - "grep docs/MCP\\.md|AGENT-OVERVIEW|docs/AGENT|agent-overview\\.md|mcp\\.md in /Users/manta/source/repos/manta/squadron"
  - "grep load|hermetic|marker|addopts|testpaths in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep STATE_READ_ERRORS|_SCHEMA_VERSION\\s*=|def load\\(|RunOwner|RUNNING_STATUS in /Users/manta/source/repos/manta/squadron"
  - "grep ^def |^class |typer\\.Option\\(|\"--[a-z-]+\"|\\\"outcome\\\"|\\\"reviews\\\"|\\\"untrusted_text\\\"|\\\"kind\\\"|\\\"pipeline\\\":|\\\"log_path\\\"|\\\"resume_options\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep ^def |^@runs_app|^@app|\\\"--(kind|status|all|project|pipeline|json|timeout|yes|older-than|after)\\\"|\\\"--[a-z-]+\\\"|_JSON_STDOUT|echo\\(|err=True|stderr in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep def check_run|def list_runs|run_outcome\\(|wait_for_run|runs_dir|sq runs|--json in /Users/manta/source/repos/manta/squadron/src"
  - "grep refuse\\(|typer\\.Option\\(|\\\"--[a-z-]+\\\"|def |resolve_and_fetch_pull_request|resolve_locator\\(|check_judge_options\\(|failing|\\.run\\(|persist|CliPersist in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep unusable_alias_reason|will not be saved|Could not match|not be saved in /Users/manta/source/repos/manta/squadron/tests"
  - "grep unusable_alias_reason|_refuse_verifiers|validate_recipe_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"log_path\"|\"kind\"|keys\\(\\)|key set|exact|expected_keys|LISTING_KEYS|== \\{ in /Users/manta/source/repos/manta/squadron/tests/cli/test_runs_command.py"
  - "grep def save_review_result|def read_saved_review|def read_review|reviews_dir|archive|def _review_dir|project-documents/user/reviews|resolve_project_reviews|def save_provider_failure in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep def read_saved_review|def read_review|def save_review|def with_outcomes in /Users/manta/source/repos/manta/squadron/src"
  - "grep read_saved_review|with_outcomes in /Users/manta/source/repos/manta/squadron"
  - "grep ^def |^class  in /Users/manta/source/repos/manta/squadron/src/squadron/review/read_record.py"
  - "grep read_saved_review|with_outcomes|read_review\\b|review_tools in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md"
  - "grep read_saved_review|with_outcomes in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_review_floor.py"
  - "grep @review_app\\.command|typer\\.Option\\(\\s*$|^\\s+\"--[a-z-]+\",?$|isdigit|int\\(|--commit|--files|--diff|--dry-run|--drop|--from|missing_parameter|_run_review_command\\(|gate_task_files|_gate_task_parts\\(|CliPersist\\(|_exit_on\\(|STRAY_PARAM in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep NOT_FOUND|status=404|404|HostRequestRejectedError\\(|PullRequestNotFoundError\\(|HostCommandTimeoutError\\(|ProcessTimedOutError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep kind|KIND in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - "grep resolve_and_fetch_pull_request|resolve_locator|resolve_pull_request_target|fetch_pull_request in /Users/manta/source/repos/manta/squadron/tests"
  - "grep apply_prune\\(|plan_prune\\(|wait_for_run\\(|run_outcome\\(|list_run_summaries\\(|run_log_path|remove_stray|_save_and_report|resolve_reviewer|_exit_on\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep StartFailureKind|check_credentials|cli/background/start\\.py|test_start_hook|test_messages|test_start\\.py|Task 15\\.[23]|15\\.2 |15\\.3 |\\*\\*15\\.|start_unconfirmed in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/482-tasks.background-runs.md"
  - "list_files tests/**/{test_review_profile_parity,test_review_command_recipe,test_save_target,test_review_profile}.py in /Users/manta/source/repos/manta/squadron"
  - "grep timeout|TIMEOUT.*=\\s*\\d+ in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep Unreleased|^## \\[ in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep 20 seconds|20s|start.*bound|35 seconds|bound.*20 in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/482-tasks.background-runs.md"
  - "grep add_column|Table\\(|def render_|\"Target\"|\"At\"|\"Pipeline\"|\"Status\"|Panel\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/run_views.py"
  - "grep language|load_review_rules|_resolve_pr_rules_content|discussion|worktree|detect|resolve_reviewer|resolve_review_model|_resolve_model_and_profile|check_profile|changed_files in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep TargetKind\\(|targetKind|rglob|user_reviews_root\\(\\)|reviews/\\*|glob\\(\"\\*\\.md\"\\) in /Users/manta/source/repos/manta/squadron/src"
  - "grep TargetKind|user_reviews_root|targetKind in /Users/manta/source/repos/manta/squadron/tests"
  - "grep credential|Credential in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks/482-tasks.background-runs.md"
  - "grep credential|check_credentials in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep _resolve_save_outcome\\(|ArchTarget\\(|SliceTarget\\(|target=slice_info|target=arch|persist = CliPersist in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def checkout_root|def run_background|def start_worker|def lock_exclusive_within|class StartFailure|def run_start|def listing_document|class ReviewJob|class BackgroundReview|def read_saved_review in /Users/manta/source/repos/manta/squadron/src"
sectionsInDocument: 27
sectionsCovered: 27
effort: xhigh
turns: 78
promptTokens: 9445979
cachedTokens: 9104222
cacheWriteTokens: 341671
completionTokens: 214077
durationSeconds: 852.6
costUsd: 1.206727
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: precondition
    summary: "The projectState says slices 480–483 are built; this checkout has none of their code"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:9-11"
  - id: F002
    severity: concern
    category: existing-tests
    summary: "Tasks 6.4 and 6.5 contradict each other on the `unusable_alias_reason` test"
    location: "tests/recipes/test_model_ref.py:326-328"
  - id: F003
    severity: concern
    category: error-handling
    summary: "Task 6 gives the judge and `_classify_or_exit()` two different kinds, and does not say how callers catch the raise"
    location: "src/squadron/cli/commands/review.py:825"
  - id: F004
    severity: concern
    category: spec-gap
    summary: "Unnamed reviews (D5) are assigned to slice only; tasks, arch and code never reach a file"
    location: "src/squadron/cli/commands/review.py:1604-1606"
  - id: F005
    severity: concern
    category: under-specified
    summary: "The code-host error mapping is not enumerated, so Task 7.4's test cannot be written from it"
    location: "src/squadron/codehost/errors.py:24"
  - id: F006
    severity: concern
    category: missing-requirement
    summary: "The untrusted-text marking and the review document's values are not planned"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:101-103"
  - id: F007
    severity: concern
    category: test-coverage
    summary: "Task 23.2 does not test the 45-second bound, nor the 483 parity, decoy and schema tests for `start_review`"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:365-370"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "The design's \"each other refused option\" test case is not covered for `sq review pr`"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:315-319"
  - id: F009
    severity: concern
    category: commit-cadence
    summary: "Commit markers sit after all 26 tasks"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:69-405"
  - id: F010
    severity: concern
    category: task-size
    summary: "Tasks 15 and 19 are too large"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:257-281"
  - id: F011
    severity: concern
    category: clarity
    summary: "Task 26.4 does not say which two documents"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:403"
  - id: F012
    severity: note
    category: dependency-naming
    summary: "Several 481–483 names are used without a name or a path"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:62"
  - id: F013
    severity: note
    category: design-sync
    summary: "Task 2 makes a decision that is in neither the design nor the \"Decided here\" list"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:81"
  - id: F014
    severity: note
    category: design-sync
    summary: "Task 18.2 widens D3's `git_missing` row without changing the design"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:300"
  - id: F015
    severity: note
    category: error-handling
    summary: "Task 6.2 maps every `DiffSpecError` to `invalid_parameter`, but one subclass is not a bad spec"
    location: "src/squadron/review/git_utils.py:185-191"
  - id: F016
    severity: note
    category: foreground-unchanged
    summary: "Task 15.5 changes a warning shared with the foreground"
    location: "src/squadron/cli/commands/review.py:638-651"
  - id: F017
    severity: note
    category: ci-accuracy
    summary: "Task 22.3 says the `hermetic` job runs the whole suite; it deselects three markers"
    location: "scripts/test-hostile-env:108"
  - id: F018
    severity: note
    category: test-runtime
    summary: "The load test for five types and three failure modes may add several minutes to CI"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:352-354"
  - id: F019
    severity: note
    category: error-handling
    summary: "A write failure in `create()` after `go` has no mapped kind"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:267"
  - id: F020
    severity: note
    category: timing
    summary: "The 15-second host budget and the 20-second `ready` bound leave about 5 seconds for the worker's own start"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:311-313"
  - id: F021
    severity: note
    category: spec-gap
    summary: "Task 19.2 does not mention the rules reload after the fetch"
    location: "src/squadron/cli/commands/review_pr.py:386-388"
  - id: F022
    severity: note
    category: test-coverage
    summary: "The `unknown_status` outcome of D7 is not tested"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:105-109"
  - id: F023
    severity: note
    category: signature
    summary: "`mark_started(start, reviewer)` is called without a reviewer in Task 16.1"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:264"
  - id: F024
    severity: note
    category: clarity
    summary: "Task 5.4 reads \"`--yes` with a failed review: it stays\" as absolute"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:138"
  - id: F025
    severity: note
    category: clarity
    summary: "Task 24.1 reads as if `list_runs` now shells out to `sq`; 483 builds it in-process"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:376"
  - id: F026
    severity: pass
    category: existing-names
    summary: "Names from 481–483 resolve in their task files"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:37"
  - id: F027
    severity: pass
    category: test-with
    summary: "Every implementation task has its tests inside it"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:65"
  - id: F028
    severity: pass
    category: ci-gating
    summary: "The load test is gated by CI"
    location: ".github/workflows/ci.yml:38"
  - id: F029
    severity: pass
    category: sequencing
    summary: "Dependencies and sequencing hold"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:38"
  - id: F030
    severity: pass
    category: process
    summary: "No step is left to a person, and no task merges or pushes the slice or target branch"
    location: "project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md:396-405"
---

# Review: tasks — slice 484

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The projectState says slices 480–483 are built; this checkout has none of their code

Lines 9–11 say 480–483 "are built before this slice". In this checkout they are not. There is no `src/squadron/cli/background/` and no `mcp_server/`. `start_worker`, `StartFailure`, `run_start`, `lock_exclusive_within`, `checkout_root`, `ReviewJob` and `BackgroundReview` do not exist under `src/`. `run_outcome()` (src/squadron/pipeline/run_outcome.py:59) has no `runs_dir` argument, which 481 adds. Line 37 ("Needs slices 480 to 483 built") is the right precondition, but the projectState line says otherwise. Correct it to "not yet built" so that Task 1 is not started against a checkout that lacks 481–483.

### [CONCERN] Tasks 6.4 and 6.5 contradict each other on the `unusable_alias_reason` test

Task 6.4 (line 156) makes the missing-key check at the end of `unusable_alias_reason()` raise `MissingKeyError`. The test at lines 326–328 asserts that the function returns the message string for an unset key. Task 6.5 (line 158) says `test_model_ref.py` "pass[es] with what they assert unchanged". Both cannot hold. Design D3 (lines 231–232) is the named decision that reverses this behavior, so the assertion may change. The file's own rule (line 53) then requires the test to be noted under the task, and 6.5 does not note it. Decide whether the function raises (and note the test change) or whether the raise sits in a separate check that leaves the return value alone.

### [CONCERN] Task 6 gives the judge and `_classify_or_exit()` two different kinds, and does not say how callers catch the raise

Task 6.2 (line 154) makes `_classify_or_exit()` `classification_failed`. Task 6.4 (line 156) makes it and the judge `missing_credential`. `_classify_or_exit()` catches every `ReviewModelError` at review.py:825, so a `MissingKeyError` subclass gets `classification_failed` unless that handler branches on the type. Task 6.3 (line 155) gives `check_judge_options()` `invalid_parameter` for all its refusals. But review_pr_judge.py:77–79 takes the key reason as a string from `unusable_alias_reason()` and passes it to `refuse()`, so a raise there reaches no handler. `_refuse_verifiers()` (model_ref.py:191–193) has the same string-loop shape. Give one kind for the key check and say how each caller catches it.

### [CONCERN] Unnamed reviews (D5) are assigned to slice only; tasks, arch and code never reach a file

Task 15.5 (line 270) says the save step uses `UnnamedTarget` and `unnamed_reviews_dir()` "without a slice", for `slice` only. `review_tasks` (review.py:1384–1385), `review_arch` (1236–1238, `target=arch_index`) and `review_code` (1604–1606) pass `slice_info` or `arch_index`, which is None for a path or a diff. `_resolve_save_outcome` then returns `NOT_PERSISTABLE` (review.py:430), and nothing is saved. Tasks 17.2 (line 293, "a path gives an unnamed file") and 18.3 (line 302, two `--diff main` reviews each with a file) test this, but no task implements it for these three commands. Task 16 names no target for a tasks file given by path, although D4 (lines 254–255) says Context Forge matches it to a slice. Name the save target and the target rule for each command.

### [CONCERN] The code-host error mapping is not enumerated, so Task 7.4's test cannot be written from it

`codehost/errors.py` has 25 `CodeHostError` subclasses. D3 (lines 222–227) names four of them, then says "the errors that say which pull request or remote was not found or is ambiguous are `target_not_found`". That phrase covers at least seven classes: `PullRequestNotFoundError`, `NoOpenPullRequestForBranchError`, `AmbiguousBranchPullRequestsError`, `ForeignRepositoryError`, `NoHostRemoteError`, `AmbiguousHostRemoteError` and `TargetUnresolvableError`. Task 7.3 (line 167) says "from one table (D3)", and Task 7.4 (line 170) requires that "every subclass … has the kind D3 gives it". No table of the 25 classes exists in either place, so the test has no expected value per class. D3's "The message keeps the error's hint" (line 227) is in no task. Put the class-to-kind table in Task 7.3 and the hint requirement in its test.

### [CONCERN] The untrusted-text marking and the review document's values are not planned

D7 (design line 340) sets `untrusted_text` to `["failure.message"]` for a review's document, and D8 (lines 350–351) gives a review's listing entry an empty `untrusted_text`. The design's Special Considerations (lines 685–686) give the reason: `failure.message` can quote the model's or the PR's text. Task 3.2 (lines 101–103) says only that a review has "every key of a run's". Task 4.1 (lines 115–117) does not mention `untrusted_text`, and neither 3.4 nor 4.3 tests it. Also unplanned: D7's null values (`pipeline`, `checkpoint`, `resume_options`), the contents of the `review` object (type, target, model, post), and the shape of `not_found` and `unreadable` documents, which "has neither this nor review" (design line 336). Add these to Task 3.2 and test them in 3.4.

### [CONCERN] Task 23.2 does not test the 45-second bound, nor the 483 parity, decoy and schema tests for `start_review`

The design's Technical Requirements say `start_review` "answers within the 45 seconds of 483" (design line 491) and that 483's parity, decoy-directory and schema tests "cover `start_review`" (line 492). Task 22.1 (line 352) tests only the CLI's 35-second start bound. Task 23.2 tests receipts, arguments, `post` and `target`, but neither the timing nor the extension of 483's tests. `run_start()` likely inherits the 45-second bound (483 task 18.2), but nothing checks it for this tool. Add a timing test to 23.2, and name the 483 tests that gain `start_review`.

### [CONCERN] The design's "each other refused option" test case is not covered for `sq review pr`

The design's Test Cases (line 604) list "each other refused option: `invalid_parameter`, and no worker." Task 15.6 (line 271) covers the refused options of `sq review slice` only. `--from`, `--drop` and `--dry-run` (D3, line 237) exist on `sq review pr` (src/squadron/cli/commands/review_pr.py:292–307), and no task lists tests for them. Task 19.3 lists the pr failures but not these three. Add them to 19.3.

### [CONCERN] Commit markers sit after all 26 tasks

Every task ends with a `**Commit**:` line, so the markers do nothing that "no markers" would not do. They belong at working, tested points. For this slice those are: after Task 5 (every read and prune path for reviews, with foreground unchanged), after Task 12 (the refactors and the job are in and tested), after Task 15 (one background command end to end), after Task 19 (all five types), after Task 21 (failed-start table), after Task 24 (MCP), and after Task 26. Remove the others.

### [CONCERN] Tasks 15 and 19 are too large

Task 15 carries the launcher, the decorator, `ReviewStart`, the `_run_review_command` wiring, the `review_slice` option and `UnnamedTarget`, plus eight test groups with real processes (15.8). Task 19 (lines 309–326) carries the pr start order, the 15-second limit, the post and judge ends, and about fifteen real-process cases. Split Task 15 into (a) the launcher, decorator and `ReviewStart` with 15.6–15.7 and (b) the slice wiring with the real-process tests of 15.8. Split Task 19 into (a) the start checks and their tests in 19.3 and (b) the fetch, post and judge ends in 19.2 and 19.4.

### [CONCERN] Task 26.4 does not say which two documents

"it names the key `review` in both documents" has no antecedent in the file. The design says Amoeba sees the key "in the outcome document and in each listing entry" (lines 461–462), which is the likely reading. A junior agent cannot be sure, so the success criterion is unclear. Name the two documents.

### [NOTE] Several 481–483 names are used without a name or a path

Task 1.1 (line 62) says "the constant that 481 uses for `kind`", and 481's task file says only "from one constant". Task 4.1 (line 117) says "the project filter" without naming it, and `sq runs list` has no `--project` in this checkout (src/squadron/cli/commands/runs.py:42–53). Task 10.4 (line 197) uses `read_saved_review()`, which 483 creates (task 8.1), but the Context Summary's list of names (line 37) omits it.

### [NOTE] Task 2 makes a decision that is in neither the design nor the "Decided here" list

Task 2.2 (line 81) says a record without a project root counts with its working directory. D4 does not say this, and the list at lines 40–51 leaves it out. It matters for reviews run outside a git checkout. Record it in D4 and in the list.

### [NOTE] Task 18.2 widens D3's `git_missing` row without changing the design

D3's table (design line 216) gives `git_missing` for a pr review or a code review of a diff. Task 18.2 (line 300) also gives it for a slice number and for `--commit`. The slice-number path does use git (review.py:1531–1537), so the task is right, but the design should say so.

### [NOTE] Task 6.2 maps every `DiffSpecError` to `invalid_parameter`, but one subclass is not a bad spec

Task 6.2 (line 151) maps every `DiffSpecError` to `invalid_parameter`. `NotAGitRepositoryError` is documented as "nothing about the spec is at fault" (git_utils.py:185–191). Background is covered by `check_git()` before the first git call, so this matters only for a directory that is not a repository. Say so in 6.2.

### [NOTE] Task 15.5 changes a warning shared with the foreground

`_slice_for_path()` is called by foreground reviews too. Task 15.5 (line 270) says its warning "then says that the review is saved without a name", and does not say the text stays the same without a hook. Design D5 and the excluded list (line 58) require the foreground output to stay the same. Make the warning conditional on the hook.

### [NOTE] Task 22.3 says the `hermetic` job runs the whole suite; it deselects three markers

The hermetic job runs `pytest -m "not host_cf and not real_history and not live_docker"`. The `test` job runs everything except `live_docker` (pyproject.toml:99). The load test runs in the `test` job, so the gate holds. Only "whole suite" for `hermetic` is inaccurate.

### [NOTE] The load test for five types and three failure modes may add several minutes to CI

Task 22.1 (line 352) runs each of five types in up to three failure modes, each up to 35 seconds, with "the real constants". The `test` job runs on Python 3.12 and 3.13 (.github/workflows/ci.yml:15), so the cost is paid twice per push. Accept it, or mark the test so it can be run separately.

### [NOTE] A write failure in `create()` after `go` has no mapped kind

Task 15.3 (line 267) maps `ReviewRunningError` and a held lock. An `OSError` from the write inside `create()` after `go` is not mapped. The decorator re-raises before a job exists (Task 15.2, line 263), so the launcher gets whatever 482 reports for a worker that dies after `go`. This is not normal use, but the file should say which kind it is.

### [NOTE] The 15-second host budget and the 20-second `ready` bound leave about 5 seconds for the worker's own start

Task 19.1 (line 312) limits host calls to 15 seconds before `ready`. 482 gives 20 seconds to `ready` (482 task 11.1, line 222). Interpreter start, imports, rules and the recipe search must fit in the remaining 5 seconds, and nothing measures that. A slow machine can then fail with `start_timeout`. The test in 19.3 checks only that the constant is below the bound.

### [NOTE] Task 19.2 does not mention the rules reload after the fetch

D2 (design lines 184–186) says the rules are loaded "again after the fetch to add the language rules, as today". `_resolve_pr_rules_content(..., changed_paths)` does that at review_pr.py:386. Task 19.2 keeps the code after the start, so the step survives only if nothing after the fetch is moved. Say so.

### [NOTE] The `unknown_status` outcome of D7 is not tested

D7 (design line 330) lists `unknown_status` as a review outcome with exit code 7. Task 3.4 does not test it. Add it to 3.4, or say it cannot happen for a review.

### [NOTE] `mark_started(start, reviewer)` is called without a reviewer in Task 16.1

Task 15.3 defines `mark_started(start, reviewer)`. Task 16.1 (line 285) says the merge-step gate calls it "without a reviewer". Make `reviewer` optional, and say what step 1 (`check_profile()`) does when there is none.

### [NOTE] Task 5.4 reads "`--yes` with a failed review: it stays" as absolute

It holds only without `--kind review`, and the next bullet covers `--kind review`. Add "without `--kind review`".

### [NOTE] Task 24.1 reads as if `list_runs` now shells out to `sq`; 483 builds it in-process

Task 24.1 says "`list_runs` is now `sq runs list --kind all --json`". 483 task 13.1 builds the tool in-process from `list_run_summaries()` and `listing_document()`. The output must match `--kind all`, but the file should say whether the mechanism changes.

### [PASS] Names from 481–483 resolve in their task files

I checked the Context Summary's names against the 481, 482 and 483 task files. `start_worker`, `StartHook`, `StartFailure`, `StartFailureKind` (482 task 7.1), `check_credentials` (482 task 13.2), `run_log.py`, `remove_stray_logs(runs_dir, has_record)`, `run_sq()`, `checkout_root` (481 task 15.1), `lock_exclusive_within` (483 task 4.1), `run_start`, `ToolSpec`, `capabilities.toml` and `review-work` all exist there. Where a name lives in a different module from the one the design implies, the task file does not give the path, which is acceptable.

### [PASS] Every implementation task has its tests inside it

Tasks 1–19 each end with their own tests (1.4 at line 65, 2.4 at 87, 3.4 at 105, and so on). Tasks 20 and 21 are test-only and come after the implementations they test. Task 22 is the load test, after 21.

### [PASS] The load test is gated by CI

The `test` job runs `uv run pytest` (ci.yml:38), and `pyproject.toml:97` sets `testpaths = ["tests"]`. `tests/load/test_background_review.py` therefore runs and gates CI with no new step. Task 22.3 (line 354) says so, and it is correct.

### [PASS] Dependencies and sequencing hold

The order is: 1 before 2; 2 before 3–5; 6–12 before the commands in 15–19; 13 before 15; 23 after 15–19 and after 3–5; 24 after 23. The merge-step gate in Task 16 uses the `CliPersist` change of Task 12.2. I found no cycle.

### [PASS] No step is left to a person, and no task merges or pushes the slice or target branch

Task 26 and the walkthrough (design lines 510–597) are the agent's own work. That includes the throwaway push and draft PR of walkthrough step 5, which the rules allow. No task merges to `main` or to the slice branch.

### Run Digest

- Response length: 28612 chars
- Response is newline-free: no
- Tool calls made: 77
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 78
- Tokens — prompt / cached / cache write / completion / reasoning: 9445979 / 9104222 / 341671 / 214077 / not computed
- Duration: 852.6 s
- Cost: $1.21 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 30
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 30
- Finding-shaped matches — surviving validation: 30
