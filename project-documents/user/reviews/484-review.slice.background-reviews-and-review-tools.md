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
reviewedSha: fb527613dd9ce9ab5b0201ad3b9549deaa99b186
reviewedBlob: b7ab3c6008a090ecbdc1e99aad7f322e387eb081
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 90
injected:
  - key: input
    path: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md"
    chars: 38396
    sha256: dad9c522974a6ca7ab4638435c2e586c31829bf4795e5ec148b7c48c6e3638be
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20305
    sha256: 67b8a28bffc2c941f68dbef015747eee70766c7c5fe33dbd4ae5eef8de5e8137
    whole: true
filesRead:
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_heartbeat.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_listing.py"
  - "project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/review/save_target.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/review/parts.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/providers/auth.py"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "src/squadron/cli/commands/auth.py"
  - "src/squadron/providers/openai/agent.py"
  - "tests/cli/conftest.py"
searches:
  - "grep class RunOwner|RUNNING_STATUS|class RunState|class StateManager|STATE_READ_ERRORS|class UnreadableRun|UnreadableRun\\b|def prune|def load\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep def assess_liveness|def wait_for_run|def plan_prune|class RunHeartbeat|run_heartbeat_interval_s|class CliPersist|def run\\(|def resolve_auth_strategy_for_profile|class SaveTarget|class .*Target\\b|def resolve_and_fetch_pull_request|GIT_FETCH_TIMEOUT_SECONDS|class GitHubCliMissingError|class HostUnauth\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/slices/48*.md in /Users/manta/source/repos/manta/squadron"
  - "grep def |--status|--timeout|--all|--project|--pipeline|PruneUsageError|Exit\\(|exit_code|raise typer in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep ^def |^class |_ENTRY|\"pipeline\"|\"params\"|\"active_step\"|\"checkpoint\"|\"resume_options\"|\"untrusted_text\"|\"kind\"|\"log_path\"|outcome_document|def .*document in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_listing.py"
  - "grep untrusted_text|\"reviews\"|\"template\"|\"counts\"|\"paths\"|\"round\"|\"step\"|not_found|unreadable|\"kind\"|\"outcome\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep kind|untrusted_text|resume_options|log_path|run_log|start_worker|StartHook|StartFailure|StartFailureKind|cli/background|holder|start_timeout|start_failed|\\b20 seconds|\\b35\\b|\\b45\\b|2,000|word limit|capability|review-work|read_review|check_run|list_runs|instructions|sq_command|start_pipeline|--\\`|aft\u2026 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep StartHook|StartFailure|start_worker|holder|start_timeout|start_unconfirmed|start_failed|20 seconds|\\b20s\\b|35 seconds|\\b35\\b|ready\\(|go\\b|log_path|run_log|cli/background|background/|run_background|--run-id|pid|failure\\.|receipt|\\bgo\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep start_pipeline|45 seconds|\\b45\\b|2,000|capability|review-work|read_review|check_run|list_runs|resume_run|run_not_found|invalid_arguments|omitted|limit|parity|decoy|sq_command|\\-\\-\\`|after \\`--\\`|`--`|instructions\\.py|start_tools|run_tools|tools table|tool table|word limit|words|output schema|schema|\u2026 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "grep inside a run|reviews of its own|own work|review of its own|pipeline's own agent|own agent in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep typer\\.Option\\(|^def |^class |Exit\\(|archive|--max|--revise-model|--no-save|--from|--drop|--dry-run|--judge|--inline|--json|--post|--cwd in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep ^def |^class |Exit\\(|typer\\.Option\\(|CliPersist|archive|template|PrTarget|resolve_and_fetch|GitHubCliMissingError|HostUnauthenticatedError|TargetSyntaxError|reviews_dir|unnamed in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep ^def |^class |Exit\\(|CliPersist|persist|save|archive|template|resolve_auth|profile in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep archive|targetKind|def save_review_result|def resolve_reviews_dir|config/squadron|external_reviews_dir|unnamed|per-user|Path\\.home|user_reviews|USER_REVIEWS|def  in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep archive|targetKind|def save_review_result|def resolve_reviews_dir|config/squadron|external_reviews_dir|\\.config|Path\\.home|reviews_dir_under|def  in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep save_provider_failure|TargetKind|targetKind|REVIEWS_DIR\\s*=|def save_review_result|reviews_dir in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/reviews/** in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/test_save_target*.py in /Users/manta/source/repos/manta/squadron"
  - "grep resolve_and_fetch_pull_request|resolve_pull_request|fetch_pull_request|def _from|review_pr_from|def review_pr_from|from_file in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^class |fix_hint in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/errors.py"
  - "grep timeout|TIMEOUT_SECONDS\\s*=|_TIMEOUT|timeout_s\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep ^\\s+\\d+\\s*$|REVIEWS_DIR|^def review_slice|^def review_code in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "list_files {src/squadron/pipeline/owned_record.py,src/squadron/pipeline/background_review.py,src/squadron/pipeline/work_records.py,src/squadron/pipeline/run_log.py,src/squadron/pipeline/start_failure_kind.py,src/squadron/cli/background/*.py,src/squadron/cli/commands/run_background.py,src/squadron/cli/commands/\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep runs list|runs wait|runs prune in /Users/manta/source/repos/manta/squadron/commands"
  - "grep TargetKind|targetKind|unnamed in /Users/manta/source/repos/manta/squadron/tests"
  - "grep TargetKind\\(|targetKind\"\\]|get\\(\"targetKind\"|\\[\"targetKind\"\\] in /Users/manta/source/repos/manta/squadron/src"
  - "grep listing_document|set\\(.*keys|\\.keys\\(\\)|\"checkpoint\"\\s*:|== \\{|sorted\\(.*keys in /Users/manta/source/repos/manta/squadron/tests/cli/test_runs_command.py"
  - "grep usage|cost|tokens|def _parse|frontmatter|reviewed|slice in /Users/manta/source/repos/manta/squadron/src/squadron/stats/reviews_report.py"
  - "grep --project|checkout_root|project filter in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep def report_sibling_paths|REPORT_JSON_SUFFIX\\s*=|def _sibling|glob in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/batch_report.py"
  - "grep RunOwner|RUNNING_STATUS in /Users/manta/source/repos/manta/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def review_parts|def gate_task_files|-\\d+\\.|name_suffix|def _part_name in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def review_parts|def split|one part|single|len\\(|task_file|tasks\\.|\\.name- in /Users/manta/source/repos/manta/squadron/src/squadron/review/parts.py"
  - "grep CliPersist\\(|_save_and_report\\(|_resolve_save_outcome\\(|persist\\.run\\(|\\.run\\(result\\)|persist= in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep fan\\b|fan\\)|fan=|fan_out|--fan in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep review_file|inside|outside|under the|within|must be in|directory in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "grep review_unreadable|is a review|frontmatter|reviewed artifact|-review\\.|verdict in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "grep mkdir|def save_review_result|directory = |directory\\.|parents=True in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep def from_config|raise ProviderAuthError|def resolve_auth_strategy\\b|environ|getenv|def credentials|def validate|def check in /Users/manta/source/repos/manta/squadron/src/squadron/providers/auth.py"
  - "grep resolve_auth|get_credentials|credential|missing_credential in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/482-slice.background-runs.md"
  - "grep active_source|resolve_auth_strategy_for_profile|get_credentials|setup_hint in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def is_valid in /Users/manta/source/repos/manta/squadron/src/squadron/providers/auth.py"
  - "grep word limit|words|\\bwords\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/480-slice.agent-overview.md"
  - "grep class RateLimitError|class ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RateLimitError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep plan_prune\\(|resolve_and_fetch_pull_request|_run_review_command|TargetKind\\)|len\\(TargetKind|list\\(TargetKind in /Users/manta/source/repos/manta/squadron/tests"
  - "grep set\\(doc\\)|set\\(document\\)|set\\(entry\\)|set\\(outcome\\)|doc\\.keys\\(\\)|sorted\\(doc|== \\{\\s*$|\"untrusted_text\"|\"resume_options\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep resolve_and_fetch_pull_request|_run_review_command in /Users/manta/source/repos/manta/squadron/tests"
  - "grep plan_prune\\(|def _plan|scan=|RunScan\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_prune.py"
  - "grep doc\\[|== \\{|set\\(|keys\\(\\)|sorted\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep timeout|TIMEOUT in /Users/manta/source/repos/manta/squadron/src/squadron/integrations/context_forge.py"
sectionsInDocument: 40
sectionsCovered: 39
sectionsNotCovered:
  - "Technical Decisions"
effort: xhigh
turns: 91
promptTokens: 10012166
cachedTokens: 9720902
cacheWriteTokens: 291158
completionTokens: 178041
durationSeconds: 742.7
costUsd: 1.074119
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "Prune cannot delete a review's record or log as the code stands"
    location: "src/squadron/pipeline/run_prune.py:211-243"
  - id: F002
    severity: concern
    category: sequencing
    summary: "A stale review can be pruned while its process still writes, so a second review of the same target starts"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:618"
  - id: F003
    severity: concern
    category: integration
    summary: "`list_runs` and `sq runs list` default to different kinds"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:366"
  - id: F004
    severity: concern
    category: architecture
    summary: "Two modules claim the outcome document for both kinds"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:92"
  - id: F005
    severity: concern
    category: accuracy
    summary: "D6's kinds overlap: a judge's provider failure matches two rows, and `post_failed` covers judging"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:280"
  - id: F006
    severity: concern
    category: architecture
    summary: "The design adds to the CLI logic that the architecture names as the problem"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:96"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Proportionality: sections restate other documents, and a few lines are not needed"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:185-186"
  - id: F008
    severity: note
    category: accuracy
    summary: "`targetKind: unnamed` has no member in `TargetKind`"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:264"
  - id: F009
    severity: note
    category: accuracy
    summary: "The credential check should name the call"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:185"
  - id: F010
    severity: note
    category: integration
    summary: "Prerequisites omit 480 and 481, which the design uses"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:71"
  - id: F011
    severity: note
    category: completeness
    summary: "Migration plan names no importers of the moved names"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:427-430"
  - id: F012
    severity: note
    category: sequencing
    summary: "Review start timing is described in two places"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:191"
  - id: F013
    severity: note
    category: integration
    summary: "`--json` with `--background` produces a file that `read_review` cannot read"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:222-223"
  - id: F014
    severity: note
    category: error-handling
    summary: "A failed end write leaves a completed review reading as orphaned, and a partial save is not covered"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:298"
  - id: F015
    severity: note
    category: error-handling
    summary: "D4's damaged-record exception lets a later review overwrite a live review's file"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:243-245"
  - id: F016
    severity: note
    category: completeness
    summary: "The refusal key misses reviews that share a user-level directory"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:230-231"
  - id: F017
    severity: note
    category: sequencing
    summary: "Context Forge calls before the start have no budget"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:178-181"
  - id: F018
    severity: note
    category: completeness
    summary: "The `runs` command-group help goes stale"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:100"
  - id: F019
    severity: note
    category: completeness
    summary: "`progress_at` has no meaning for a review"
    location: "project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:133"
---

# Review: slice — slice 484

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Prune cannot delete a review's record or log as the code stands

Design D8 (`project-documents/user/slices/484-slice.background-reviews-and-review-tools.md:337-338`) says pruning a review deletes its record and log, with both paths built from the id. Walkthrough steps 4 and 5 (lines 536, 555) depend on it. `apply_prune` only deletes inside `runs_dir`: `_delete` refuses any path that does not resolve under the root (lines 231-233), returns False, and `apply_prune` counts the candidate as failed (lines 220-226). A review candidate's path is `runs_dir / state_file_name(...)` (line 186), and its log comes from `report_sibling_paths(runs_dir, run_id)` (line 221). A record in `background-reviews/` is therefore never removed, and `sq runs prune` exits 1. The design changes `plan_prune()` (line 94) but does not name `apply_prune()` or `_delete()`, or give a review candidate its own store root. Name the change: each candidate carries its store, the root check accepts that store's directory, and the log path is `run_log_path(records_dir, id)`. Until then the test at lines 613-614 and the prune criterion cannot pass.

### [CONCERN] A stale review can be pruned while its process still writes, so a second review of the same target starts

D4 (lines 229-231) refuses a review while a live or stale review of the same target exists, because two writers would replace one file. The prune rules let a named stale record through: only LIVE is protected (`run_prune.py:134-137`, `175`). Test line 618 prunes a stale review by id and checks only that its file is kept and no record returns. Stale means the heartbeat is overdue, not that the process is gone (`run_liveness.py:29-31`). After the prune, a new review of the target is accepted, and two processes write the same file, which is the case D4 exists to stop. The design does not say whether this is accepted. Either refuse pruning a stale review by id while its owner's pid is still alive on this host (the `process_alive` check that liveness already uses), or state the double write and test it.

### [CONCERN] `list_runs` and `sq runs list` default to different kinds

The architecture requires that an MCP tool and its command return the same result (480 arch, Design Goals: "The same result as the command line"). D8 (line 323) makes `sq runs list` default to `--kind run`. D9 (line 366) says `list_runs` shows both kinds. 483's tool table maps `list_runs` to `sq runs list --json` (483 line 141). The design does not say the tool passes `--kind all`, so the same call returns different sets from the tool and from the command. Add that to D9, and say the `pipeline` filter returns runs only.

### [CONCERN] Two modules claim the outcome document for both kinds

The design gives `pipeline/work_records.py` "one listing and one outcome document over both kinds" (line 92). 481 already owns that document: `pipeline/run_outcome.py` gains `kind`, `resume_options`, `untrusted_text` and `checkpoint.message`, and `run_listing.py` gains the matching listing keys (481 slice, line 97). The design does not say whether `run_outcome()` gets a review branch or `work_records.py` wraps it. Two producers would drift on the keys Amoeba and `/sq:monitor` read. Choose one: `run_outcome()` takes a review and `work_records.py` only finds the store, or the reverse.

### [CONCERN] D6's kinds overlap: a judge's provider failure matches two rows, and `post_failed` covers judging

Row 279 maps "the provider failed" to `provider_error`. Row 280 maps "judging or posting it failed" to `post_failed`. A judge call that fails at the provider matches both rows, and the name `post_failed` reports a judge failure as a post failure. Scripts gate on these kinds (lines 274-282). Give judging its own kind, or say which row a judge's provider error takes and make `post` match it.

### [CONCERN] The design adds to the CLI logic that the architecture names as the problem

480 arch (Current State, "Logic in the CLI", line 52) names `run.py` and `review.py` as too large because they hold logic beside terminal output, and says the usage reports moved out for that reason. The design puts `ReviewJob` (record lifecycle, saved-file accounting, the kind of each end) in `cli/commands/review_job.py` (line 96), and the refusal and receipt logic in `review_background.py` (line 95). It keeps the decorator and about thirty `StartFailure` conversions in `review.py`, which is already 1,662 lines (line 97; `review.py` line 656 says "everything new is in its own module"). The D3 and D6 kind decisions then sit in the CLI. Move the record lifecycle and the kind decisions into `pipeline/` or `review/` as typed results, so that `review.py` only maps exits to kinds.

### [CONCERN] Proportionality: sections restate other documents, and a few lines are not needed

Cut or replace with references:
- Lines 185-186 restate 482 D6's credential check. Replace with "the credential check of 482 D6, for each profile the review uses, including recipe reviewers and `--judge`."
- Lines 151-153 restate 482's bound, platforms, log and exit codes. Replace with "482's bound, platforms, log and exit codes."
- Lines 246-249 restate the architecture's decision on the run lock. Cut to a reference to 480 arch.
- Lines 251-253 restate that archiving works "as today". Keep only the sentence that the record keeps its own verdict and counts.
The record (lines 129-139) has 14 keys and a post state, against the plan's "small record". D4, D6 and D7 need those additions, so say so in one line.

### [NOTE] `targetKind: unnamed` has no member in `TargetKind`

`TargetKind` (`src/squadron/review/save_target.py:105-120`) has SLICE, ARCH, STEP and PR. D5 writes `targetKind: unnamed`, but the component table (line 99) does not add the member. Nothing parses the value strictly, so this is an omission rather than a break.

### [NOTE] The credential check should name the call

`resolve_auth_strategy_for_profile()` builds the strategy without checking that a key exists (`src/squadron/providers/auth.py:104-122`). The check is `is_valid()` (line 180) or `get_credentials()` (line 162). D2 should name `is_valid()`, which is what 482 D6 means by "the call `sq auth status` uses".

### [NOTE] Prerequisites omit 480 and 481, which the design uses

Prerequisites say "Slices 482 and 483". The design also edits `docs/AGENT-OVERVIEW.md` and the capability file (lines 54, 370-384), which 480 creates, and it uses `kind` and `--project` (lines 79-80), which 481 adds. List all four.

### [NOTE] Migration plan names no importers of the moved names

`RunOwner` and `RUNNING_STATUS` have about a dozen importers in `src/` and `tests/`, including `src/squadron/benchmark/replay_outcome.py:24`, `src/squadron/pipeline/run_heartbeat.py` and `src/squadron/cli/commands/run.py`. "Importers are updated" is correct but gives no list to check against.

### [NOTE] Review start timing is described in two places

D3 puts `review_running` among the failures before the start. D4 (lines 240-242) runs the check when the record is created, which is after `go`. 482 (line 118) sends a refused claim after `go` as a failure document. The kind is the same either way, but say the check happens at creation.

### [NOTE] `--json` with `--background` produces a file that `read_review` cannot read

A background review with `--json` saves JSON, and the `reviews` entry points to it. 483's `read_review` reads only Markdown review files. The design accepts this (line 223). Refusing `--json` with `--background` would keep the two contracts consistent.

### [NOTE] A failed end write leaves a completed review reading as orphaned, and a partial save is not covered

If the end write fails, a finished review (possibly posted) reads as `orphaned`, and the only remedy named is to start it again. That re-runs the model and archives the saved file. A retry of the end write would be lighter. Separately, `save_review_result` writes the review with `write_text` (`src/squadron/review/persistence.py:1127`), not through a temporary file. A kill during that write leaves a truncated file that no record names, since the record is updated after the save. Name both cases; the probability is low.

### [NOTE] D4's damaged-record exception lets a later review overwrite a live review's file

When a record of a live review of the same target cannot be read, the check skips it and the later review replaces the file. That is the collision D4 exists to prevent. The trade-off is stated. No test covers it; a damaged record is rare, so a single case would do.

### [NOTE] The refusal key misses reviews that share a user-level directory

The identity includes the project root. A pull request review with no project reviews directory saves to `~/.config/squadron/reviews/<host>/<owner>/<repo>/` (`src/squadron/review/reviews_dir.py:113`), which two checkouts of the same repository share. Two checkouts reviewing the same PR at once write the same file and are not refused. Use the saved path, or the directory it resolves to, in the key for pull request reviews.

### [NOTE] Context Forge calls before the start have no budget

D2 budgets the host calls to 15 seconds, but not the `cf` calls for slice numbers, which have no timeout by default (`src/squadron/integrations/context_forge.py:161-190`). A slow `cf` makes the start fail as `start_timeout` with no reason. Budget it, or say so.

### [NOTE] The `runs` command-group help goes stale

`sq runs` is described as "List, wait on and prune pipeline runs." (`src/squadron/cli/commands/runs.py:36`). After this slice it covers reviews too. The design lists the docs to update but not this help string, and the architecture asks that descriptions not drift.

### [NOTE] `progress_at` has no meaning for a review

`progress_at` is in the shared base (line 133), but the review table never defines it. Either state that it stays unset for reviews, or leave it out of the base.

### Run Digest

- Response length: 26211 chars
- Response is newline-free: no
- Tool calls made: 90
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 91
- Tokens — prompt / cached / cache write / completion / reasoning: 10012166 / 9720902 / 291158 / 178041 / not computed
- Duration: 742.7 s
- Cost: $1.07 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

Changes are in `484-slice.background-reviews-and-review-tools.md` unless another file is named.

- **Finding 1 (concern): fixed.** The component table says that `apply_prune()` gets the directory of each kind, and that a candidate's files are looked for and deleted only there. For a review these are the record and `run_log_path()`.
- **Finding 2 (concern): fixed.** D4 states that a stale review can be pruned by id, what happens if its process was still working, and that the refusal message warns of it. The test case now covers both reviews saving. Refusing the prune was rejected: if another program has the old process id, the target would stay blocked.
- **Finding 3 (concern): fixed.** D9 says that `list_runs` is `sq runs list --kind all --json` and is compared with that. With `pipeline` it has runs only.
- **Finding 4 (concern): fixed.** `run_outcome.py` and `run_listing.py` stay the only builders and take a review too. `work_records.py` finds the store and gathers records.
- **Finding 5 (concern): fixed.** New kind `judge_failed` for any failure of the judge, its provider included. `provider_error` is the reviewer's provider, and `post_failed` is posting only. Test case added.
- **Finding 6 (concern): fixed.** `ReviewJob`, with the record's lifecycle and the decisions of D6, moves to `pipeline/review_job.py`. The review commands only name a kind at each exit.
- **Finding 7 (concern): fixed.** The four passages are cut to a reference or one sentence, and one line says which fields of the record serve which decision.
- **Finding 8 (note): no change.** D5 gives the value `unnamed`; the enum member follows from it.
- **Finding 9 (note): fixed by removal.** The design no longer names the call and refers to 482, D6.
- **Finding 10 (note): fixed.** Prerequisites name 480 and 481, which 482 and 483 need. The frontmatter keeps the plan's direct dependencies.
- **Finding 11 (note): no change.** `pyright` and the tests find every importer; a list would go out of date.
- **Finding 12 (note): no change.** D4 already says that the check happens when the record is created.
- **Finding 13 (note): rejected.** `--json` stays allowed, because posting a saved review later with `--from` needs that file. D3 states the limit.
- **Finding 14 (note): no change.** D6 covers the failed end write. The write that is not atomic is in today's `save_review_result()` and is the same in the foreground.
- **Finding 15 (note): no change.** The trade-off is stated in D4, and a test case has a new review start beside a damaged record.
- **Finding 16 (note): fixed.** For `pr` the project root is not part of the comparison. Test case extended.
- **Finding 17 (note): no change.** A `cf` that hangs ends as `start_timeout`, which leaves nothing behind.
- **Finding 18 (note): deferred to the implementation.** The help text is in `cli/commands/runs.py`, which the slice changes.
- **Finding 19 (note): fixed.** The record table says that `progress_at` stays unset for a review.
