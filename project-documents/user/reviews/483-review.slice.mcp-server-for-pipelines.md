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
reviewedSha: 933285a69df00f930d713d4549f51785149c4f5e
reviewedBlob: f688f175ea7ef238c5c87bb4363c6c218cbab543
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 79
injected:
  - key: input
    path: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
    chars: 30249
    sha256: 7e9f470b2767e9f172d7bb408e818a55e1813fe2873b2cf82d2aeeaa31c18b65
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20122
    sha256: 2ddc0da6bfdd9ac5e17e41f103f0a30c9e204aa2a10820eb820a71eef57dff47
    whole: true
filesRead:
  - "pyproject.toml"
  - "src/squadron/cli/commands/review_outcome.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/metrology/review_outcome_store.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/core/file_lock.py"
  - "src/squadron/review/outcomes/vocabulary.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/cli/stats_views.py"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/stats/usage_report.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/loader.py"
  - "project-documents/user/reviews/480-review.slice.agent-overview.md"
  - "src/squadron/review/persistence.py"
  - "src/squadron/data/pipelines/P2.yaml"
  - "src/squadron/pipeline/run_listing.py"
  - "tests/test_import_purity.py"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "src/squadron/pipeline/actions/review.py"
searches:
  - "grep def (load_capabilities|run_outcome|project_pipelines_dir|wait_for_run|split_document|parse_frontmatter|check_run_id|start_answer|record_answers|file_lock|_loaded_history|run_report|reviews_report|run_report_json|reviews_report_json|load_history)\\b|class (RunDirectoryUnknownError|StartFailureKind|Run\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep def (load_capabilities|run_outcome|project_pipelines_dir|wait_for_run|split_document|parse_frontmatter|check_run_id|start_answer|record_answers|_loaded_history|run_report_json|reviews_report_json|load_history)\\b|class (RunDirectoryUnknownError|StartFailureKind|RunUsageLoadError|StateManager|DocType)\u2026 in /Users/manta/source/repos/manta/squadron/squadron"
  - "list_files squadron/**/{file_lock,frontmatter,start_failure_kind,saved_review,review_outcome_edit,report_json,git_history,stats_views,review_outcome,stats,mcp_server,mcp}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def (load_capabilities|run_outcome|project_pipelines_dir|wait_for_run|split_document|parse_frontmatter|check_run_id|start_answer|record_answers|_loaded_history|run_report_json|reviews_report_json|load_history|run_report|reviews_report|slice_report|finding_outcome|record_finding|set_outcome|find_revi\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep flock|def resolve_store_dir|def write_record|def load_record|def iter_records|def delete_record|class MetrologyStore\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _iter_records|def _record_path|_logger\\.warning|except .*Error|except \\( in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep ^def |^class |^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/stats/git_history.py"
  - "grep working_directory|checkout_root|project_root|class RunState|def load\\b|def load\\(|def check_run_id|def list_runs|def list_run_summaries|def prune|def find_paused|def finalize|resume_options|pause_command|has_pause|untrusted|class RunOwner|class RunSummary in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \\\"--(all|project|json|yes)\\\"|def (runs_app|list_runs|wait|prune|runs_list|runs_wait|runs_prune)|@runs_app\\.command|add_typer\\(.*runs|runs_app =  in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def listing_document|def list_run_summaries|def _summary|cwd|Path\\.cwd|os\\.getcwd|\\.resolve\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_listing.py"
  - "grep def load_pipeline|def _search|Path\\.cwd|os\\.getcwd|cwd\\(\\)|def pipelines_dir|def project_pipelines|pipelines_dir\\(|user/pipelines|def runs_dir|self\\._runs_dir|runs_dir\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files project-documents/user/reviews/480-review*.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*(docType|reviewType|verdict|aiModel|reviewedSha|runId|dateCreated|providerFailure|sourceDocument): in /Users/manta/source/repos/manta/squadron/src/squadron/documents/schema.py"
  - "grep REVIEW\\b|providerFailure|sourceDocument|reviewedSha|aiModel|reviewType in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep providerFailure|reviewedSha|runId|dateCreated|\"verdict\"|sourceDocument|\\\"findings\\\"|finding_id|input_file|inputFile in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep providerFailure|\"runId\"|runId:|\"reviewedSha\"|\"aiModel\"|\"findings\"\\s*:|provider_failure in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\s*(findings|  - id|  id|  severity|  summary|  location|  category|runId|providerFailure): in /Users/manta/source/repos/manta/squadron/project-documents/user/reviews/480-review.slice.agent-overview.md"
  - "grep review_outcome|stats_views|_loaded_history|review_outcome_store|metrology_outcome_store|cli\\.stats_views|cli\\.commands\\.stats|cli\\.commands\\.review_outcome|outcome_app|run_report_json|reviews_report_json in /Users/manta/source/repos/manta/squadron/tests"
  - "grep @review_app\\.command|review_app = |add_typer\\(.*(review|outcome)|def show\\b|\"show\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def (split_document|parse_frontmatter)\\b|^def |^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/documents/frontmatter.py"
  - "grep ^\\s*(from squadron\\.cli|import squadron\\.cli|import typer|from typer|from rich) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep import in /Users/manta/source/repos/manta/squadron/src/squadron/__init__.py"
  - "grep has_pause_command|resume_options|needs_terminal|retry_flagged|RunDirectoryUnknownError|project_pipelines_dir|untrusted_text|run_outcome|pipelines list|--project|checkout root|directory_unknown|D8|StartFailureKind|start_failure_kind|--background|receipt|35|paused_run_exists|unknown_pipeline|checkout_\u2026 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep has_pause_command|resume_options|needs_terminal|retry_flagged|RunDirectoryUnknownError|project_pipelines_dir|untrusted_text|pipelines list|--project|directory_unknown|StartFailureKind|start_failure_kind|--background|receipt|35 s|35 seconds|paused_run_exists|unknown_pipeline|checkout_locked|directory\u2026 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep cancel|kill|SIGTERM|SIGKILL|signal|parent (process|dies)|stops the worker|stops it|timeout|35|receipt is printed|no run or|whole|as the architecture requires|directory_unknown|StartFailureKind in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep capabilit|tools|does|use_when|load_capabilities|100|instructions|one source|review-work|run-pipeline|report-usage|sq-mcp|overview in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/480-slice.agent-overview.md"
  - "grep def numbered|def answerable|def finding_input_file|def review_input_files|def review_files|def latest_review|enumerate|input_file|sourceDocument in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RunUsageLoadError\\( in /Users/manta/source/repos/manta/squadron"
  - "grep dup2|sys\\.stdout|__version__|^version|stdout\\.buffer|fileno\\(\\) in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/mcp/server/stdio.py"
  - "grep ^params:|^  [a-z_]+: (required|[a-z]+)$|^\\s+model: |^\\s+prompt:  in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep ^\\s*- dispatch:|^\\s+prompt:  in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P2.yaml"
  - "grep DISPATCH = \"dispatch\"|\"prompt\"|\\bprompt\\b.*=.*Field|class DispatchConfig|class DispatchStep in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep required in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep typer\\.Option\\(|split\\(\",\"\\)|split\\(',' ?\\)|\"--max|\"--new|\"--param|\"--target|\"--instructions|\"--decision|\"--resume|\"--dry-run|\"--flagged|\"--run-id|\"--background in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def _parse_param|def parse_param|split\\(|\"-p\"|class ItemDecision|ACCEPT|= \"accept\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep log_path|\"directory\"|working_directory|credential|api key|API key|provider key|env var|cf_missing|pid|\"run_id\"|receipt is|receipt: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep \\bpid\\b|directory|log_path|receipt|untrusted|resume_options|needs_terminal in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep from squadron\\.cli\\.commands\\.review_outcome import|from squadron\\.cli\\.commands\\.stats import|from squadron\\.cli\\.stats_views import|import squadron\\.cli\\.commands\\.review_outcome|_records_for|_finding_lines|_set_after_run|_fail\\b|_store_errors|_loaded_history|set_outcome|outcome_app|_OUTCOME_NAMES in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def (retry|_acquire|acquire|wait|_try)\\w*|POLL|RETRY|sleep in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/metadata_lock.py"
  - "grep \"outcome\"|\"list\"|sq-mcp|project\\.scripts|squadron\\.cli|import-linter|forbidden|never import|must not import|test_module_boundar|command_names|COMMANDS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review_app|registered_commands|\\.registered_groups|get_command|typer\\.main|sq review --help|\"review\", \"outcome\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep metrology|stats|FORBIDDEN|ALLOWED|forbid|must not|squadron\\.(cli|review|pipeline|mcp) in /Users/manta/source/repos/manta/squadron/tests/codehost/test_import_boundaries.py"
  - "grep review|overview|\"runs\"|EXPECTED|expected|SURFACE|== \\[|assert set in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_surface.py"
  - "grep review|outcome|sq runs|stats in /Users/manta/source/repos/manta/squadron/tests/cli/test_help.py"
  - "grep ^\\\"\\\"\\\"|^def |^class  in /Users/manta/source/repos/manta/squadron/src/squadron/review/saved_pr_review.py"
  - "grep ^\\\"\\\"\\\"|^[A-Za-z].* in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/__init__.py"
  - "grep sorted\\(|\\.sort\\(|glob\\(|iterdir|date[=:]|def reviews_usage_report in /Users/manta/source/repos/manta/squadron/src/squadron/stats/reviews_report.py"
  - "grep ReviewOutputKey\\.REVIEW_FILE\\s*[:\\]]|REVIEW_FILE:|REVIEW_FILE\\]\\s*=|review_file\\s*=\\s*str\\(|\"review_file\":|str\\(saved|relative_to|as_posix in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep review_file_path\\s*=|review_file_path:|def _review_file_path|review_file_path =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep async def _save_part|return str\\(|return path|saved_path|\\.resolve\\(\\)|as_posix\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
sectionsInDocument: 40
sectionsCovered: 40
effort: xhigh
turns: 80
promptTokens: 7804105
cachedTokens: 7543766
cacheWriteTokens: 260249
completionTokens: 176948
durationSeconds: 740.6
costUsd: 0.919761
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: contract
    summary: "`check_run` is said to return `sq runs wait --json`, but D5 makes two of its outcomes errors"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:140"
  - id: F002
    severity: concern
    category: data-loss
    summary: "An outcome recorded during a pipeline's answer write is lost; the design relies on a tool description"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:244-247"
  - id: F003
    severity: concern
    category: architecture-boundary
    summary: "The server refuses resumes itself, which duplicates 482's checks and breaks \"the server holds no operation logic\""
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:328-333"
  - id: F004
    severity: concern
    category: architecture-departure
    summary: "Resuming a run with no recorded directory departs from the architecture's \"request to name it\""
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:331-333"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F005
    severity: concern
    category: layer-responsibility
    summary: "The saved-review reader is placed in `metrology/`, the measurement layer"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:99"
  - id: F006
    severity: concern
    category: proportionality
    summary: "Overweight: duplicated sections and rationale that tests or the walkthrough already carry"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - id: F007
    severity: note
    category: error-handling
    summary: "`list_runs` drops unreadable run files silently; the result has no count"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:189-201"
  - id: F008
    severity: note
    category: testing
    summary: "The \"same result as the command line\" comparison excludes row limits"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:399-400"
  - id: F009
    severity: note
    category: error-handling
    summary: "`read_review`'s `outcomes_error` cannot report a damaged record, because the store skips it"
    location: "src/squadron/metrology/store.py:216-232"
  - id: F010
    severity: note
    category: contract
    summary: "Argument schemas for `record_finding_outcome` and `report_usage` are not fully specified"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:166"
  - id: F011
    severity: note
    category: duplication
    summary: "The 5-second lock wait needs a retry loop that already exists"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:242-243"
  - id: F012
    severity: note
    category: completeness
    summary: "The component table omits changed files and the script entry"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:90-102"
  - id: F013
    severity: note
    category: dependency
    summary: "D10's fd-1 claim is not true of the installed SDK; the 2.x behaviour is unverified here"
    location: ".venv/lib/python3.13/site-packages/mcp/server/stdio.py:49"
  - id: F014
    severity: note
    category: testing
    summary: "\"Exits within 2 seconds\" can be missed, because a cancel is seen only at the next poll"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:496"
  - id: F015
    severity: note
    category: testability
    summary: "The tests need a way to place a stand-in `sq` beside `sys.executable`"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:326-327"
  - id: F016
    severity: note
    category: single-source
    summary: "`instructions.py` keeps a second list of which capabilities appear"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:297"
  - id: F017
    severity: note
    category: completeness
    summary: "The \"what `sq` lacks\" list is short; `--project` and `--new` come from 481 and 482"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:54"
  - id: F018
    severity: note
    category: under-specification
    summary: "Walkthrough step 1 expects a server name that no section specifies"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:433"
  - id: F019
    severity: note
    category: under-specification
    summary: "The Cursor setup is unverified and deferred to the writer"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:366-368"
  - id: F020
    severity: note
    category: scope
    summary: "Editing the overview page touches 480's artifact"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:56-57"
  - id: F021
    severity: note
    category: error-handling
    summary: "A retry after `no_answer` can start a second run"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:237-239"
  - id: F022
    severity: note
    category: under-specification
    summary: "Reviews with no `dateCreated` need a place in the newest-first sort"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:199-201"
  - id: F023
    severity: note
    category: architecture-boundary
    summary: "Result shaping (`limit`, `omitted`, date sort) lives in the server"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:199-203"
  - id: F024
    severity: note
    category: wording
    summary: "\"The entry `show --json` has for it\" is ambiguous"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:275"
  - id: F025
    severity: pass
    category: verified
    summary: "The CLI moves keep the existing test patch targets valid"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:408-409"
  - id: F026
    severity: pass
    category: verified
    summary: "Importing the server can avoid `squadron.cli` and `typer`"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:407"
  - id: F027
    severity: pass
    category: verified
    summary: "The D7 frontmatter mapping matches what the review writer produces"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:254-267"
  - id: F028
    severity: pass
    category: verified
    summary: "The interfaces named from 481 and 482 match their slice documents"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:76-84"
---

# Review: slice — slice 483

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] `check_run` is said to return `sq runs wait --json`, but D5 makes two of its outcomes errors

D2 (line 140) and D4 (lines 189-191) say `check_run` returns the document `sq runs wait --json` prints, and the test at lines 399-400 compares them. D5 (line 218) makes `run_not_found` and `run_unreadable` errors for `check_run`. `sq runs wait --json` does not error for these. `src/squadron/cli/commands/runs.py:107-120` prints the outcome document for every outcome, and `src/squadron/pipeline/run_wait.py:36-43` defines `not_found` and `unreadable` as outcomes with exit codes 5 and 6. The comparison test cannot pass for those two cases as written. Pick one shape, either the document with a failure marker or an `isError` result, and state it in D2 and D4.

### [CONCERN] An outcome recorded during a pipeline's answer write is lost; the design relies on a tool description

D6 says the lock does not cover `start_answer()` and `record_answers()`, so an outcome recorded between their read and write is lost. It mitigates this only with "record outcomes when the run has stopped", which the agent can ignore. The code confirms the window. `src/squadron/pipeline/actions/review_outcomes.py:82-97` and `:100-123` load the record, `_apply_answers` awaits a git diff (`:134`, `:163-178`), then the record is saved with no lock. The fix is local: take the same `outcomes.flock` around each load-and-save in those two functions. Then every write to a review's record is under one lock, and the loss sentence can go.

### [CONCERN] The server refuses resumes itself, which duplicates 482's checks and breaks "the server holds no operation logic"

D9 has the server read the run record with `StateManager.load()`, decide `run_not_found`, `directory_missing` or `directory_unknown`, and return them without starting `sq`. 482 already runs these checks in `run_background.py` before any worker starts (`project-documents/user/slices/482-slice.background-runs.md:136-139`). It says "One set of checks. The launcher does not repeat them. Checking in both … could give two answers" (lines 133-135). Arch line 34 says "The server holds no operation logic." The server must read the recorded directory to set the working directory, but it should not decide what a missing or damaged record means. Put the lookup in one function under `pipeline/` that returns the recorded directory or raises 482's failure kind, and have both `run_background.py` and the server call it. The sentence "without a readable record … returns the kind from D5" also needs to say which kind each read failure gives, since D5 uses both `run_not_found` and `run_unreadable` for `resume_run`.

### [CONCERN] Resuming a run with no recorded directory departs from the architecture's "request to name it"

Arch line 42 says "a record without one is refused, with a request to name it." D9 refuses it and asks for a shell command, `sq run --resume` from the project's directory. D3 (line 175) gives `resume_run` no directory argument, on the ground that a directory "could not help". That holds only while 482 refuses such records (`482-slice.background-runs.md:147`). Matching the architecture means `resume_run` takes a `directory` and 482's background resume accepts it, which changes 482's `directory_unknown` contract. Either amend arch line 42 to allow the shell fallback, or add the argument and change 482. The design should say which.

### [CONCERN] The saved-review reader is placed in `metrology/`, the measurement layer

`metrology/saved_review.py` would hold the document of a saved Markdown review. `src/squadron/metrology/__init__.py:1-6` describes metrology as the durable home for oracle verdicts and measurement records. Loading saved review files already lives in `review/`: `src/squadron/review/saved_pr_review.py:1` loads a saved PR review. Put the reader in `review/` (for example `review/saved_review.py`). `metrology/review_outcome_edit.py` stays where it is, because outcome records are metrology records.

### [CONCERN] Overweight: duplicated sections and rationale that tests or the walkthrough already carry

The document runs to 546 lines with ten decisions, 27 test cases, a five-step walkthrough, and success criteria that restate both. Cuts:
- D4 lines 197-198 and 203: the two measured sizes and the 95% figure. Keep the rule (`limit` default 20, maximum 50; `read_review` cut at 40,000) and drop the measurements, which cannot be reproduced here anyway.
- D9 lines 331-333: the #303 history. One sentence is enough.
- D3 lines 178-181: the reasons for the comma and `review_file` rules. The rules stay; the tests carry them.
- Success Criteria, Functional Requirements (lines 387-395): these repeat walkthrough steps 3 and 5 (lines 454-476) and test cases at lines 484-496. Keep one.
- Special Considerations (lines 544-545): the no-`$ref` rule is a schema test, not prose.
- D10 (lines 345-347): once child output is captured (D9 line 336), the fd-1 sentence is unnecessary (see the NOTE on that claim). Keep the `sys.stdout` redirect only.

### [NOTE] `list_runs` drops unreadable run files silently; the result has no count

`StateManager.list_runs` skips a state file it cannot read and logs a warning only (`src/squadron/pipeline/state.py:896-903`). D4's listing result carries `omitted`, which counts only what `limit` cut. A damaged run disappears from the agent's view with no sign. Add an `unreadable` count to the result, or say in the description that unreadable files are skipped.

### [NOTE] The "same result as the command line" comparison excludes row limits

The test compares each result with its `sq` command "apart from the wrapping and the order in D4". D4 also cuts rows at `limit` (default 20). A project with more than 20 runs or reviews fails the comparison as written. Compare with `limit` at 50, or exclude `omitted` and the cut from the comparison.

### [NOTE] `read_review`'s `outcomes_error` cannot report a damaged record, because the store skips it

D7 (line 266) says `outcomes_error` gives "why the records could not be read". The store reads through `iter_records`, which skips an unreadable file with a warning (`store.py:216-232`). `MetrologyOutcomeStore.for_project` uses it (`src/squadron/metrology/review_outcome_store.py:44-52`). A damaged record therefore shows as no outcome, and `outcomes_error` stays null. `sq review outcome set` picks `records[-1]` (`src/squadron/cli/commands/review_outcome.py:110`), which can be an older record. Add a Test Cases line for a damaged record, and change the read path if `outcomes_error` must report it.

### [NOTE] Argument schemas for `record_finding_outcome` and `report_usage` are not fully specified

D3 does not list the values of `outcome`. The answerable values are `fixed`, `wrong`, `intended` and `not-worth-fixing` (`src/squadron/review/outcomes/vocabulary.py:35-40`), with a hyphen; D8 (line 293) writes "not worth fixing". D3 also does not give the type of `slice`: `sq stats slice` takes an index, and `sq stats reviews --slice` takes an index or a name. It does not say which reports accept `slice` and `pipeline`. `sq stats runs` takes both, and `sq stats reviews` takes a slice filter. The rule "an argument the chosen report does not use is refused" (lines 182-184) cannot be applied until these are listed. Publish them as literals in the schema, as the design's own rule at line 544 asks.

### [NOTE] The 5-second lock wait needs a retry loop that already exists

`src/squadron/core/file_lock.py:32-52` takes only a non-blocking lock, so "tries for up to 5 seconds" needs a poll loop. `src/squadron/codehost/metadata_lock.py:93-111` already has one (`_acquire`, 0.05 s poll). Move that loop into `core/file_lock.py` and call it, rather than writing a second.

### [NOTE] The component table omits changed files and the script entry

Missing from the table: `stats/usage_report.py` gains a flag on `RunUsageLoadError` (`src/squadron/stats/usage_report.py:43-50`, raised at lines 120 and 126). The two moved functions also need `_totals_json` from `src/squadron/cli/stats_views.py:237-250`, which the design does not name. `pyproject.toml:46-48` needs the `sq-mcp` script. The module for `sq review show` is not named; arch line 52 puts `review.py` at about 1,700 lines.

### [NOTE] D10's fd-1 claim is not true of the installed SDK; the 2.x behaviour is unverified here

D10 (line 345) says the SDK "points file descriptor 1 at stderr" while it serves. The installed `mcp` (1.x) wraps `sys.stdout.buffer` and does no `dup2`. The 2.3 behaviour the design relies on cannot be checked here. D9 already captures child output through pipes, so the protocol does not depend on the fd claim. Keep the `sys.stdout` redirect and the test at line 405, and verify the SDK claim when #74 lands.

### [NOTE] "Exits within 2 seconds" can be missed, because a cancel is seen only at the next poll

`wait_for_run` sleeps for at most `WAIT_POLL_INTERVAL_SECONDS = 2.0` (`src/squadron/pipeline/run_wait.py:33`, `:114`). A `sleep` that sets a flag and then calls `time.sleep` is noticed up to 2 s later, and the interpreter waits for the worker thread before it exits. Make the injected `sleep` wait on a `threading.Event`, so a cancel wakes it at once. The 2-second test is then achievable.

### [NOTE] The tests need a way to place a stand-in `sq` beside `sys.executable`

Test cases at lines 490, 494 and 515 use a stand-in `sq`, and D9 finds `sq` only beside `sys.executable`. No injection point is named, so a test would have to write into the interpreter's own bin directory. Name a seam in `sq_command.py`, for example a function that takes the interpreter path.

### [NOTE] `instructions.py` keeps a second list of which capabilities appear

The capability file (480) is meant to be the one source. D8 has `instructions.py` name `run-pipeline` and `report-usage`, so which capabilities appear is decided in code as well as in the file, and 484 must edit code to add `review-work`. A flag on each capability in the file would keep that in one place. This needs a 480 change, so it is a note.

### [NOTE] The "what `sq` lacks" list is short; `--project` and `--new` come from 481 and 482

Included says the only things `sq` lacks are D7's. `sq runs list` has no `--project` today (`src/squadron/cli/commands/runs.py:41-60`), and `list_runs` and walkthrough step 5 (line 471) depend on it. 481 adds it, along with `sq pipelines list --json --cwd` (481 D9). 482 adds `--new`. The dependency is real and in Interfaces Required, but the Included list should say so.

### [NOTE] Walkthrough step 1 expects a server name that no section specifies

The expected `serverInfo.name` of `squadron` appears only in the walkthrough. D1 or D4 should set it.

### [NOTE] The Cursor setup is unverified and deferred to the writer

The design says Cursor's documentation "could not be read" and will be checked "when the page is written". The `docs/MCP.md` deliverable (line 411) cannot be specified until then. Read the Cursor page before approval, or mark the Cursor section as unverified in the document.

### [NOTE] Editing the overview page touches 480's artifact

`docs/AGENT-OVERVIEW.md` is 480's page, and 480 owns its capability-text test (`tests/docs/test_capability_texts.py`, 480 slice lines 186-192 and 376). Lines 56-57 and 411-412 add MCP text without saying which lines. Name them, and run 480's test after the edit.

### [NOTE] A retry after `no_answer` can start a second run

`start_pipeline` lets `sq` choose the run id. After `no_answer` the agent is told the run "may have started" and to check `list_runs`. A retry without checking starts a second run of a non-mutating pipeline. 482 accepts `--run-id` and refuses an existing run (`run_exists`), so the server could pass its own id and make a retry safe. This needs a 45-second timeout first, so it is a note.

### [NOTE] Reviews with no `dateCreated` need a place in the newest-first sort

`src/squadron/stats/reviews_report.py:30` gives rows `date: str | None`, and the rows come in file-name order (`:59`). The newest-first rule needs a rule for `None`, for example last.

### [NOTE] Result shaping (`limit`, `omitted`, date sort) lives in the server

Arch line 34 says that if the server needs something `sq` cannot do, `sq` learns it. The row limit and date sort are not specific to MCP, so they could be `sq` options that the server calls, which would keep the shell result the same. The stated reason (Claude Code's 50,000-character limit) concerns the output size, which is the server's business. The sort and cut could still move to shared code. Decide and state it.

### [NOTE] "The entry `show --json` has for it" is ambiguous

This could mean `sq review outcome show --json`, which prints a list of records, or `sq review show --json`, which prints the findings. Say which.

### [PASS] The CLI moves keep the existing test patch targets valid

`tests/cli/test_review_outcome.py:20,33` patches `review_outcome.metrology_outcome_store`. The design keeps that call in the CLI and passes the store in, so the patch still applies. `tests/cli/test_stats.py:90` patches `squadron.cli.stats_views.get_all_aliases`, which stays in the renderer. No test imports the private helpers the design moves (`_records_for`, `_loaded_history`, `_finding_lines`).

### [PASS] Importing the server can avoid `squadron.cli` and `typer`

No module outside `src/squadron/cli/` imports `squadron.cli`, `typer` or `rich`. The import test at line 407 is achievable, provided the moved code stays free of CLI imports.

### [PASS] The D7 frontmatter mapping matches what the review writer produces

The writer emits `providerFailure: true` (`src/squadron/review/persistence.py:532`), `runId` (`:600`) and `verdict: UNKNOWN` for provider failures (`:1173`). The sample review `project-documents/user/reviews/480-review.slice.agent-overview.md` has `reviewType`, `aiModel`, `reviewedSha`, `dateCreated`, `sourceDocument`, and findings with `id`, `severity`, `category`, `summary` and `location`.

### [PASS] The interfaces named from 481 and 482 match their slice documents

481 gives `project_pipelines_dir(directory)` (`project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:100`) and `RunDirectoryUnknownError` (`:298`). 482 gives `pipeline/start_failure_kind.py` (`482-slice.background-runs.md:89`), the receipt keys `working_directory`, `log_path` and `pid` (`:207-214`), and `missing_credential` (`:242`). `wait_for_run()` already takes `sleep` (`src/squadron/pipeline/run_wait.py:73-85`). The 481 and 482 items are not in code yet, which is expected for dependencies.

### Run Digest

- Response length: 33805 chars
- Response is newline-free: no
- Tool calls made: 79
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 80
- Tokens — prompt / cached / cache write / completion / reasoning: 7804105 / 7543766 / 260249 / 176948 / not computed
- Duration: 740.6 s
- Cost: $0.92 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 28
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 28
- Finding-shaped matches — surviving validation: 28

## Resolution

- Finding 1, `check_run` outcomes that are errors: changed. D4 says that `not_found` and `unreadable` are errors here, where `sq runs wait --json` prints a document.
- Finding 2, outcome lost during a pipeline's write: changed. The outcome store gets `update()`, which reads, changes and writes under the lock. The tool, `sq review outcome set` and both pipeline functions use it. The sentence that accepted the loss is gone, and a test case covers it.
- Finding 3, checks repeated in the server: changed. `recorded_directory()` in `pipeline/` makes them once, for the server and `run_background.py`. D9 names the kind for each failure.
- Finding 4, "request to name it": changed. The architecture now says that a check asks for the directory and a resume is refused with the shell command that works. 482 is unchanged.
- Finding 5, reader in `metrology/`: changed. The reader is `review/saved_review.py`. `metrology/review_outcome_edit.py` adds the outcomes, so `review/` still does not import `metrology/`.
- Finding 6, overweight: changed. All six named cuts are made. The bounded check, which stood only under Functional Requirements, is now a test case, and the `$ref` rule is a line under the schema requirement.
- Finding 7, unreadable run files (note): no change. `sq runs list` skips them the same way; a note adds no material.
- Finding 8, row limits in the comparison (note): changed. The criterion now excepts what D4 says about wrapping, order, `limit` and cut text.
- Finding 9, damaged outcome record (note): no change. The store's rule of skipping one with a warning is older than this slice.
- Finding 10, argument values (note): no change. D3 says the schemas are published; their values come from `ANSWERABLE_OUTCOMES` and the `sq stats` options.
- Finding 11, existing retry loop (note): no change; left to the task breakdown.
- Finding 12, component table (note): no change beyond the rows for findings 2, 3 and 5. D5 names the `RunUsageLoadError` flag and the scope names the script.
- Finding 13, file descriptor 1 (note): changed. The sentence is cut with finding 6. The claim holds for `mcp` 2.3.0 and 2.4.1, which were installed and read; the review looked at 1.26.
- Finding 14, exit within 2 seconds (note): rejected. The prototype's `sleep` runs on the event loop and is woken by the cancel at once; the server closed in 0.1 to 0.2 seconds.
- Finding 15, stand-in `sq` (note): no change; left to the task breakdown.
- Finding 16, second list of capabilities (note): no change. It goes away when 484 adds `review-work`, and a flag in the file would change 480.
- Finding 17, what `sq` lacks (note): no change. Interfaces Required lists what 481 and 482 provide.
- Finding 18, server name (note): no change. The walkthrough states it.
- Finding 19, Cursor setup (note): no change. The design already marks it as unverified.
- Finding 20, overview page (note): no change. The full test suite, which includes 480's test, is a criterion.
- Finding 21, retry after `no_answer` (note): no change. The error says to look at `list_runs` first.
- Finding 22, reviews without a date (note): no change; a note adds no material.
- Finding 23, result shaping in the server (note): no change. The limit is about the size of a tool result, which is the server's concern.
- Finding 24, "the entry `show --json` has for it" (note): changed. It names `sq review outcome show --json`.
- Finding 25, test patch targets (pass): nothing to change.
- Finding 26, imports (pass): nothing to change.
- Finding 27, frontmatter mapping (pass): nothing to change.
- Finding 28, interfaces from 481 and 482 (pass): nothing to change.
