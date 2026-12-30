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
reviewedSha: d0fae5d1eb545bf0f5ae86a42286d9a92aa9f95e
reviewedBlob: 1e45e5cfb19abbc47013021a8e7ef5afd1dc8e93
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 70
injected:
  - key: input
    path: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
    chars: 27817
    sha256: 9fecb5cca852b2519e78ddb3a55d20265cf1142c0174c14c8c362835dc97564d
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20122
    sha256: 2ddc0da6bfdd9ac5e17e41f103f0a30c9e204aa2a10820eb820a71eef57dff47
    whole: true
filesRead:
  - "pyproject.toml"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "project-documents/user/slices/480-slice.agent-overview.md"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/cli/commands/review_outcome.py"
  - "src/squadron/stats/git_history.py"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/cli/stats_views.py"
  - "src/squadron/stats/json_support.py"
  - "src/squadron/__init__.py"
  - "src/squadron/metrology/review_outcome_store.py"
  - "src/squadron/review/outcomes/vocabulary.py"
  - "src/squadron/cli/app.py"
  - "project-documents/user/reviews/480-review.slice.agent-overview.md"
  - "src/squadron/metrology/store.py"
  - "tests/test_import_purity.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/logging.py"
  - "src/squadron/metrology/identity.py"
  - "src/squadron/cli/stats_runs_views.py"
  - "src/squadron/stats/reviews_report.py"
  - "src/squadron/stats/usage_report.py"
  - "src/squadron/pipeline/schema.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/review/persistence.py"
searches:
  - "list_files src/squadron/**/*.py in ."
  - "list_files **/pyproject.toml in ."
  - "list_files project-documents/user/architecture/*capab* in ."
  - "grep load_capabilities|capabilities in ."
  - "list_files src/squadron/{cli,metrology,stats,pipeline,mcp_server,cli/background}/**/*.py in ."
  - "grep def wait_for_run|def run_outcome|def load_capabilities|def project_pipelines_dir|class RunDirectoryUnknownError|class StartFailureKind|def run_report_json|def reviews_report_json|def load_history|def find_review_records|def set_outcome in src"
  - "list_files src/squadron/**/*.py in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "list_files project-documents/user/slices/4[89]*.md in /Users/manta/source/repos/manta/squadron"
  - "grep load_history|def |^from|^import in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep ^\\s*(from squadron\\.cli|from squadron import cli|import typer|from typer|import squadron\\.cli) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep typer\\.(Option|Argument)\\(|@(run|runs|outcome|review|pipelines)_?\\w*\\.command|\\.command\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep typer\\.(Option|Argument)\\(|\\.command\\(|\\.add_typer|add_typer in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep load_dotenv|dotenv in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep flock|fcntl|Lock\\(|lock|os\\.replace|tempfile|def write_record|def iter_records|def load_record in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep docType|frontmatter|def parse_|def read_review|def load_review|reviewed_sha|provider_failure|untrusted in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep reviewType|review_type|\"verdict\"|provider_failure|providerFailure|reviewed_sha|\"run_id\"|untrusted_text|def read_review_frontmatter in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^(findings|provider|providerFailure|provider_failure|runId|run_id|dateCreated|dateUpdated|aiModel|reviewedSha|docType|verdict):|^  - id|^---$ in /Users/manta/source/repos/manta/squadron/project-documents/user/reviews/480-review.slice.agent-overview.md"
  - "grep def save_provider_failure|def save_review_result|provider_failure|providerFailure|\"docType\"|DocType\\.REVIEW|def save_|findings in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def save_provider_failure|provider|PROVIDER_FAILURE|docType|DOC_TYPE|REVIEWS_DIR =|def save_review in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep cli\\.stats_views|cli\\.commands\\.stats|cli\\.commands\\.review_outcome|cli\\.commands\\.runs|_loaded_history|_records_for|set_outcome|run_report_json|reviews_report_json|_totals_json|load_history|git_history|cli\\.commands\\.review\\b|typer in /Users/manta/source/repos/manta/squadron/tests"
  - "grep cli\\.stats_views|cli\\.commands\\.stats\\b|cli\\.commands\\.review_outcome|_loaded_history|_records_for|set_outcome|run_report_json|reviews_report_json|_totals_json|load_history|cli\\.stats_|stats_views in /Users/manta/source/repos/manta/squadron/tests"
  - "grep (review_outcome|outcome_app|stats_app|stats_views|git_history|review\\.py|review_outcome_store|runs\\.py|runs_app) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _MODULE|patch\\(|monkeypatch\\.setattr|import  in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_outcome.py"
  - "grep squadron\\.(cli|stats|metrology|pipeline)\\.[a-z_.]+\\\"|\\\"squadron\\.[a-z_.]+\\.[a-z_]+\\\"|f\\\"\\{_MODULE\\} in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_save_outcome.py"
  - "grep def listing_document|def list_run_summaries|return \\{|return \\[|\\\"runs\\\"|def unavailable_summary|def unavailable_details|def render_run_listing in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |^from |^import |Path\\.cwd|os\\.getcwd in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_listing.py"
  - "list_files {docs/*.md,README.md,CHANGELOG.md,AGENTS.md,DEVLOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep command\\(\\\"show\\\"|command\\(\\\"list\\\"|def show|@review_app|review_app = |invoke_without_command|def _emit_listing|def derive_project_id|raise MetrologyIdentityError|class StartFailure|FailureKind in /Users/manta/source/repos/manta/squadron/src"
  - "grep def derive_project_id|def read_review_frontmatter|raise MetrologyIdentityError|def review_file_key|def resolve_store_dir|Path\\.cwd|os\\.getcwd in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep sort|sorted\\(|reverse=|def reviews_usage_report|def runs_usage_report|def run_usage_report|class RunUsageLoadError|def to_json_dict in /Users/manta/source/repos/manta/squadron/src/squadron/stats"
  - "grep DEFAULT_CATEGORIES|def plan_prune|run_ids|statuses or|if not run_ids|if run_ids|statuses is None|statuses=None in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_prune.py"
  - "grep dispatch|prompt|model|params|\\bparams\\b|class .*Step|required in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/schema.py"
  - "grep project-documents|pipelines|def project_pipelines_dir|def discover_pipelines|def load_pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep ^\\s*(dispatch|prompt|model|params):|prompt:|class DispatchConfig|class DispatchStepConfig|dispatch in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep prompt|\\{model\\}|dispatch:|required in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep \"prompt\"|'prompt'|prompt in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/dispatch.py"
  - "grep number=|number:\\s*int|def review_file_key|class OutcomeFinding|class ReviewOutcomes|review_files|F\\{|f\\\"F|id=\\\"F in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep OutcomeFinding\\(|number|class OutcomeFinding|class ReviewOutcomes|review_files|def review_file_key in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/review_outcome_models.py"
  - "grep OutcomeFinding\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep isatty|typer\\.confirm\\(|input\\(|sys\\.stdin in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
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
turns: 71
promptTokens: 5353382
cachedTokens: 5090600
cacheWriteTokens: 262718
completionTokens: 181128
durationSeconds: 747.1
costUsd: 0.8448
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: existing-code
    summary: "`read_review` treats \"no outcome record\" as an error, so the common case fails"
    location: "src/squadron/cli/commands/review_outcome.py:56"
  - id: F002
    severity: concern
    category: data-safety
    summary: "Outcome writes are read-modify-write with no lock across processes"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:241-243"
  - id: F003
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 5 prunes every default-category run on the machine if the id list is empty"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:475"
  - id: F004
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 4 cannot fail"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:465"
  - id: F005
    severity: concern
    category: security
    summary: "Start-document failure messages carry worker output that is not marked as untrusted"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:214"
  - id: F006
    severity: concern
    category: alignment
    summary: "A pause with `has_pause_command: null` falls through to \"answer it\""
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:299"
  - id: F007
    severity: concern
    category: error-handling
    summary: "`resume_run` falls back to the user's home directory, and the server's read of the run record is not designed"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:320-322"
  - id: F008
    severity: concern
    category: error-handling
    summary: "Child `sq` processes inherit the server's stdin, which carries the protocol"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:323-324"
  - id: F009
    severity: concern
    category: error-handling
    summary: "D5 leaves three error paths without a kind"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:219"
  - id: F010
    severity: concern
    category: test-impact
    summary: "\"Tests change only in imports\" is wrong: a test patches a moved name"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:404-405"
  - id: F011
    severity: concern
    category: boundaries
    summary: "The `notes` key depends on CLI text the server cannot import"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:195-196"
  - id: F012
    severity: concern
    category: existing-code
    summary: "The `reviews` report is ordered by file name, so `limit` does not keep the newest rows"
    location: "src/squadron/stats/reviews_report.py:59"
  - id: F013
    severity: concern
    category: integration
    summary: "`read_review` promises \"what was done about each finding\", but the document has two lists with no join"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:257-259"
  - id: F014
    severity: concern
    category: test-design
    summary: "Provider-failure reviews are unspecified for `read_review`, and their verdict is not null"
    location: "src/squadron/review/persistence.py:1173"
  - id: F015
    severity: concern
    category: duplication
    summary: "`saved_review.py` duplicates the existing review-frontmatter reader and docType rule, and the key mapping is not stated"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:99"
  - id: F016
    severity: concern
    category: integration
    summary: "`StartFailureKind` is moved out of a module 482 defines as a `typer` class"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:225"
  - id: F017
    severity: concern
    category: alignment
    summary: "The `check_run` tool sentence promises reviews the server cannot return until 484"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:281"
  - id: F018
    severity: concern
    category: proportionality
    summary: "The design is heavier than the slice needs; name the cuts"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - id: F019
    severity: note
    category: under-specification
    summary: "The `resume_run` naming rule does not hold for its own arguments"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:178"
  - id: F020
    severity: note
    category: under-specification
    summary: "D2's \"Runs what\" column names `sq` commands for reads, but the data flow runs them in-process"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:137"
  - id: F021
    severity: note
    category: under-specification
    summary: "D6 does not say how the cancelled sleep ends the thread"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:235-236"
  - id: F022
    severity: note
    category: test-design
    summary: "Test-case mechanism for a stand-in `sq` is not stated"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:493"
  - id: F023
    severity: note
    category: alignment
    summary: "Instructions say \"tell the user\"; the architecture says \"tell the Project Manager\""
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:300"
  - id: F024
    severity: note
    category: alignment
    summary: "\"As 480 expected\" misstates 480's slice"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:271-272"
  - id: F025
    severity: note
    category: integration
    summary: "484's \"one row and one function\" understates the work per tool"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:412"
  - id: F026
    severity: note
    category: alignment
    summary: "The 1,200-word page limit has no budget for the lines this slice adds"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:408"
  - id: F027
    severity: note
    category: process
    summary: "The #217 comment is outward-facing and has no owner or command"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:372-373"
  - id: F028
    severity: note
    category: under-specification
    summary: "Several external claims could not be checked here"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:231"
  - id: F029
    severity: note
    category: test-design
    summary: "The lower `mcp` bound has no test"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:73-74"
  - id: F030
    severity: note
    category: under-specification
    summary: "Placement of the new `sq review show` command is not stated"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:250"
  - id: F031
    severity: note
    category: under-specification
    summary: "The `report_usage` argument-to-report mapping is incomplete"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:183-185"
  - id: F032
    severity: pass
    category: alignment
    summary: "The slice plan's 483 scope is fully covered"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:46-57"
  - id: F033
    severity: pass
    category: existing-code
    summary: "`sq` flags and listing shape match the walkthrough and the tool table"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:146"
  - id: F034
    severity: pass
    category: boundaries
    summary: "The import boundary holds today"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:403"
  - id: F035
    severity: pass
    category: existing-code
    summary: "The walkthrough's pipeline is valid for this schema"
    location: "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md:441-443"
---

# Review: slice — slice 483

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] `read_review` treats "no outcome record" as an error, so the common case fails

The design says `outcomes` is "empty when nothing is recorded" (483 line 259). The code does not do that. `_records_for()` raises `_fail("no outcome record for …")`, which exits 1, whenever a file has no records. Records exist only for pipeline reviews with a CONCERN or FAIL finding, so most saved reviews have none. The design also says the moved commands "print the same text and exit with the same codes" (483 lines 404–405). A moved finder that still raises would make `read_review` report `outcomes_error` for almost every review. Fix: the moved finder returns `[]` when there is no record, and the CLI `show` keeps its own "no outcome record" error. Add a Test Cases line: "`read_review` on a review with no outcome record: `outcomes` is `[]`, `outcomes_error` is `null`."

### [CONCERN] Outcome writes are read-modify-write with no lock across processes

Lines 241–243 say calls run one at a time, so five findings recorded at once are not lost. They do not say how. A lock inside one server does not cover a second session's `sq-mcp`, a `sq review outcome set`, or a pipeline saving the same record. `MetrologyOutcomeStore.save` (src/squadron/metrology/review_outcome_store.py:22) and `MetrologyStore.write_record` (src/squadron/metrology/store.py:451) write atomically, which prevents a torn file but not a lost update. Two sessions open two servers, so this is normal use. Fix: take an exclusive file lock around the read-modify-write, the way 482 does for `claim.flock` (482 D8), and have the CLI `set` use the same helper. Add a Test Cases line: two processes record on one review, and both outcomes are kept.

### [CONCERN] Walkthrough step 5 prunes every default-category run on the machine if the id list is empty

`sq runs prune --yes $(… | jq -r '.[].run_id')` runs with no ids when the list is empty, for example after step 3 fails or when the `--project` filter matches nothing. `plan_prune` then selects `DEFAULT_CATEGORIES` for every project (src/squadron/pipeline/run_prune.py:120, and the `named` check at 129–132). The walkthrough has no preview. The step also uses bash word splitting. The environment's shell is zsh, where the ids would arrive as one argument. Fix: `ids=$(…); [ -n "$ids" ] && "$out/env/bin/sq" runs prune --yes ${(z)ids}` or the equivalent, or run prune without `--yes` for this step.

### [CONCERN] Walkthrough step 4 cannot fail

`… & wait` ends with a bare `wait`, which returns 0 whatever the three pytest runs returned. A failing test therefore still ends the step with "Expected: all pass" unchecked. Fix: run the three files in one command, `uv run pytest tests/mcp_server/test_tools.py tests/mcp_server/test_start_tools.py tests/mcp_server/test_server_process.py -q`, or wait on each PID and check its status.

### [CONCERN] Start-document failure messages carry worker output that is not marked as untrusted

D4 (lines 203–204) marks `untrusted_text` on run documents only. The start document from 482 has no such key. Its `failure.message` for `start_failed` is "the last 20 lines of what the worker wrote" (482 slice line 249), which includes agent output. The architecture (480 arch line 119) requires model-written text in results to be marked as material to judge. Fix: state that the start document carries `untrusted_text: ["failure.message"]`, either added by 482 or added by the server wrapper. Name which one.

### [CONCERN] A pause with `has_pause_command: null` falls through to "answer it"

The instructions treat only `true` as "leave it alone". Everything else goes to "Otherwise … answer only what the user's instructions settle" (lines 299–302). In 481 D6, `null` means the record predates the field, so the value is not known. A run paused before the upgrade with a pause command configured would be answered while that command also handles it. The architecture's "Who answers a pause" (480 arch line 101) exists to prevent that double answer. Fix: the instructions say `null` means not known, so leave the pause and tell the user. Add a Test Cases line that checks the instructions text names the `null` case.

### [CONCERN] `resume_run` falls back to the user's home directory, and the server's read of the run record is not designed

D9 says that with no usable record or directory, the server runs `sq` in the user's home. The architecture says a resumed run uses the recorded directory and that a record without one is refused with a request to name it (480 arch line 42). The general rules forbid silent fallbacks. The design also never names the read that finds the run's directory before `sq` starts: `StateManager.load` or 481's `run_outcome`. An unknown run id therefore reaches `sq` in home, where `load_dotenv` reads `.env` from home (src/squadron/cli/app.py:89) before `sq` refuses it. Fix: the server reads the record. If the record is missing or unreadable, return `run_not_found` or `run_unreadable`. If it has no directory, return `directory_unknown` with 481's `RunDirectoryUnknownError` message. Do not start `sq` in either case. Remove the home fallback and add a Test Cases line for an unknown run id.

### [CONCERN] Child `sq` processes inherit the server's stdin, which carries the protocol

D9 covers arguments, directory, outcome and environment, but not stdin. The architecture says "No worker can touch the server's input or output, which carry the protocol" (480 arch line 87). A child that reads stdin would consume protocol bytes. Today the implicit-resume prompt is guarded by `sys.stdin.isatty()` (src/squadron/cli/commands/run.py:1737), so the current command is safe, but the design does not guarantee it for any spawn. Fix: state `stdin=DEVNULL` for every `sq` spawn, with stdout and stderr captured. Add a process test with a stand-in that reads stdin.

### [CONCERN] D5 leaves three error paths without a kind

(a) `record_finding_outcome` on a project with no git remote and no recorded `metrology.project_id`: `derive_project_id` raises `MetrologyIdentityError` (src/squadron/metrology/identity.py:155). The CLI's `_store_errors` also catches `MetrologyStoreError` and `OSError` (src/squadron/cli/commands/review_outcome.py:52). D5 maps only "no record, no such finding, or a finding the reviser already answered" to `outcome_refused`. `report_failed` covers identity and store failures for `report_usage` only. These cases fall to `internal_error`, which logs a traceback and is meant for bugs. A local-only project is normal use, and D7 already treats it that way for `read_review`.
(b) `report_usage` for a run: `run_usage_report` raises one `RunUsageLoadError` for a missing run (src/squadron/stats/usage_report.py:119–122) and for an unreadable one (lines 123–126). D5 has `run_not_found` and `run_unreadable`, but the error has no kind to tell them apart.
Fix: name the kind for (a), for example `report_failed`. For (b), check `FileNotFoundError` before loading, or give the error a kind attribute and say so.

### [CONCERN] "Tests change only in imports" is wrong: a test patches a moved name

Lines 404–405 and development step 1 (line 521) say the moved commands' tests change only in imports. `tests/cli/test_review_outcome.py:20,33` monkeypatches `squadron.cli.commands.review_outcome.metrology_outcome_store`. Once the store call moves to `metrology/review_outcome_edit.py`, that patch no longer reaches the code. The test would hit the real store, not the fake. That is a patch-target change, not an import change. Fix: list each moved name's old and new patch target, or inject the store as a parameter.

### [CONCERN] The `notes` key depends on CLI text the server cannot import

D4 says `notes` holds what `sq runs list` writes to stderr. That text comes from `unavailable_summary()` and `unavailable_details()` in src/squadron/cli/run_views.py:266–276. The design says the server never imports `squadron.cli` (line 105), and the moved-code list (lines 55, 89–102) does not include these helpers. Fix: move the two text helpers into `pipeline/run_listing.py` and call them from both the CLI and the server, or drop `notes` and return counts as data. Dropping it also cuts scope (see the proportionality finding).

### [CONCERN] The `reviews` report is ordered by file name, so `limit` does not keep the newest rows

D4 (lines 200–201) says `limit` "keeps the newest entries or rows, in the document's own order". For `reviews`, rows come from `sorted(reviews_dir.glob("*.md"))`, which orders by file name, and the file name starts with the slice index. The date is `dateCreated` (line 101). With the default `limit` of 20 on this project's 480 reviews, the server keeps the 20 highest file names, not the 20 newest. The `runs` report does sort newest first (src/squadron/stats/usage_report.py:245). Fix: state that `reviews` rows are sorted by `date` descending before `limit` applies, and add a Test Cases line for it.

### [CONCERN] `read_review` promises "what was done about each finding", but the document has two lists with no join

The tool sentence (line 282) promises per-finding outcomes. The `findings` list (line 257) comes from frontmatter and is keyed by `id`, such as `F001`. The `outcomes` list (line 259) holds records whose findings have an integer `number` and a `finding_id` (src/squadron/metrology/review_outcome_models.py:39–44). `record_finding_outcome` takes `number` (line 168), as `sq review outcome set` does (src/squadron/cli/commands/review_outcome.py:100). The design never says which key joins the two, or that an agent takes `number` from `outcomes`. Fix: state that `outcomes[].findings[].finding_id` equals `findings[].id`, and either attach each record's `number` to the matching `findings` entry or name the source of `number` in the tool description.

### [CONCERN] Provider-failure reviews are unspecified for `read_review`, and their verdict is not null

D7 (line 255) says `verdict` is `null` when absent. A provider-failure review is not absent its verdict. The writer passes `verdict=Verdict.UNKNOWN.value` to the frontmatter writer (line 1173), sets `provider_failure=True` (line 1188), and writes `**Verdict:** unknown` in the body (line 1201). The body has no findings section. Provider failures are normal use, such as rate limits or an expired sign-in. Fix: add a Test Cases line: "`read_review` on a provider-failure review: `provider_failure` is `true`, `verdict` is `unknown`, `findings` is `[]`, and `text` is cut as usual."

### [CONCERN] `saved_review.py` duplicates the existing review-frontmatter reader and docType rule, and the key mapping is not stated

The codebase already has:
- `read_review_frontmatter()` (src/squadron/metrology/identity.py:167). It raises `MetrologyTargetError` for a missing or frontmatter-less file, which is the behavior D5's `review_unreadable` needs.
- The docType rule: `review_verdict_gate.py:137` compares `docType` with `DocType.REVIEW`.
- `read_frontmatter()` and `parse_frontmatter()` (src/squadron/documents/frontmatter.py:68,77).
Saved reviews use camelCase keys: `reviewType`, `aiModel`, `reviewedSha`, `runId`, `dateCreated`, `providerFailure` (see `project-documents/user/reviews/480-review.slice.agent-overview.md`, lines 2–17 and 131). D7 (lines 254–255) lists snake_case output keys as "from the frontmatter" without the mapping. `stats/reviews_report.py:101` already maps `dateCreated` to `date`. Fix: reuse these readers, and add the key mapping to D7.

### [CONCERN] `StartFailureKind` is moved out of a module 482 defines as a `typer` class

Lines 224–226 say the kinds are taken from `StartFailureKind`, which moves from `cli/background/start_failure.py` to `pipeline/start_failure_kind.py`. 482's design (`project-documents/user/slices/482-slice.background-runs.md:89`) puts `StartFailureKind` and `StartFailure` in one module, and `StartFailure` is a `typer.Exit` subclass. 482 does not provide the split. A server importing that module would load `typer` and `squadron.cli`, which line 403 forbids. The move also changes 482's layout, and 482's Integration Points do not list it. Fix: have 482 put the enum in `pipeline/start_failure_kind.py` and keep `StartFailure` in `cli/`. Name that as a dependency under Interfaces Required.

### [CONCERN] The `check_run` tool sentence promises reviews the server cannot return until 484

The sentence says "Reports where a run stands: its status, pause, failure and reviews." Reviews are not in the run outcome document until 484. The design applies this rule to `review-work` (line 287: "Listing `review-work` now would promise something the server cannot do"), and it applies here too. Fix: remove "and reviews" until 484.

### [CONCERN] The design is heavier than the slice needs; name the cuts

The design runs to 535 lines for eight tools, two `sq` additions, three moves and the docs. Most of it is required. These parts are not:
1. The `notes` key (lines 195–196). It needs CLI text and adds a key nothing requires. Use a count from the listing if one is wanted.
2. The home-directory fallback (lines 320–322). See the `resume_run` finding.
3. A separate `usage_tool.py` (component table, line 98) for one tool, while `run_tools.py` already holds the three read tools. Put `report_usage` beside them.
4. The prototype narrative in D1 (lines 128–131), and the external timing justification in D6 (line 231, "Codex gives a call 60 seconds…"). Keep the bounds and drop the justification.
Keep the Cursor setup docs, because the slice plan lists them (480-slices lines 82–98). Keep `sq review show`, the `params` comma rule, `limit` and `omitted` (lines 198–200 show why), and the 40,000-character cut.

### [NOTE] The `resume_run` naming rule does not hold for its own arguments

"The argument names are those in `resume_options`, without the dashes." `max_cost_usd` is not one of them (481 D1 lists `--instructions`, `--decision`, `--flagged`). `--flagged` appears for a completed batch with flagged items (481 D2, `retry_flagged`), and 482 refuses it in the background (482 D8). 482 says a resume tool leaves `retry_flagged` to the shell (482 slice lines 367–368). State that `flagged` is not an argument, name the shell path for `retry_flagged`, give `max_cost_usd` its flag `--max-cost`, and decide whether `model` and `io_dir` are exposed (482 D8 accepts them).

### [NOTE] D2's "Runs what" column names `sq` commands for reads, but the data flow runs them in-process

Lines 109–113 and the plan say reads call shared code. The table reads as subprocess calls. The distinction matters: `sq stats slice` and `sq stats reviews` read the cwd (src/squadron/cli/commands/stats.py:79,117), so an in-process call must pass `directory`. `check_run`'s document is assembled in the CLI (src/squadron/cli/commands/runs.py:110–111: `wait_for_run`, then `run_outcome`), and the server has to repeat that or share it. Fix: state that reads are in-process, that the table names the `sq` command the comparison test uses, and move the `wait` composition into `pipeline/run_wait.py` or `run_outcome.py`.

### [NOTE] D6 does not say how the cancelled sleep ends the thread

`wait_for_run()` takes an injectable `sleep` (src/squadron/pipeline/run_wait.py:80) and calls it between polls (line 114). A `sleep` that returns normally keeps polling until the deadline, so "no thread is left behind" needs the sleep to raise a cancellation exception, which `wait_for_run` lets through. Say so. The "server exits within 2 seconds" test would catch a wrong version.

### [NOTE] Test-case mechanism for a stand-in `sq` is not stated

The server locates `sq` beside `sys.executable` (lines 318–319), which a PATH change cannot replace. Say how the stand-in gets there, for example a stand-in in the test interpreter's bin directory or an injectable path.

### [NOTE] Instructions say "tell the user"; the architecture says "tell the Project Manager"

480 arch line 101 says the agent tells the Project Manager. The instructions say "tell the user". Either wording may suit the audience, but the two should match. This is wording only, so no scope change.

### [NOTE] "As 480 expected" misstates 480's slice

480's slice (lines 313–315) expects 483 to add "a sentence for each tool that opens its description". Using a per-tool sentence is the right choice. The citation to 480 is what is wrong.

### [NOTE] 484's "one row and one function" understates the work per tool

A new tool also needs a Pydantic argument model (D3), output-schema keys (D4), a `tools` sentence (D8), the published-set check and tests. Say "one row, one function, one model, one sentence, and its tests."

### [NOTE] The 1,200-word page limit has no budget for the lines this slice adds

480 D6 caps the page at 1,200 words, and 480's Test Cases include "The page over 1,200 words: fails." Lines 56–57 add MCP lines to the same page, and line 408 says only "within its word limit." Name the section that gets the lines and check the count in the walkthrough.

### [NOTE] The #217 comment is outward-facing and has no owner or command

"A comment there says so when it ships" posts to a public issue and names no one to post it. Name the command (`gh issue comment 217 --body …`) and who runs it, or mark it as a Project Manager step.

### [NOTE] Several external claims could not be checked here

Not verified: the Codex and TypeScript SDK 60-second defaults (line 231), Claude Code's 50,000-character file threshold and 2,048-character cut (lines 198, 312), the machine sizes of 65,000 and 263,000 characters, and "95% of 480 reviews are under 20,000" (lines 199, 202). The Cursor configuration form is flagged for checking when the page is written (lines 358–360). Check the first group the same way, or cite a source.

### [NOTE] The lower `mcp` bound has no test

The design says 2.3.0 is "the oldest release checked", but no success criterion runs the suite on 2.3.0. Add a check on the lower bound, or say that the bound is the prerequisite's claim and not this slice's test.

### [NOTE] Placement of the new `sq review show` command is not stated

`review.py` is about 1,700 lines (480 arch line 52), so the new command should not go there. Name the new module and its registration in `app.py`.

### [NOTE] The `report_usage` argument-to-report mapping is incomplete

`slice` also filters `sq stats reviews --slice` and `sq stats runs --slice` (src/squadron/cli/commands/stats.py:72–75, 193–195). `pipeline` applies to `runs` only. Rule 185 ("an argument the report does not use is refused") needs the full mapping. Also say what `reviews` returns when `project-documents/user/reviews/` is missing: `missing_dir` (src/squadron/stats/reviews_report.py:55), which is normal in a new project.

### [PASS] The slice plan's 483 scope is fully covered

Against the 483 entry in `480-slices.agent-facing-interface.md` (lines 82–98), the design has the eight tools, `sq-mcp`, `sq review show` and `--json` for outcome set, the capability sentences and `instructions`, the setup docs, and every plan success criterion. Nothing is dropped.

### [PASS] `sq` flags and listing shape match the walkthrough and the tool table

`sq stats run`, `reviews`, `slice` and `runs` each have `--json` (src/squadron/cli/commands/stats.py:54,71,111,192). `sq runs list` has `--all`, `--pipeline` and `--json` (src/squadron/cli/commands/runs.py:42–55). `listing_document` returns a bare array (src/squadron/pipeline/run_listing.py:184), so the walkthrough's `.[].run_id` parses. `sq runs prune` prints "Removed N run(s)." (runs.py:199), as step 5 expects. `sq review outcome set` requires `--reason` (review_outcome.py:102), as D3 assumes.

### [PASS] The import boundary holds today

A search of `src/squadron` outside `cli/` finds no module that imports `typer` or `squadron.cli`. The server's read paths can stay clean, provided the moved code takes no cli or typer imports, as the design requires. The moves in the component table (`stats/report_json.py`, `metrology/review_outcome_edit.py`) need care, because the functions they move currently sit next to cli imports.

### [PASS] The walkthrough's pipeline is valid for this schema

`params` is `dict[str, str]` (src/squadron/pipeline/schema.py:53), so `word: required` and `model: haiku` load. A `dispatch` step accepts `model` and `prompt` (src/squadron/pipeline/steps/dispatch.py:44–66), and `{model}` substitution matches shipped pipelines (src/squadron/data/pipelines/P5.yaml:20). The project pipeline directory matches (src/squadron/pipeline/loader.py:38).

### Run Digest

- Response length: 35619 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 5353382 / 5090600 / 262718 / 181128 / not computed
- Duration: 747.1 s
- Cost: $0.84 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 35
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 35
- Finding-shaped matches — surviving validation: 35
