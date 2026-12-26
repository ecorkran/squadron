---
docType: review
layer: project
reviewType: code
slice: background-reviews-and-review-tools
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/484-slice.background-reviews-and-review-tools.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: a2eedc71f78b389dac1505c37ead038ea22d461f
reviewedBlob: 215b254d9efe494b367c0bb8d717737ac210122b
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/cli/background/start.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/cli/commands/review_progress.py"
  - "src/squadron/pipeline/background_review.py"
  - "src/squadron/pipeline/review_job.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/background/start_hook.py"
  - "src/squadron/cli/background/start_failure.py"
  - "src/squadron/cli/background/launcher.py"
  - "src/squadron/cli/background/worker.py"
  - "src/squadron/pipeline/run_log.py"
  - "src/squadron/cli/commands/review_start_checks.py"
  - "src/squadron/cli/commands/review_pr_start.py"
  - "docs/COMMANDS.md"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/mcp_server/review_tools.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/work_records.py"
  - "src/squadron/pipeline/run_listing.py"
searches:
  - "grep background|--no-save|no_save|\\-\\-max|--fan in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep raise typer\\.Exit|raise refuse|\\brefuse\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def post_inline|raise|return in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_inline.py"
  - "grep resolve_slice_info|def slice_for_document|def resolve_slice_diff_range|def resolve_arch_file|def checkout_root|def assert_reviewable_scope in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def cf_project_name|def get_project|class ContextForgeClient|timeout|def _run|raise  in /Users/manta/source/repos/manta/squadron/src/squadron/integrations/context_forge.py"
  - "grep def read_saved_review|targetKind|TargetKind|def _|slice in /Users/manta/source/repos/manta/squadron/src/squadron/review/saved_review.py"
  - "grep targetKind|TargetKind\\.|reviews_root|\"unnamed\"|rglob|user_reviews_root in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def save_review_result|def format_review_markdown|def save_provider_failure|def archive_existing_review|reviews_dir|def _safe|mkdir in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep class ProcessTimedOutError|class HostCommandTimeoutError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ProcessTimedOutError|def _run\\b|def _gh|self\\._runner\\.run|self\\.runner\\.run in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep ContextForgeClient\\(|def cf_project_name in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _resolve_review_cwd|def resolve_repo_cwd in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def review_parts in /Users/manta/source/repos/manta/squadron/src/squadron/review/parts.py"
  - "grep _listed_names|def slice_name_for in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep run_heartbeat|def heartbeat_interval_s in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_heartbeat.py"
  - "grep pipeline\\b.*None|\\.pipeline\\b|row\\.params|summary\\.pipeline|summary\\.params in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def gate_task_files|def missing_input_files in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def resolve_locator|resolve_and_fetch_pull_request|resolve_locator\\( in /Users/manta/source/repos/manta/squadron"
  - "grep RunOwner|RUNNING_STATUS|run_background\\.start_worker|RUN_KIND|_unfit_alias_reason|_missing_key_reason|unusable_alias_reason\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def has_record|def state_file_name|def check_run_id|def load\\(|def _state_path in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def get_positive_int_config|def get_config in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep def normalize_diff_spec|def commit_diff_spec|def extract_diff_paths|def run_git|def find_git_root|timeout in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep def resolve_review_model_ref|def classify_review_model|def missing_key_reason|MissingKeyError in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/model_ref.py"
  - "grep _logger\\.(exception|error)|except Exception|except BaseException in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep severity_counts in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/convergence.py"
  - "grep def test_|asked\\b in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_background_pr_end.py"
  - "grep project_name|heading_label in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep _NO_VALUE|UNSUPPORTED|--kind|review_running|unnamed|background review in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "list_files {CHANGELOG.md,DEVLOG.md,docs/*.md,plugins/**/skills/**/SKILL.md} in ."
  - "grep ProcessNotFoundError|ProcessCwdNotFoundError in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/remotes.py"
  - "grep ProcessTimedOutError|def list_remotes|runner\\.run in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/remotes.py"
  - "grep (?i)background|review --background|start_review|--kind in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep unrecorded|KeyError|no traceback|a bug|test_any_other_error in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_review_progress.py"
  - "grep _slice_for_path|SPLIT|by_the_path|part-1 in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_background_documents.py"
  - "grep run_review_with_profile|def _execute|logger\\.exception in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep def judge_review|JudgeError\\(|except  in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/pr_judge.py"
  - "grep line-length|select|testpaths|load in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep nothing_to_prune\\(|class RecordStore|PruneRefusal\\(run_id|raise ProcessTimedOutError\\(argv, 0\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 66
promptTokens: 6200537
cachedTokens: 5788287
cacheWriteTokens: 412216
completionTokens: 36318
durationSeconds: 232.5
costUsd: 2.690699
runId: run-20261226-p6-37febf75
squadronVersion: 0.26.4
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "An unexpected error in a background review loses its type and traceback"
    location: "src/squadron/cli/commands/review.py:1122"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "The shared host time limit can report a misleading timeout"
    location: "src/squadron/core/limited_runner.py:46"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "`sq runs prune <id>` messages still say \"run\" for review ids"
    location: "src/squadron/cli/commands/runs.py:263"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "Two protocols are both named `RecordStore`"
    location: "src/squadron/cli/background/start.py:59"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "`review.py` keeps growing past the size guideline"
    location: "src/squadron/cli/commands/review.py:885-961"
  - id: F006
    severity: pass
    category: correctness
    summary: "Start, ownership and end-of-review handling"
    location: "src/squadron/pipeline/review_job.py:135-139"
---

# Review: code — slice 484

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 6 findings | $2.6907 |

## Findings

### [CONCERN] An unexpected error in a background review loses its type and traceback

In the single-model path, `except Exception` calls `note_failed(None, str(exc))`, prints `Review failed — {exc}` and raises `typer.Exit`. It calls no `logger.exception`, and `review_client.py` has no handler that logs one.

A background review has nobody watching the terminal, so the log and the record are all that is left. For an unexpected bug such as `KeyError('choices')`, both say only `'choices'`, with no exception type and no traceback. The record's `kind` is also `null`, so nothing narrows it down. For an exception with an empty message, `note_failed` turns `""` into `None` and the message becomes the log tail, which holds the same bare line.

The same omission of the type is in:
- `src/squadron/cli/commands/review_recipe.py:121`, which passes `str(exc)`. Its comment says the recipe flow already logs the traceback, so only the record message is affected.
- `src/squadron/cli/commands/review_progress.py:236`, where `_reason` adds the type only when the message is empty.

`_end_message` in `review_background.py` already writes `TypeName: message`. To fix this:
- Call `_logger.exception(...)` in the `review.py` handler.
- Record unclassified failures in the `TypeName: message` form in all three places.

`test_any_other_error_has_no_kind` currently pins the bare message, so it needs updating with the fix.

Reviewer: sonnet-high

### [NOTE] The shared host time limit can report a misleading timeout

When the shared 15 s is used up, `LimitedRunner` raises `ProcessTimedOutError(argv, 0)`, so the failure reads "… exceeded 0s". A call capped by the remaining time likewise reports a fraction of a second or a few seconds, not the 15 s limit that was actually hit. This text reaches `failure.message` of the start document. Saying that the shared limit ran out would make a `host_failed` start easier to understand.

Reviewer: sonnet-high

### [NOTE] `sq runs prune <id>` messages still say "run" for review ids

With ids, both kinds are searched, but the empty result is forced to `KindFilter.RUN`. Pruning a live review therefore prints "review is live; not pruned" followed by "No runs to prune."

An unknown id is also reported as `run X: no such run` (`src/squadron/pipeline/run_prune.py:161`), even if a review id was meant. Passing `chosen` to `nothing_to_prune` fixes the first message.

Reviewer: sonnet-high

### [NOTE] Two protocols are both named `RecordStore`

`start.py` and `src/squadron/pipeline/run_wait.py:68` each define a `RecordStore` protocol with `kind` and `load`. The one in `start.py` also has `has_record`. Extending the `run_wait` protocol, or renaming one, would avoid the two drifting apart.

Reviewer: sonnet-high

### [NOTE] `review.py` keeps growing past the size guideline

The file is now about 1,830 lines against a guideline of about 300. This change adds `SingleModel`, `ResolvedReviewer`, `resolve_reviewer` and `_SavePlace` to it. The reviewer resolution is self-contained and `review_pr.py` already imports it, so it could move to its own module. `review_pr` in `review_pr.py:254-626` is also far over the function guideline and gained the background pre-check.

Reviewer: sonnet-high

### [PASS] Start, ownership and end-of-review handling

I checked these against the surrounding code:
- A review is never marked `completed` unless the command reached its last step.
- A failed save takes precedence over other failures.
- The record is created under a lock, so two starts for one target cannot both succeed.
- A pruned record is not normally recreated by a late heartbeat.
- `post_review` returns normally only after a write, apart from `--dry-run`, which `--background` refuses. `note_posted()` is therefore accurate.
- MCP targets go after `--`, so a target cannot turn into `--post`.

Reviewer: sonnet-high

### Run Digest

- Response length: 4151 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 66
- Tokens — prompt / cached / cache write / completion / reasoning: 6200537 / 5788287 / 412216 / 36318 / not computed
- Duration: 232.5 s
- Cost: $2.69
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
