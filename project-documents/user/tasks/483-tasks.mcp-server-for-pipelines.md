---
docType: tasks
slice: mcp-server-for-pipelines
project: squadron
lld: user/slices/483-slice.mcp-server-for-pipelines.md
dependencies:
- 480
- 481
- 482
projectState: 0.26.2 released; initiative 480 has its architecture, slice plan, all
  five designs and the tasks of slices 480 to 482; those three and issue 74 (mcp 2.x)
  are built before this slice
dateCreated: 20261225
dateUpdated: 20261225
status: complete
turns: 44
promptTokens: 2665471
cachedTokens: 2396906
cacheWriteTokens: 268533
completionTokens: 44226
durationSeconds: 357.9
costUsd: 3.512685
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.5126851
    completionTokens: 44226
---

# Tasks: MCP Server for Pipelines

## Context Summary

- `sq-mcp` is a stdio MCP server with eight tools. An agent lists, starts, resumes and follows pipelines, reads reviews, records what was done with a finding and sees what was spent. Each tool runs code that `sq` runs too.
- The slice design (`lld` above) governs; a task that implements a decision cites it (D1–D10). Read that part first. The tools' sentences are in D8's table and the text of `instructions` is in D8: copy them, do not reword them.
- Needs slices 480, 481 and 482 built, and #74 on the target. `mcp` 1.x does not have the `Server` constructor this slice uses. Names taken from the earlier task files: `load_capabilities()` (480); `run_outcome()`, `list_run_summaries()`, `listing_document()`, `pipeline_document()`, `project_pipelines_dir()`, `checkout_root()`, `RunDirectoryUnknownError`, `paused_run()` (481); `StartFailureKind`, `run_background.py`, `claim_lock()`, `tests/cli/background/support.py` with `run_sq()` (482). Where the built code differs, use the built name.
- Order: code shared with `sq` (1–3), the locked update of outcomes (4–5), outcomes and saved reviews out of the CLI (6–8), the `tools` table (9), the server with its first tool (10–12), the other reads (13–16), recording an outcome (17), starting and resuming (18–20), `instructions` (21), load test (22), docs (23), validation (24).
- **Decided here, with the design updated to match:**
  - A finding of a record belongs to a review's finding only when the title matches too. Ids start at `F001` in every review, and a file can be overwritten while an old record still names it. In the records on this machine, 36 findings share an id with a different finding (D7).
  - `save()` and `delete()` of the outcome store take the lock of `update()` too. Otherwise an update could put back a record that a new review has just replaced (D6).
  - `lock_exclusive_within()` in `core/file_lock.py` holds the loop that tries a lock for a given time (Component Structure).
  - The recorded directory comes from two functions, because `run_background.py` refuses prompt-only and live runs between them (D9).
  - `list_runs` reports `git_failed` when git cannot be run (D5). `slice` is an index, and a name only for `reviews` (D3).
  - `sys.stdout` stays redirected until the process ends (D10). Stopping `sq` is SIGTERM, then SIGKILL (D9).
  - A tool, its sentence in the capability file and its description come in one commit (D8).
- **Tried on `mcp` 2.3.0 for this breakdown:** a low-level `Server` answers a second call in milliseconds while a first one waits in a thread; an error result is not checked against the output schema; the server exits 0.1 seconds after its input closes during such a wait. `Client(..., mode="legacy")` speaks 2025-11-25. `mode="auto"` finds 2026-07-28 and receives `instructions`. A client pinned with `mode="2026-07-28"` never asks for them, so it is not used to test them.
- **What a killed step leaves:** the server keeps no state. A stopped `sq` leaves what 482 (D9) describes. A record of an outcome is written whole or not at all, and the lock goes with its process.
- **Existing tests:** mechanical updates (a moved name, a changed signature, a patch target, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- **Every task** ends with `uv run ruff format`, `uv run ruff check`, `uv run pyright` (zero errors) and the touched area's tests passing.
- Next: slice 484, Background Reviews and Review Tools. It adds one tool to this server.

## Task 1 — Usage reports out of the CLI (`src/squadron/stats/`)

- [x] **1.1 Create `stats/report_json.py`**: move `run_report_json()`, `reviews_report_json()` and `_totals_json()` there from `cli/stats_views.py`. `cli/commands/stats.py` imports them from the new place, and nothing is re-exported
- [x] **1.2 Move `_loaded_history()`** from `cli/commands/stats.py` to `stats/git_history.py` as `load_history(project_root) -> GitHistory`. It raises `GitHistoryError`
  - [x] `sq stats slice` and `sq stats slices` turn that error into today's message and exit 1
- [x] **1.3 `RunUsageLoadError` gets `missing: bool`**: `true` for a run without a file, `false` for one that cannot be read. `run_usage_report()` sets it
- [x] **1.4 Test it**
  - [x] `tests/stats/test_report_json.py`: both documents, with a row without usage and an unreadable one
  - [x] `load_history()` outside a repository raises `GitHistoryError`
  - [x] `missing` for a run without a file and for a damaged file
  - [x] `tests/cli/test_stats.py` and `test_stats_effort.py` pass with what they assert unchanged

**Commit**: `refactor(stats): move the report JSON and the history loader out of the CLI`

## Task 2 — The list of pipelines for a directory

- [x] **2.1 `pipelines_document(directory: Path)`** in `pipeline/pipeline_listing.py` returns the array that `sq pipelines list --json --cwd DIR` prints: the pipelines found with `project_pipelines_dir(directory)`, each through `pipeline_document()`, sorted by name. The command calls it
- [x] **2.2 Test it** in `tests/pipeline/test_pipeline_listing.py`
  - [x] A project pipeline of the directory is in the list, and one of the current directory is not
  - [x] The tests of `sq pipelines` pass unchanged

**Commit**: `refactor(pipeline): build the list of pipelines in one function`

## Task 3 — The directory a run recorded (D9)

- [x] **3.1 Create `pipeline/recorded_directory.py`**
  - [x] `RecordedRunError(Exception)` with `kind: StartFailureKind` and a message
  - [x] `load_recorded_run(run_id, state_manager) -> RunState` raises it with `run_not_found` or, for `STATE_READ_ERRORS`, `run_unreadable`
  - [x] `recorded_directory(state) -> Path` raises it with `directory_unknown`, whose message gives the plain command to use in the project's directory (`resume_command()`), or with `directory_missing`, which names the directory
- [x] **3.2 Use both in `cli/commands/run_background.py`** in place of its own checks, in the same order: the record, then prompt-only and live, then the directory. `RecordedRunError` becomes a `StartFailure` with the same kind and message
  - [x] A missing directory is now found there, before a worker starts. `enter_run_directory()` calls `recorded_directory()` too, in place of its own check of the directory. A run without a record or with a damaged one is still left, without a message, to the resume path to report. On `directory_missing` it prints that message, which is today's text, and exits 1. A run that recorded none still resumes where the shell is
- [x] **3.3 Test it**
  - [x] `tests/pipeline/test_recorded_directory.py`: each of the four kinds, and a run with its directory
  - [x] `tests/cli/test_run_background_resume.py`: `directory_missing` starts no worker and leaves the record and the log as they were. The other tests there keep what they assert

**Commit**: `refactor(pipeline): find a run's recorded directory in one place`

## Task 4 — A locked update of an outcome record (D6)

- [x] **4.1 `lock_exclusive_within(lock_file, seconds)`** in `core/file_lock.py`: it tries `lock_exclusive_nowait()` with a short pause until the time has passed, and then raises `BlockingIOError`. Any other `OSError` propagates at once
  - [x] `claim_lock()` in `pipeline/run_claim.py` (482) and `_acquire()` in `codehost/metadata_lock.py` (929) use it. Each turns the `BlockingIOError` into the error it raises today: `RunLiveError`, and `MetadataLockError` with `timed_out=True` and its "timed out" message. `_acquire()` still turns any other `OSError` into its "flock failed" `MetadataLockError`. Their times and what their tests assert do not change
- [x] **4.2 `OutcomeStore.update(record_id, change) -> ReviewOutcomes | None`**, in the protocol (`metrology/review_outcome_models.py`) and in `MetrologyOutcomeStore`
  - [x] It takes the lock, reads the record, calls `change(record)`, writes the record and returns it. Without a record it returns `None` and does not call `change`. When `change` raises, nothing is written and the exception propagates
  - [x] The lock is on `outcomes.flock` in `store_dir` of the store that `_open_store()` returns. The store is opened first, since that creates the directory. It tries for up to 5 seconds (a named constant), then raises `MetrologyStoreError`, which names the file
  - [x] `save()` and `delete()` take the same lock. `update()` writes through a private function that does not, since a second open of the file would wait for the first
- [x] **4.3 `FakeOutcomeStore`** (`tests/metrology/outcome_store_fake.py`) gets `update()` with the same contract, and raises `fail_load` and `fail_save` in it
- [x] **4.4 Test it**
  - [x] `tests/core/`: `lock_exclusive_within()` gets a lock that is released in time, and gives up on one that is not
  - [x] `tests/metrology/test_review_outcome_models.py`: an update, one without a record, and one whose `change` raises, after which the file is unchanged byte for byte
  - [x] Two processes that each update one record twenty times: every change is kept
  - [x] The lock is held: `MetrologyStoreError` for `update()`, `save()` and `delete()`, with the constant shortened
  - [x] `outcomes.flock` is not taken for a record by `for_project()`

**Commit**: `feat(metrology): change an outcome record under a lock`

## Task 5 — The pipeline records through `update()` (D6)

- [x] **5.1 `start_answer()`** (`pipeline/actions/review_outcomes.py`): when the loaded record has no `fix_base`, it works one out first and then sets it through `update()`, only if the record still has none
- [x] **5.2 `record_answers()`**: it parses the reply and computes the diff before the update. The change does to the record as it is then what `_apply_answers()` does today: it sets the answers, skips each finding with the source `after_run`, sets `updated` and clears `fix_base`
  - [x] The warning about findings without an answer line counts on the updated record
- [x] **5.3 A record that is gone at the update** gives the warning that `_answered_record()` gives today for a missing one
- [x] **5.4 Test it** in `tests/pipeline/actions/test_review_outcomes_answer.py`
  - [x] An outcome that is recorded by hand while the diff is computed is kept, and the reviser's other answers are too
  - [x] No git call runs while the lock is held
  - [x] The existing tests of this file and of `test_review_outcomes_executor.py` pass with what they assert unchanged

**Commit**: `fix(pipeline): keep outcomes recorded while a reviser's answers are written`

## Task 6 — Finding and setting an outcome out of the CLI (`metrology/review_outcome_edit.py`)

- [x] **6.1 Create the module** with what `cli/commands/review_outcome.py` does today. Its functions take the store and the directory, and print nothing
  - [x] `records_for(store, directory, review_file)`: the file's records, oldest first, and an empty list when there is none
  - [x] `set_finding_outcome(store, directory, review_file, number, outcome, reason) -> OutcomeFinding`: it picks the newest record and changes it through `update()`. The checks for the number and for a reviser's answer run inside the change. It returns the finding as recorded
  - [x] `OutcomeRefusedError`, with today's messages, for no record, no such finding, and a reviser's answer
- [x] **6.2 The commands use it**. `review_outcome.py` still calls `metrology_outcome_store()` itself, where its tests replace it, and turns the errors into today's messages and exit codes
- [x] **6.3 Test it** in `tests/metrology/test_review_outcome_edit.py`
  - [x] Each refusal, after which the record is unchanged
  - [x] A directory that is not the current one, with a relative and an absolute file
  - [x] Five threads that each set another finding of one record: all five are kept
  - [x] `tests/cli/test_review_outcome.py` passes with what it asserts unchanged

**Commit**: `refactor(metrology): move the outcome edit out of the CLI`

## Task 7 — `sq review outcome set --json` (D7)

- [x] **7.1 Add `--json`** to `outcome set`: it prints the finding as recorded, as one JSON object with the keys a finding has in `sq review outcome show --json`, and nothing else on stdout
- [x] **7.2 Test it** in `tests/cli/test_review_outcome.py`: the output equals the finding with that `number` in the last record that `show --json` prints afterwards. A refusal exits 1 with nothing on stdout

**Commit**: `feat: add --json to sq review outcome set`

## Task 8 — `sq review show` (D7)

- [x] **8.1 Create `review/saved_review.py`**: `read_saved_review(path: Path)` returns the document of D7's table, with every `outcome` and `outcomes_error` `null` and `text_truncated` `false`
  - [x] It reads with `split_document()` and `parse_frontmatter()`. A key that is absent is `null`. A number, such as a date, becomes text
  - Decided: the document also has `source_document`, which 8.3 needs to match the parts of a split review. D7's table lists it
  - [x] `SavedReviewError` for a file that is missing, cannot be read or decoded, has no frontmatter, or whose `docType` is not `DocType.REVIEW`. The message names the path and never holds content of the file
- [x] **8.2 Test it** in `tests/review/test_saved_review.py`
  - [x] A review that `save_review_result()` wrote, with findings with and without a location
  - [x] A review with no findings, and a provider failure: `provider_failure` is `true`, the verdict is `UNKNOWN`, and the text is there
  - [x] A `.env` file, a design document, a directory, a missing file and bytes that are not UTF-8: `SavedReviewError` without any of the content
  - [x] Every file in `project-documents/user/reviews/` whose frontmatter parses and has the `docType` `review` reads, and at least one is found
- [x] **8.3 Add the outcomes**: `with_outcomes(document, store, directory)` in `review_outcome_edit.py` (D7, "Matching")
  - [x] The newest record of the file. A finding matches on the id, on the text of the finding, which is `title` in the record and `summary` in the review, both with runs of whitespace as one space, and, when the record names more than one review file, on `input_file` being the review's `sourceDocument`
  - [x] `MetrologyIdentityError`, `MetrologyStoreError` and `OSError` give `outcomes_error`, and the review is still returned
- [x] **8.4 Test that** in `test_review_outcome_edit.py`
  - [x] No record: every `outcome` is `null`, and so is `outcomes_error`
  - [x] A part of a split review, where two parts have an `F001`: only that part's outcomes
  - [x] A file overwritten by a later review that opened no record, with the same id and another title: every `outcome` is `null`
  - [x] A project with no remote and no recorded id: the reason in `outcomes_error`
- [x] **8.5 The command** in `cli/commands/review_show.py`, registered on `review_app` as `review_pr.py` is, with its import beside that one in `cli/app.py`, before `review_app` is added to `app`: `sq review show FILE [--json]`, relative to the current directory. Without `--json` it prints the review's text. `SavedReviewError` is one line on stderr and exit 1
- [x] **8.6 Test the command** in `tests/cli/test_review_show.py`: both forms; with an outcome recorded; a refused file, with nothing on stdout

**Commit**: `feat: read a saved review with sq review show`

## Task 9 — Tools in the capability file (D8)

- [x] **9.1 `capabilities.py`** accepts an optional `tools` table for a capability: tool name to sentence. The catalog holds it as a tuple of frozen entries, empty when there is none
  - [x] The sentence has the same limit of 100 characters and must not be blank. A tool named twice, in one capability or in two, is refused. Errors name the file and the entry
- [x] **9.2 Test it** in `tests/test_capabilities.py`: a table, none, and each refusal. The comment at the top of `capabilities.toml` says that the server's descriptions carry these sentences
  - Verified: a tool named twice in one capability is refused by the TOML parser, as a duplicate key. The error names the file, the tool and the line

**Commit**: `feat: let the capability file describe MCP tools`

## Task 10 — What every tool shares (`src/squadron/mcp_server/tool_spec.py`)

- [x] **10.1 Create the package and the module**
  - [x] `ToolErrorKind`, a `StrEnum` with the kinds of D5 that are not in `StartFailureKind`
  - [x] `ToolFailure(Exception)` with a kind of either enum, or the text of a kind from a start document, the message, and an optional document for the structured content
  - [x] `ToolSpec`: name, the text after the first line of the description, the argument model, the output keys, the hints of D2, whether the server's time limit applies, and the async function to run
  - [x] A helper that runs shared code with `anyio.to_thread.run_sync()`. The caller says whether a cancelled call leaves it or waits for it, and can give a limiter of its own
  - [x] A base argument model that refuses unknown keys, and one type for `directory`: an absolute path of an existing directory. One type for `run_id`, whose validator calls `check_run_id()`: its `ValueError` becomes part of the `ValidationError`, and so `invalid_arguments`
  - [x] An argument schema without `$ref`. A closed set of values is written into the schema from the enum or constant that defines it, such as `ANSWERABLE_OUTCOMES`, and is not repeated
  - [x] An output schema built from the output keys. It declares each top-level key and leaves nested objects and further keys open
- [x] **10.2 Test it** in `tests/mcp_server/test_tool_spec.py`: a relative directory, a missing one, a file, and an unknown key, each named in the error; no `$ref` in a schema of a model with a closed set

## Task 11 — The error boundary (`mcp_server/server.py`)

- [x] **11.1 `pyproject.toml`**: the bound `mcp>=2.3,<3`, then `uv lock` and `uv sync`
  - #74 already set this bound, so the file does not change
- [x] **11.2 `build_server(tools, capabilities) -> Server`** on the SDK's low-level `Server` (D1). One function turns a call into a result
  - [x] The first line of a description is the tool's sentence from the capability catalog. A tool without one stops the server from being built
  - [x] The arguments are checked in a thread, since that looks at the disk, and then the tool's function is awaited
  - [x] A result is the document as structured content and as one JSON text block (D4)
  - [x] An error has `is_error`, text that starts with `{kind}: {message}`, and `failure` in the structured content (D5). A `ValidationError` is `invalid_arguments` and names each argument. Anything unexpected is `internal_error`, logged with its traceback
  - [x] A read is given up after 45 seconds (a named constant) with `no_answer`. The limit does not apply to `record_finding_outcome`, which is never cut off, nor to the two start tools, which have their own (Task 18)
  - [x] One line is logged per call: tool, duration and error kind, never the arguments (D10)
  - [x] A tool name that does not exist is an error of the protocol
- [x] **11.3 Test support** in `tests/mcp_server/support.py` and `conftest.py`
  - [x] A client connected in memory to `build_server()`, and a function that calls a tool and checks a successful result against the tool's output schema, including that every top-level key is declared
  - [x] An autouse fixture that puts the current directory in a decoy project, with its own pipeline, review and run. `call` asserts that nothing of the decoy is in a result. A test turns that off only where the tool covers every project
  - [x] 482's fixtures are imported from `tests/cli/background/`, not copied. `run_sq()` in its `support.py` gets an optional keyword `directory` here, the directory the process runs in. Its present callers do not change
  - Decided: `run_sq()` already has this keyword under the name `cwd`, so it is used and nothing is added
- [x] **11.4 Test it** in `tests/mcp_server/test_server.py`, with tools and a catalog made by the test
  - [x] A tool that raises: `internal_error`, and the next call is answered. One that takes longer than the bound, shortened: `no_answer`
  - [x] The log line has no argument in it
  - [x] A tool without a sentence: the server is not built

**Commit**: `feat: add the error boundary of the MCP server`

## Task 12 — `list_pipelines` and the script `sq-mcp`

- [x] **12.1 `list_pipelines`** in `mcp_server/run_tools.py`: `{"pipelines": pipelines_document(directory)}`. Its sentence goes into `capabilities.toml` under `run-pipeline`. The table of the server's tools is in `server.py`
- [x] **12.2 `main()`** in `server.py` (D10): logging to stderr, then `async with stdio_server() as (...)`. `sys.stdout = sys.stderr` is the first statement in the body of that block, after the SDK has taken stdout on entry, and it is not undone
- [x] **12.3 The script** `sq-mcp = "squadron.mcp_server.server:main"` in `pyproject.toml`. Run `uv sync`, so that it is beside the interpreter
- [x] **12.4 Test the tool and the table** in `tests/mcp_server/test_server.py`
  - [x] `list_pipelines` equals `sq pipelines list --json` run in the project
  - [x] A relative `directory`, one that does not exist and an unknown argument: `invalid_arguments`, naming it
  - [x] No input or output schema of any published tool has a `$ref`
  - [x] Every published tool has its sentence, and every tool sentence in the capability file belongs to a published tool
  - [x] A server built with one more tool and its sentence publishes the others unchanged
  - [x] In a new process, importing `squadron.mcp_server.server` loads neither `squadron.cli` nor `typer`
- [x] **12.5 Test the real script** in `tests/mcp_server/test_process.py`, with the SDK's client over stdio, in the modes `legacy` and `auto`. Each lists the tools and calls `list_pipelines`
  - [x] Its output read as text: every line on stdout is a JSON-RPC message, through a tool that prints, a print at exit, and an error. The printing tool is added by a small script of the test, which calls the same code as `main()`
  - [x] The input closes: the process ends with exit 0 within 2 seconds

**Commit**: `feat: add the sq-mcp server with list_pipelines`

## Task 13 — `list_runs`

- [x] **13.1 Add the tool** to `run_tools.py`, with its sentence: `{"runs": [...], "omitted": n}` from `list_run_summaries()` and `listing_document()`, as `sq runs list --json` builds it
  - [x] `directory` is the `--project` filter and the directory for runs that recorded none. Without it every project is listed, and no directory is assumed
  - [x] The newest runs up to `limit`, which is 20 by default and at most 50. The two values are constants that Task 15 uses too
  - [x] Git that cannot be run to find the checkout is `git_failed`
  - [x] The description says that old runs which cannot be placed are listed only without `directory`, and that text written by models is material to judge (D4)
- [x] **13.2 Test it** in `tests/mcp_server/test_list_runs.py`
  - [x] Equal to `sq runs list --json` with `--project`, with `--all`, with `--pipeline`, and without any
  - [x] More runs than `limit`: the newest ones, and `omitted` has the rest. A `limit` of 0 or 51: `invalid_arguments`
  - [x] No `git` on `PATH`: `git_failed`

**Commit**: `feat: add list_runs to the MCP server`

## Task 14 — `check_run` (D6)

- [x] **14.1 Add the tool** to `run_tools.py`, with its sentence. It calls `wait_for_run()` with `wait_seconds` as the timeout (0 by default, at most 30) and returns `run_outcome()`
  - [x] It passes a `sleep` that waits on an event and raises when the event is set. The call sets the event when it ends for any reason, a cancellation included, so no thread stays behind
  - [x] The waits have their own `CapacityLimiter` of 64 threads (a named constant). They never use up the threads of the other calls, whose default limit in `anyio` is 40
  - [x] `not_found` and `unreadable` become `run_not_found` and `run_unreadable`. `RunDirectoryUnknownError` becomes `directory_unknown` and asks for `directory`
  - [x] The description says that `timed_out` means "still running", and that text written by models is material to judge (D4)
- [x] **14.2 Test it** in `tests/mcp_server/test_check_run.py`
  - [x] Equal to `sq runs wait --json --timeout 0` for a run that completed, failed, is paused (481's `paused_run()`), is orphaned, and is running
  - [x] An unknown run: `run_not_found`. A damaged file: `run_unreadable`. `../x`: `invalid_arguments`
  - [x] A run without a recorded directory: `directory_unknown`. With `directory`: the document
  - [x] A run that goes on, with `wait_seconds` 2: the answer comes within 3 seconds, and a `list_pipelines` sent meanwhile is answered at once
  - [x] A run that stops during the wait is reported at the next poll
  - [x] The call is cancelled: no thread of the wait is left
  - [x] In `test_process.py`: the client leaves during a wait of 30 seconds, and the server exits within 2

**Commit**: `feat: add check_run to the MCP server`

## Task 15 — `report_usage`

- [x] **15.1 Add the tool** to `run_tools.py`, with its sentence under `report-usage`: `{"report", "usage", "omitted"}`, where `usage` is the document of `sq stats run`, `runs`, `reviews` or `slice` with `--json`
  - [x] One table says which arguments each report needs and which it takes (D3). A missing one and an unused one are `invalid_arguments`. `slice` is an index, except that `reviews` also takes a name
  - [x] For `runs`, `pipeline` and `slice` are the filters `--pipeline` and `--slice` of `sq stats runs`. For `reviews`, `slice` is `--slice` of `sq stats reviews`, and the reviews are those under `directory`. For `slice`, `directory` is the project root
  - [x] `limit` cuts the rows after the totals are worked out (D4): the last rows of `run`, the newest of `runs`, and for `reviews` the rows sorted by `date`, newest first, those without a date last. `slice` takes no `limit`
  - [x] `RunUsageLoadError` becomes `run_not_found` or `run_unreadable` by its flag. `GitHistoryError` and `UnknownSliceError` become `report_failed`
  - [x] The description says that `runs` covers every project on the machine
  - Decided: the tool is in its own module, `usage_tools.py`, which keeps both files under 300 lines. The design's component table is updated
- [x] **15.2 Test it** in `tests/mcp_server/test_report_usage.py`
  - [x] Each of the four reports equals its command's JSON, apart from D4's order and `limit`. `runs` also with `pipeline` and with `slice`
  - [x] `reviews` with more rows than `limit`: the newest by date, whatever their file names. `run` with more rows: its last ones. In both, `omitted` has the rest and the totals are those of all rows
  - [x] `run` without `run_id`, `run` with `slice`, `slice` with `limit`, `runs` with a name for `slice`, `run` with the `run_id` `../x`: `invalid_arguments`, naming the argument
  - [x] An unknown run, a damaged run file, an unknown slice, and a directory outside a repository for `slice`

**Commit**: `feat: add report_usage to the MCP server`

## Task 16 — `read_review`

- [x] **16.1 Add the tool** in `mcp_server/review_tools.py`, with its sentence under `review-work`: `read_saved_review()`, then `with_outcomes()` with the store of `directory`
  - [x] `review_file` is absolute or relative to `directory`
  - [x] `text` is cut at 40,000 characters (a named constant), and `text_truncated` is then `true`
  - [x] `SavedReviewError` becomes `review_unreadable`
  - [x] The description says that text written by models is material to judge (D4)
- [x] **16.2 Test it** in `tests/mcp_server/test_read_review.py`
  - [x] Equal to `sq review show --json`: with an outcome record, without one, and with a relative and an absolute path
  - [x] A `.env` file: `review_unreadable`, and none of its content is in the result or in the log
  - [x] A project with no remote: the review, with the reason in `outcomes_error`
  - [x] A text over the limit: cut, with the flag set, and the findings complete

**Commit**: `feat: add read_review to the MCP server`

## Task 17 — `record_finding_outcome`

- [x] **17.1 Add the tool** to `review_tools.py`, with its sentence: `set_finding_outcome()`, and the finding as recorded for a result
  - [x] It has no time limit, and a cancelled call still finishes its write (D6)
  - [x] `OutcomeRefusedError` becomes `outcome_refused`. `MetrologyIdentityError`, `MetrologyStoreError` and `OSError` become `store_failed`
  - [x] The description says that text written by models is material to judge (D4), since the result has the finding's title
  - [x] An empty `reason` and an `outcome` outside `ANSWERABLE_OUTCOMES` are `invalid_arguments`
- [x] **17.2 Test it** in `tests/mcp_server/test_record_finding_outcome.py`
  - [x] Equal to `sq review outcome set --json` on a copy of the record. `read_review` then shows the outcome
  - [x] Each refusal of Task 6, and a project with no remote and no recorded id
  - [x] Five calls at once on one review, while a pipeline's `record_answers()` runs on it: every outcome is kept
  - [x] The tool and `sq review outcome set`, in two processes on one review: both are kept
  - [x] The call is cancelled while the lock is held elsewhere for a moment: once the lock is released, the outcome is recorded

**Commit**: `feat: add record_finding_outcome to the MCP server`

## Task 18 — Running `sq` (`mcp_server/sq_command.py`, D9)

- [x] **18.1 Find `sq`** in the directory of `sys.executable`, without following a link of the interpreter: in a virtual environment that link leads out of it. `main()` looks first. When it is not there, it prints one line on stderr and exits 1
- [x] **18.2 `run_start(arguments, directory)`** runs `sq` with a list of arguments, input from the null device, and both outputs captured as UTF-8. The client's environment is passed on
  - [x] Exit 0 or 1 with a JSON object that has `started`: the document. `started` `false` becomes a `ToolFailure` with the document's kind and message, and the whole document as structured content and after the first line of the text (D5)
  - [x] Anything else is `internal_error` with the last 20 lines of stderr
  - [x] After 45 seconds, or when the call is cancelled: SIGTERM to that process, SIGKILL after 5 seconds, and it is always waited on. The stop runs to its end although the call is cancelled. The bound passing is `no_answer`, and its message says that the run may have started and that `list_runs` shows it
- [x] **18.3 Test it** in `tests/mcp_server/test_sq_command.py`, with stand-in scripts
  - [x] A receipt; a failure with a `holder`; a kind that this version does not know, which passes through
  - [x] Exit 2 with text on stderr, exit 0 without a document, and output that is not JSON: `internal_error`
  - [x] A script that reads its input gets the end of the file
  - [x] A script that never returns, one that ignores SIGTERM too, and a cancelled call, with the times shortened: the process is gone, and the server answers the next call
  - [x] No `sq` beside the interpreter: exit 1, one line on stderr, nothing on stdout

**Commit**: `feat: run sq from the MCP server`

## Task 19 — `start_pipeline` (`mcp_server/start_tools.py`)

- [x] **19.1 Add the tool**, with its sentence: `sq run --background` in `directory`
  - [x] Every option has the form `--name=value`: one `--param` for each entry of `params`, `--new` for `start_new`, and `--max-cost` for `max_cost_usd`, which must be above 0. `pipeline` and `target` follow `--`
  - [x] A boolean in `params` becomes `true` or `false`. A comma in a name or a value, a `=` in a name, and an empty name are `invalid_arguments`, since `param_pairs()` would split them
  - [x] The description says that the call returns when the run has started, that a paused run of the same work refuses the start, and what `start_new` does
- [x] **19.2 Test it** in `tests/mcp_server/test_start_pipeline.py`, with 482's stub model server
  - [x] A receipt that equals the output of the `sq` that the tool ran. The run completes after the client has gone, and `check_run` reports it
  - [x] `params` with a string that has spaces, quotes and `=`, a number and a boolean: the run's record has them
  - [x] `{"word": "a,b=2"}`: `invalid_arguments`, and `sq` is not started
  - [x] A `pipeline` of `--dry-run`: `unknown_pipeline`
  - [x] A paused run of the same work: `paused_run_exists`, with that run's `resume_options`. With `start_new`: a second run
  - [x] A checkout that is locked: `checkout_locked` with its `holder`

**Commit**: `feat: add start_pipeline to the MCP server`

## Task 20 — `resume_run`

- [x] **20.1 Add the tool** to `start_tools.py`, with its sentence. It calls `load_recorded_run()` and `recorded_directory()` in a thread, and runs `sq run --background --resume=<id>` in that directory, with `--instructions`, `--decision` and `--max-cost` in the same form
  - [x] `RecordedRunError` is passed on with its kind, and `sq` is not started
  - [x] An empty `instructions` is `invalid_arguments`
- [x] **20.2 Test it** in `tests/mcp_server/test_resume_run.py`
  - [x] A run paused with a question, with `instructions`: a receipt that equals the output of the `sq` that the tool ran, and `check_run` right after it does not show the old pause
  - [x] `instructions` that start with a dash, and ones with quotes and newlines: the run's record has them unchanged
    Decided: `sq` gives them to the model and does not write them to the run's record, so the test reads the prompt that the stub model got.
  - [x] `decision` `accept` on a paused loop. Another value: `invalid_arguments`
  - [x] A run whose directory is gone, an unknown id, a damaged record and a run without a directory: the kind, and `sq` is not started
  - [x] A run whose provider key is only in the project's `.env`: it starts
  - [x] A run that needs a terminal: `needs_terminal`, passed through

**Commit**: `feat: add resume_run to the MCP server`

## Task 21 — `instructions` (`mcp_server/instructions.py`, D8)

- [x] **21.1 Build the text** of D8, with one line for each of `run-pipeline` and `report-usage`: its `does` and its `use_when` sentence. The two names are one constant in this module. A name the capability file does not have stops the server from being built. `build_server()` passes the text on
- [x] **21.2 Test it** in `tests/mcp_server/test_instructions.py`
  - [x] Under 2,000 characters
  - [x] It says to leave a pause alone when `has_pause_command` is `true` or `null`, and what to do with an option that has `--flagged` or `needs_terminal`
  - [x] Every tool it names is published
- [x] **21.3 Extend the process test**: the clients in `legacy` and `auto` mode both receive this text, and both see exactly the eight tools of D8's table, with the hints of D2

**Commit**: `feat: tell MCP clients when and how to use squadron`

## Task 22 — Load test (`tests/load/test_mcp_server.py`)

The project's Python rules (`.claude/rules/python.md`, `tests/load/`) require a load test for concurrent code.

- [x] **22.1 Calls that wait do not hold up the others**: with the real script and 20 `check_run` calls that wait 5 seconds on a running run, ten `list_runs` over 100 recorded runs are each answered within 2 seconds, and every wait returns within 6
- [x] **22.2 CI needs no change**: its `test` and `hermetic` jobs run the whole suite
  - Verified: read `.github/workflows/ci.yml`. `test` runs `uv run pytest` and `hermetic` runs `scripts/test-hostile-env`, so both collect `tests/load`

**Commit**: `test: hold the MCP server to its answer times under load`

## Task 23 — Documentation

- [x] **23.1 Write `docs/MCP.md`** (API Contracts, D9)
  - [x] What the server is for, and each tool with its arguments, its result and its limits
  - [x] Every error kind with its cause. The kinds of a start link to `## run --background` in `docs/COMMANDS.md`
  - [x] The registration in Claude Code, Codex and Cursor. Check each against the client's current documentation, and the first two with the installed `claude` and `codex`
    - Verified: ran `claude mcp add` (2.1.357) and `codex mcp add` (0.163.0) with scratch configurations. A Claude session started and found a run through the server, and `codex exec` called `list_pipelines` and quoted the `instructions`
  - [x] What the client's environment must hold, and that the session is restarted after an upgrade

  When Cursor's documentation still cannot be read, the page gives its `mcp.json` form and says that it was not checked.

  Found: Cursor's address now redirects to `docs.grok.com/build`, which describes `.cursor/mcp.json` under another product name. The page gives that form, links it and says that it was not tried. Codex 0.163.0 passes on only a few variables, so the page shows `env_vars` for the provider keys; Claude Code 2.1.357 passes on all.
- [x] **23.2 Test the page** in `tests/docs/test_mcp_page.py`: it names every published tool and every member of `ToolErrorKind`
- [x] **23.3 `docs/COMMANDS.md`**: a section `### review show` with the keys of the document, and `--json` for `review outcome set`
- [x] **23.4 The README**: `docs/MCP.md` in the documentation list, and one sentence that `sq-mcp` is installed with squadron
- [x] **23.5 `docs/AGENT-OVERVIEW.md`**: one line on the server, with an absolute link. The page keeps its word limit
- [x] **23.6 `CHANGELOG.md`**, under `[Unreleased]`
  - [x] Added: `sq-mcp`; `sq review show`; `sq review outcome set --json`
  - [x] Fixed: an outcome recorded while a pipeline writes its reviser's answers is kept

**Commit**: `docs: describe the MCP server`

## Task 24 — Validation

- [x] **24.1 Full checks**: `uv run ruff format --check`, `uv run ruff check`, `uv run pyright` and `uv run pytest` are clean, `cf validate frontmatter` passes, and so does `scripts/test-hostile-env`
  - Verified: at 7c84a664 `ruff format --check`, `ruff check`, `pyright` (0 errors) and `cf validate frontmatter` are clean. The full suite, run in two parts at afaffcd4, had 2,334 and 12,045 passed, and `scripts/test-hostile-env` 14,348. The code changed since then only by the bound on `typer`, whose locked version stays, and its test, which passes
- [x] **24.2 Run the design's Verification Walkthrough**, steps 1 to 5, and replace the draft's expected output with the real output
  - Verified: ran steps 1 to 5 with a wheel in a new environment. The run that one session started, `run-20261226-essay-f09fe730` (its date is UTC), was reported as completed by the next; `tests/mcp_server` had 140 passed
  - [x] The design no longer calls the walkthrough a draft
  - [x] Step 5 removed the demo run and both scratch directories
    - Verified: it printed `Removed 1 run(s).`, and `/tmp/sq-483` is gone

  Found: in a new environment `sq run --background` crashed, because `typer` 0.26 and later have their own copy of `click`. Decided: keep `typer` below 0.26, with a test, in this commit. The walkthrough uses one scratch directory with a fixed name, so its `rm -rf` cannot reach the checkout.
- [x] **24.3 Read the design's Success Criteria** and confirm that each was met by the task that covers it. Note any difference in the design
  - Verified: each criterion was matched to a test or to a result above. The differences noted in the design are the bound on `typer`, and that Cursor's form was not tried
- [x] **24.4 Write the DEVLOG entry**

**Commit**: `docs: close slice 483 validation and walkthrough`
