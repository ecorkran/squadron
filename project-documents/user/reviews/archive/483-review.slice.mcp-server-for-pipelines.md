---
docType: review
layer: project
reviewType: slice
slice: mcp-server-for-pipelines
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/483-slice.mcp-server-for-pipelines.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 7aac4d82ee04897a55f5ecaedf9c416b48c8e36f
reviewedBlob: 4a8a5a568bd0415688893b066cadf1f6cd43fb77
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 76
injected:
  - key: input
    path: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
    chars: 30343
    sha256: 651933d14617fdfa5df17413d6fc9058dc070f85aa43a7f80794ed1cc2bb51c4
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20122
    sha256: 2ddc0da6bfdd9ac5e17e41f103f0a30c9e204aa2a10820eb820a71eef57dff47
    whole: true
filesRead:
  - "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "src/squadron/core/file_lock.py"
  - "src/squadron/cli/commands/review_outcome.py"
  - "src/squadron/cli/stats_views.py"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/metrology/review_outcome_store.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/stats/reviews_report.py"
  - "src/squadron/pipeline/state.py"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "src/squadron/review/outcomes/vocabulary.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/codehost/metadata_lock.py"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
searches:
  - "list_files **/pyproject.toml in ."
  - "list_files project-documents/user/**/*{480,481,482,484}*.md in ."
  - "list_files **/{file_lock,frontmatter,start_failure_kind,stats_views,review_outcome,review,stats,saved_review,state}.py in ."
  - "grep 483|MCP server|sq-mcp in project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "grep ^#|start-new|start_new|--max-cost|max_cost|has_pause_command|resume_options|--decision|--instructions|--project|checkout_root|unplaced|untrusted_text|pipelines list|35 seconds|exit code|StartFailureKind|sq pipelines|run_outcome|RunDirectoryUnknownError|project_pipelines_dir|load_capabilities|pipelin\u2026 in project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep start-new|start_new|max-cost|max_cost|exit|35|45|StartFailureKind|checkout_locked|paused_run_exists|unknown_pipeline|cost_cap|directory_missing|holder|--background|--run-id|--json|receipt|log|stdin|untrusted|no_answer|usage|Repo|unplaced|omitted|--cwd|--decision|--instructions in project-documents/user/slices/482-slice.background-runs.md"
  - "grep unplaced|omitted|flagged|--flagged in project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep ^(def |class |from |import )|typer|rich|console|lock|flock|finding_id|input_file in src/squadron/cli/commands/review_outcome.py"
  - "grep ^(def |class |from |import )|typer|sys\\.stdout|print\\(|console in src/squadron/cli/stats_views.py"
  - "grep ^(def |class |from |import )|load_history in src/squadron/cli/commands/stats.py"
  - "grep load_history|outcomes\\.flock|lock_exclusive_nowait|def wait_for_run|def check_run_id|class RunUsageLoadError|def load\\(|timed_out|class RunDirectoryUnknownError|def run_outcome|def project_pipelines_dir|def checkout_root|def load_capabilities in src"
  - "grep ^class |^    [a-z_]+: |^def |finding_id|input_file|number in src/squadron/metrology/review_outcome_models.py"
  - "grep ^class |^    [A-Z_]+ = |ANSWERABLE in src/squadron/review/outcomes/vocabulary.py"
  - "grep ^def |^class DocType|REVIEW|^    [A-Z_]+ =  in src/squadron/documents/frontmatter.py"
  - "grep ^(mcp|pydantic|typer|dependencies|\\[project\\.scripts\\]|\\[project\\]|requires-python)|sq = |sq-|squadron.*=|pydantic|mcp in pyproject.toml"
  - "grep class DocType|REVIEW = |providerFailure|provider_failure|sourceDocument|reviewType|aiModel|reviewedSha|runId in src/squadron"
  - "grep @review_app\\.command|@app\\.command|add_typer|outcome_app|\\\"show\\\"|--json|as_json|def show|def pr\\b|def _pr|sq review pr in src/squadron/cli"
  - "grep max.cost|--instructions|--decision|--flagged|--new|--run-id|--project|--cwd|--json in src/squadron/cli/commands/run.py"
  - "grep \\.command\\(|^def |add_typer|json in src/squadron/cli/commands/review.py"
  - "grep providerFailure|dateCreated|\"runId\"|runId:|reviewedSha|docType in src/squadron/review"
  - "grep @pr_app\\.command|pr_app = |def show|--json|as_json in src/squadron/cli/commands/pr.py"
  - "grep \\.save\\(|\\bsave\\(|def save|flock|file_lock|os\\.replace|write_text|atomic|outcomes\\.|\\.flock in src/squadron"
  - "grep @runs_app\\.command|runs_app = |def runs_list|def runs_prune|def runs_wait|--yes|--project|--all|--json|argument\\(|class StateManager|def __init__ in src/squadron/cli/commands"
  - "grep ^class StateManager|    def __init__|def load\\(self|def prune|def list_runs|def find_matching_run in src/squadron/pipeline/state.py"
  - "grep \\.save\\(|store\\.save|record_outcome|def record_|outcome_store\\( in src"
  - "grep def write_record|def load_record|os\\.replace|rename|tmp|NamedTemporaryFile|write_text|write_bytes|def _write|atomic in src/squadron/metrology/store.py"
  - "grep ^\\s*(from|import) (typer|rich|squadron\\.cli)|^\\s*from squadron\\.cli in src/squadron"
  - "grep ^\\s*from squadron\\.cli|^\\s*import squadron\\.cli in src/squadron/stats"
  - "grep def stats_runs|@stats_app\\.command\\(\"runs\"\\)|--pipeline|--since|--slice|--project|--all|--json in src/squadron/cli/commands/stats.py"
  - "grep ^\\s*(from|import) (typer|rich|squadron\\.cli)\\b in src/squadron/pipeline"
  - "grep ^\\s*(from|import) (typer|rich|squadron\\.cli)\\b in src/squadron/stats"
  - "grep ^\\s*(from|import) (typer|rich|squadron\\.cli)\\b in src/squadron/metrology"
  - "grep ^\\s*(from|import) (typer|rich|squadron\\.cli)\\b in src/squadron/review"
  - "grep review_outcome|stats_views|commands\\.stats|_loaded_history|_records_for|_set_after_run|_finding_lines|run_report_json|reviews_report_json|_totals_json|monkeypatch\\.setattr\\(.*(outcome|stats)|patch\\(.*(outcome_store|metrology_outcome_store|Path\\.cwd) in tests"
  - "grep squadron\\.cli\\.app|from squadron\\.cli import|\\\"review\\\", \\\"show\\\"|\\\"pipelines\\\", \\\"list\\\"|\\\"outcome\\\"|--help|commands/\\*|\\.md\\\"|package_data|wheel|sq-mcp|console_scripts|\\[project\\.scripts\\] in tests"
  - "grep enumerate|def _answerable_of|def open_outcomes|number|input_file|def _outcome_finding|def review_input_files in src/squadron/pipeline/actions/review_outcomes.py"
  - "grep class ReviewsUsageReport|class ReviewUsageRow|date:|path:|def reviews_usage_report|reviews_dir|missing_dir|skipped in src/squadron/stats/reviews_report.py"
  - "grep def numbered|def answerable|def review_input_files|def finding_input_file|def latest_review in src"
  - "grep capabilit|does|use_when|tools|review-work|run-pipeline|report-usage|hand-off|sentence in project-documents/user/slices/480-slice.agent-overview.md"
  - "grep ^from mcp|^import mcp|ClientSession|mcp\\.client|mcp\\.server|StdioServerParameters in src"
  - "grep terminal|interactive|needs_terminal|sets the directory|directory of the|cwd|\\.env|35 seconds|D3 \u2014|D8 \u2014|refused|refuses in project-documents/user/slices/482-slice.background-runs.md"
  - "grep def _default_runs_dir|load_dotenv|dotenv in src/squadron"
  - "grep findings|summary|\\\"id\\\"|severity|category|location in src/squadron/review/persistence.py"
  - "grep split\\(\",\"\\)|split\\(\\\"=\\\"|\\\"--param\\\"|\\\"-p\\\"|param_pairs|def _parse_param|def parse_param|partition\\(\"=|\\.split\\(\\\"=\\\" in src/squadron/cli"
  - "grep finding_id=|finding_id\\b.*=|def finding_id|\\\"id\\\":|\\\"id\\\"\\)|F\\{|F00|id: str in src/squadron"
  - "list_files docs/*.md in ."
  - "grep commands\\.stats\\.(run_git|GitHistory|find_git_root|_loaded|load)|stats_views\\.(run_report|reviews_report|_totals)|review_outcome\\.(_records_for|_fail|find|derive_project_id|Path)|commands\\.review_outcome\\.derive_project_id|commands\\.review_outcome\\.Path in tests"
  - "list_files project-documents/user/reviews/*.md in ."
  - "grep : required$|^\\s+- dispatch:|^params:|command\\(\"pr\"|\\\"pr\\\"\\) in src"
  - "grep review_app\\.command\\(\\\"pr\\\"|def review_pr|use_json|--json in src/squadron/cli/commands/review_pr.py"
  - "grep class DispatchStep|class DispatchSpec|\\\"prompt\\\"|prompt:|name: str|prompt_file|def _dispatch_step|required=|\\\"name\\\" in src/squadron/pipeline/definitions"
  - "grep class DispatchStep|class DispatchSpec|prompt_file|\\\"prompt\\\"|dispatch step needs|must have a name|requires a name|\\\"dispatch\\\" in src/squadron/pipeline"
  - "grep ^dateCreated:|^docType:|^reviewType: in project-documents/user/reviews"
  - "grep def save_provider_failure|verdict=Verdict\\.UNKNOWN|Verdict\\.UNKNOWN|provider_failure=True in src/squadron/review/persistence.py"
sectionsInDocument: 40
sectionsCovered: 30
sectionsNotCovered:
  - "D1 \u2014 The SDK's low-level `Server`"
  - "D2 \u2014 Tool names and what they run"
  - "D3 \u2014 Arguments"
  - "D4 \u2014 Results"
  - "D5 \u2014 Errors"
  - "D6 \u2014 How long a call takes"
  - "D7 \u2014 What `sq` gains"
  - "D8 \u2014 `instructions` and descriptions"
  - "D9 \u2014 Running `sq`"
  - "D10 \u2014 Only the protocol on standard output"
effort: xhigh
turns: 77
promptTokens: 4082724
cachedTokens: 3867081
cacheWriteTokens: 215583
completionTokens: 148814
durationSeconds: 622.1
costUsd: 0.622748
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "`resume_run` cannot pass `--flagged`, which `resume_options` names"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:175-176"
  - id: F002
    severity: concern
    category: integration
    summary: "`unplaced` is attributed to 481, which does not provide it"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:192-194"
  - id: F003
    severity: concern
    category: error-handling
    summary: "An outcome update can be lost between a pipeline and `record_finding_outcome`"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:238-242"
  - id: F004
    severity: concern
    category: proportionality
    summary: "The size rule leaves the `run` usage report unbounded"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:196-199"
  - id: F005
    severity: concern
    category: integration
    summary: "A resume with no recorded directory cannot be named by the agent"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:327-328"
  - id: F006
    severity: concern
    category: architecture
    summary: "`read_review` and `record_finding_outcome` are filed under `run-pipeline`"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:286-291"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Overweight: the walkthrough and some prose restate other sections"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:466-475"
  - id: F008
    severity: note
    category: testing
    summary: "Output schemas must declare `failure`, or the criterion at line 405 fails on every error"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:188-190"
  - id: F009
    severity: note
    category: naming
    summary: "`load_history()` does not exist under that name"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:102"
  - id: F010
    severity: note
    category: completeness
    summary: "Component table omits helpers and the changed error class"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:101"
  - id: F011
    severity: note
    category: proportionality
    summary: "The 5-second lock wait is new code where a helper exists"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:240-241"
  - id: F012
    severity: note
    category: testing
    summary: "The `outcome` argument has no schema"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:165"
  - id: F013
    severity: note
    category: testing
    summary: "The `slice` argument has three shapes in the CLI, and `runs` has no argument rule"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:166"
  - id: F014
    severity: note
    category: error-handling
    summary: "Reviews with no date have no sort rule"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:199"
  - id: F015
    severity: note
    category: testing
    summary: "Walkthrough shell steps are fragile in zsh"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:483"
  - id: F016
    severity: note
    category: integration
    summary: "Interfaces Required omits two items the design uses"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:79-82"
  - id: F017
    severity: note
    category: alignment
    summary: "`instructions` extends the architecture's rule"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:312-313"
  - id: F018
    severity: note
    category: alignment
    summary: "The instructions' preamble is text outside the one source"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:297"
  - id: F019
    severity: note
    category: unverified
    summary: "Measured and external claims I could not check"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:196-199"
  - id: F020
    severity: pass
    category: integration
    summary: "`wait_for_run` takes the injected `sleep` and can report `timed_out`"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:230-233"
  - id: F021
    severity: pass
    category: dependencies
    summary: "No new package is needed"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:73-74"
  - id: F022
    severity: pass
    category: testing
    summary: "Existing test seams survive the moves"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:410-411"
  - id: F023
    severity: pass
    category: architecture
    summary: "The server's import graph is clean today"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:409"
---

# Review: slice — slice 483

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] `resume_run` cannot pass `--flagged`, which `resume_options` names

D3 says `instructions` and `decision` "are the arguments `resume_options` names". 481 D1 names `--flagged` as well (`project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:149`), and `retry_flagged` is an action in 481 D2 (line 178). `sq run` prints `sq run --resume <id> --flagged` for a batch with open items (`src/squadron/cli/commands/run.py:821`). 482 says a resume tool leaves `retry_flagged` to the shell (`project-documents/user/slices/482-slice.background-runs.md:367-369`), and this design never says so. The instructions (lines 306-307) ask the agent to answer from `resume_options` and say nothing about options the tool cannot run, or about `needs_terminal`, which 482 returns as a failure (482 lines 334-336). Fix: state in D3 that `retry_flagged` is not offered and the agent is told to run `sq run --resume <id> --flagged` from a shell, and add that case to the instructions.

### [CONCERN] `unplaced` is attributed to 481, which does not provide it

D4 puts `"unplaced"` in the listing result and cites 481 D7 for it. 481 D7 (`481-slice...md:275-276`) says runs that cannot be placed "are left out and one line on stderr counts them". 481 has no JSON key for that count; I searched it and found no `unplaced`. The server would have to parse stderr, or 481 must add the key. Neither is in Interfaces Required (lines 79-80). Fix: list the key as a 481 interface and make 481 add it, or drop it from the result.

### [CONCERN] An outcome update can be lost between a pipeline and `record_finding_outcome`

D6 says the lock keeps "a second server and `sq review outcome set`" from losing each other's outcomes, and that a pipeline "takes no lock". The pipeline also does a whole-record read-modify-write: `start_answer` loads the record, sets `fix_base` and saves (`src/squadron/pipeline/actions/review_outcomes.py:82-95`), and `record_answers` loads, applies answers and saves (`:100-121`). If `record_finding_outcome` writes between a pipeline's load and save, the pipeline's save silently drops that outcome. `_write_atomic` in `metrology/store.py:190-201` prevents a torn file, but not a stale write. Fix: have the pipeline's record updates take the same lock through one shared helper, or narrow the claim and name the writes that are unprotected.

### [CONCERN] The size rule leaves the `run` usage report unbounded

D4 bounds lists and the `reviews` report with `limit`. `run_report_json` (`src/squadron/cli/stats_views.py:61-84`) returns every step action as `rows`, so a long loop run can exceed the 50,000-character limit the design itself cites. D3 (line 166) does not say which reports `limit` applies to, and D4 does not say what `runs` returns. The test cases (lines 508-510) cover only `list_runs` and reviews. Fix: state the bound for each report, including the rows of a run, and add a test case for a run with more rows than the limit.

### [CONCERN] A resume with no recorded directory cannot be named by the agent

The architecture requires a record without a directory to be refused "with a request to name it" (`project-documents/user/architecture/480-arch.agent-facing-interface.md:42`). D9 instead tells the agent to "resume from a shell in the project's directory", and `resume_run` has no `directory` argument (line 175). Value (line 41) promises that agents use squadron "without a shell", so an agent with only this server cannot follow the message. The plan says a resume uses the recorded directory (`project-documents/user/architecture/480-slices.agent-facing-interface.md:84`), which this keeps. Fix: add an optional `directory` to `resume_run`, used only when the record has none and checked to be an existing directory, and have the message name it.

### [CONCERN] `read_review` and `record_finding_outcome` are filed under `run-pipeline`

The architecture defines a capability as something a user asks for, such as "review work" or "run a pipeline" (arch line 125). `run-pipeline`'s `does` is about running "a multi-step workflow ... from one command" (`project-documents/user/slices/480-slice.agent-overview.md:152`). Under that capability, `instructions` describe reading and recording reviews as part of running a pipeline, and 484 must then move both tools (lines 376-378). Under `review-work`, `instructions` would promise review starts the server cannot do yet. Fix: file both under `review-work` now and say how `instructions` leave out `review-work`'s `does` sentence until 484, or record that this slice departs from the architecture's definition.

### [CONCERN] Overweight: the walkthrough and some prose restate other sections

Walkthrough step 4 (lines 466-475) repeats the Technical Requirements (lines 401-402) and the test list. API Contracts (lines 361-370) writes out the registration content that `docs/MCP.md` will hold, and lines 317-318 explain client truncation limits that the 2,000-character criterion already enforces. Cut: reduce step 4 to a pointer to the test files, keep steps 1, 2, 3 and 5, reduce lines 361-370 to "`docs/MCP.md` documents each tool and the three registrations", and reduce lines 317-318 to one sentence with the test that enforces the limit.

### [NOTE] Output schemas must declare `failure`, or the criterion at line 405 fails on every error

D4 says each output schema lists the top-level keys. D5 (lines 208-209) puts `failure` in every error's structured content. Line 405 requires every top-level key a result has to be declared. Declare `failure` as an optional key in every schema, and say so.

### [NOTE] `load_history()` does not exist under that name

The CLI function is `_loaded_history(project_root)` (`src/squadron/cli/commands/stats.py:101-108`). It builds `GitHistory` and turns `GitHistoryError` into a typer exit, so the move rewrites the error path as well as renaming. Name the real function.

### [NOTE] Component table omits helpers and the changed error class

`run_report_json` and `reviews_report_json` call `_totals_json` (`src/squadron/cli/stats_views.py:237-249`), which must move with them. D5 also adds a flag to `RunUsageLoadError` (`src/squadron/stats/usage_report.py:43`), an existing class that the table does not list.

### [NOTE] The 5-second lock wait is new code where a helper exists

`core/file_lock.py:32` offers only `lock_exclusive_nowait`, with no timeout. `codehost/metadata_lock.py:93-111` already polls it against a deadline. Say whether the outcome lock reuses that loop or moves it to `core/`, so the logic is not written twice.

### [NOTE] The `outcome` argument has no schema

The accepted values are `fixed`, `wrong`, `intended` and `not-worth-fixing` (`src/squadron/review/outcomes/vocabulary.py:11-14, 35-40`). D8 writes "not worth fixing" in prose, which an agent would send with a space. Publish an enum with the wire values.

### [NOTE] The `slice` argument has three shapes in the CLI, and `runs` has no argument rule

`sq stats slice` takes an integer index (`src/squadron/cli/commands/stats.py:112-114`), `sq stats runs --slice` an integer (`:194`), and `sq stats reviews --slice` an index or a name (`:73-74`). State the type. Also state what `runs` accepts (`--slice`, `--pipeline`, `limit`), since D3 gives `runs` no rule.

### [NOTE] Reviews with no date have no sort rule

`ReviewUsageRow.date` is `str | None` (`src/squadron/stats/reviews_report.py:30`, set from `dateCreated` at `:101`). The oldest reviews I checked carry `dateCreated`, so this is a latent case. Add one test-case line that says where undated rows sort.

### [NOTE] Walkthrough shell steps are fragile in zsh

The platform shell is zsh, which does not word-split an unquoted `$(echo "$ids")`, so two or more run ids reach `prune` as one argument. Step 4 (line 472) also skips `wait $b` and `wait $c` when `wait $a` fails, so "FAILED" can print while they still run. Loop over the ids and wait for every job.

### [NOTE] Interfaces Required omits two items the design uses

`start_new` maps to 482's `--new`, which works only with `--background` (`482-slice...md:287`). The pipeline listing needs `--cwd DIR` (`481-slice...md:61`), and the design calls `sq pipelines list` without naming it. Add both to the 481 and 482 lines.

### [NOTE] `instructions` extends the architecture's rule

The architecture says the instructions tell an agent inside a run that it "does not start reviews of its own work" (arch line 115). The design widens this to "do not start or resume a run for that work or review it", which changes what an agent does. Keep the architecture's wording, or change the architecture in the same review.

### [NOTE] The instructions' preamble is text outside the one source

"Squadron runs multi-step agent workflows, called pipelines, in a project." is hard-coded and nearly repeats `run-pipeline`'s `does` (`480-slice...md:152`). The architecture asks that what squadron does be stated in one place (arch line 30). Build the sentence from the capability, or give it a place in the 480 comparison.

### [NOTE] Measured and external claims I could not check

Without a shell I could not check the 65,000 and 263,000 character sizes, the 95%-under-20,000 figure, the 3.5-second slowest read (line 237), or the SDK's file-descriptor behaviour (lines 340-342). The 50,000-character Claude Code limit is external. Mark each as measured or assumed, with the date and machine.

### [PASS] `wait_for_run` takes the injected `sleep` and can report `timed_out`

`src/squadron/pipeline/run_wait.py:73-85` accepts `timeout` and `sleep`, and `WaitOutcome.TIMED_OUT` exists (line 40). D6's thread-and-cancel design can be built on it unchanged.

### [PASS] No new package is needed

`pydantic>=2.0` is already a direct dependency (`pyproject.toml:22`), so only `mcp` changes, under #74.

### [PASS] Existing test seams survive the moves

`tests/cli/test_review_outcome.py:33` patches `squadron.cli.commands.review_outcome.metrology_outcome_store`, which stays in the CLI under this design. No existing test patches `commands.stats` git helpers or the moved stats functions, so "tests change only in imports" holds for the tests that exist.

### [PASS] The server's import graph is clean today

No module under `pipeline/`, `stats/`, `metrology/` or `review/` imports `typer`, `rich` or `squadron.cli`. Importing the server therefore avoids the CLI, provided the moved code keeps that rule.

### Run Digest

- Response length: 24769 chars
- Response is newline-free: no
- Tool calls made: 76
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 77
- Tokens — prompt / cached / cache write / completion / reasoning: 4082724 / 3867081 / 215583 / 148814 / not computed
- Duration: 622.1 s
- Cost: $0.62 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 23
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 23
- Finding-shaped matches — surviving validation: 23
