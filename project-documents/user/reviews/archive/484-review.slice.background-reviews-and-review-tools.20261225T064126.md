---
docType: review
layer: project
reviewType: slice
slice: background-reviews-and-review-tools
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/484-slice.background-reviews-and-review-tools.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 583f1768c9005ca59038d71b1503c356448ca25b
reviewedBlob: 52e710e59cd97b4be3c93a7cfba1c0e57da01b5d
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 58
injected:
  - key: input
    path: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md"
    chars: 30764
    sha256: bea5698877c4c78e53c48f5b1c36e46c41910ebe2b70ddac3a2889e5f8e4b222
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20179
    sha256: fd16323e8ca5672ca6735d74e5c7a348d24ab8d13ea9164383e956adfbf2e4ad
    whole: true
filesRead:
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/review/save_target.py"
  - "tests/cli/test_runs_command.py"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "src/squadron/pipeline/run_heartbeat.py"
searches:
  - "grep class RunOwner|RUNNING_STATUS\\s*=|class RunState|def assess_liveness|def wait_for_run|def plan_prune|class CliPersist|class SaveTarget|def resolve_auth_strategy_for_profile|def resolve_and_fetch_pull_request|GIT_FETCH_TIMEOUT_SECONDS\\s*=|class CodeHostError|run_heartbeat_interval_s|def prune\\b|def _\u2026 in ."
  - "list_files project-documents/user/slices/4[78]*.md in ."
  - "list_files src/**/*.py in ."
  - "grep class RunOwner|^RUNNING_STATUS|class RunState\\b|def assess_liveness|def wait_for_run|def plan_prune|class CliPersist|class SaveTarget|def resolve_auth_strategy_for_profile|def resolve_and_fetch_pull_request|^GIT_FETCH_TIMEOUT_SECONDS|class CodeHostError|def prune\\b|def _run_review_command|class Stat\u2026 in ."
  - "list_files src/squadron/{cli,mcp_server,pipeline,review}/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def (list_runs|scan_runs|load|prune|save|_write|runs_dir)|^RESUMABLE_STATUSES|^STATE_READ_ERRORS|^def state_file_name|class RunScan|class UnreadableRun|_SCHEMA_VERSION\\s*=|keep: int in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep untrusted_text|resume_options|\"kind\"|checkout_root|--kind|background-reviews|reviews/unnamed|run_not_found|omitted in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep kind|checkout_root|project_root|untrusted_text|resume_options|limit|omitted|2,000|2000|read_review|start_tools|sq_command|instructions|review-work|capabilit in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep untrusted_text|limit|omitted|2,000|2000|read_review|start_tools|sq_command|instructions|review-work|capabilit|list_runs|check_run|start_review|error form|tools table|parity|decoy|resume_run|run_not_found|invalid_arguments|start_pipeline|StartFailure in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "grep typer\\.(Option|Argument)\\(|@review_app\\.command|@app\\.command|^def |Exit\\(|raise typer\\.Exit|\\.run\\(|_save|save_target|SaveTarget|judge|merge|no_save|unnamed|reviews_dir|~/\\.config|config_dir in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep \"--max\"|\"--judge\"|\"--from\"|\"--drop\"|\"--dry-run\"|\"--inline\"|\"--post\"|\"--revise-model\"|\"--commit\"|\"--json\"|\"--kind\"|\"--background\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def save_review_result|^REVIEWS_DIR|def archive|archive|def _write|reviews_dir|class TargetKind|def save_provider_failure|def _reviews_root|def review_path|unlink|rename|replace\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "list_files src/squadron/{mcp_server,cli/background}/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/AGENT-OVERVIEW.md,docs/MCP.md,docs/COMMANDS.md,CHANGELOG.md,commands/sq/monitor.md} in /Users/manta/source/repos/manta/squadron"
  - "grep RunOwner|RUNNING_STATUS|from squadron\\.pipeline\\.state import in /Users/manta/source/repos/manta/squadron"
  - "grep \\.keys\\(\\)\\s*==|set\\(doc\\)|set\\(entry\\)|== \\{\\s*$|assert doc ==|assert entry ==|== \\{\"run_id\"|== \\{\"outcome\"|\"outcome\": \"|sorted\\(doc|listing_document\\(|run_outcome\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep reviews|runs_dir|scan_runs|list_runs in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep runs list|runs wait|runs prune in /Users/manta/source/repos/manta/squadron/commands/sq/monitor.md"
  - "grep def reviews_usage_report|def _scan|glob|rglob|archive|iterdir in /Users/manta/source/repos/manta/squadron/src/squadron/stats/reviews_report.py"
  - "grep project_run_lock|run_lock|RunLockHeldError|_take_run_lock in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 484|Reviews|review tool|background review|unnamed|prune in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "grep \\bprompt\\b.*input\\(|typer\\.confirm|typer\\.prompt|input\\(|Confirm\\.ask|Prompt\\.ask|click\\.confirm|click\\.prompt in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep GIT_FETCH_TIMEOUT_SECONDS|def fetch_pull_request_refs|def resolve_pull_request|class ExecutionStatus|COMPLETED = |FAILED = |PAUSED = |automatic|keep: int|keep= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep automatic prune|prune.*automatic|automatic.*prune|keep.*ten|ten per pipeline in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep == \\{|set\\(doc|keys\\(\\)|assert doc\\b|assert outcome ==|assert result == in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep timeout|TIMEOUT_SECONDS in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep GIT_QUERY_TIMEOUT_SECONDS\\s*=|GH_.*TIMEOUT.*=|_TIMEOUT_SECONDS\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep ^class \\w+\\(|fix_hint in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/errors.py"
  - "grep write_text|write_bytes|os\\.replace|\\.replace\\(|tmp|atomic in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep review_file|under the directory|inside|outside|within|project-documents/user/reviews|REVIEWS_DIR|escape in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
sectionsInDocument: 40
sectionsCovered: 30
sectionsNotCovered:
  - "Technical Decisions"
  - "D1 \u2014 The same start as a run"
  - "D2 \u2014 When a review counts as started"
  - "D3 \u2014 Failures before the start"
  - "D4 \u2014 One live review per target"
  - "D5 \u2014 A background review always leaves a file"
  - "D6 \u2014 How a review ends"
  - "D7 \u2014 The outcome document"
  - "D8 \u2014 Listing and pruning both kinds"
  - "D9 \u2014 `start_review`"
effort: xhigh
turns: 59
promptTokens: 5613235
cachedTokens: 5352485
cacheWriteTokens: 260686
completionTokens: 186221
durationSeconds: 780.4
costUsd: 0.855997
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: fail
    category: security
    summary: "A `target` that starts with `--` becomes an option, so an agent can post with `post: false`"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:297-312"
  - id: F002
    severity: concern
    category: architecture
    summary: "PR checks run after the start, which contradicts D3 and the code"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:165-168"
  - id: F003
    severity: concern
    category: error-handling
    summary: "A missing `git` gives a receipt and then a failure with no kind"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:182-191"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Every `CodeHostError` becomes `target_not_found`, so a missing `gh` or a sign-in failure reports the wrong cause"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:184"
  - id: F005
    severity: concern
    category: architecture
    summary: "A background review does not take the run lock that the architecture requires for background starts"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:210-212"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F006
    severity: concern
    category: correctness
    summary: "Default pruning of reviews removes every finished review's record and log"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:286-288"
  - id: F007
    severity: concern
    category: correctness
    summary: "Two save paths bypass `CliPersist`, so the D6 claim and the `reviews` list are wrong"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:251-253"
  - id: F008
    severity: concern
    category: correctness
    summary: "The usage claim is wrong for unnamed reviews"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:63"
  - id: F009
    severity: concern
    category: testing
    summary: "\"Existing tests pass unchanged\" is false: two tests pin key sets that the new `review` key changes"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:410-412"
  - id: F010
    severity: concern
    category: scope
    summary: "Automatic pruning of review records is not in the plan and deletes logs unasked"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:291-292"
  - id: F011
    severity: concern
    category: architecture
    summary: "The server duplicates CLI validation and uses a different kind name"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:309-310"
  - id: F012
    severity: concern
    category: nfr
    summary: "The latency target for the start is not restated"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:298"
  - id: F013
    severity: concern
    category: hidden-dependency
    summary: "The D4 identity of a document path depends on Context Forge, and the design does not say so"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:206-209"
  - id: F014
    severity: concern
    category: integration
    summary: "The split of `run_background.py` changes 482's contract without saying so"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:92"
  - id: F015
    severity: concern
    category: scope
    summary: "`resolve_and_fetch_pull_request` is missing from the component table, and `sq pr show` shares it"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:95"
  - id: F016
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 5 needs a comment that no step creates"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:487-488"
  - id: F017
    severity: concern
    category: architecture
    summary: "The start instructions repeat a tool description"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:331-332"
  - id: F018
    severity: note
    category: architecture
    summary: "Pre-start resolution can also run past the 20-second start bound"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:165-168"
  - id: F019
    severity: note
    category: duplication
    summary: "The heartbeat thread duplicates `RunHeartbeat`'s policy"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:157-158"
  - id: F020
    severity: note
    category: error-handling
    summary: "A lock timeout reports `start_failed`, where the same pattern reports the live-holder kind"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:211-212"
  - id: F021
    severity: note
    category: naming
    summary: "Judge failures are classed as `post_failed`"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:242"
  - id: F022
    severity: note
    category: under-specification
    summary: "The verdict order for \"the worst\" is undefined, and `review` has two shapes"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:281-283"
  - id: F023
    severity: note
    category: state
    summary: "A kill during a save can leave a partial review file that the record does not list"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:254-255"
  - id: F024
    severity: note
    category: under-specification
    summary: "Background `--json` reviews are unreadable by the review tool, and `--output-path` does not go to the log"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:195-196"
  - id: F025
    severity: note
    category: walkthrough
    summary: "The walkthrough waits on a fixed sleep and on a string it may never see"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:450-451"
  - id: F026
    severity: note
    category: proportionality
    summary: "The examples restate 482 and 481"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:339-372"
  - id: F027
    severity: pass
    category: architecture
    summary: "Review records sit outside the runs directory, and the shared owner part matches the architecture"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:118-139"
  - id: F028
    severity: pass
    category: integration
    summary: "The walkthrough's keys and exit codes exist in the run code"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:455-461"
---

# Review: slice — slice 484

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A `target` that starts with `--` becomes an option, so an agent can post with `post: false`

D9 builds `sq review <type> --background` from the caller's `target` and says posting happens only with `"post": true` (line 311). It never says how `target` is passed. With `review_type: "pr"` and `target: "--post"`, the command becomes `sq review pr --post --background`. Click reads `--post` as the flag, and `target` is an optional positional (`src/squadron/cli/commands/review_pr.py:233-239`), so the review posts to the current branch's pull request. Test line 546 expects `target_not_found` and nothing posted, which this mechanism does not produce. Architecture line 44 says posting happens "only when the call explicitly asks." Fix: pass each value as `--option=value`, pass the target after `--`, and validate the target's form (index, path, or PR reference) before building the argv.

### [CONCERN] PR checks run after the start, which contradicts D3 and the code

D2 starts a PR review before the fetch and says "nothing to review" ends as `failed`. D3 treats `nothing_to_review` (line 185) and a bad rules file as `invalid_parameter` (line 188) as failures before the start. In `src/squadron/cli/commands/review_pr.py`, the metadata fetch (`:356`), the empty-scope check (`:372`), the rules load (`:386-388`) and the reviewer resolution (`:470`) all run after `resolve_and_fetch_pull_request` (`:352`). The same bad rules file or empty diff therefore gives `invalid_parameter` for `code` and `failed` with `kind: null` for `pr` (D6, line 243). Name which checks move before `go`, so each condition has one kind.

### [CONCERN] A missing `git` gives a receipt and then a failure with no kind

The architecture says a start that fails for a missing `cf`, `git` or credential must say which one (480-arch lines 93 and 117). D3 has `cf_missing` and `missing_credential` but no git kind. The PR fetch needs `git` and runs after the start, so a missing `git` ends as `failed` with `kind: null`. Restating 482 would also need the table to say where `git_missing` and `git_failed` come from (482 lines 245-246). Add the two kinds and check `git` on `PATH` before `go`. The table also lacks a row for an unreadable task file, which `review.py:796-799` exits on.

### [CONCERN] Every `CodeHostError` becomes `target_not_found`, so a missing `gh` or a sign-in failure reports the wrong cause

Line 184 maps any `CodeHostError` to `target_not_found` and relies on the hint text. The code host raises distinct subclasses: `GitHubCliMissingError` and `HostUnauthenticatedError` (`src/squadron/codehost/errors.py:39-46`), `HostCommandTimeoutError` (`:51`), `TargetSyntaxError` (`:96`) and `PullRequestNotFoundError` (`:66`). A missing or unauthenticated `gh` is `missing_credential`, a syntax error is `invalid_parameter`, and only not-found is `target_not_found`. 482 D4 maps by exact exception type, and this design should too. Test line 522 expects `target_not_found` for "gh not signed in", which that mapping would not give.

### [CONCERN] A background review does not take the run lock that the architecture requires for background starts

The architecture says `sq review` gains a background form, and "the worker records its start only after it holds the run lock" (480-arch lines 84-91). D1 records the review only after `go` (lines 146-147), and D4 uses a new `create.flock` in the records directory. The slice never says whether a review takes the run lock. Foreground reviews do not take it today: only `sq run`, `item_resume` and `review_revise` call `project_run_lock`. So a background review can write `project-documents/user/reviews/484-review...` while a mutating pipeline in the same checkout writes that file too, and D4 covers only background-against-background. Either take the run lock (which changes D2 and D4 and adds `checkout_locked`) or state why reviews fall outside the rule.

### [CONCERN] Default pruning of reviews removes every finished review's record and log

D8 says the prune categories and protections "are those of runs" (line 288), and line 91 says `run_prune.py` considers review records. For runs, `UNAVAILABLE` means the pipeline definition cannot be loaded (`src/squadron/pipeline/run_prune.py:178-179`). `UNAVAILABLE` is in `DEFAULT_CATEGORIES` (`:40-47`) and is not protected. A review has no pipeline: `RunState.load_target` is `pipeline_path or pipeline` (`src/squadron/pipeline/state.py:312-317`), and `DefinitionCache.get` would call the loader with nothing (`src/squadron/pipeline/run_listing.py:132-146`). Every finished review would then be `UNAVAILABLE`, and `sq runs prune --kind review --yes` would delete each finished review's record and log. The design must say review records never get `UNAVAILABLE` and list the categories they do use.

### [CONCERN] Two save paths bypass `CliPersist`, so the D6 claim and the `reviews` list are wrong

D6 says `CliPersist.run()` is "the one place that every saved part passes." The provider-failure branch writes a file with verdict UNKNOWN through `save_provider_failure` (`src/squadron/cli/commands/review.py:982-1000`, `src/squadron/review/persistence.py:1223`) without `CliPersist`. The merge-step gate saves through `_save_part` (`review.py:1368-1397`), which D6 does plan to change. The design does not say whether the provider-failure file is in `reviews`. Test line 526-527 ("reviews has the first file") leaves the second part's failure file unaddressed. Decide whether it is listed, with what verdict and kind.

### [CONCERN] The usage claim is wrong for unnamed reviews

Line 63 says the saved file carries the usage and `sq stats reviews` reads it. `sq stats reviews` reads `Path.cwd() / REVIEWS_DIR` (`src/squadron/cli/commands/stats.py:79`), and `reviews_usage_report` globs `*.md` in that single directory (`src/squadron/stats/reviews_report.py:59`). A D5 review under `~/.config/squadron/reviews/unnamed/` is never read, so its spend is missing from a report the architecture lists as "what runs and reviews spent" (480-arch line 74). Either have usage read the unnamed directory, or state that these reviews are excluded.

### [CONCERN] "Existing tests pass unchanged" is false: two tests pin key sets that the new `review` key changes

D7 and D8 add `review` to every run's outcome document and listing entry (lines 268, 281-283, 386-387). `tests/cli/test_runs_command.py:128-138` asserts `set(entry)` equals a nine-key set, so it fails. `tests/pipeline/test_run_outcome.py:192` asserts an exact dict for a not-found outcome, which fails if `review` is emitted on that path. The criterion should say these tests change, as 482 does at lines 399-400.

### [CONCERN] Automatic pruning of review records is not in the plan and deletes logs unasked

The plan says pruning is manual: "Pruning removes an old review record and its log, and never the saved review" (480-slices line 113), and `list` and `prune` cover reviews only when `--kind` asks (line 107). The 50-record cap with automatic deletion has no requirement behind it, and the rationale (a removed record cannot be checked later) is a trade-off the plan did not make. Cut it. `sq runs prune --kind review` covers cleanup, and the docs can say records accumulate.

### [CONCERN] The server duplicates CLI validation and uses a different kind name

D9 refuses `inline` without `post`, `post` for `code`, and `pr` without `target` as `invalid_arguments`. The CLI already refuses `--inline` and `--dry-run` without `--post` (`src/squadron/cli/commands/review_pr.py:315-323`), and treats a missing target as the current branch (`:233-239`). The architecture says "the server holds no operation logic" (480-arch line 34). Move the rules into the CLI's `--background` refusal (D3's `invalid_parameter`), which also needs a refusal for a `pr` background review with no target, so shell callers get the same answer. The server currently names the same error `invalid_arguments`.

### [CONCERN] The latency target for the start is not restated

The architecture bounds a background start: "well inside a client's call limit" (480-arch line 91). 482 sets the target at 35 seconds (482 line 402). D9 says only "with the bound and error form of `start_pipeline`," and the functional criteria (lines 398-399) cite 482 for finishing, not starting. State the target: a receipt or a failure within 35 seconds for all five types and for `start_review`.

### [CONCERN] The D4 identity of a document path depends on Context Forge, and the design does not say so

"A document path that belongs to a slice therefore matches that slice's number" depends on `slice_for_document`, which goes through Context Forge (`src/squadron/cli/commands/review.py:638-651`). Without Context Forge, `_slice_for_path` logs a warning and returns None, so the review is saved as unnamed, which changes the file it writes without telling the caller. For `arch`, a path never yields an initiative index (`review.py:1216-1219`, `:1238`), so `arch <path>` is always unnamed. Walkthrough step 3 (lines 466-470) expects that, but the design never states it. Test line 536 also needs Context Forge. State the rule for paths, and make the fallback visible in the receipt or record.

### [CONCERN] The split of `run_background.py` changes 482's contract without saying so

482 puts the start document, the platform check and the log message in `cli/commands/run_background.py` (482 line 91, exit rules at 223-226). This design moves those to `cli/background/start.py` for both commands (line 92) and says nothing about 482. Either 482's component table changes, or this slice lists the change under Interfaces Required. Both are unbuilt, so the fix is cheap, but an implementer building 482 as written would then have to split it.

### [CONCERN] `resolve_and_fetch_pull_request` is missing from the component table, and `sq pr show` shares it

D2 says the function is split in two (line 168), and the table lists `review_pr.py` as changed (line 95). The function is defined in `src/squadron/cli/commands/pr.py:80-102`, where `sq pr show` and `sq pr create` also use it. Add `pr.py` to the table and state that `sq pr show` behaves as before, so its tests count as part of the foreground check.

### [CONCERN] Walkthrough step 5 needs a comment that no step creates

The step needs PR 426 to exist with a squadron comment, and the before/after comparison depends on it (lines 487-491). No step creates that comment, and I could not verify the PR from here. Start the step with `$SQ review pr 426 --model haiku --post --background` and wait, or name the comment the operator must create. Mark the precondition as unverified in the walkthrough.

### [CONCERN] The start instructions repeat a tool description

The architecture says `instructions` "do not repeat tool descriptions" (480-arch line 80). "start_review starts a review" repeats the tool's first line from D9's text table (line 323). Keep the call order and the follow-up sentences, and drop the first sentence.

### [NOTE] Pre-start resolution can also run past the 20-second start bound

D2 moves the 300-second fetch behind the start, but the resolve calls before the start can each take up to 30 seconds: `list_remotes` (`src/squadron/codehost/git_refs.py:24`) and the `gh` call (`src/squadron/codehost/github_cli.py:86`). Two slow calls can exceed 20 seconds and produce `start_timeout` for a valid pull request. State that outcome, or add it to the test list.

### [NOTE] The heartbeat thread duplicates `RunHeartbeat`'s policy

D1 adds a thread heartbeat at the run interval but does not say which code writes the record or what happens when a write fails. `RunHeartbeat` (`src/squadron/pipeline/run_heartbeat.py:35-68`) already logs expected I/O failures and does not raise. Share the tick, the interval and the failure policy through `OwnedRecord`.

### [NOTE] A lock timeout reports `start_failed`, where the same pattern reports the live-holder kind

482 D8 reports a claim-lock timeout as `run_live`, the live-holder kind. Here a `create.flock` timeout is `start_failed`, whose message is the worker's last 20 lines (482 line 250). A timeout means another start holds the lock, so `review_running` fits better.

### [NOTE] Judge failures are classed as `post_failed`

A judge is a model call, so its failure is a provider failure. D6 has `provider_error` for that. Map judge failures to `provider_error`, or add a `judge_failed` kind.

### [NOTE] The verdict order for "the worst" is undefined, and `review` has two shapes

The listing's `review` gets `verdict`, "the worst one of its files" (line 283), but no order is given for PASS, CONCERN, FAIL and UNKNOWN. The outcome document's `review` (line 268) has no `verdict`. Give the order and use one shape for `review` in both places.

### [NOTE] A kill during a save can leave a partial review file that the record does not list

`save_review_result` writes with `write_text` (`src/squadron/review/persistence.py:1015`, `:1127`), which is not atomic. A kill during the write leaves a truncated file at the review path. The previous version is archived first, and the record is updated only after the save, so this is a narrow window. It is pre-existing for foreground reviews, and background runs make kills more likely. Writing to a temporary file and renaming fixes it.

### [NOTE] Background `--json` reviews are unreadable by the review tool, and `--output-path` does not go to the log

The design accepts `--json` with `--background` and says output "goes to the log." The saved file is JSON, which `read_review` cannot read (483 line 166), and `--output-path` writes to its own path. Refuse `--json` with `--background`, or state the limit in the docs.

### [NOTE] The walkthrough waits on a fixed sleep and on a string it may never see

Step 2 reads the pty until it sees `\n}`. If `sq` prints an error instead, the loop ends when the `sleep 60` ends, and the read fails with an unhandled error. Step 6 waits with `sleep 30` (line 506). Poll `sq runs list --all --kind review --json --project "$demo"` until no entry is `running`.

### [NOTE] The examples restate 482 and 481

The receipt example (339-354), the outcome example (356-372) and the data flow (106-116) repeat 482 D4 and 481's document. Refer to those documents and show only the review's keys: `kind: review`, `review`, and the `reviews` entry.

### [PASS] Review records sit outside the runs directory, and the shared owner part matches the architecture

Review records live outside the runs directory, so `StateManager.prune()`, the paused-run search and run usage read only runs (480-arch line 103). `RunOwner`, `RUNNING_STATUS`, `assess_liveness`, `wait_for_run`, `plan_prune` and `resolve_auth_strategy_for_profile` all exist as the design describes (`src/squadron/pipeline/state.py:61,232`, `run_liveness.py:69`, `run_wait.py:73`, `run_prune.py:104`, `providers/auth.py:256`).

### [PASS] The walkthrough's keys and exit codes exist in the run code

`sq runs wait --json` provides `status`, `liveness`, `reviews[].verdict` and `reviews[].path` (`src/squadron/pipeline/run_outcome.py:71-104`). `--timeout 0` is valid (`src/squadron/cli/commands/runs.py:84-91`). The exit codes 0, 1, 4, 6 and 7 exist (`src/squadron/pipeline/run_wait.py:48-57`).

### Run Digest

- Response length: 32017 chars
- Response is newline-free: no
- Tool calls made: 58
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 5613235 / 5352485 / 260686 / 186221 / not computed
- Duration: 780.4 s
- Cost: $0.86 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 28
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 28
- Finding-shaped matches — surviving validation: 28
