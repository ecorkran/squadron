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
reviewedSha: 44da0a14722b7c8e951058e4da788ad55e45ccd9
reviewedBlob: be07e8a228fa3db92bb3b004b303ba483c47535b
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 87
injected:
  - key: input
    path: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md"
    chars: 37296
    sha256: 1834b7cf33aecc1d79d907ec2dce92f3dcc7efba54791a96e4fa91ef354e3f2b
    whole: true
  - key: against
    path: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
    chars: 31831
    sha256: a86f752fc8a14e9cefce3bd4fba93ef22d01f9993e01f35f9bc41acd3de9f505
    whole: true
filesRead:
  - "project-documents/user/tasks/482-tasks.background-runs.md"
  - "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/stats/usage_report.py"
  - "src/squadron/core/file_lock.py"
  - "src/squadron/metrology/review_outcome_store.py"
  - "src/squadron/cli/commands/review_outcome.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/cli/app.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_wait.py"
  - ".github/workflows/ci.yml"
  - "scripts/test-hostile-env"
  - "src/squadron/codehost/metadata_lock.py"
  - "src/squadron/pipeline/run_lock.py"
  - "tests/metrology/outcome_store_fake.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/cli/commands/param_parsing.py"
  - "src/squadron/documents/frontmatter.py"
  - "tests/cli/test_command_surface.py"
  - "tests/docs/test_pr_doc_examples.py"
  - "src/squadron/cli/stats_views.py"
  - "tests/cli/test_run_directory.py"
searches:
  - "list_files project-documents/user/tasks/48*.md in ."
  - "list_files src/squadron/**/*.py in ."
  - "grep def run_report_json|def reviews_report_json|def _totals_json|class RunUsageLoadError|def run_usage_report|def _loaded_history|class GitHistoryError|class UnknownSliceError in src/squadron"
  - "grep lock_exclusive_nowait|def lock_exclusive|BlockingIOError in src/squadron"
  - "grep claim_lock|def _acquire|class MetadataLockError|RunLiveError in src"
  - "grep stats_views|_loaded_history|load_history|RunUsageLoadError|GitHistoryError|UnknownSliceError in ."
  - "grep class |def |outcomes\\.flock|store_dir|MetrologyStoreError|MetrologyIdentityError|fix_base in src/squadron/metrology/review_outcome_store.py"
  - "grep class |Protocol|def |ANSWERABLE_OUTCOMES in src/squadron/metrology/review_outcome_models.py"
  - "grep def |class |fix_base|_answered_record|warn|git|ANSWERABLE in src/squadron/pipeline/actions/review_outcomes.py"
  - "grep def |class |metrology_outcome_store|OutcomeRefusedError|typer.Exit|ANSWERABLE in src/squadron/cli/commands/review_outcome.py"
  - "grep store_dir|def resolve_store_dir|def write_record|def delete_record|def load_record in src/squadron/metrology/store.py"
  - "grep def split_document|def parse_frontmatter|class DocType|REVIEW\\s*=|sourceDocument|providerFailure|reviewType|aiModel|reviewedSha|dateCreated in src/squadron"
  - "grep review_app|review_pr|def save_review_result|outcome_app|review show|register_command in src/squadron"
  - "grep mcp|anyio|^\\[project\\.scripts\\]|squadron|typer|\\[project\\]|requires-python in pyproject.toml"
  - "list_files {.claude/rules/*.md,tests/load/*.py,scripts/test-hostile-env,tests/conftest.py,tests/docs/*,tests/core/*,tests/cli/background/*,docs/MCP.md,docs/AGENT-OVERVIEW.md,CHANGELOG.md,src/squadron/mcp_server/*,src/squadron/capabilities*,src/squadron/**/capabilities.toml} in /Users/manta/source/repos/manta/squadron"
  - "grep summary|\\\"id\\\"|id:|severity|category|location in src/squadron/review/persistence.py"
  - "grep tests/load|load|pytest|hermetic|test-hostile|--ignore|-m |marker in .github/workflows"
  - "grep load|concurren in .claude/rules"
  - "grep def wait_for_run|def check_run_id|def param_pairs|STATE_READ_ERRORS\\s*=|ANSWERABLE_OUTCOMES\\s*=|def resume_command|\\\"overview\\\"|def overview|Removed .* run|def runs_prune|--yes in src/squadron"
  - "list_files docs/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep \\[tool\\.pytest|addopts|testpaths|norecursedirs|markers|ignore|load in pyproject.toml"
  - "grep STATE_READ_ERRORS|ANSWERABLE_OUTCOMES|overview|def prune|def runs_prune in src/squadron"
  - "grep AGENT-OVERVIEW|capabilities\\.toml|load_capabilities|use_when|\\bdoes\\b|review-work|report-usage|run-pipeline|tools\\b in project-documents/user/tasks/480-tasks.agent-overview.md"
  - "list_files project-documents/user/reviews/480-review*.md in /Users/manta/source/repos/manta/squadron"
  - "grep report-usage|review-work|run-pipeline in project-documents"
  - "grep @runs_app\\.command\\(\\\"list\\\"\\)|--all|--json|json\\.dumps|def list_runs|\\\"--project\\\"|--pipeline in src/squadron/cli/commands/runs.py"
  - "grep report-usage|review-work|run-pipeline|hand-off-session in project-documents/user"
  - "grep def listing_document|def list_run_summaries|class RunListing|def run_outcome|def wait_for_run|def run_wait|sleep in src/squadron/pipeline"
  - "grep _totals_json|run_report_json|reviews_report_json|get_all_aliases in src/squadron/cli/stats_views.py"
  - "grep _totals_json|run_report_json|reviews_report_json|stats_views in tests"
  - "grep ^#+ |^##  in docs/COMMANDS.md"
  - "grep def for_review_file|def for_project|def update\\(|OutcomeStore\\b in ."
  - "grep outcome_store|metrology_outcome_store|MetrologyOutcomeStore|\\.save\\(record|store\\.delete|\\.delete\\(record_id in ."
  - "grep store_dir\\.(glob|iterdir)|iterdir\\(\\)|listdir|os\\.scandir|\\.glob\\(\\\"\\*\\\"\\) in src/squadron/metrology"
  - "grep def finding_input_file|def review_input_files|def review_files in src/squadron"
  - "grep docType in src/squadron/review/persistence.py"
  - "grep run_git\\b in src"
  - "grep Unreleased|^## \\[ in CHANGELOG.md"
  - "grep docs/|documentation|Documentation in README.md"
  - "grep json|def stats_runs|def stats_run\\b|def stats_reviews|runs_report|from squadron in src/squadron/cli/commands/stats.py"
  - "grep def .*json|json\\.dumps|to_json_dict|def runs_usage_report|def reviews_usage_report in src/squadron"
  - "grep typer\\.(Option|Argument)\\(|^def stats_|^@stats_app in src/squadron/cli/commands/stats.py"
  - "grep which no longer exists|no longer exists|enter_run_directory in tests"
  - "grep commands\\.stats\\.(run_git|GitHistory|_loaded|find_git_root|REVIEWS_DIR)|metadata_lock\\.(_METADATA|METADATA_LOCK|_acquire|time)|file_lock\\.|review_outcomes\\.(_|store)|review_outcome\\.(metrology|_)|stats_views\\.|usage_report\\.RunUsage|_METADATA_LOCK_POLL|METADATA_LOCK_TIMEOUT in tests"
  - "list_files tests/{cli/test_stats_effort.py,cli/test_review_outcome.py,core/test_file_lock.py,stats/test_usage_report.py,pipeline/actions/test_review_outcomes_answer.py,codehost/test_metadata_lock*.py,test_capabilities.py} in /Users/manta/source/repos/manta/squadron"
  - "grep ^(from|import) (squadron\\.cli|typer|click|rich)|^\\s+(from squadron\\.cli|import typer|from typer) in src/squadron"
  - "grep from squadron\\.cli|import squadron\\.cli in src/squadron/review"
  - "grep ^(from|import) (squadron\\.cli|typer|click|rich)\\b|^\\s+(from squadron\\.cli|import typer|from typer) in src/squadron"
  - "grep import typer|from typer in src/squadron/pipeline"
  - "grep from squadron\\.cli|import squadron\\.cli in src/squadron"
  - "grep runId:|verdict:|UNKNOWN|providerFailure|reviewedSha:|aiModel: in src/squadron/review/persistence.py"
  - "grep --timeout|\\\"--after\\\"|def wait in src/squadron/cli/commands/runs.py"
  - "grep project\\.scripts|entry_points|console_scripts|CHANGELOG|AGENT-OVERVIEW|README\\.md|mcp>=|\"sq-|sq-mcp in tests"
  - "grep review_app\\.registered_commands|registered_commands|list_commands|get_command\\(|\\\"review\\\".*\\\"pr\\\"|expected_commands|COMMAND_NAMES in tests"
  - "list_files .venv/lib/python3*/site-packages/mcp-*.dist-info in /Users/manta/source/repos/manta/squadron"
  - "grep capture_output|stdout=subprocess\\.PIPE|stdout=PIPE|def run_git in src/squadron/review/git_utils.py"
  - "grep subprocess\\.(run|Popen|call|check_call|check_output)\\( in src/squadron/stats"
  - "grep FINDING_INPUT_FILE\\b.*=|FINDING_INPUT_FILE\\]|\\\"input_file\\\"\\s*:|\\[FINDING_INPUT_FILE|sourceDocument|source_document in src/squadron/review"
sectionsInDocument: 25
sectionsCovered: 25
effort: xhigh
turns: 88
promptTokens: 6126321
cachedTokens: 5836895
cacheWriteTokens: 289358
completionTokens: 177725
durationSeconds: 702.2
costUsd: 0.919828
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: existing-code
    summary: "Task 8.5 does not import `review_show`, so `sq review show` never registers"
    location: "src/squadron/cli/app.py:32"
  - id: F002
    severity: concern
    category: coverage
    summary: "`report_usage`'s `pipeline` argument has no mapping, task or test"
    location: "src/squadron/cli/commands/stats.py:193"
  - id: F003
    severity: concern
    category: process
    summary: "23 of 24 tasks carry a commit marker, which the rules discourage"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md"
  - id: F004
    severity: note
    category: existing-code
    summary: "Task 3.1 does not fix the `directory_missing` text that Task 3.2 says is kept"
    location: "src/squadron/cli/commands/run_directory.py:37"
  - id: F005
    severity: note
    category: existing-code
    summary: "Task 19.1 invites an import of `param_pairs()` that would break the import test"
    location: "src/squadron/cli/commands/param_parsing.py:29"
  - id: F006
    severity: note
    category: testing
    summary: "Tests cover only Python-level stdout, not a child that inherits fd 1"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:212"
  - id: F007
    severity: note
    category: proportionality
    summary: "Four tasks are small enough to fold into a neighbour"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:68"
  - id: F008
    severity: note
    category: design-consistency
    summary: "Task 14.1's 64-thread limit is not in the design"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:245"
  - id: F009
    severity: note
    category: test-coverage
    summary: "Two listed test cases are not asserted in full"
    location: "project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md:298"
---

# Review: tasks — slice 483

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 8.5 does not import `review_show`, so `sq review show` never registers

Task 8.5 (line 162) registers the command on `review_app` "as `review_pr.py` is". `cli/app.py:32-36` imports `review_pr` only for that side effect, and the comment there says the import must run before `review_app` is added to `app` at line 53. The plan names no import of `review_show`, so nothing loads it and `sq review show` does not exist. Task 8.6's CLI test would fail. Fix: have 8.5 add the import beside line 34, before line 53.

### [CONCERN] `report_usage`'s `pipeline` argument has no mapping, task or test

D3 (slice design line 170) gives `report_usage` a `pipeline?` argument, but no bullet of D3 (lines 185–188) says what it does. `sq stats runs` takes `--slice` (an index) and `--pipeline` (stats.py:194–195). Task 15.1 (lines 261–262) refers to a table of arguments "(D3)", but D3 has no such table. Task 15.2 (lines 266–270) tests no `runs` call with a filter. Task 15 also never says that `directory` for `reviews` replaces the `Path.cwd() / REVIEWS_DIR` at stats.py:79. Fix: state in 15.1 that `pipeline` maps to `--pipeline` and `slice` to `--slice` for `runs`, and add one `runs` test that uses each.

### [CONCERN] 23 of 24 tasks carry a commit marker, which the rules discourage

The markers are at lines 66, 75, 89, 107, 120, 135, 142, 165, 173, 207, 225, 239, 257, 272, 287, 303, 319, 335, 350, 361, 370, 389 and 400. Task 10 has none and ships with 11. The rule is markers at working, tested points, not after every task. Merging these groups gives about twelve commits, each test-green: 1–2, 3, 4–5, 6–7, 8, 9–11, 12, 13–15, 16–17, 18–20, 21–22, 23–24.

### [NOTE] Task 3.1 does not fix the `directory_missing` text that Task 3.2 says is kept

Task 3.1 (line 82) says `directory_missing` "names the directory". Task 3.2 (line 84) says `enter_run_directory()` prints "today's text". That text is `Error: run {id} started in {dir}, which no longer exists.`, printed through rich with escaping (lines 37–41). The test that covers this path, `tests/cli/test_run_directory.py:62-71`, is not named by Task 3, and it checks only the exit code. Name the exact message in 3.1 and assert it in 3.3.

### [NOTE] Task 19.1 invites an import of `param_pairs()` that would break the import test

`param_parsing.py` imports typer (lines 8–9). If the server imports `param_pairs` to run Task 19.1's three checks, Task 12.4's test that importing the server loads neither `squadron.cli` nor typer will fail. Say that the checks are restated in the server. Also, `param_pairs()` strips whitespace from keys and values (line 29), so a `params` value with leading or trailing spaces reaches the run trimmed. Decide whether the tool refuses that or accepts the same trim, and say which.

### [NOTE] Tests cover only Python-level stdout, not a child that inherits fd 1

Task 12.2 and D10 redirect Python's `sys.stdout` only. A child process that inherits fd 1 writes straight into the protocol. No current path does that: `run_git` captures its output (`src/squadron/review/git_utils.py:60`), and Task 18.2 captures `sq`. Task 12.5 (line 222) checks only a Python `print`. Add a stand-in child that writes to fd 1 in 12.5, so the first later tool that starts an uncaptured child fails the test.

### [NOTE] Four tasks are small enough to fold into a neighbour

Task 2 is one function, one command change and two tests. Task 7 is one flag and one test. Task 9 is one table and two tests. Task 22 is one load test and a CI note. Fold 2 into 1 (both move code shared with `sq`), 7 into 6 (same command), 9 into 10 (both server plumbing for D8 and D3), and 22 into 21. That also removes four commits.

### [NOTE] Task 14.1's 64-thread limit is not in the design

The "Decided here" list (lines 40–47) says the design is updated to match the task's decisions. The 64-thread `CapacityLimiter` appears in neither D6 nor that list. Add it to D6, or mark it as a task-level choice.

### [NOTE] Two listed test cases are not asserted in full

The design's Test Cases name two results the tasks do not assert. A project with no remote and no recorded id should give `store_failed` (design line 525), but 17.2 (line 298) names the case without the kind. A script that reads its input should leave the server answering the next call (design line 498), but 18.3 (line 315) asserts only the end-of-file read. Each case has a task, so this is a NOTE.

### Run Digest

- Response length: 18917 chars
- Response is newline-free: no
- Tool calls made: 87
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 88
- Tokens — prompt / cached / cache write / completion / reasoning: 6126321 / 5836895 / 289358 / 177725 / not computed
- Duration: 702.2 s
- Cost: $0.92 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 9
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 9
- Finding-shaped matches — surviving validation: 9

## Resolution

- Finding 1: fixed. Task 8.5 names the import of `review_show` beside the one of `review_pr` in `cli/app.py`, before `review_app` is added to `app`.
- Finding 2: fixed. Task 15.1 maps `pipeline`, `slice` and `directory` to the options and directories of each report, and 15.2 tests `runs` with each filter.
- Finding 3: rejected. The task breakdown guide's default is one marker after each task or group of closely related tasks (Commit Strategy). Each of the 23 markers is at a working, tested point.
- Finding 4: no change (note). Task 3.2 says the text is today's, and that text is in `run_directory.py`.
- Finding 5: no change (note). Task 12.4's import test already stops an import of `param_pairs()`. The trim of outer spaces is what `sq run --param` does.
- Finding 6: rejected (note). On `mcp` 2.x, `stdio_server()` points descriptor 1 at stderr while it serves, so a child that inherits it does not reach the protocol (`mcp/server/stdio.py`, read in 2.3.0).
- Finding 7: rejected (note). Folding is optional, each small task is a tested point of its own, and folding would renumber the tasks others refer to.
- Finding 8: no change (note). The limit is a detail of the implementation inside D6, which only says that the wait runs in a thread. The "Decided here" list does not claim it.
- Finding 9: no change (note). Task 17.1 maps a missing project identity to `store_failed`, and 18.3 already asserts that the server answers the next call after a stopped script.
