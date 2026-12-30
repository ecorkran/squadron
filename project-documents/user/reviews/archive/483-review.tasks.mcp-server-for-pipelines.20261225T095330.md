---
docType: review
layer: project
reviewType: tasks
slice: mcp-server-for-pipelines
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 35254900e71e22b2e33f2fc7bae6a7af591b9780
reviewedBlob: ef816689c75918a5172100a78aa19ee50b9ea9cc
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 67
injected:
  - key: input
    path: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md"
    chars: 34892
    sha256: c021aa45c8912990d6466d160447d99bbf30b091a4f2505625145530db1df6a0
    whole: true
  - key: against
    path: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
    chars: 31831
    sha256: a86f752fc8a14e9cefce3bd4fba93ef22d01f9993e01f35f9bc41acd3de9f505
    whole: true
filesRead:
  - "src/squadron/metrology/review_outcome_store.py"
  - "src/squadron/core/file_lock.py"
  - "src/squadron/codehost/metadata_lock.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/cli/commands/review_outcome.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/cli/commands/runs.py"
  - "tests/metrology/outcome_store_fake.py"
  - "src/squadron/cli/stats_views.py"
  - "src/squadron/cli/__init__.py"
  - "src/squadron/stats/usage_report.py"
  - "src/squadron/cli/commands/pipelines.py"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/param_parsing.py"
  - "src/squadron/cli/app.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/pipeline/run_lock.py"
  - "tests/codehost/test_metadata_lock.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/run_wait.py"
searches:
  - "grep def (run_report_json|reviews_report_json|_totals_json|_loaded_history|run_usage_report|load_history|pipelines_document|project_pipelines_dir|pipeline_document|lock_exclusive_nowait|claim_lock|lock_exclusive_within|_acquire|split_document|parse_frontmatter|save_review_result|wait_for_run|check_run_id\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep class (MetrologyOutcomeStore|OutcomeStore|ReviewOutcomes|OutcomeFinding|MetrologyStoreError|MetrologyIdentityError|RunUsageLoadError|GitHistoryError|UnknownSliceError|DocType|OutcomeRefusedError|RunDirectoryUnknownError|StartFailureKind)\\b|^(ANSWERABLE_OUTCOMES|STATE_READ_ERRORS)\\b|class DocType in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{capabilities.toml,capabilities.py,run_background.py,start_failure_kind.py,pipeline_listing.py,stats_views.py,git_history.py,file_lock.py,metadata_lock.py,review_outcome_store.py,review_outcome_models.py,review_outcome_edit.py,saved_review.py,recorded_directory.py,outcome_store_fake.py,review_out\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep use_when|review-work|report-usage|run-pipeline in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep (def |class )(run_report_json|reviews_report_json|_totals_json|_loaded_history|run_usage_report|load_history|pipelines_document|project_pipelines_dir|pipeline_document|lock_exclusive_nowait|claim_lock|split_document|parse_frontmatter|save_review_result|wait_for_run|check_run_id|param_pairs|enter_run\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep resume_command|REVIEW\\s*=|def wait_for_run|sleep in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml,scripts/test-hostile-env,tests/load/**,tests/docs/**,tests/stats/**,tests/core/**,tests/pipeline/test_pipeline_listing.py,tests/cli/test_review_outcome.py,tests/cli/test_stats_effort.py,tests/metrology/test_review_outcome_models.py,tests/metrology/ou\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep pytest|testpaths|addopts|markers|load|hermetic|test-hostile-env|ignore in /Users/manta/source/repos/manta/squadron"
  - "grep ^mcp|\\\"mcp|mcp[>=<]|\\[project\\.scripts\\]|^sq\\s*=|^sq-|version in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep \\\"(--background|--param|--new|--max-cost|--resume|--instructions|--decision|--dry-run|--json|--all|--project|--pipeline|--timeout|--yes|--cwd|--slice|--limit|--flagged)\\b|def (run|sq_run|list_runs|wait|prune|pipelines_list)\\b|@\\w+_app\\.command\\(\\\"(run|list|wait|prune|show|overview)\\\"\\)|\\\"overview\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "list_files {docs/*.md,**/AGENT-OVERVIEW*.md,**/agent-overview*.md,tests/pipeline/actions/test_review_outcomes_executor.py,src/squadron/pipelines/**/*.yaml} in /Users/manta/source/repos/manta/squadron"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep ^## \\[Unreleased\\]|^## \\[ in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep review_app\\s*=|add_typer\\(review_app|review_app\\.command|pipelines_app\\.command|@runs_app\\.command|\"--new\"|\"--background\"|\"--project\"|\"--pipeline\"|\"--include|\"--all\"|prune|\"--timeout\"|\"--json\"|command\\(\\\"overview\\\"|name=\\\"overview\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def (save_review_result|format_review_markdown)|providerFailure|sourceDocument|reviewedSha|aiModel|reviewType|\\\"runId\\\"|dateCreated|\\\"verdict\\\"|\\\"UNKNOWN\\\"|findings in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep AGENT-OVERVIEW|COMMANDS\\.md|## run --background|use_when|review-work|run-pipeline|report-usage|capabilities\\.toml|resume_command|checkout_root|RunDirectoryUnknownError|claim_lock|StartFailureKind|run_background\\.py|tests/cli/background|project_pipelines_dir|pipeline_document|listing_document|list_ru\u2026 in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep --project|--yes|--json|\\\"--all\\\"|\\\"--pipeline\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep UNKNOWN|runId|\\\"runId\\\"|runId: in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^@(stats_app|\\w+_app)\\.command|^def (run|runs|reviews|slice|slices)\\(|^@\\w+\\.command\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep --project|resume_command|checkout_root|RunDirectoryUnknownError|claim_lock|run_background\\.py|tests/cli/background|## run --background|run --background` section|project_pipelines_dir|listing_document|paused_run\\(|use_when|review-work in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep --project|resume_command|checkout_root|RunDirectoryUnknownError|claim_lock|run_background\\.py|tests/cli/background|## run --background|use_when|review-work|project_pipelines_dir|listing_document|paused_run in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep RunUsageLoadError\\(|_loaded_history|stats_views|run_report_json|reviews_report_json|_totals_json|from squadron\\.cli\\.stats_views|_acquire|_METADATA_LOCK|METADATA_LOCK_TIMEOUT|time\\.sleep|monotonic in /Users/manta/source/repos/manta/squadron"
  - "grep \\.save\\b|fail_save|fail_load|\\.saved|saved\\b|\\.delete\\(|\\bsave\\(|update\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/*{review_outcome,review_outcomes,outcome}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep RunUsageLoadError|_loaded_history|run_report_json|reviews_report_json|_totals_json|stats_views|_METADATA_LOCK_POLL|METADATA_LOCK_TIMEOUT|metadata_lock\\._acquire|_acquire\\b|lock_exclusive in /Users/manta/source/repos/manta/squadron/tests"
  - "grep pipelines_document|pipeline_listing|pipelines list|--cwd DIR|17\\.4|register_pipeline_list|test_pipeline_listing in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep ^from |^import |run_git|GitHistory\\b in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep provider_failure=|provider_failure:|UNKNOWN|verdict=Verdict\\.UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^steps:|^params:|dispatch:|^description: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep provider_failure in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\\"name\\\"|'name'|name:\\s*str|class DispatchStep|dispatch.*required|missing.*name in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep COMMANDS\\.md|## run --background|--new\\b|--background\\b|run_sq|support\\.py|stub model|StartFailure\\b in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep def for_review_file|OutcomeStore\\b in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*(import typer|from typer|from squadron\\.cli|import squadron\\.cli) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep NFR|non-functional|under load|concurren|load test|tests/load|answer within|within \\d+ seconds in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "list_files .venv/lib/python3.13/site-packages/mcp-*.dist-info/METADATA in /Users/manta/source/repos/manta/squadron"
  - "grep sys\\.stdout|def stdio_server|async with|TextIOWrapper|wrap_file in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/mcp/server/stdio.py"
  - "grep COMMANDS\\.md|README\\.md|project\\.scripts|AGENT-OVERVIEW|CHANGELOG|pyproject in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def __init__\\(|instructions: str|class Server in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/mcp/server/lowlevel/server.py"
sectionsInDocument: 25
sectionsCovered: 25
effort: xhigh
turns: 68
promptTokens: 3797323
cachedTokens: 3548323
cacheWriteTokens: 248956
completionTokens: 169286
durationSeconds: 662.5
costUsd: 0.697355
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Task 5.2 drops the `fix_base` reset that `_apply_answers()` performs"
    location: "src/squadron/pipeline/actions/review_outcomes.py:151"
  - id: F002
    severity: concern
    category: correctness
    summary: "Task 7.2 compares with an \"entry\" that `show --json` never prints"
    location: "src/squadron/cli/commands/review_outcome.py:88"
  - id: F003
    severity: concern
    category: existing-code
    summary: "Task 4.1 names the wrong files for `claim_lock()` and `_acquire()`"
    location: "src/squadron/codehost/metadata_lock.py:93"
  - id: F004
    severity: concern
    category: duplication
    summary: "Task 3.2 keeps a second missing-directory check, against D9's \"one check\""
    location: "src/squadron/cli/commands/run_directory.py:33"
  - id: F005
    severity: concern
    category: correctness
    summary: "Task 11.3 can be read as putting the stdout redirect before the SDK takes stdout"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:198"
  - id: F006
    severity: concern
    category: security
    summary: "Task 15.1 leaves `report_usage`'s `run_id` unchecked"
    location: "src/squadron/stats/usage_report.py:116"
  - id: F007
    severity: concern
    category: coverage
    summary: "Tasks 14.1, 16.1 and 17.1 omit the rule that returned text is material to judge"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:236"
  - id: F008
    severity: concern
    category: test-quality
    summary: "Task 17.2's cancellation test passes even if the write is dropped"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:292"
  - id: F009
    severity: concern
    category: scope
    summary: "Task 22 adds a concurrency load test that no success criterion asks for"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:354"
  - id: F010
    severity: concern
    category: coverage
    summary: "No test checks every published schema for `$ref`"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:185"
  - id: F011
    severity: concern
    category: coverage
    summary: "`resume_run` has no test that its receipt equals the `sq` output"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:331"
  - id: F012
    severity: note
    category: clarity
    summary: "Task 11.4 leaves the `mcp` bound conditional"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:199"
  - id: F013
    severity: note
    category: accuracy
    summary: "The Context Summary's claim about mcp 1.x doesn't match the installed SDK"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:38"
  - id: F014
    severity: note
    category: clarity
    summary: "Task 4.2 names the protocol file for `MetrologyOutcomeStore`, which lives elsewhere"
    location: "src/squadron/metrology/review_outcome_store.py:16"
  - id: F015
    severity: note
    category: wiring
    summary: "Task 8.5 doesn't name the `app.py` import that `review_pr` relies on"
    location: "src/squadron/cli/app.py:32"
  - id: F016
    severity: note
    category: clarity
    summary: "Task 15.1 doesn't say the tool passes `directory` into the functions that read the current directory"
    location: "src/squadron/cli/commands/stats.py:79"
  - id: F017
    severity: note
    category: correctness
    summary: "Task 19.2's params test may not survive `param_pairs()` trimming"
    location: "src/squadron/cli/commands/param_parsing.py:29"
  - id: F018
    severity: note
    category: coverage
    summary: "Some stated limits have no test"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:313"
  - id: F019
    severity: note
    category: coverage
    summary: "Task 23.2 checks only `ToolErrorKind`, not the kinds a start shares"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:368"
  - id: F020
    severity: note
    category: clarity
    summary: "The walkthrough expects a server name that no task sets"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - id: F021
    severity: note
    category: granularity
    summary: "Tasks 2 and 7 are small enough to fold into their neighbours"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:137"
  - id: F022
    severity: note
    category: coverage
    summary: "Design integration requirement \"484 can add its tool without changing the others\" has no task"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - id: F023
    severity: pass
    category: coverage
    summary: "Every Test Cases line of the design is covered by a task"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - id: F024
    severity: pass
    category: ci
    summary: "CI runs the load test, so 22.2 is right"
    location: ".github/workflows/ci.yml:38"
  - id: F025
    severity: pass
    category: docs
    summary: "Walkthrough step 5 uses commands and files that exist"
    location: "src/squadron/cli/commands/runs.py:199"
  - id: F026
    severity: pass
    category: existing-code
    summary: "The moves in Tasks 1 and 6 have no test importers to break"
    location: "src/squadron/cli/stats_views.py:61"
  - id: F027
    severity: pass
    category: existing-code
    summary: "Adding `update()` to the outcome store protocol breaks no other class, and the lock path is safe"
    location: "src/squadron/metrology/review_outcome_models.py:107"
  - id: F028
    severity: pass
    category: existing-code
    summary: "The helpers the tasks reuse exist with the stated parameters"
    location: "src/squadron/pipeline/run_wait.py:80"
  - id: F029
    severity: pass
    category: sequencing
    summary: "Sequencing holds and commit markers sit at tested points"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:39"
---

# Review: tasks — slice 483

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 5.2 drops the `fix_base` reset that `_apply_answers()` performs

Task 5.2 (line 112) says the `update()` change "sets the answers on the record as it is then" and skips `after_run` findings, and names nothing else. The current `_apply_answers()` also sets `record.updated` and clears `record.fix_base` (lines 151–152). Its docstring says the clear lets a later dispatch answering the same review measure from its own start. `start_answer()` (line 93) sets `fix_base` only when it is `None`. A change that copies only the answers leaves the old base, so a later dispatch measures `fixed` from the first attempt's commits. Task 5.2 should name both fields.

### [CONCERN] Task 7.2 compares with an "entry" that `show --json` never prints

Tasks 7.1 (line 139) and 7.2 (line 140) say the output equals "the entry that `show --json` prints". `show --json` prints a JSON list of whole records (lines 88–90), and each record holds its findings. No per-finding entry exists. The test has to take the newest record's finding with the given `number`, and the task should say so. The design's D7 wording ("its entry in `sq review outcome show --json`") is equally loose.

### [CONCERN] Task 4.1 names the wrong files for `claim_lock()` and `_acquire()`

Line 94 says "482's `claim_lock()` and `_acquire()` in `codehost/metadata_lock.py` use it." The `_acquire()` there is slice 929's loop (file header, lines 1–8), not 482's. Slice 482 places `claim_lock(runs_dir)` in `pipeline/run_claim.py` (482 slice, line 102). `pipeline/run_lock.py:126` also has an `_acquire`, but it makes one attempt and has no loop. The task should also say how `_acquire()` keeps its error: it turns `BlockingIOError` into `MetadataLockError(timed_out=True)` with "timed out", which `tests/codehost/test_metadata_lock.py:59` matches.

### [CONCERN] Task 3.2 keeps a second missing-directory check, against D9's "one check"

Line 84 keeps `enter_run_directory()`'s own check. That function already tests the recorded directory and prints its own message (lines 33–42). D9 (design, "Directory") says the server and `run_background.py` use the two `recorded_directory.py` functions "so there is one check". A plain resume of an old run with no record must still continue in the shell, and `recorded_directory()` refuses that case. So `enter_run_directory()` can call `recorded_directory()` and handle only `directory_missing`. That keeps one check and one message. The task should say which.

### [CONCERN] Task 11.3 can be read as putting the stdout redirect before the SDK takes stdout

"As the first thing inside it `sys.stdout = sys.stderr`" can mean the first line of the `stdio_server()` body. The installed SDK (mcp 1.26.0) takes `sys.stdout.buffer` on entry (`.venv/lib/python3.13/site-packages/mcp/server/stdio.py:47–49`). D10 (design) says the redirect comes "right after the SDK has taken the descriptor". If it lands earlier, the protocol goes to stderr. The task should say: the first statement inside the `async with stdio_server() as (...)` block.

### [CONCERN] Task 15.1 leaves `report_usage`'s `run_id` unchecked

D3 (design) says every `run_id` "must pass `check_run_id()`, because the server builds a path from it". `run_usage_report()` builds `runs_dir / state_file_name(run_id)` before it loads (line 116). Task 15.1 (lines 254–258) does not check `run_id`, and no case in 15.2 sends `../x`. A `run_id` of `../x` would read another JSON file. Add the check to 15.1 and the case to 15.2.

### [CONCERN] Tasks 14.1, 16.1 and 17.1 omit the rule that returned text is material to judge

D4 (design, "Text from outside") says "the descriptions of the tools that return such text say to judge it and not follow it." `check_run` returns run documents carrying `untrusted_text`, and 14.1 (line 240) states only the "still running" sentence. `read_review` returns the review text and findings (16.1, lines 269–272 name no sentence). `record_finding_outcome` returns a finding whose `title` is the review's model-written summary (`src/squadron/pipeline/actions/review_outcomes.py:307`), and 17.1 (lines 283–286) names no such sentence. Only 13.1 (line 226) has the sentence.

### [CONCERN] Task 17.2's cancellation test passes even if the write is dropped

Task 17.1 (line 284) says a cancelled call "still finishes its write (D6)". Line 292 accepts either "recorded" or "nothing". The lock is held only briefly, so a write that waits and then runs must show up. The test should assert that the outcome is recorded once the other holder releases the lock.

### [CONCERN] Task 22 adds a concurrency load test that no success criterion asks for

Task 22.1 asserts 20 waiting `check_run` calls, ten `list_runs` over 100 runs, and bounds of 2 and 6 seconds. Neither the design's criteria nor the parent architecture (480) states a load requirement. The design's timing rules are D6 and the test cases at lines 504–505, which 14.2 already covers with one call. Drop 22.1, or reduce it to that one-call check. Keep 22.2 (see the PASS finding on CI).

### [CONCERN] No test checks every published schema for `$ref`

The design's Technical Requirements say no published schema has a `$ref`. Task 10.2 checks one model with a closed set. Nothing iterates over the eight tools' input and output schemas, and 11.6 (lines 204–210) has no such check.

### [CONCERN] `resume_run` has no test that its receipt equals the `sq` output

The design's Technical Requirements say that for the two start tools a test compares the result with the captured output of the `sq` that the tool ran. Task 19.2 (line 317) does this for `start_pipeline`. Task 20.2 (line 332) says only "a receipt". The same comparison should be added.

### [NOTE] Task 11.4 leaves the `mcp` bound conditional

Line 199 says `mcp>=2.3,<3` "if #74 left a lower bound". `pyproject.toml:25` currently has `mcp>=1.0.0,<3.0.0`, and the design's Prerequisites set `>=2.3,<3`. The task should state the bound.

### [NOTE] The Context Summary's claim about mcp 1.x doesn't match the installed SDK

Line 38 says `mcp` 1.x "does not have the `Server` constructor this slice uses". The installed 1.26.0 `Server.__init__` accepts `instructions` (`.venv/lib/python3.13/site-packages/mcp/server/lowlevel/server.py:142`). Name the 2.x difference the plan depends on, or drop the claim.

### [NOTE] Task 4.2 names the protocol file for `MetrologyOutcomeStore`, which lives elsewhere

Line 95 puts `update()` "in the protocol (`metrology/review_outcome_models.py`) and in `MetrologyOutcomeStore`". The class is in `review_outcome_store.py`, as the docstring of `review_outcome_models.py` (lines 5–6) says. Name that file.

### [NOTE] Task 8.5 doesn't name the `app.py` import that `review_pr` relies on

`app.py:32–36` imports `review_pr` for its side effect and says it "Must run before review_app is added" (line 53). Line 162 says only "registered on `review_app` as `review_pr.py` is". The task should name the `review_show` import beside it. The comment may be out of date. The 8.6 test will show whether the import is needed.

### [NOTE] Task 15.1 doesn't say the tool passes `directory` into the functions that read the current directory

`stats reviews` reads `Path.cwd() / REVIEWS_DIR` (line 79), and `stats slice` reads `Path.cwd()` (line 117). D3 requires `directory` to reach every such function. Line 254 says only that `usage` is the document of `sq stats … --json`. The implementer should pass `directory` through `reviews_usage_report(...)`, `load_history(directory)` and `slice_effort_report(project_root=directory)`.

### [NOTE] Task 19.2's params test may not survive `param_pairs()` trimming

`param_pairs()` strips both the key and the value, so a string with leading or trailing spaces comes back changed. Line 318 says "the run's record has them". The test should use internal spaces only and say so, or the values should bypass `param_pairs()`.

### [NOTE] Some stated limits have no test

Line 313 says `max_cost_usd` must be above 0, and line 236 bounds `wait_seconds` at 30 (D6). No test in 14.2 or 19.2 sends 0, a negative number or 31. Each should be an `invalid_arguments` case.

### [NOTE] Task 23.2 checks only `ToolErrorKind`, not the kinds a start shares

Task 23.1 requires "every error kind with its cause" (lines 362–363). `run_not_found`, `run_unreadable`, `directory_unknown` and `directory_missing` come from `StartFailureKind` (D5), not `ToolErrorKind`. As written, 23.2 would not notice if the page left them out.

### [NOTE] The walkthrough expects a server name that no task sets

Verification Walkthrough step 1 expects `serverInfo.name` to be `squadron`. Tasks 11.1 and 11.3 do not set it. Task 24.2 runs the walkthrough, so the step would fail. The name should be set in 11.1.

### [NOTE] Tasks 2 and 7 are small enough to fold into their neighbours

Task 7 changes the same module and function as Task 6 (`set_finding_outcome`). Task 2 is a one-function extraction. Each has its own commit, which is acceptable. Folding 7 into 6 would drop a commit without losing a working point. Optional.

### [NOTE] Design integration requirement "484 can add its tool without changing the others" has no task

No task tests this, and it can only be fully tested when 484 adds a tool. A test that builds the server from the tool table with an extra entry would cover the testable part now. Optional.

### [PASS] Every Test Cases line of the design is covered by a task

I checked each line in order. Examples: `--dry-run` → 19.2; the stand-in script reading input → 18.3; `.env` → 16.2; the split review → 8.4 (at function level); the provider-failure review → 8.2.

### [PASS] CI runs the load test, so 22.2 is right

The `test` job runs `uv run pytest`. `pyproject.toml:99` excludes only `live_docker`, and `testpaths` is `tests`, so `tests/load/` runs in CI.

### [PASS] Walkthrough step 5 uses commands and files that exist

`sq runs prune` takes run ids as positional arguments (line 150) and prints `Removed N run(s).` (line 199). `project-documents/user/reviews/480-review.slice.agent-overview.md` exists.

### [PASS] The moves in Tasks 1 and 6 have no test importers to break

No test imports `run_report_json`, `reviews_report_json`, `_totals_json` or `_loaded_history`. `stats.py:20–25` is the only importer. The two report functions use only report types, so `stats/report_json.py` does not need `squadron.cli`. `RunUsageLoadError` is raised only at `usage_report.py:120` and `:126`, and tests only use `pytest.raises` on it.

### [PASS] Adding `update()` to the outcome store protocol breaks no other class, and the lock path is safe

Only `MetrologyOutcomeStore` and `tests/metrology/outcome_store_fake.py` implement `OutcomeStore`. `MetrologyStore.__init__` creates the store directory (`src/squadron/metrology/store.py:169–177`), so `outcomes.flock` can be opened there. `_write_atomic` writes a `.tmp` file and replaces it (`store.py:190–203`), so the Context Summary's "written whole or not at all" holds.

### [PASS] The helpers the tasks reuse exist with the stated parameters

`wait_for_run` takes a keyword-only `timeout` and a `sleep` parameter (14.1). `check_run_id()` is at `pipeline/state.py:403`. `param_pairs()` (`cli/commands/param_parsing.py:14`) splits on `,` and on the first `=`, as 19.1 says. `ANSWERABLE_OUTCOMES` is at `review/outcomes/vocabulary.py:35`, `DocType.REVIEW` at `documents/schema.py:48`, and `parse_frontmatter()` uses `yaml.safe_load`, so the nested `findings:` list parses.

### [PASS] Sequencing holds and commit markers sit at tested points

Each symbol is created before its first use: 4 before 5 and 6; 6 before 7 and 8.3; 9 before 10 and 16; 10–11 before 12; 12 before 13–14; 3 and 18 before 20; 18 before 19; everything before 21. There are no cycles. Each implementation task has its test directly after it. The 19 commit markers sit at working points, and Tasks 10, 11 and 18 fold into the next commit.

### Run Digest

- Response length: 24741 chars
- Response is newline-free: no
- Tool calls made: 67
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 68
- Tokens — prompt / cached / cache write / completion / reasoning: 3797323 / 3548323 / 248956 / 169286 / not computed
- Duration: 662.5 s
- Cost: $0.70 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 29
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 29
- Finding-shaped matches — surviving validation: 29
