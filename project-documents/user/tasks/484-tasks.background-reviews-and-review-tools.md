---
docType: tasks
slice: background-reviews-and-review-tools
project: squadron
lld: user/slices/484-slice.background-reviews-and-review-tools.md
dependencies:
- 482
- 483
projectState: 0.26.2 released; initiative 480 has its architecture, slice plan, all
  five designs and the tasks of slices 480 to 483; none of those four and issue 74
  (mcp 2.x) is built yet, and all of them have to be before this slice starts
dateCreated: 20261225
dateUpdated: 20261226
status: complete
turns: 50
promptTokens: 3640710
cachedTokens: 3289617
cacheWriteTokens: 351063
completionTokens: 55515
durationSeconds: 447.3
costUsd: 4.577238
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.5772378
    completionTokens: 55515
---

# Tasks: Background Reviews and Review Tools

## Context Summary

- `sq review slice|tasks|arch|code|pr --background` starts a review in a process of its own and prints a receipt. The review has a small record, so `sq runs wait`, `list` and `prune` work on it. The MCP server gets `start_review`.
- The slice design (`lld` above) governs; a task that implements a decision cites it (D1–D9). Read that part first. The tools' sentences are in D9: copy them, do not reword them.
- Needs slices 480 to 483 built. Names taken from their task files: `start_worker()`, `start.py`, `StartHook`, `current_start_hook()`, `reports_start_failure`, `StartFailure`, `StartFailureKind`, `check_credentials()`, `run_log.py`, `tests/cli/background/support.py` with `run_sq()` (482); `checkout_root()`, `listing_document()`, `run_outcome()` (481); `lock_exclusive_within()`, `run_start()`, `ToolSpec`, `run_tools.py`, `start_tools.py`, `instructions.py` (483). Where the built code differs, use the built name.
- Order: the shared part of both records (1), the review's record (2), `sq runs wait`, `list` and `prune` for reviews (3–5), failure kinds in the review commands (6–8), the reviewer function (9), the file of an unnamed review (10), `ReviewJob` and what the commands tell it (11–12), the start code shared with `sq run` (13), test support (14), the launcher (15), the option for each type (16–21), endings and races with real processes (22–23), load test (24), the MCP server (25–26), docs (27), validation (28).
- Until Task 16 no command writes a review record. The tests before it build records with the store.
- **Decided here, with the design updated to match:**
  - `OwnedRecord` holds `updated_at` too: `sq runs wait --after` and the age in `sq runs prune` read it (Component Structure).
  - The worker sends the target and the directory of the review to the launcher with its messages. The launcher cannot work them out without repeating the worker's checks (D1).
  - The log, the start and the `start_unconfirmed` rule move from `run_background.py` to `start.py`, so runs and reviews share them (D1).
  - `gh` answers a number that does not exist with a GraphQL `NOT_FOUND`, which the adapter raises as `HostRequestRejectedError` with status 404 (tried live). While a pull request is resolved, that is `target_not_found` too (D3).
  - An explicit range such as `nosuch..HEAD` is not checked by `normalize_diff_spec()`. It ends as an `EmptyScopeError`, whose `case` tells an unknown ref from an empty range (D3).
  - A missing key of a recipe's verifier or of the judge is found by the model checks before the credential check. It gets an error of its own, so it is `missing_credential` like any other (D3).
  - An `--output` that cannot work is refused in the background. In the foreground it fails after the model has answered and before the review is saved (D3).
  - Which failure counts when a review has two, and that a recipe with no usable answer is `no_verdict` (D6).
  - A review whose command did not reach its end is never `completed`, even when every file so far was saved (D6).
  - Reviews left out by `--pipeline` give no hint at `--kind all`, which would not show them (D8).
  - New small modules: `review_progress.py`, `review_start_checks.py`, `credentials.py`, `limited_runner.py` (Component Structure).
- **What a killed step leaves:** before `go`, at most a log without a record, which a later start removes once it is an hour old. A `.tmp` file of a write that was cut off goes the same way. After the record is made, a review that reads as orphaned: start it again, or prune it. A lock goes with its process.
- **Existing tests:** mechanical updates (a moved name, a changed signature, a patch target, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. The tests of foreground reviews change in imports only (Technical Requirements). Tests named below are examples, not the whole list.
- **Every task** ends with `uv run ruff format`, `uv run ruff check`, `uv run pyright` (zero errors) and the touched area's tests passing.
- This is the last planned slice of initiative 480.

## Task 1 — The part both records share (`src/squadron/pipeline/owned_record.py`)

- [x] **1.1 Create the module** (Migration Plan). It imports nothing from `state.py`, which imports it
  - [x] `RunOwner` and `RUNNING_STATUS` move there from `state.py`. Nothing is re-exported; every importer is updated, in `src/` and `tests/`
  - [x] `OwnedRecord(BaseModel)` with `status`, `updated_at`, `owner`, `heartbeat_at` and `progress_at`. `RunState` inherits from it and no longer declares them
  - [x] `RecordKind`, a `StrEnum` with `run` and `review`. The constant that 481 uses for `kind` gives way to it
- [x] **1.2 `run_liveness.py`**: `assess_liveness()` and `is_live()` take an `OwnedRecord`
- [x] **1.3 `run_wait.py`**: `wait_for_run()` takes any store with `load(run_id)`, a small protocol that is generic in the record. `WaitResult.state` has the type of that record. `_poll()` takes the same store, `_already_seen()` and `orphaned_message()` an `OwnedRecord` or `None`, so the module no longer imports `StateManager` or `RunState`
- [x] **1.4 Test it**
  - [x] `tests/pipeline/test_owned_record.py`: a state file written before this task, kept as a fixture, loads with every value as before. A saved `RunState` has the same keys as that file
  - [x] `test_run_liveness.py`, `test_run_wait.py`, `test_run_heartbeat.py` and `test_state.py` pass with changed imports only
    - Verified: all four pass. The diff changes only imports in three of them, and `test_run_wait.py` not at all

**Commit**: `refactor(pipeline): share owner and heartbeat between record types`

## Task 2 — The record of a background review (`pipeline/background_review.py`)

- [x] **2.1 The model** `BackgroundReview(OwnedRecord)` with the fields of "State Management"
  - [x] `ReviewType`, a `StrEnum` of the five types, with the template name that a review of the type reports: `code` for `pr`, else its own. `PostState` for `pending`, `posted` and `not_posted`
  - [x] A saved review has an absolute path, a verdict and the counts of `severity_counts()`. A failure has `kind` (text or `null`) and `message`
  - [x] `new_review_id(review_type)`: `review-<date>-<type>-<8 hex digits>`. It passes `check_run_id()`
- [x] **2.2 `BackgroundReviewStore(records_dir=None)`**, by default `~/.config/squadron/background-reviews/`. Building it, loading and scanning never create the directory
  - [x] `load(run_id)` raises `FileNotFoundError` or one of `STATE_READ_ERRORS`, `SchemaVersionError` for another version included. `has_record(run_id)` is false for an id that fails `check_run_id()`
  - [x] `scan()` returns the readable records and an `UnreadableRun` for each other `*.json`. A missing directory gives none
  - [x] `create(record)` checks for a live or stale review of the same target and writes the new record, both while it holds `create.flock` (D4). It gets the lock with `lock_exclusive_within()`, 2 seconds (a named constant). It returns a `ReviewRecordWriter`
  - [x] The same target: type and target are equal, compared without regard to case for `pr`; and the project root is equal, except for `pr`. A record without a project root counts with its working directory. A record of an unnamed review never matches; the model says so in a field `named`
  - [x] A match raises `ReviewRunningError` with that record. An unreadable record is skipped with a warning
  - [x] After the write, still under the lock, it calls `remove_stray_logs()` and removes each `*.tmp` that is older than an hour
- [x] **2.3 `ReviewRecordWriter`**: `change(function)` and `heartbeat()`. It keeps the record in memory, with one lock for its threads
  - [x] A change is made in memory and the whole file is replaced through a temporary file. `heartbeat()` leaves `updated_at` as it is
  - [x] A write that fails is a warning, and the next one has the missed change. When the file is gone, nothing is written
- [x] **2.4 Test it** in `tests/pipeline/test_background_review.py`, with a helper in `tests/pipeline/review_record_support.py` that makes a completed, failed, live, stale and orphaned review
  - [x] Each field round-trips. A damaged file, and one with a newer version
  - [x] Another project, another worktree, another type, an unnamed target: created. The same pull request from two checkouts, in another case too: refused. An orphaned or finished review of the target: created
  - [x] Two processes create a review of one target at the same moment, twenty times over: one succeeds each time
  - [x] The lock is held: `BlockingIOError` after the bound, which is shortened
  - [x] The write that adds a saved file fails once: the record has the file after the next write
  - [x] A pruned record does not come back with the next heartbeat
  - [x] An old log and an old `.tmp` file without a record go; a recent one of each stays

**Commit**: `feat(pipeline): add the record of a background review`

## Task 3 — `sq runs wait` for a review (D7)

- [x] **3.1 Create `pipeline/work_records.py`**: `find_store(run_id, runs, reviews)` returns the run store when it has the id, else the review store when that has it, else the run store, whose `load()` then reports `not_found`
- [x] **3.2 `run_outcome()`** takes a `BackgroundReview` too and builds D7's document
  - [x] A run's document gets the key `review` with `null`. A review's has every key of a run's, with the values of D7's table: `kind` `review`, `review` with `type`, `target`, `model` and `post`, `untrusted_text` `["failure.message"]`, `log_path` from the record, and `null` for `pipeline`, `checkpoint`, `unfinished_pause` and `resume_options`. A `not_found` or `unreadable` outcome keeps its two keys and has neither `kind` nor `review`
  - [x] The output keys of `check_run` in `mcp_server/run_tools.py` get `review` here: 483's tests require every top-level key to be declared
- [x] **3.3 `sq runs wait`** looks the id up with `find_store()`. Without `--json` it prints a panel for a review from `cli/run_views.py`: type, target, model, status, each file with its verdict, the post and the failure. Its text on stderr says `review` where it says `run` for a run
- [x] **3.4 Test it** in `test_run_outcome.py`, `test_runs_command.py` and `tests/pipeline/test_work_records.py`
  - [x] The key set of a review's document is that of a run's, and the values are those of D7's table. `not_found` and `unreadable` have two keys
  - [x] Completed with a FAIL verdict: exit 0. Failed with `no_verdict`: exit 1. A live one with `--timeout 0`: exit 4. Orphaned: exit 8, with the files saved so far. A damaged record: exit 6. A damaged run and no review: exit 6
  - [x] Text in a failure message that looks like Rich markup is printed as it is
  - [x] A run's document has its old keys and values, and `review` `null`

**Commit**: `feat: follow a background review with sq runs wait`

## Task 4 — `sq runs list --kind` (D8)

- [x] **4.1 Gather both kinds** in `work_records.py`: the summaries of `list_run_summaries()` and one for each review, sorted together, newest first
  - [x] `RunSummary` gets the review's facts in an optional field, and its `pipeline` and `params` may be `None`. `listing_document()` stays the only builder of an entry. For a review it has `kind` `review`, `log_path`, `project_root` and `working_directory` from the record, D8's `null` keys, an empty `untrusted_text`, and `review` with `verdict` added
  - [x] A review is left out once it has completed, unless `--all` is given. The project filter uses its `project_root`; one that recorded none is counted as not placed, like a run. With `pipeline`, there are no reviews
  - [x] An unreadable review record is a warning, and the rest is listed
- [x] **4.2 `--kind run|review|all`** on `sq runs list`, `run` by default, from one enum in `work_records.py`. `review` loads no pipeline and reads no run
  - [x] The table shows a review as `review <type>` under Pipeline and its target under Target. "At" is empty
  - [x] With the default, the table is followed by one line on stderr when the same options with `--kind all` would list reviews: how many, and `--kind all`. `--json` and `--pipeline` give no such line
- [x] **4.3 Test it** in `test_runs_command.py`, `test_run_listing.py` and `test_work_records.py`
  - [x] `--json` without `--kind`, with a running review: no entry for it and nothing on stderr. The table: the same rows as before and the one line
  - [x] Each value of `--kind`, with and without `--all`, `--project` and `--pipeline`. The exact key set in `test_runs_command.py` gains `review`
  - [x] A review's entry has the values of 4.1. The worst verdict of two files is the one in the entry. Without a file it is `null`
  - [x] A damaged review record: the other entries are listed

**Commit**: `feat: list background reviews with sq runs list --kind`

## Task 5 — `sq runs prune --kind` (D8)

- [x] **5.1 `plan_prune()`** takes the scan of the reviews as well, or none
  - [x] A review gets its categories from its status and liveness and loads no pipeline. A candidate gets `kind`, `run` by default. Protection, the age and the refusal of a live one are those of runs
  - [x] Ids are looked up in both kinds
- [x] **5.2 `apply_prune()`** takes the directory of each kind. A review's files are its record and `run_log_path()` in the records directory. The paths in `reviews` are never read
- [x] **5.3 `--kind`** on `sq runs prune`, with the enum of 4.2 and `run` by default. With ids it is a usage error (exit 2). The preview shows a review as in 4.2
  - Decided: the preview has no Target column, so a review's target follows its type under Pipeline (`review slice 484`). A run's rows stay as they were.
- [x] **5.4 Test it** in `test_run_prune.py` and `test_runs_command.py`
  - [x] `--yes` with a failed review: it stays. `--kind review --yes` with a completed, a failed and a stale one: only the failed one goes, with its log
  - [x] By id: a stale one goes; a live one is refused; a finished one whose saved file was moved loses record and log. The saved file of a pruned review stays
  - [x] A damaged record is selected as `unreadable`; one with a newer version only with `--status unsupported-schema`
  - [x] A record whose `log_path` names a file elsewhere: that file stays
  - [x] An id given with `--kind`: exit 2

**Commit**: `feat: prune background reviews with sq runs prune --kind`

## Task 6 — Failure kinds of the review commands (D3)

- [x] **6.1 `StartFailureKind`** gets the five kinds marked new in D3. The tests of 482 that require a case or a sentence in the docs for every member leave these five out by name, until Tasks 23 and 27 add them
- [x] **6.2 The exits in `review.py`** that D3 lists first print what they print today, to the same stream, and then raise `StartFailure` with today's exit code. The five commands get 482's `reports_start_failure`, which does nothing without a hook
  - [x] `_resolve_slice_number()`: `cf_missing`, `cf_failed`, and `target_not_found` for its `ValueError`. `_resolve_arch_file()`, a missing design or task file, `_exit_on_missing_inputs()` and `TaskFileReadError`: `target_not_found`
  - [x] A missing `--against`, and nothing given to `sq review code`: `missing_parameter`. A slice number that is not numeric, `--commit` with `--diff`, and every `DiffSpecError`: `invalid_parameter`
  - [x] `DiffRangeUnresolvedError`: `nothing_to_review`. `EmptyScopeError` by its `case`: `NO_CHANGES` and `ALL_EXCLUDED` are `nothing_to_review`, the other two `invalid_parameter`
  - Decided: `review_start_checks.py` starts here, with `empty_scope_kind()`, since `review.py` and `review_pr.py` both need it. The plain half of 6.5's tests also passed on the code from before this task.
  - [x] `_resolve_rules_content()` and `load_review_rules_or_exit()`: `invalid_parameter`
  - [x] `_reject_unknown_alias()`, `_classify_or_exit()` and `_require_persist()`: `classification_failed`, except for a missing key (6.4)
- [x] **6.3 The option checks of `review_pr.py`** and `check_judge_options()`: `invalid_parameter`, except for a missing key (6.4). `refuse()` in `refusal.py` gets an optional kind, and with one it returns a `StartFailure`
- [x] **6.4 A missing key** is `missing_credential`. In `recipes/model_ref.py` the key check at the end of `unusable_alias_reason()` becomes `missing_key_reason(role, alias)`, which also returns a text or `None`. Both callers call it right after `unusable_alias_reason()`, so the order of the checks and the messages stay
  - [x] `_refuse_verifiers()` raises `MissingKeyError`, a subclass of `ReviewModelError`, with the text `_refuse()` gives today. `_classify_or_exit()` catches it before `ReviewModelError`. The pipeline's callers catch `ReviewModelError` as before
  - [x] `check_judge_options()` passes the text to `refuse()` with that kind. Nothing is raised there but the `StartFailure`
- [x] **6.5 Test it** in `tests/cli/commands/test_review_start_failures.py`: one case for each exit above, with a fake hook: the kind, and the exit code, stdout and stderr of the plain command as they were before this task
  - [x] The existing tests of the review commands and of `test_model_ref.py` pass with what they assert unchanged. `test_a_judge_without_its_key_is_told_the_variable` calls `missing_key_reason()`, where its text moved
    - Verified: they pass. No test file of the review commands is changed in the diff, and `test_model_ref.py` only as named here

**Commit**: `refactor(cli): give the failures of a review a kind`

## Task 7 — Resolving and fetching a pull request (D2)

- [x] **7.1 `core/limited_runner.py`**: `LimitedRunner(runner)`, a `ProcessRunner` with a context manager `limit(seconds)`. Inside it, each call gets at most what is left of the time; with none left it raises `ProcessTimedOutError` and starts nothing. Outside it, calls pass through unchanged
- [x] **7.2 `cli/commands/pr.py`**: `resolve_pull_request_target(target, repo_cwd, runner=None)` returns the host, the locator and the resolved pull request. `fetch_pull_request(...)` takes these, fetches and prints the adjustments. `resolve_and_fetch_pull_request()` calls both. `resolve_locator()` takes the optional runner
  - [x] `review_pr()` calls the two functions in a row, with the same process calls in the same order as today
- [x] **7.3 Kinds of code host errors** in `cli/commands/review_start_checks.py`: `code_host_kind(error)` by exact type, from this table (D3). The message of the failure is the error's text with its `fix_hint`

  | Kind | Error |
  |---|---|
  | `gh_missing` | `GitHubCliMissingError` |
  | `missing_credential` | `HostUnauthenticatedError` |
  | `invalid_parameter` | `TargetSyntaxError` |
  | `target_not_found` | `PullRequestNotFoundError`, `NoOpenPullRequestForBranchError`, `AmbiguousBranchPullRequestsError`, `ForeignRepositoryError`, `NoHostRemoteError`, `AmbiguousHostRemoteError`, `TargetUnresolvableError`, and `HostRequestRejectedError` with status 404 |
  | `host_failed` | Every other `CodeHostError`, and `ProcessTimedOutError`, which a `git` call lets through |

- [x] **7.4 Test it**
  - [x] `tests/core/test_limited_runner.py`: calls share the time; the limit ends with the block; an inner error passes through
  - [x] `tests/cli/commands/test_review_start_checks.py`: every subclass of `CodeHostError` in `codehost/errors.py` has the kind of the table, with the fixture `graphql-notfound.json` for a number that does not exist. An error with a hint: the message has both
  - [x] `test_pr_show.py`, `test_pr_resolve_locator.py`, `test_review_pr*.py` and the tests of `--from` pass unchanged
    - Verified: they pass, and none of them is in the diff

**Commit**: `refactor(cli): resolve and fetch a pull request in two steps`

## Task 8 — Credentials for any command (`cli/background/credentials.py`)

- [x] **8.1 `check_profile(profile_name, used_by)`**, taken out of 482's `check_credentials()`, which calls it for each step. It raises `StartFailure` with `missing_credential`, and the message names `used_by`, the profile and the setup hint
- [x] **8.2 Test it**: a profile without its key, one that does not exist, an unknown auth type, a Claude profile and a server on localhost. The tests of `check_credentials()` pass unchanged

**Commit**: `refactor(cli): check one profile's credentials in one function`

## Task 9 — The reviewer function (D2, Credentials)

- [x] **9.1 `resolve_reviewer(...)`** in `review.py`: the part of `_run_review_command()` that turns the flags and the config into a recipe, or into a model with its profile, alias, effort, tools and output limit. It returns a frozen `ResolvedReviewer` and takes the directory to search for recipes and whether there is a diff. `_run_review_command()` calls it where that code is today
  - [x] `ResolvedReviewer.name`: the alias or the recipe as given, `None` when nothing names a model
  - [x] `ResolvedReviewer.profiles`: pairs of alias and profile; for a recipe one for each of `member_aliases`
- [x] **9.2 Test it** in `tests/cli/test_review_resolve_reviewer.py`: an alias; a literal id with `--profile`; a recipe with members of two providers; no model at all; the default of a code review
  - [x] `test_review_profile.py`, `test_review_command_recipe.py` and `test_review_profile_parity.py` pass unchanged
    - Verified: they pass, and none of them is in the diff

**Commit**: `refactor(cli): resolve a review's reviewer in one function`

## Task 10 — The file of an unnamed review (D5)

- [x] **10.1 `TargetKind.UNNAMED` and `UnnamedTarget`** in `review/save_target.py`: it takes the review's id, the reviewed document or `None`, the directory and the rules source. The file name is the id. It has no `slice` key and no heading label
- [x] **10.2 `unnamed_reviews_dir()`** in `review/reviews_dir.py`: `user_reviews_root() / "unnamed"`
- [x] **10.3 `_save_and_report()`** gets an optional `reviews_dir`. Its present callers do not pass it
- [x] **10.4 Test it** in `test_save_target.py`: the checks that the other targets have there. A review saved under it reads with `read_saved_review()`, with and without a document, and as `--json` it is `<id>.json`

**Commit**: `feat(review): name the file of a review without a slice`

## Task 11 — `ReviewJob` (`pipeline/review_job.py`, D6)

- [x] **11.1 `ReviewFailureKind`**, a `StrEnum` with the five kinds that only D6 has
- [x] **11.2 `ReviewJob`**: it takes a `ReviewRecordWriter` and the interval of the heartbeat. It imports nothing from `cli/`
  - [x] `start()` begins a daemon thread that calls the writer's `heartbeat()`. An unexpected error in it is logged with its traceback, and the review goes on
  - [x] `saved(path, verdict, counts)`, `not_saved(message)`, `posted()`, `failed(kind, message)`, of which the first call counts, and `reached_end()`
  - [x] `end(message)` stops and joins the thread, then writes the end once. The kind is, in this order: `not_saved` when a file could not be written; the kind given to `failed()`; `no_verdict` when a verdict is `UNKNOWN`. With none of these, the review is `completed` if it reached its end, and otherwise `failed` with `null`
  - [x] The message is that of the kind, else the one given to `end()`. A `post` that is still `pending` becomes `not_posted`
- [x] **11.3 Test it** in `tests/pipeline/test_review_job.py`
  - [x] Each row of D6, and each pair where two kinds compete
  - [x] Every file saved but the end not reached: `failed` with `null`
  - [x] The heartbeat writes while the main thread adds files, with a short interval: nothing is lost, and no write follows the end

**Commit**: `feat(pipeline): decide how a background review ended`

## Task 12 — What the review commands tell the job (D6)

- [x] **12.1 Create `cli/commands/review_progress.py`**: `current_review_job()` reads the job from Click's `ctx.meta` under one constant and gives `None` without a context or a job. The functions below do nothing without a job
  - [x] `note_saved(result, paths)`; `note_failed(kind, message)`; `note_posted()`; `note_end()`
  - [x] `failing_as(kind)`, a context manager: an exception that leaves it is noted with the kind and raised again. The message is that of the exception, or of its cause for a `typer.Exit`
- [x] **12.2 Where files are saved**: `CliPersist.run()` calls `note_saved()` after its save step. No path means that the file could not be written. The path is made absolute against the current directory
  - Decided: the two places that catch the `OSError` of a save also call `note_not_saved(error)`, so the record has the reason. A failure without a text of its own gets the message of `end()`.
  - [x] The merge-step gate in `review_tasks()` saves each part through a `CliPersist`
- [x] **12.3 Where a review ends**: `_exit_on()` calls `note_end()` first
  - [x] `RateLimitError` and `ProviderError` in `_run_review_command()`: `provider_error` with the error's text, and the path of the failure file when one was written. Any other exception there: `null` with its text. The same two cases in `run_recipe_cli()`
  - [x] A recipe that ends with `UNKNOWN`: `no_verdict`, and the message names each failed stage and its reason
- [x] **12.4 `review_pr.py`**: the judge runs inside `failing_as(judge_failed)`, for asking it and for applying its answer, and the post inside `failing_as(post_failed)`, followed by `note_posted()`
- [x] **12.5 Test it** in `tests/cli/commands/test_review_progress.py`, with a fake job in the context
  - [x] Every place above, for a single model and for a recipe, with the kind and the message
  - [x] `--judge` drops the finding behind a FAIL: the verdict noted is that of the saved file
  - [x] Split task files where the provider fails on the second: one file noted, then `provider_error`
  - [x] Without a job, the existing tests of all review commands pass with imports as their only change
    - Verified: `tests/cli` and `tests/review` pass, and no existing test of a review command is in the diff

**Commit**: `refactor(cli): let a review report its files and failures`

## Task 13 — The start that runs and reviews share (D1)

- [x] **13.1 `StartHook`** gets `ready_blocking()`, which `ready()` calls in a thread, and `describe(review, working_directory)`. What was described goes with the next `ready` or `failed` message, and `start_worker()` returns the last one it got
- [x] **13.2 Move from `run_background.py` to `start.py`** what Tasks 15.2 and 15.3 of 482 built for a new run, as one function: lock and empty the log, call `start_worker()`, apply the `start_unconfirmed` rule, take the message and remove the log. It takes the directory, the id, and functions that say whether there is a record and who owns it. `run_background.py` calls it
  - Decided: it is the class `BackgroundStart` with `new()` and `again()`, since a resume shares the inner half. It takes the store, which has both functions. Two tests now replace `start_worker()` in `start.py`, where it is called.
- [x] **13.3 The start document** gets the key `review`, `null` for a run. The output keys of `start_pipeline` and `resume_run` in `mcp_server/start_tools.py` get it here
- [x] **13.4 Test it** in `test_start_hook.py`, `test_messages.py` and `test_start.py`: a description with `ready`, with `failed`, and none. The tests of 482 and 483 pass with only the new key added

**Commit**: `refactor(cli): share the background start between commands`

## Task 14 — Test support for reviews in real processes

- [x] **14.1 Extend `tests/cli/background/support.py`**
  - [x] The stub model server can answer by a function of the request, so that one test can give a PASS, a FAIL, no verdict, a judge's reply and an HTTP error
  - [x] The stand-in `cf` answers what `ContextForgeClient` asks for a slice: its slices, its tasks and the project. It can list a slice with split task files
  - [x] A scratch project with an architecture document, a slice design, a slice branch with a commit, a recipe with two reviewers, a clean task file, and a second task file that the merge-step gate fails
  - Decided: `support.py` gets the answers and what `cf` says; the project is in `review_project.py`, and 14.2 is in `code_host.py` with the script `stand_in_gh.py`, so no file grows too long. `Scratch.workers()` finds a worker by the `HOME` in its arguments, since runs and reviews have two directories.
- [x] **14.2 A code host without a network**
  - [x] A bare repository with `refs/heads/main` and `refs/pull/7/head`, a checkout with the remote `git@github.com:o/r.git`, and a stand-in for `ssh` in `GIT_SSH_COMMAND` with `GIT_SSH_VARIANT=simple`. It runs the command it is given in the directory of the bare repository (tried: `git fetch` works, and `git remote get-url` still gives the GitHub address). It can wait or fail
  - [x] A stand-in `gh`, first on `PATH`. It answers resolving, the discussions, the user, the comments and a post, writes each call to a file, and can hang, exit 4, refuse a write, or say `NOT_FOUND`
- [x] **14.3 Smoke tests** with foreground commands: `sq review` of each type saves its file with one request to the server, and `~/.config/squadron/background-reviews/` does not exist afterwards; `sq review pr 7 --post` makes one write to the host

**Commit**: `test: add real-process support for background reviews`

## Task 15 — The launcher, the decorator and the start (D1, D2)

- [x] **15.1 The launcher** in `cli/commands/review_background.py`. The checks before a worker, in this order: the platform; the refused options of D3, from one table, by whether they were given; `--output` with an unknown value, or `file` without a path; for `pr`, a missing or blank target; the records directory can be made (`log_failed`)
  - [x] Then a new id that has neither record nor log, and 13.2's function. The document has `kind` `review`, `review` with the type and the target, and `working_directory`. The target and the directory are `null` until the worker has described them
  - Decided: `OutputMode` moved to `review_output.py`, since `review.py` imports the launcher. An unknown `--output` is refused beside `--json` too
- [x] **15.2 Test it** in `tests/cli/test_review_background.py`, called from a small command of the test that has every option of D3's table, with `start_worker()` replaced by one that fails the test: each refused option; `--output xml` and `--output file` alone; a directory that is not writable. Each gives its kind, exit 1 and no record or log

**Commit**: `feat(cli): add the launcher of a background review`

- [x] **15.3 The decorator** `background_review(review_type)`, under `@review_app.command(...)`. Without `--background` it calls the command and does nothing else. With the option and no hook it runs the launcher and never comes back. With a hook it calls the command as the worker
  - [x] It takes the place of `reports_start_failure` from Task 6 and does its work too, with `typer.BadParameter` as `invalid_parameter`. Each command changes over in its own task
  - [x] As the worker it catches whatever ends the command, calls `end()` when there is a job, and raises the same thing again. A `StartFailure` after the start is noted with its kind and message. For any other exception the message is its type and text, and for a plain exit the last 20 lines of the log
  - Decided: a hook alone makes the process a worker, since only `--background` starts one. `ReviewStart` carries the hook, and a record that cannot be written is `start_failed`
- [x] **15.4 `ReviewStart`** in `review_progress.py`: type, target, whether it is named, directory, and whether a post was asked for. A command builds it when its target is known, which also calls `describe()`; without a hook it gets `None`. `mark_started(start, reviewer)` does this once per command (D2):
  1. [x] `check_profile()` for each profile of the reviewer
  2. [x] It reads the heartbeat interval and `checkout_root()`, so that nothing after `go` runs git
  3. [x] `ready_blocking()`, then `create()` with this process as owner. `ReviewRunningError` becomes `review_running` with its holder and the message of D4; a lock that stays held becomes `start_failed`
  4. [x] The `ReviewJob` starts and is put into `ctx.meta`, then `started()`
- [x] **15.5 `_run_review_command()`** takes an optional `ReviewStart` and calls `mark_started()` after `resolve_reviewer()` and before the first model call
- [x] **15.6 Test the decorator and `mark_started()`** on a small command of the test: options, help, usage errors and exit codes with and without a hook. With a fake hook: the order of 15.4, a second call that does nothing, a held lock, and a target that is taken

**Commit**: `feat(cli): add the start of a background review`

## Task 16 — `sq review slice --background`

- [x] **16.1 The option and the decorator**. The target is the slice's index, or the path as given when no slice was found
- [x] **16.2 The save target of a review without a name** (D5): one function in `review_progress.py` that gives an `UnnamedTarget` when there is a hook and `None` without one. `review_slice()` uses it when it has no slice, and saves to `unnamed_reviews_dir()` then. With a hook, the warning of `_slice_for_path()` says that the review is saved without a name. Without one its text stays as it is
  - Decided: the working directory is worked out before the check of `--against`, so that failure names its target too
- [x] **16.3 Test it with real processes**, in `tests/cli/test_review_background.py`
  - [x] `--max 2`, `--revise-model` and `--no-save`: `invalid_parameter`
  - [x] By number: a receipt with every key of D1; the record is there with the same id, log and process; then `completed`. The file has the path of a foreground review and the same content apart from dates and durations
  - [x] The terminal is closed and the caller's whole process group is killed after the receipt: the review completes
  - [x] By path, without `cf`: the receipt has the path, and the file is `reviews/unnamed/<id>.md`
  - [x] By number, and then the design by path while the first runs: `review_running` with its holder. `--against` missing: `missing_parameter`
  - [x] A foreground review makes no record and no records directory, also beside a background one
  - [x] A background review starts while a run holds the run lock

**Commit**: `feat: review a slice design in the background`

## Task 17 — `sq review tasks --background`

- [x] **17.1 The option and the decorator**. The target is the slice's index, for a number and for a path that Context Forge matches, else the path as given. Without a slice, the save step uses 16.2's function. One `ReviewStart` serves all parts, so `mark_started()` acts for the first one only. The merge-step gate marks the start, without a reviewer, before its first result is saved
- [x] **17.2 Test it** with real processes: the same file as in the foreground; a file with a merge step is `completed` with FAIL, no request to the model, and `model` is `null`; a path without `cf` gives an unnamed file; split files give one record with both files; the provider fails on the second: `provider_error`, and the record has the first file only

**Commit**: `feat: review a task file in the background`

## Task 18 — `sq review arch --background`

- [x] **18.1 The option and the decorator**. The target is the initiative's index. A path is always unnamed (D4), and its save step uses 16.2's function
- [x] **18.2 Test it** with real processes: the same file as in the foreground; a path gives an unnamed file; an index and a path of one document run side by side; an index without a document: `target_not_found`

**Commit**: `feat: review an architecture document in the background`

## Task 19 — `sq review code --background`

- [x] **19.1 The option and the decorator**. The target is the slice's index, else the value of `--diff`, `--commit` or `--files` as given. Without a slice, the save step uses 16.2's function
  - Decided: the target is described before the slice is looked up, so a failure to find the slice or its diff names it too.
- [x] **19.2 Checks only for the background**, in `review_start_checks.py`: `check_git()` gives `git_missing` when the review has a slice number, `--diff` or `--commit`, before the first git call. `check_rules_file()` gives `invalid_parameter` for a rules file that cannot be read or decoded
- [x] **19.3 Test it** with real processes
  - [x] By slice number: the same file as in the foreground. Two reviews of `--diff main` at once: both run, each with a file of its own, and pruning both keeps the files
  - [x] `--diff HEAD`: `nothing_to_review`. `--diff nosuch` and `--diff nosuch..HEAD`: `invalid_parameter`. No `git` on `PATH`: `git_missing`; with `--files` alone it starts
  - [x] A rules file that does not exist, and one that is not text: `invalid_parameter`
  - [x] A missing key for one reviewer of a recipe, and for its verifier: `missing_credential`, naming the alias

**Commit**: `feat: review code in the background`

## Task 20 — `sq review pr --background`: the start (D2)

- [x] **20.1 The option and the decorator**. With a hook the order is: the options, `check_git()`, resolving within `limit()`, the rules without the changed files through `check_rules_file()` and `load_review_rules_or_exit()`, `resolve_reviewer()` on the checkout with a diff, the credentials with the judge's, `mark_started()`. The target is the pull request's key
  - [x] The limit is 15 seconds, a named constant in `review_start_checks.py`. The `LimitedRunner` stays the host's runner, without a limit after that
  - [x] Without a hook, nothing of this runs
- [x] **20.2 Test the start** with real processes
  - [x] The same file as in the foreground. The same pull request from two checkouts: `review_running`
  - [x] No such number, and a target of `--post` after `--`: `target_not_found`. `gh` exits 4: `missing_credential`. No `gh`: `gh_missing`. `gh` hangs: `host_failed`. No `git`: `git_missing`. No target, and a blank one: `missing_parameter`. `--inline` without `--post`: `invalid_parameter`
  - [x] An unknown model, and a rules file that does not exist: their kinds, and nothing was fetched
  - [x] The constant is below the bound of `start_worker()`
  - [x] `--from`, `--drop`, `--dry-run` and `--no-save`: `invalid_parameter`, and no worker

**Commit**: `feat: review a pull request in the background`

## Task 21 — `sq review pr --background`: what follows the start (D2, D6)

- [x] **21.1 The kinds after the start**: the fetch and entering the worktree run inside `failing_as(git_failed)`. An error of the discussions gets `code_host_kind()`. `EmptyScopeError` with the case `UNCOMPUTABLE` is `git_failed` here, and otherwise as in Task 6
- [x] **21.2 Test it** with real processes
  - [x] The fetch waits longer than the start's bound, which is shortened: a receipt, then the review goes on. The fetch fails: `git_failed`. The range is empty: `nothing_to_review`
  - [x] Without `--post`, `gh` gets no write and `post` is `null`. With it, `posted`. The host refuses the write: `post_failed`, `not_posted`, and the record has the file
  - [x] The judge's provider fails: `judge_failed`, `not_posted`, no write, and the record has the file
  - [x] The provider fails: `provider_error` with the provider's text and no file. The same for an unnamed review

**Commit**: `feat: say why a started pull request review failed`

## Task 22 — How a review ends, with real processes

- [x] **22.1 Test it** in `tests/cli/test_review_background_end.py`
  - [x] FAIL: `completed`, and `sq runs wait` exits 0. No verdict: `no_verdict`, exit 1. The reviews directory is not writable and the verdict is FAIL: `not_saved`
  - [x] The worker is killed during the model call: `orphaned`, and a new review of the target starts. Killed during the post: `orphaned`, `post` is `pending`, and the record has the file
  - [x] The worker is stopped with SIGSTOP until its heartbeat is overdue, with a short interval: `stale`, and a new review of the target is `review_running`, whose message has the prune command
  - [x] That review is pruned by id and goes on, and a new one of the target starts: both save, the earlier file is in `archive/`, and the pruned record does not come back
  - [x] The records are damaged: a new review of the target starts, with a warning in its log
  - Decided: the two saves follow each other in the test. Two at the same moment can lose one, as D4 accepts for foreground reviews.

**Commit**: `test: cover the ends of a background review`

## Task 23 — Every kind of a failed start has a case

- [x] **23.1 A table for reviews** beside that of 482, from each kind in D3 to how it is caused. Each case checks the document, exit 1, and that no worker, record or log is left. It uses the cases of Tasks 15 to 21 where they exist. `git_failed` is not in it: it only follows a start
  - [x] `start_timeout`: a stand-in worker that sends no `ready`, with the bound shortened. `unsupported_platform`: the constant of supported platforms is patched, and no worker is started
  - [x] 482's table no longer leaves out the new kinds by name: a test requires that each `StartFailureKind` is in one of the two tables
    - Verified: `test_every_kind_has_a_case` covers every kind without an exception. The in-process table in `test_run_start_failures.py`, which has only the exits of `sq run`, still leaves out the five kinds that only a review has
  - [x] `start_unconfirmed` uses a stand-in worker that has made the record: both files stay, and `run_id` is set
- [x] **23.2 Two starts for one slice at the same moment**: one receipt and one `review_running`

**Commit**: `test: cover every failed start of a review`

## Task 24 — Load test (`tests/load/test_background_review.py`)

The project's Python rules require a load test for concurrent code.

- [x] **24.1 The time to an answer**, with the real constants: for each of the five types, a start whose `cf` or `gh` hangs, or whose stand-in worker sends no `ready`, answers within 35 seconds
  - Decided: a hanging `cf` or `gh` is tested for each type, and the silent worker for one: its command line never runs, so the type makes no difference.
- [x] **24.2 Many at once**: with 200 finished records in the directory, eight starts of different targets at the same moment all give a receipt
- [x] **24.3 CI needs no change**: its `test` job runs this file

**Commit**: `test: hold background reviews to their start time`

## Task 25 — `start_review` (`mcp_server/start_tools.py`, D9)

- [x] **25.1 Add the tool**, with its sentence in `capabilities.toml` under `review-work`, through `run_start()` in `directory`
  - [x] One table says which arguments each type takes and which it needs. An unused or a missing one is `invalid_arguments`. `review_type` is a closed set from `ReviewType`
  - [x] Options have the form `--name=value`. `--post` and `--inline` are added only for `true`. `target` follows `--`
  - [x] The hints of D9. The description says that `post` publishes to the pull request under the user's account, and that `check_run` follows the review
  - [x] The message of `no_answer` in `sq_command.py` says "run or review"
  - Decided: `post: false` and `inline: false` are accepted for every type, since they ask for nothing.
- [x] **25.2 Test it** in `tests/mcp_server/test_start_review.py`
  - [x] A receipt for each type that equals the output of the `sq` that the tool ran. The review completes after the client has gone
  - [x] `post` for `code`, `against` for `arch`, `slice` without `target`: `invalid_arguments`, and `sq` is not started. `inline` without `post`: `invalid_parameter` from `sq`
  - [x] A `target` of `--post` with `post` `false`: `sq` gets it after `--`, the answer is `target_not_found`, and `gh` got no write
  - [x] `post` left out, `false` and `true`: writes to the host only for `true`
  - [x] `resume_run` with a review's id: `run_not_found`
  - [x] An `sq` that never returns, with 483's bound of 45 seconds shortened: `no_answer` for this tool, and the process is gone
  - [x] Every call goes through 483's `call`, which checks the result against the output schema and for text of the decoy project. The tests of `test_server.py` over every published tool pass with `start_review` among them

**Commit**: `feat: add start_review to the MCP server`

## Task 26 — Reviews in the read tools and `instructions` (D9)

- [x] **26.1 `list_runs`** now returns what `sq runs list --kind all --json` prints, and **`check_run`** finds its record with `find_store()`. Their sentences change to those of D9, in `capabilities.toml`
- [x] **26.2 `instructions.py`** names `review-work` too, its first line names reviews, and D9's two lines follow the order of calls
- [x] **26.3 Test it**
  - [x] The parity test of `list_runs` compares with `--kind all`, as D9 decides. More runs and reviews than `limit`: the newest of both kinds, and `omitted` has the rest. With `pipeline`: runs only
  - [x] `check_run` equals `sq runs wait --json --timeout 0` for a review that completed, failed, is running and is orphaned. A damaged record: `run_unreadable`
  - [x] The decoy project of 483's fixture gets a background review
  - [x] The instructions stay under 2,000 characters, and both client modes receive them and see nine tools

**Commit**: `feat: show background reviews in the MCP server`

## Task 27 — Documentation

- [x] **27.1 `docs/COMMANDS.md`**: a section `## review --background` with what it refuses, the receipt, the kinds of D3, the ends of D6, where an unnamed review is saved, and the records directory, whose finished records stay until they are pruned. `runs list`, `wait` and `prune` get `--kind` and the keys of a review
  - [x] 482's test on kinds covers both sections and no longer leaves any out
- [x] **27.2 `docs/MCP.md`**: `start_review` with its arguments, and both kinds in `list_runs` and `check_run`
- [x] **27.3 `docs/AGENT-OVERVIEW.md`**: how to start and follow a review in the background. The page keeps its word limit, and its examples parse
- [x] **27.4 `CHANGELOG.md`**, under `[Unreleased]`: `--background` for `sq review`, `--kind`, the new key `review`, and `start_review`
  - Decided: the entry on `sq-mcp`, which is not released yet, names `start_review` instead of a second entry

**Commit**: `docs: describe background reviews`

## Task 28 — Validation

- [x] **28.1 Full checks**: `uv run ruff format --check`, `uv run ruff check`, `uv run pyright` and `uv run pytest` are clean, `cf validate frontmatter` passes, and so does `scripts/test-hostile-env`
  - Verified: run again at `7c17e2f1`: 14,897 passed and 9 skipped, which is every collected test. Format, lint, `pyright` and `cf validate frontmatter` are clean. The hostile suite passes. Three Ctrl-C tests failed there at first, because the parts were started with `&` in a script, where SIGINT is ignored: they fail each time that way and pass each time without it
  - Decided: both suites ran in parts, because one command may take ten minutes here. `scripts/test-hostile-env` itself is unchanged; a temporary copy took the test paths
  - Decided: the full run found three gaps, fixed here: `--no-save` built the save target, which broke two foreground tests; `review.md` and the Codex skill did not have `--background`; and a test let two reviews save one file at the same moment, which can refuse one (as in Task 22). That failure came once under load and did not come back, so its cause is inferred from the code
- [x] **28.2 Run the design's Verification Walkthrough**, steps 1 to 7, and replace the draft's expected output with the real output
  - Verified: steps 1 to 4 and 6 run again live, with the results the design shows; step 6 used `sq-mcp` of the checkout and not a wheel. Step 5 was read on pull request #432, which has the one comment of the review with `--post`. Step 7 is in 28.1
  - [x] The design no longer calls the walkthrough a draft
  - [x] The draft pull request of step 5 is closed, and its branch, its worktree and the scratch project are gone
    - Verified: `gh pr view 432` says `CLOSED`, `main` is the only branch on the remote, and `git worktree list` has no scratch worktree
- [x] **28.3 Read the design's Success Criteria** and confirm that each was met by the task that covers it. Note any difference in the design
  - Decided: no difference in behavior. The command files of `/sq:review` and `$sq-review` changed too, which the design does not name
- [x] **28.4 Write the DEVLOG entry**: it names the new key `review` in `sq runs wait --json` and in each entry of `sq runs list --json`, for the report to Amoeba

**Commit**: `docs: close slice 484 validation and walkthrough`
