---
docType: review
layer: project
reviewType: slice
slice: background-reviews-and-review-tools
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/484-slice.background-reviews-and-review-tools.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 674b7520cb7b631522f37f870f05f0991e8e35ee
reviewedBlob: 46aacce0c1a3bc1d7bc95b332baabd95b8a6e77c
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 69
injected:
  - key: input
    path: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md"
    chars: 35399
    sha256: 1c96dc2b2e588c684a2da9f7fab26b0b4fc68a25a0aa92756d19ae73fe06daf4
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20179
    sha256: fd16323e8ca5672ca6735d74e5c7a348d24ab8d13ea9164383e956adfbf2e4ad
    whole: true
filesRead:
  - "src/squadron/pipeline/state.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/review/save_target.py"
  - "src/squadron/review/persistence.py"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "src/squadron/pipeline/run_lock.py"
  - "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "tests/cli/test_runs_command.py"
  - "tests/cli/test_review_pr.py"
  - "tests/pipeline/test_run_prune.py"
searches:
  - "list_files src/**/*.py in ."
  - "grep RUNNING_STATUS|class RunOwner|class RunState|def assess_liveness|def wait_for_run|def plan_prune|class CliPersist|class SaveTarget|def resolve_auth_strategy_for_profile|GIT_FETCH_TIMEOUT_SECONDS|run_heartbeat_interval_s|def resolve_and_fetch_pull_request|def save_provider_failure|class GitHubCliMiss\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/48*.md in /Users/manta/source/repos/manta/squadron"
  - "grep start_worker|StartHook|StartFailure|run_background|background|log_path|\\.flock|run_lock|RunLock in /Users/manta/source/repos/manta/squadron/src"
  - "grep class CliPersist|def run\\(|merge|def _persist|def save_review|CliPersist\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep start_worker|StartFailure|StartHook|StartFailureKind|run_background|def ready\\(|log_path in /Users/manta/source/repos/manta/squadron"
  - "grep checkout_root|def run_outcome|def prune|class RunState|kind|RESUMABLE_STATUSES|unsupported-schema|unavailable|orphaned|stale|def find_matching_run|def plan_prune|exit_code|Exit\\(code=6\\)|code=6|STATE_READ_ERRORS in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files src/squadron/{mcp_server,mcp,cli/background,cli/run_views.py,cli/commands/runs.py,pipeline/run_outcome.py,pipeline/work_records.py,pipeline/owned_record.py,pipeline/background_review.py,review/reviews_dir.py} in /Users/manta/source/repos/manta/squadron"
  - "grep typer\\.Option\\(|^def |@review_app|@app\\.command|\\\"--[a-z-]+\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep \"--(drop|dry-run|from|post|inline|judge|fan|files|rules|max|revise-model|no-save|json|diff|commit|against|cwd)\"|typer\\.Option\\(\\s*$|^def |review_app\\.command|@review_app|@app\\.command in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep typer\\.Option|typer\\.Argument|@runs_app|@app\\.command|def (list|wait|prune|_list|_wait|_prune)|exit_code|Exit\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep exact|keys\\(\\)|== \\{|set\\(.*\\) ==|sorted\\( in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep \"kind\"|reviews_dir|def resolve_reviews_dir|reviews directory|stats reviews|\\breviews\\b.*glob|rglob|glob\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\\"kind\\\"|--project|checkout_root|project filter|kind: run|kind: review|log_path|StartFailureKind|paused_run|holder in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep class TargetKind|TargetKind\\.|targetKind|TARGET_KIND|def .*target_kind in /Users/manta/source/repos/manta/squadron/src"
  - "grep def filename_stem|return f\"|-review\\.|class ArchTarget|class SliceTarget in /Users/manta/source/repos/manta/squadron/src/squadron/review/save_target.py"
  - "grep \\.gitignore|background|reviews/unnamed|unnamed in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep StartHook|StartFailure|StartFailureKind|ready\\(|run_log|log_path|run_background|start_worker|worker|holder|paused_run|\\bkind\\b|heartbeat|go\\b|exit code|exit 2|exits? (0|1|2)|35 seconds|20 seconds|\\bbound\\b|run lock|run-lock|lock in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep run lock|needs the lock|takes the lock|holds the lock|commit|move.{0,20}slice|Context Forge in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep _TIMEOUT_SECONDS\\s*=|TIMEOUT_SECONDS =|timeout= in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep lock in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep list_runs|check_run|read_review|start_review|both kinds|kind|limit|omitted|invalid_arguments|sq_command|error form|tools table|capabilit|instructions|2,000|review-work|parity|decoy|--\\s|after `--`|-- |every value|--name|untrusted|45 seconds|35 seconds in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "grep project_run_lock|RunHeartbeat\\(|class RunHeartbeat|threading|Thread\\(|asyncio\\.(create_task|sleep)|def __init__|def start|def stop|def _beat|def _run in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep PATCH|\\.update\\(|edit|existing comment|find.*comment|squadron's comment|upsert|def post_review in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_post.py"
  - "grep ^\\s*\"(haiku|haiku-xhigh)\"|^\\s*haiku|haiku-xhigh|\\[scripts\\]|^sq\\s*=|^sq-mcp|sq = |sq-mcp = in /Users/manta/source/repos/manta/squadron"
  - "grep haiku in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def cf_project_name|def resolve_arch_file|def worst_verdict|def review_parts in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\[.*haiku|^name\\s*=\\s*\"haiku|^\\[models\\.haiku|haiku-xhigh in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep PruneCandidate\\(|resolve_and_fetch_pull_request|_run_review_command|list\\(TargetKind\\)|TargetKind\\)|set\\(doc\\)|set\\(outcome\\)|set\\(document\\)|== \\{\\s*$|run_outcome\\(|\"checkpoint\",|\"resume_options\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep setattr\\(.*(resolve_and_fetch|fetch_pull_request|resolve_pull_request|build_github_host|resolve_locator|assemble_pr_metadata|ScratchWorktree) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep PruneCandidate\\(|run_outcome\\(|from squadron\\.pipeline\\.run_outcome import|WaitResult\\(|wait_for_run\\(|assess_liveness\\(|OwnedRecord|RunOwner\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep TargetKind|targetKind in /Users/manta/source/repos/manta/squadron/tests/review/test_save_target.py"
  - "grep PruneCandidate\\(|set\\(doc|set\\(outcome|== set\\(|keys\\(\\)|\\.keys\\(|assert doc == \\{|assert outcome == \\{ in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "list_files {docs/AGENT-OVERVIEW.md,docs/COMMANDS.md,docs/MCP.md,CHANGELOG.md,commands/sq/*.md,commands/agents/sq-*/SKILL.md} in /Users/manta/source/repos/manta/squadron"
  - "grep STATE_READ_ERRORS\\s*=|class RunScan|class UnreadableRun|def scan_runs|def prune\\(|def load\\(|def claim\\(|unsupported_schema:|unsupported_schema\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
sectionsInDocument: 40
sectionsCovered: 39
sectionsNotCovered:
  - "Technical Decisions"
effort: xhigh
turns: 70
promptTokens: 5840797
cachedTokens: 5599348
cacheWriteTokens: 241375
completionTokens: 160937
durationSeconds: 666.4
costUsd: 0.78981
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: error-handling
    summary: "Pull-request pre-start host calls can outlast the 20-second start bound, so `host_failed` cannot be returned"
    location: "src/squadron/codehost/github_cli.py:86"
  - id: F002
    severity: concern
    category: sequencing
    summary: "The pre-start reviewer check has no inputs for a pull request, and the design does not say whether foreground runs it"
    location: "src/squadron/cli/commands/review_pr.py:390"
  - id: F003
    severity: concern
    category: error-handling
    summary: "D6's failure kinds cannot be produced from exit codes, and the merge-step gate has no assigned CliPersist change"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:279-281"
  - id: F004
    severity: concern
    category: contract
    summary: "The provider-failure file claim is wrong for `sq review pr` and for unnamed reviews, so D5's \"always leaves a file\" fails for them"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:282-283"
  - id: F005
    severity: concern
    category: integration
    summary: "Review records do not fit the run readers the design says it reuses"
    location: "src/squadron/pipeline/state.py:360"
  - id: F006
    severity: concern
    category: testing
    summary: "`PruneCandidate` gains a `kind` that breaks an existing test helper"
    location: "tests/pipeline/test_run_prune.py:303"
  - id: F007
    severity: concern
    category: architecture-alignment
    summary: "The design drops the run lock that the architecture says the worker takes before its receipt"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:235-239"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F008
    severity: concern
    category: duplication
    summary: "The second heartbeat for reviews duplicates `RunHeartbeat`"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:161-162"
  - id: F009
    severity: concern
    category: scope
    summary: "The design builds 482's start helpers and then moves them"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:75-78"
  - id: F010
    severity: concern
    category: safety
    summary: "Walkthrough step 5 overwrites a comment on a public pull request, which cannot be undone"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:525-539"
  - id: F011
    severity: concern
    category: error-handling
    summary: "D4 does not say how the record scan handles an unreadable record, a stale live record, or an atomic write"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:232-234"
  - id: F012
    severity: concern
    category: error-handling
    summary: "Mid-run record writes have no failure handling"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:279-285"
  - id: F013
    severity: concern
    category: sequencing
    summary: "A worker killed during the post leaves `post: pending` with no way to continue"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:139"
  - id: F014
    severity: concern
    category: contract
    summary: "D3 gives one bad diff two kinds"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:193"
  - id: F015
    severity: concern
    category: testing
    summary: "The unnamed-review criterion cannot be met as written, and the unnamed save path has no test line"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:435-436"
  - id: F016
    severity: concern
    category: proportionality
    summary: "Overweight for a 3/5 slice: three parts can be cut without losing a requirement"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md#development-approach"
  - id: F017
    severity: note
    category: scope
    summary: "`--fan` on `sq review code` is not addressed"
    location: "src/squadron/cli/commands/review.py:1474"
  - id: F018
    severity: note
    category: contract
    summary: "The prune stderr line is in the criteria but not in D8"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:438-439"
  - id: F019
    severity: note
    category: contract
    summary: "D6's rows overlap for an UNKNOWN verdict that was not saved"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:266-267"
  - id: F020
    severity: note
    category: error-handling
    summary: "Lock contention is reported as `start_failed`"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:232-234"
  - id: F021
    severity: note
    category: docs
    summary: "The Claude Code and Codex review commands are excluded, which holds only if `review-work`'s \"does\" sentence stays the same"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:65"
  - id: F022
    severity: note
    category: architecture-alignment
    summary: "Usage reports leave out unnamed background reviews"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:63-64"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F023
    severity: note
    category: testing
    summary: "Walkthrough steps have races and leftovers"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:482-492"
  - id: F024
    severity: note
    category: integration
    summary: "Amoeba's parsing cannot be checked from this repo"
    location: "unverified"
  - id: F025
    severity: note
    category: dependencies
    summary: "482 and 483 are unbuilt, so their claims were checked against their slice docs"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:75-82"
  - id: F026
    severity: pass
    category: architecture-alignment
    summary: "Review records stay out of the runs directory"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:124-128"
  - id: F027
    severity: pass
    category: architecture-alignment
    summary: "Posting happens only when asked, and the fake-host criterion covers the no-write case"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:346-347"
  - id: F028
    severity: pass
    category: contract
    summary: "Outcomes and exit codes match the wait command"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:290-291"
---

# Review: slice — slice 484

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Pull-request pre-start host calls can outlast the 20-second start bound, so `host_failed` cannot be returned

D2 puts the pull request's resolution before `ready` (design lines 171-173). 482's bound is 20 seconds from the worker's start to `ready` (482 line 185). The host calls have a 30-second timeout (`HOST_COMMAND_TIMEOUT_SECONDS = 30`, github_cli.py:86, used at 205 and 622), and the remote listing has one too (`GIT_QUERY_TIMEOUT_SECONDS = 30`, codehost/remotes.py:29, used at 65 and 73). A host that does not answer is cut off by the bound at 20 seconds and reported as `start_timeout`, not `host_failed` (design line 202, test at 561-562). The 35-second guarantee holds, but the kind is wrong. Fix: give the pre-start calls one budget below the bound, as a named constant checked against it, and have the worker map its own timeout there to `host_failed`.

### [CONCERN] The pre-start reviewer check has no inputs for a pull request, and the design does not say whether foreground runs it

D2 says the reviewer function is called before the start (design lines 180-181). Today the reviewer step is inside `_run_review_command`, and `_classify_or_exit` reads `inputs["diff"]` and `inputs["cwd"]` (review.py:802-829, `has_diff` at 820 and the search directory at 818). In `review_pr`, `inputs` is built after the fetch (review_pr.py:390, from `fetched.diff_range` at 363), and `inputs["cwd"]` is set inside `_run` (459). The design does not name the pre-start values (for a pull request, `has_diff` is always true and the search directory is the checkout). It also does not say whether a foreground review calls the pre-start form. If it does, a bad model fails before the fetch in the foreground too, which the Excluded list (line 58) rules out.

### [CONCERN] D6's failure kinds cannot be produced from exit codes, and the merge-step gate has no assigned CliPersist change

D6 gives each failure a kind (`no_verdict`, `not_saved`, `provider_error`, `post_failed`, or null), and says the decorator "catches whatever ends the command" (lines 280-281). But each of these ends the command with the same exit code: UNKNOWN (`_exit_on`, review.py:502-505, exit 1), a provider error (review.py:976-1001, exit 1), any other exception (review.py:1002-1005, exit 1), and a failed post (review_pr_post.py:199, exit 1). A decorator that sees exit 1 cannot choose a kind. Each point that ends a review needs to record its kind on `ReviewJob`, the way the start is marked. Separately, the merge-step gate saves through `_save_part` directly (review.py:1390-1398), not `CliPersist`. Line 279 depends on that change, but the review.py row of the component table (line 98) does not list it.

### [CONCERN] The provider-failure file claim is wrong for `sq review pr` and for unnamed reviews, so D5's "always leaves a file" fails for them

D6 says a provider failure "also writes a file today, through `save_provider_failure()`". The call happens only when `failure_target is not None and not no_save` (review.py:982). `sq review pr` passes `failure_target=None` (review_pr.py:473), and an unnamed review has no slice target. So for a PR review and for an unnamed review, no failure file is written, and `failure.message` (line 283) has nothing to name. D5 (lines 245-246 and 254) says a background review always leaves a file. Fix: say what `failure.message` carries for these reviews, or give the unnamed path a failure file, and correct lines 282-283.

### [CONCERN] Review records do not fit the run readers the design says it reuses

`plan_prune` takes a `RunScan` of `states: list[RunState]` and `unreadable: list[UnreadableRun]` (state.py:360-378), and builds each candidate's path from the run file name (run_prune.py:186). `wait_for_run` catches only `FileNotFoundError` and `STATE_READ_ERRORS` (run_wait.py:126-133). The design says the readers take "any store with `load()`" (line 93) and that prune "considers review records too" (line 94). It does not say: which error the review store's `load()` raises (the damaged-record case at line 589 expects exit 6, which needs one of the caught types); what the scan returns for an unreadable review (needed for the `unreadable` and `unsupported-schema` categories, lines 318-319); or how `_consider` treats a record with no pipeline, since it calls `definitions.get(state)` (run_prune.py:178).

### [CONCERN] `PruneCandidate` gains a `kind` that breaks an existing test helper

The component row for `run_prune.py` (line 94) gives a candidate a `kind`. The existing `_plan_for` builds `PruneCandidate(run_id=..., pipeline=..., status=..., categories=..., age=..., path=...)` with no kind (test_run_prune.py:301-310). If `kind` has no default, that test fails. The design says existing tests change only by imports (line 445-446 for foreground tests, and line 78 for 482's tests), and the Development Approach step 2 (line 613) does not name this test. Fix: give `kind` a default of `run`, or list the test as changed in step 2.

### [CONCERN] The design drops the run lock that the architecture says the worker takes before its receipt

The architecture (480 line 91) says the background form "records its start only after it holds the run lock, so a run that is refused never gets a receipt", in the paragraph on `sq run` and `sq review`. D4 (lines 235-239) says reviews take no lock. The design's reason is sound: the architecture itself expects a live review beside a build (480 line 115), and only mutating step types take the lock (run_lock.py:37-40). But the architecture sentence then does not hold for reviews, and a review receipt can be given while a build holds the checkout. The PM should decide, either by amending the architecture sentence to exempt reviews with the line-115 reason, or by having reviews take the lock. The design should name which.

### [CONCERN] The second heartbeat for reviews duplicates `RunHeartbeat`

D1 makes the review heartbeat a thread and reuses only the interval key. The existing `RunHeartbeat` (src/squadron/pipeline/run_heartbeat.py:27-66) already writes a run's owner and heartbeat on a timer. The new `owned_record.py` holds the shared fields (line 90) but not the write loop. So the write logic would exist twice, with separate lock rules. Fix: move the timed write into `owned_record.py` and have `RunHeartbeat` and the review thread both use it, or state why the asyncio class cannot be shared.

### [CONCERN] The design builds 482's start helpers and then moves them

482's component table puts the platform check, the log-failure message and the document printing in `cli/commands/run_background.py` (482 line 91). 484 moves them to `cli/background/start.py` (line 95) after 482 is built, and says 482's tests change only by imports (line 78). That is build-then-move churn, and it changes 482's module table without 482 recording the change. Fix: have 482 create `cli/background/start.py` directly, and drop the move from 484.

### [CONCERN] Walkthrough step 5 overwrites a comment on a public pull request, which cannot be undone

The step posts twice to PR 426 of the squadron repository (lines 529-533). The design says a post "updates squadron's comment there" (line 526), and `post_review` finds the operator's marked comment via `find_marked_comments` (review_pr_post.py:80) and writes it through `_write_summary` (line 103). The earlier text of that comment is lost, and the expected result is only "a newer time or a new comment" (lines 537-538). Nothing restores it. The success criteria already cover this with a fake host (lines 440-441). Fix: drop the live post from the walkthrough, or run it on a throwaway PR that the run opens and closes, with the cleanup written out.

### [CONCERN] D4 does not say how the record scan handles an unreadable record, a stale live record, or an atomic write

The check runs under `create.flock` for "a live or stale" record (lines 221-224 and 232-234). It does not say what happens when a record cannot be read or has another schema version (line 133). A scan that skips such a record lets two reviews of one target write one file, which is the case D4 exists to stop. A scan that raises stops every start. A stale record (heartbeat overdue, process alive) can be pruned by id: it is not live (run_prune.py:175), so the named prune proceeds and does not stop the process. The process's later whole-file write (lines 142-143) then recreates the record. Lines 142-143 also do not say the write is an atomic replace. Fix: an unreadable record fails closed with a named cause; writes go through a temp file and rename; state what a late write after a prune does.

### [CONCERN] Mid-run record writes have no failure handling

D6 says what happens when the end cannot be written (line 284). It says nothing about a failed heartbeat write (disk full, permissions), a failed `reviews` update after a save (the file is on disk but not listed), or a failed log write during the run. 482's heartbeat logs and stops, so the run turns stale (run_heartbeat.py:76). Each new write needs a stated handling and a stated outcome for the reader.

### [CONCERN] A worker killed during the post leaves `post: pending` with no way to continue

`post` is `pending` until the post finishes (line 139). A worker killed during the post leaves `pending` on a record that reads `running`, then `orphaned` (lines 284-285). The design does not say what `post` reads then, or how to finish the post, and the comment may or may not have been posted. Because the post updates the marked comment (review_pr_post.py:80), posting again is safe. The design should say so and say what an orphaned record shows.

### [CONCERN] D3 gives one bad diff two kinds

`nothing_to_review` covers a diff range that "cannot be resolved" (line 193), and `invalid_parameter` covers "a bad `--diff`" (line 196). An unknown ref matches both. The test at line 560 covers only an empty range. Agents branch on these kinds. Fix: an unknown or unparseable ref is `invalid_parameter`, and a resolvable empty range is `nothing_to_review`. State it.

### [CONCERN] The unnamed-review criterion cannot be met as written, and the unnamed save path has no test line

The criterion says each of the five types writes "the file that a foreground review writes for the same settings". A foreground review with an unnamed target writes nothing (review.py:428-430 returns `NOT_PERSISTABLE`). D5 (lines 252-258) names the unnamed file but has no test line for its path, its `targetKind: unnamed` frontmatter, or that prune never removes it. `UnnamedTarget` must also satisfy `SaveTargetProtocol` (review/persistence.py:92-116), which `tests/review/test_save_target.py` checks. Split unnamed task files get `part-N` names through `review_parts` (review/parts.py:33-45), which the design's `<id>.md` does not cover. Fix: limit the criterion to named settings, add the unnamed test line, and state the split naming.

### [CONCERN] Overweight for a 3/5 slice: three parts can be cut without losing a requirement

Cut, in order of size: (1) the second heartbeat (lines 161-162; see the heartbeat finding), which should reuse `RunHeartbeat`; (2) the move of 482's helpers to `cli/background/start.py` (lines 75-78 and 95; see that finding), which 482 should create directly; (3) the live PR post in step 5 (lines 525-539), whose job the fake-host criterion at lines 440-441 already covers. Removing these keeps every requirement the architecture states.

### [NOTE] `--fan` on `sq review code` is not addressed

`sq review code` has `--fan` (review.py:1474-1476). The refused list (lines 212-213) does not name it, and D3 (line 214) says other options mean what they mean today. A fan run may save several files, so the start and the `reviews` shape (D7) need a stated rule: either the same D7 shape, or refused with `--background`.

### [NOTE] The prune stderr line is in the criteria but not in D8

The criterion says `sq runs prune` without `--kind` prints "the one line on stderr" (lines 438-439). D8 (line 310) gives that line for `sq runs list` only. Pick one.

### [NOTE] D6's rows overlap for an UNKNOWN verdict that was not saved

Row 2 gives `no_verdict` for an UNKNOWN verdict. Row 3 gives `not_saved` "whatever the verdict". An UNKNOWN verdict that was not saved matches both rows. State which wins.

### [NOTE] Lock contention is reported as `start_failed`

A timeout on `create.flock` after 2 seconds gives `start_failed`, which 482 defines as "anything else" (482 line 250). `review_running` names the cause better.

### [NOTE] The Claude Code and Codex review commands are excluded, which holds only if `review-work`'s "does" sentence stays the same

The architecture requires each command's text to contain its capability's "what it does" sentence (480 line 125). The exclusion is safe only if 484 leaves `review-work`'s `does` sentence unchanged. Lines 356-360 add only tool sentences, so the design should say the `does` sentence is unchanged.

### [NOTE] Usage reports leave out unnamed background reviews

The architecture's Usage operation covers "what runs and reviews spent" (480 line 74). `sq stats reviews` reads `Path.cwd() / REVIEWS_DIR` (stats.py:79), so unnamed reviews, saved under `reviews/unnamed` (D5), are missing from it and from 483's `report_usage`. Bringing it in line would change `sq stats`, which this slice excludes. The design should record the gap, or the architecture should.

### [NOTE] Walkthrough steps have races and leftovers

Step 2's loop waits for `\n}` with no exit if `sq` dies without output. Step 3's refusal check depends on the first review (about 10 seconds) still running when the third start is made. Step 6 leaves its records in `~/.config/squadron/background-reviews/`, and no later step prunes them.

### [NOTE] Amoeba's parsing cannot be checked from this repo

D8 (lines 307-309) and the Provides section (lines 421-422) rely on Amoeba's parsers: a pipeline name on every listing entry, and unknown keys ignored. Amoeba is not in this repo. The default `--kind run` protects it, and that part is checkable.

### [NOTE] 482 and 483 are unbuilt, so their claims were checked against their slice docs

`start_worker`, `StartHook`, `StartFailure`, `run_log.py`, `mcp_server/` and `owned_record.py` are absent from `src/`. The 482 kinds the design relies on (482 lines 228-250) and the 483 tool table (483 lines 285-294) match the design. `docs/AGENT-OVERVIEW.md` is 480's output and is not yet present (482 line 57 assumes it too). Build order: 481, then 482, then 483, then this slice, as the Development Approach states.

### [PASS] Review records stay out of the runs directory

The architecture (480 line 103) says a review record is not a run record, so the run readers are unaffected. The design keeps review files out of the runs directory and names the readers that keep reading runs only (line 104). The code agrees: `StateManager.prune` (state.py:926) and the run listing read the runs directory.

### [PASS] Posting happens only when asked, and the fake-host criterion covers the no-write case

D9 adds `--post` only for `"post": true` (lines 346-347). The architecture (480 line 44) says publishing is asked for by name. The criterion at lines 440-441 checks the no-write case with a fake host.

### [PASS] Outcomes and exit codes match the wait command

D7 gives reviews the run outcomes and exit codes. `WAIT_EXIT_CODES` (run_wait.py:48-57) maps completed to 0, failed to 1, and unreadable to 6. The damaged-record test at line 589 matches.

### Run Digest

- Response length: 30907 chars
- Response is newline-free: no
- Tool calls made: 69
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 70
- Tokens — prompt / cached / cache write / completion / reasoning: 5840797 / 5599348 / 241375 / 160937 / not computed
- Duration: 666.4 s
- Cost: $0.79 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 28
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 28
- Finding-shaped matches — surviving validation: 28
