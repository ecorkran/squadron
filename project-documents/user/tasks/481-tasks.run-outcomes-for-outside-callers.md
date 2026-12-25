---
docType: tasks
slice: run-outcomes-for-outside-callers
project: squadron
lld: user/slices/481-slice.run-outcomes-for-outside-callers.md
dependencies: []
projectState: 0.26.2 released; initiative 480 has its architecture, slice plan, all
  five designs and the tasks of slice 480; no code of the initiative is written
dateCreated: 20261225
dateUpdated: 20261225
status: complete
turns: 40
promptTokens: 1855060
cachedTokens: 1576514
cacheWriteTokens: 278520
completionTokens: 38156
durationSeconds: 294.4
costUsd: 3.307079
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.3070787
    completionTokens: 38156
---

# Tasks: Run Outcomes for Outside Callers

## Context Summary

- `sq runs wait --json` and `sq runs list --json` gain the ways to continue a run, and the end of `sq run` prints the same ones. A pause records whether a configured command will handle it, and a run records its checkout. `sq runs list` can be limited to one project, and `sq pipelines` gets JSON.
- The slice design (`lld` above) governs; a task that implements a decision cites it (D1–D9). Read that part first. The descriptions of the options are in D2's table: copy them, do not reword them.
- No dependencies and no new package. Slice 480 can land before or after this one.
- Order: resume command text (1), the two moves (2–3), test support (4), pipelines loaded from the run's directory (5–7), orphaned runs (8), options (9), outcome document (10), listing (11), terminal text (12–13), pause-command flag (14), project root and filter (15–16), pipelines JSON (17), docs (18), validation (19).
- State files are still written whole and renamed into place. No task adds a second write for a fact, so a run killed at any point leaves a file that every command here can read.
- **Decided here, with the design updated to match:**
  - `run_outcome()` takes a required keyword `runs_dir`, because the batch report behind `retry_flagged` lies there (D8).
  - `load_named_pipeline()` is split out of `load_pipeline()`. `load_pipeline()` first looks for a file of that name in the current directory, which `load_run_definition()` must never do (D8).
  - A recorded directory that no longer exists gives way to the shell's directory. Otherwise a default prune would delete the finished runs of a removed worktree, which it keeps today. `sq run --resume` refuses such a run, so it gets no options (D8).
  - The end of `sq run` loads the run's pipeline as `sq runs wait` does, so the two cannot differ (D3).
  - The lost-session message prints the run's real id (D3).
  - `failed_action()` and `failure_kind_of()` live in `pause_kind.py`: the options, `checkpoint.message` and `failure` all need them (Component Structure).
  - An orphaned run whose pipeline cannot be loaded now counts in the listing's summary line, since its resume point is worked out like a failed run's (D2).
  - A pipeline default is always a string: the schema refuses an unquoted date or number, so the JSON needs no conversion (D9).
  - Option lines are printed without wrapping, so a command stays on one line when the output is piped (D3).
  - `docs/PIPELINES.md` is updated too: it lists the markers and describes the end-of-run text.
- **Existing tests:** mechanical updates (a moved name, a changed signature, a logger name, a patch target, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- **Every task** ends with `uv run ruff format`, `uv run ruff check`, `uv run pyright` (zero errors) and the touched area's tests passing.
- Next: slice 482, Background Runs. It reads `resume_options`, `project_root` and `run_checkout_root()`.

## Task 1 — One function for the resume command (`src/squadron/pipeline/resume_command.py`)

- [x] **1.1 Create `resume_command(run_id: str, argument: str | None = None) -> str`** (D3)
  - [x] It returns `sq run --resume {run_id}`, followed by a space and the argument text when one is given
  - [x] The module imports nothing from squadron: `executor.py` needs it, and `state.py` imports `executor.py`
- [x] **1.2 Use it in every message that prints the command for a real run id**, with the wording around it unchanged
  - [x] `pipeline/executor.py`: the Exit line of the checkpoint menu
  - [x] `pipeline/prompt_renderer.py`: both checkpoint sentences
  - [x] `pipeline/actions/cf_op.py`: `_decisions_pending()`
  - [x] `events/builtin/blocked_tasks.py`: the blocked-tasks message
  - [x] `cli/commands/run.py`: the two interrupt messages that know the run id, and the lost-session message. The end-of-run functions are replaced in Task 13
  - [x] Help text, docstrings and the `<run-id>` placeholder messages stay as they are
- [x] **1.3 Give the lost-session message the real run id**. A fresh run prints `sq run --resume unknown` today
  - [x] `LazySessionConnectError` gets `run_id: str | None = None`. `_run_pipeline()` sets it where it finalizes the failed run, and `_run_pipeline_sdk()` prints that id. The `"unknown"` fallback goes
- [x] **1.4 Test it** in `tests/pipeline/test_resume_command.py`
  - [x] With and without an argument
  - [x] A fresh run that loses its session prints the command with the id its state file has (`tests/cli/commands/test_run_pipeline_lazy.py`)
  - [x] The existing tests of the changed messages pass with the text they assert unchanged
  - Note: targeted run of the touched test files, including `tests/cli/commands/test_run.py` and `test_run_pipeline.py`: 2775 passed.
- Note: when a lost session carries no run id, the message leaves the resume line out instead of naming a run that does not exist.

**Commit**: `refactor(pipeline): build the resume command in one function`

## Task 2 — Move the kind of pause to `pipeline/pause_kind.py`

- [x] **2.1 Move from `run_outcome.py`**: `CheckpointKind`, `checkpoint_kind()`, `_paused_step`, `_last_step`, `_checkpoint_kind`, `_metadata`, `_outputs`. Names that `run_outcome.py` still uses lose their leading underscore. Behavior is unchanged and nothing is re-exported
  - [x] `usage_limit_resets_at()` stays in `run_outcome.py`
- [x] **2.2 Extract two helpers from `_failure()`** into the new module, and make `_failure()` use them
  - [x] `failed_action(step)`: the step's last action with `success` false, or `None`
  - [x] `failure_kind_of(state)`: the kind `failure.kind` reports today. A recorded `halt_message` means `git_environment`, ahead of any failed step
- [x] **2.3 Update the importers**
  - [x] `benchmark/pause_answer.py`, `benchmark/replay_one.py`, `benchmark/replay_outcome.py`
  - [x] Tests, such as `tests/pipeline/test_convergence_loop.py`, `test_parent_conflict_e2e.py`, `test_run_outcome.py`, `tests/cli/test_install_commands.py` and `test_command_gate_text.py`
- [x] **2.4 Test the helpers** in `tests/pipeline/test_pause_kind.py`. The `checkpoint_kind` tests stay in `test_run_outcome.py`, with the helpers they call
  - [x] `failure_kind_of()` for a cost cap, for an untagged failure (`None`), and for a run halted by git whose last failed step has another kind
  - [x] The tests of `run_outcome` and of the benchmark pass with what they assert unchanged
  - Note: targeted run of `tests/pipeline/test_run_outcome.py` and `tests/benchmark`: passed.
- Note: `_metadata` and `_outputs` became `action_metadata` and `action_outputs`, because the bare names would be shadowed by local variables of the same name.

## Task 3 — Move the resume point to `pipeline/run_resume.py`

- [x] **3.1 Move `narrow_for_params()`** from `cli/commands/run_producer_only.py` to `pipeline/producer_only.py`, and update its importers
- [x] **3.2 Move from `run_listing.py`**: `ResumeKind`, `ResumePoint`, `ResumeProblem`, `DefinitionCache`, `ReportLoader`, `_DEFINITION_ERRORS`, `_resolve()` (now `resolve_resume()`), `_resolve_step()` and `_resolve_items()`. Behavior is unchanged
  - [x] `DefinitionLoader` is defined only here; the copy in `run_outcome.py` goes
  - [x] `run_resume.py` imports neither `run_outcome` nor `run_listing`, which both import it
- [x] **3.3 Update the importers**: `run_prune.py`, `run_outcome.py`, `cli/run_views.py`, and tests such as `test_run_listing.py`, `test_run_views.py` and `test_run_resume_path.py`
  - [x] Tests that check a warning by logger name use the new module's name
- [x] **3.4 Check the moves**: `tests/pipeline`, `tests/cli` and `tests/benchmark` pass with what they assert unchanged
  - Note: targeted run of the touched files in those directories, including the importers and `test_run_listing.py`, `test_run_views.py`, `test_run_resume_path.py`: 2775 passed.

**Commit**: `refactor(pipeline): move pause kinds and resume points to their own modules`

## Task 4 — Test support: a run paused in each way

- [x] **4.1 Create `tests/pipeline/pause_support.py`**
  - [x] Move the helpers of `test_run_outcome.py` that build and run a small pipeline with fake actions (`_register`, `_review`, `_action`, `_loop_definition`, `_single`, `_run`, `_stalled_step`) there, under public names
  - [x] `paused_run(sm, kind)` returns the run id and the definition of a run paused as `kind`, for every `CheckpointKind`. It records a working directory. `parent_conflict`, `not_converging` and `other` may be recorded with `record_step_completed()`, as `test_run_outcome.py` does today; the others run the pipeline
  - [x] A variant gives a `not_converging` pause over the size limit
  - [x] The tests of `test_run_outcome.py` pass on the moved helpers
  - Note: targeted run of `tests/pipeline/test_run_outcome.py`: passed.
- Note: `paused_run()` also writes the pipeline as a file into the run's recorded directory, so tests that reload it by name find it. `paused_run()` runs the pipeline itself, so it is called from plain tests, not coroutines.

**Commit**: `test: add a paused run of every kind as shared support`

## Task 5 — Load a pipeline for a given directory (D8)

- [x] **5.1 Split the loader** (`pipeline/loader.py`)
  - [x] `project_pipelines_dir(directory: Path) -> Path` is the one function that turns a directory into its `project-documents/user/pipelines`. `_project_dir()` uses it
  - [x] `load_named_pipeline(name, *, project_dir, user_dir)` holds the part of `load_pipeline()` after its file check, including the warning on missing built-in steps. `load_pipeline()` calls it
- [x] **5.2 Add to `run_resume.py`**
  - [x] `RunDirectoryUnknownError`, whose message names the run and asks for its directory. It is not a subclass of anything in `_DEFINITION_ERRORS`
  - [x] `load_run_definition(state, unrecorded_directory: Path | None)`. A recorded `pipeline_path` is loaded as it is. Otherwise the directory is `state.working_directory`, else `unrecorded_directory`, else `RunDirectoryUnknownError`. When the recorded directory no longer exists and `unrecorded_directory` is given, that one is used. With a directory: a file at `directory / state.pipeline` is loaded, as resuming there would; else `load_named_pipeline()` with that directory's pipelines
  - [x] It never reads the current directory
  - [x] `narrow_for_run(definition, params)` applies `narrow_for_params()` and then `narrow_until_for_params()`
- [x] **5.3 Use `narrow_for_run()` in `run.py`**: `_load_run_definition()`, which keeps its call of `load_pipeline()` and its messages, and `_run_pipeline_sdk()`. `_run_pipeline()` still needs the selection for its record
- [x] **5.4 Test the loader** in `tests/pipeline/test_loader.py`: `project_pipelines_dir()`; `load_named_pipeline()` ignores a file of that name in the current directory, and `load_pipeline()` still finds it
- [x] **5.5 Test the rest** in `tests/pipeline/test_run_resume.py` (new)
  - [x] Two projects with different pipelines of the same name: each run gets its own, with the current directory in a third place
  - [x] A record without a directory and none given: `RunDirectoryUnknownError`, even when the current directory has the pipeline
  - [x] A record with a pipeline path and no directory loads
  - [x] A record whose directory is gone: loaded from the directory given. With none given, a built-in pipeline still loads and a project's own is not found
- Note: `_load_yaml()` is now the public `load_pipeline_file()`, because `load_run_definition()` loads a recorded path without the name search that reads the current directory.

**Commit**: `refactor(pipeline): load a run's pipeline for a given directory`

## Task 6 — Use it in `sq runs` (D8)

- [x] **6.1 Change `DefinitionLoader` to take a `RunState`**
  - [x] `DefinitionCache` keys by load target and recorded directory. `failures` still returns one entry per pipeline name
  - [x] It treats `UnicodeDecodeError` as a pipeline that does not load, and lets `RunDirectoryUnknownError` through
- [x] **6.2 Update the callers of the loader type**
  - [x] `run_outcome()` and `list_run_summaries()` take `load_definition: DefinitionLoader | None = None` and `unrecorded_directory: Path | None = None`. Without a loader they use `load_run_definition()`
  - [x] `run_outcome()` raises `RunDirectoryUnknownError` and returns no document
  - [x] `plan_prune()` keeps its required loader argument
  - [x] `cli/commands/runs.py`: `wait`, `list` and `prune` pass the shell's directory
- [x] **6.3 Test it**
  - [x] `sq runs wait --json` from another directory gives `max_rounds` for a project's own pipeline
  - [x] A default prune from another directory keeps a completed run whose pipeline loads from its recorded directory, and removes a run whose pipeline is found nowhere
  - [x] A default prune from the project keeps a completed run of the project's own pipeline whose recorded directory, a removed worktree, is gone
  - [x] Runs in `test_run_outcome.py` record a working directory, as the design's Technical Requirements say

**Commit**: `fix: look up a run's pipeline from the directory it started in`

## Task 7 — Resolve each run on the steps it has (D8)

- [x] **7.1 Add three members to `ResumeProblem`**: `DIRECTORY_UNKNOWN` (`directory_unknown`), `DIRECTORY_GONE` (`directory_gone`) and `PIPELINE_CHANGED` (`pipeline_changed`)
  - [x] A run that has a resume point but whose recorded directory no longer exists gets `DIRECTORY_GONE` instead, because `sq run --resume` refuses it
  - [x] `resolve_resume()` narrows the definition with `narrow_for_run()`; the cache keeps the whole pipeline. `ProducerOnlyError` or `UntilError` gives `PIPELINE_CHANGED`
  - [x] `list_run_summaries()` catches `RunDirectoryUnknownError` per run and records `DIRECTORY_UNKNOWN` with `max_rounds` `null`
  - [x] `RESUME_PROBLEM_MARKERS` in `cli/run_views.py` gets `<directory unknown>`, `<directory gone>` and `<pipeline changed>`
- [x] **7.2 Load each pipeline once per command**
  - [x] `checkpoint_document(state, step, recorded, kind, definition)` takes the paused step, its recorded checkpoint, the kind of pause, and the loaded definition or `None` instead of a loader. `max_rounds` comes from that definition
    - Note: in the final code this five-argument form is the private `_pause_document()` in `run_document.py`; the public `checkpoint_document(state, definition)` calls it.
  - [x] `run_outcome()` and the listing get the definition from their one `DefinitionCache`
  - [x] A pipeline that cannot be loaded gives one warning, logged in `run_outcome()`, with the run and the cause. It replaces the one `_max_rounds()` logs today
- [x] **7.3 Test the resume point** (`test_run_resume.py`): for a `--producer-only` and an `--until` run that failed, it is a step the run has
- [x] **7.4 Test the listing and prune**
  - [x] One old run without a directory among others, with none given: it is listed with `DIRECTORY_UNKNOWN`, and the others are resolved
  - [x] A paused run and a completed batch with open items whose directory was removed, with the pipeline found in the directory given: `DIRECTORY_GONE`
  - [x] Several paused loop runs of one pipeline: the pipeline is loaded once
  - [x] A failed `--until` run whose step was removed from the file is listed with `PIPELINE_CHANGED`. A default prune keeps a completed one
- Note: a run without a directory is refused by `run_outcome()` for every paused run, not only for a paused loop, since Task 10 needs the pipeline for all of them.

**Commit**: `fix: resolve runs cut short on purpose on the steps they have`

## Task 8 — Where an orphaned run resumes (D2)

- [x] **8.1 Add `unfinished_pause_kind(state, step)`** to `pause_kind.py` ("A resume that died")
  - [x] The kind from the latest record of `step`, whatever the run's status. `None` when there is no record or the latest one is not a pause
  - [x] `state.checkpoint` counts only when it names the same step
- [x] **8.2 Resolve orphaned runs**: `resolve_resume(state, runs_dir, definitions, load_report, liveness)` takes the run's `RunLiveness | None` as its new last argument. A running run that is `orphaned` is resolved like a failed one; any other running run has no resume point and loads no pipeline
  - [x] The listing passes the liveness it assessed for a running run, and `None` otherwise. Orphaned rows get their resume point, and their table row still shows the active step
- [x] **8.3 Test it** in `test_pause_kind.py`, `test_run_resume.py` and `test_run_listing.py`
  - [x] `unfinished_pause_kind()` for an orphaned run resumed from `agent_question` that died in that step: that kind. The same run dying in a later step, with and without a record of that step: `None`. The same two after a `parent_conflict` pause
  - [x] An orphaned run has the resume point of a failed one. `stale`, `live` and `unowned` runs have none
  - [x] `test_running_rows_load_no_definition_or_report` uses an orphaned run, which D2 now resolves. It becomes: a live run loads nothing, and an orphaned run of a missing pipeline is reported as unavailable
  - [x] `test_io_is_bounded_per_pipeline_and_per_batch_run` passes with its counts unchanged
  - Note: targeted run of `tests/pipeline/test_run_listing.py`: passed.
- Note: `test_running_rows_load_no_definition_or_report` became `test_a_live_row_loads_nothing_and_an_orphaned_one_its_pipeline`: D2 reverses the half of it that used an orphaned run.

**Commit**: `feat(pipeline): work out where an orphaned run resumes`

## Task 9 — The ways to continue a run (`run_resume.py`)

- [x] **9.1 Add the option types**
  - [x] `ResumeAction` (`resume`, `answer`, `accept`, `retry_flagged`) and a frozen `ResumeOption` with D1's six fields and a method that returns them as a dict
  - [x] `command` comes from `resume_command()`. For `answer` it holds `"<answer>"`; it never holds text from the run
- [x] **9.2 Add `resume_options(state, resume)`**, from one table for D2, where `resume` is the `ResumePoint | None` that `resolve_resume()` found
  - [x] `None` when there is no resume point; an empty list for a pause with `split_advised`
  - [x] A paused run uses `checkpoint_kind()`; a failed or orphaned one uses `unfinished_pause_kind()` for the step it resumes at
  - [x] `accept` only when the paused step's recorded type is `loop`
  - [x] A failed run with `failure_kind_of()` `cost_cap` and no unfinished pause gets the cost-cap description
- [x] **9.3 Test it** in `test_run_resume.py`
  - [x] For the `paused_run()` of every `CheckpointKind`: that kind, and the actions, arguments and descriptions of D2, in order. A test requires a table entry for each member
  - [x] `loop_exhausted` on a step that is not a loop: `resume` only
  - [x] `interactive_checkpoint`: `needs_terminal` is `true`. For every other option it is `false`
  - [x] An over-limit `not_converging` pause: an empty list
  - [x] An orphaned run that died answering an `agent_question`: that pause's options. One that died in a later step: a plain `resume`
  - [x] A failed run with a cost cap; a failed run with any other cause; a run halted by git after an earlier cost cap: a plain `resume`
  - [x] An orphaned run with no earlier pause: `resume`. A `stale` run: `None`
  - [x] A completed batch with open items: `retry_flagged`. With all items passed, or with two `each` steps: `None`
- Note: The option types, `resume_options()` and their tests are in `pipeline/resume_options.py` and `tests/pipeline/test_resume_options.py`, because `run_resume.py` would have grown well past 300 lines. The design names the module.

**Commit**: `feat(pipeline): work out the ways to continue a run`

## Task 10 — The outcome document (`sq runs wait --json`)

- [x] **10.1 Add the keys** (D1, D2, D4, D5)
  - [x] `kind`: `run`, from one constant
  - [x] `resume_options`: the options as dicts, or `null`. `run_outcome()` gets the required keyword `runs_dir` for the batch report, and `sq runs wait` passes the state manager's. It works them out with the liveness it was given
  - [x] `unfinished_pause`: the checkpoint object of the pause a failed or orphaned run still answers for, else `null`. `checkpoint_document()` builds both
    - Note: `unfinished_pause_document()` builds the second one; both go through `_pause_document()`.
  - [x] `untrusted_text`: D4's list of ten key paths, one constant
  - [x] `checkpoint.message`: the error text of the paused step's `failed_action()`, or `null`
  - [x] A `not_found` or `unreadable` outcome keeps its two keys
- [x] **10.2 Log the cause of a `null`**: `run_outcome()` gives `PIPELINE_CHANGED` and `DIRECTORY_GONE` the warning that Task 7.2 gives a pipeline that cannot be loaded. `resolve_resume()` gains no log call: it already warns about the other problems, and the listing must not warn about each unavailable run
- [x] **10.3 Test it** in `test_run_outcome.py`
  - [x] For every `CheckpointKind`, the document has the options `resume_options()` gives
  - [x] A run paused on a `BLOCKED:` line has its text in `checkpoint.message`, and `reason` is still `checkpoint`. A `parent_conflict` pause has `message` `null`
  - [x] An orphaned run that died answering a question: `checkpoint` is `null`, and `unfinished_pause` has the question and the reply. It is `null` when the run died in a later step
  - [x] A run whose pipeline file was deleted: `resume_options` is `null`, one warning, and the rest of the document as before. The same for a failed `--until` run whose step was removed from the file, and for a paused run whose directory was removed
  - [x] No option's `command` contains the question, reply or error text of the run
  - [x] Every path in `untrusted_text` names a key the document can have
- Note: The parts that the outcome document and the listing share are in a new `pipeline/run_document.py`, and the tests of Task 10 are in `tests/pipeline/test_run_document.py`; `test_run_outcome.py` only gets the `runs_dir` argument. The design names the module.
- Note: `unfinished_pause` is `null` when there is no resume point, because the step it belongs to is then not known.
- Note: `tests/pipeline/test_parent_conflict_e2e.py` still called `checkpoint_document()` as it was before Task 6; it now gets the definition.

**Commit**: `feat: report how to continue a run in sq runs wait --json`

## Task 11 — The listing (`sq runs list --json`)

- [x] **11.1 Add the keys to each entry**: `kind`, `resume_options`, `unfinished_pause` and `untrusted_text`, which here leaves out the two `failure` paths
  - [x] `RunSummary` carries the options and the unfinished pause, with defaults so that existing constructions still work
- [x] **11.2 Test it**
  - [x] An entry has the same `resume_options`, `checkpoint` and `unfinished_pause` as `sq runs wait --json` for the same run: paused, failed, orphaned, a completed batch, and a failed `--until` run whose step was removed from the file (`resume_options` `null`)
  - [x] The exact key set in `test_runs_command.py` gains these four
  - [x] `test_unavailable_has_one_entry_per_pipeline` still finds no warning
  - Note: targeted run of `tests/pipeline/test_run_listing.py`: passed.
- [x] **11.3 Load test** in `tests/load/test_run_outcome_latency.py`: with 100 runs in a temporary runs directory (paused, failed, orphaned and completed batches), `sq runs list --all --json` and `sq runs wait --json --timeout 0` through the test runner each finish within 2 seconds
  - [x] CI needs no change: it runs the whole suite. The time of the whole process, start-up included, is measured in Task 19.3

**Commit**: `feat: report how to continue each run in sq runs list --json`

## Task 12 — The end-of-run text (`src/squadron/cli/run_recovery.py`)

- [x] **12.1 Move out of `run.py`** the texts for a question, a parent conflict and a loop that is not converging, with the counts table and the document line. They read the run's saved state, not the in-memory result
- [x] **12.2 Add `print_recovery(state, runs_dir, unrecorded_directory) -> None`** (D3)
  - [x] It prints the question, reason, counts, document size and review file where the pause has them, then each option as `{description}: {command}`, one per line. The option lines go through `print_lines()` (`cli/run_views.py`), which never wraps
  - [x] A failed run with an unfinished pause also gets that pause's question or reason
  - [x] An empty list prints today's text about splitting the slice, and no command
  - [x] It works out the resume point with `resolve_resume()`, given a `DefinitionCache` on `load_run_definition()`, `BatchReport.load` and liveness `None`, since the run has ended. It takes the run's own pipeline, as `run_outcome()` does, and never the one `run()` has loaded: a matched paused run can belong to another checkout
  - [x] `null` options of a paused or failed run print an error on stderr. A completed run with nothing open prints nothing
- [x] **12.3 Test it** in `tests/cli/test_run_recovery.py`
  - [x] Move the end-of-run tests of `test_run.py` that go through `_display_result()` (recovery command, agent question, parent conflict, not converging) here. Each gets a saved state and the new labels, as the design's Technical Requirements list
  - [x] A completed batch with two `each` steps: no retry line
  - [x] Text from the run that looks like Rich markup is printed as it is
  - [x] A command longer than 80 columns, with the output not a terminal and at its default width: it is on one line
- Note: The pause above the options is read from the same objects as the JSON (`checkpoint`, `unfinished_pause`), so there is no second lookup in the saved state.
- Note: A failed run with an unfinished pause that has no question gets one line, `Step {step} paused earlier: {message or reason}`.
- Note: A completed run gives no error, as the task says; `resolve_resume()` already warns about two `each` steps and an unreadable report.

## Task 13 — `sq run` uses it

- [x] **13.1 Change `_finish_run()`** in `run.py`
  - [x] It loads the saved state and calls `print_recovery()` with the shell's directory, where `_display_recovery()` ran before
  - [x] A state that cannot be read (`FileNotFoundError` or `STATE_READ_ERRORS`) prints an error on stderr, and starts no pause command
  - [x] A result without a run id reads no state and prints no options
  - [x] The exit code still comes from the result's status
- [x] **13.2 Change the question on a matching paused run**: `run()` keeps today's rule through `paused_on_parent_conflict()` and `paused_not_converging()`, prints `print_recovery()` for those two and asks about a new run. Any other kind is asked as today
- [x] **13.3 Remove what is left over**: `_display_recovery`, `_command_line`, `_parent_conflict_text`, `_not_converging_text`, `_counts_table`, `_document_line`, `_held_pause_text`, `_parent_conflict`, `_not_converging` and `_agent_question`, and imports nothing uses. Move nothing else out of `run.py`
- [x] **13.4 Test it**
  - [x] The agreement test, in `test_run_recovery.py`: for every `CheckpointKind`, a failed run and a batch with flagged items, the commands `_finish_run()` prints are those of `run_outcome()`, in the same order
  - [x] A plain `sq run` that resumes a matching run of another checkout, whose pipeline of the same name differs: the commands printed are those of `run_outcome()`
  - [x] An unreadable state: an error on stderr and the exit code of the status, for paused and for failed
  - [x] A plain `sq run` at a terminal that matches a run paused as `parent_conflict` or `not_converging` prints the options and asks about a new run. For `agent_question` and `loop_exhausted` it asks to resume
  - [x] Tests that mock `StateManager` and reach `_finish_run()`, such as those in `test_run.py`, `test_run_pipeline.py` and `test_run_pause_hook.py`, give the result a saved state or no run id
  - [x] `grep -rn 'sq run --resume {' src/squadron --include='*.py'` finds only `resume_command.py`
  - Note: ran the grep; its one match is `src/squadron/pipeline/resume_command.py:12`.
- Note: The agreement test for a run of another checkout ends the resumed run failed while it still answers for its pause: only then do two pipelines of one name give different options.
- Note: `test_run_resume_path.py` had a fake loader that took a name; Task 6 changed the argument to the run, and the test now follows.

**Commit**: `feat: print every way to continue a run when it ends`

## Task 14 — Record whether a pause starts a command (D6)

- [x] **14.1 Share the lookup** in `pipeline/pause_hook.py`
  - [x] `pause_command_configured(cwd: str) -> bool` and `start_pause_command()` read the key through one function
  - [x] That function catches `OSError`, `UnicodeDecodeError` and `tomllib.TOMLDecodeError`, logs a warning and reports no command
- [x] **14.2 Save the flag** in `pipeline/state.py`
  - [x] `CheckpointState.has_pause_command: bool | None = None`. The schema version stays 5
  - [x] `observer()` and `record_step_completed()` take an optional check, a callable that returns `bool`. It is called only when a step pauses, and its answer goes into the `CheckpointState` of that same write. Without a check the pause is saved with `false`
  - [x] `RunStateRecorder` (`run_observer.py`) passes the check on
- [x] **14.3 Pass it through `run.py`**
  - [x] `_run_pipeline_sdk()` and `_run_pipeline()` take `pause_hook: bool = False`. `_run_pipeline()` gives the check to `observer()` only when it is `true`
  - [x] All five calls on the fresh, `--resume` and implicit-resume paths of `run()` pass the value they give `_finish_run()`. The item paths pass nothing
  - [x] `_finish_run()` starts the command only when `pause_hook` is on, the result is paused, and the saved state is paused with the flag `true`
- [x] **14.4 Add `has_pause_command`** to the checkpoint object, for `checkpoint` and `unfinished_pause`
- [x] **14.5 `tests/pipeline/test_pause_hook.py`**: `pause_command_configured()` set and unset. A broken config file and an unreadable one: a warning, `False`, and `start_pause_command()` starts nothing
- [x] **14.6 `tests/pipeline/test_state.py`**
  - [x] A recorded pause with a check that is `true`, one that is `false`, and none (`false`). The check is not called for a step that completes or fails
  - [x] A file without the key loads, and reads `None`
- [x] **14.7 A run that pauses, through `_run_pipeline()`**
  - [x] Every write of the state file is recorded. Each one with status `paused` has `has_pause_command` set
  - [x] The config file is broken when the step pauses: `false`, with a warning
- [x] **14.8 `tests/cli/test_run_pause_hook.py`**
  - [x] Its runs get a saved state with the flag set, and what it asserts stays
  - [x] The command does not exist: a warning, the flag stays `true`, and the state file is not written again
  - [x] A command configured after the pause was saved: not started, and the flag stays `false`
  - [x] `--no-pause-hook` with a command configured: `false`, and nothing starts
  - [x] A resumed run that pauses again: `true`, and the command starts
  - [x] An item retried with `--item` that pauses while a command is configured: `false` wherever a pause is recorded
- [x] **14.9 `test_run_outcome.py`**: the flag appears as `true`, `false`, and `null` for an older record
- Note: The broken-config test of 14.7 breaks the file when the pause is checked. A file broken earlier fails the run in the events lookup, before any pause; that is as before and not part of this slice.

**Commit**: `feat: record whether a pause starts the configured command`

## Task 15 — Record a run's project (D7)

- [x] **15.1 Add `checkout_root(directory: Path) -> Path | None`** to `review/git_utils.py`
  - [x] The resolved git root; the resolved directory itself outside a repository; `None` only when git cannot be run
  - [x] It shares one git call with `find_git_root()`, whose results do not change
- [x] **15.2 Record it**
  - [x] `RunState.project_root: str | None = None`, and a `project_root` argument of `init_run()`
  - [x] `_run_pipeline()` and `_handle_prompt_only_init()` pass the root of the current directory. When git cannot be run they record `None` and log a warning
  - [x] A resume keeps the recorded value
- [x] **15.3 Create `pipeline/run_project.py`** with `run_checkout_root(state, find_root=checkout_root) -> Path | None`: the recorded root, else the root of an existing recorded directory, else `None`
- [x] **15.4 Test it**
  - [x] `tests/review/test_git_utils.py`: a checkout, a subdirectory, a symlink to it, a separate worktree, a directory outside any repository, and git that cannot be run
  - [x] `tests/pipeline/test_run_project.py`: a recorded root wins, even when its directory is gone; an older record is looked up; a missing directory and a missing record give `None`
  - [x] Both ways of creating a run record the root, and a resume from another directory keeps it
  - [x] A file without the key loads, and reads `None`
- Note: The warning and the string to record are in `project_root_to_record()` in `run_project.py`, so both ways of creating a run share them.

**Commit**: `feat: record the checkout a run belongs to`

## Task 16 — `sq runs list --project DIR`

- [x] **16.1 Filter in `list_run_summaries()`**: `project_root: Path | None = None`
  - [x] Runs are filtered before any pipeline is loaded. The root of each older directory is looked up once per call
  - [x] Runs that cannot be placed are left out and counted in a new field of `RunListing`
- [x] **16.2 Add the option** to `sq runs list`
  - [x] A `DIR` that is not an existing directory is a usage error (exit 2). When git cannot be run to find its root, the command prints an error and exits 1
  - [x] Left-out runs give one line on stderr with their number
  - [x] It combines with `--all`, `--pipeline` and `--json`
- [x] **16.3 Add `project_root` to each entry**: the recorded value, `null` for an older record
- [x] **16.4 Test it** in `test_runs_command.py` and `test_run_listing.py`
  - [x] The checkout, a subdirectory and a symlink give the same runs. A separate worktree gives none of them, also when it lies inside the checkout
  - [x] An older record is found by its working directory. One whose directory is gone is left out and counted
  - [x] A run started outside any repository is found with that directory
  - [x] Runs of other projects load no pipeline
  - [x] Without `--project`, the same runs as before. The exact key set gains `project_root`
  - Note: targeted run of `tests/cli/test_runs_command.py` and `tests/pipeline/test_run_listing.py`: passed.

**Commit**: `feat: limit sq runs list to one project`

## Task 17 — `sq pipelines` as JSON (D9)

- [x] **17.1 One constant for the word `required`**, `REQUIRED_PARAM` in `pipeline/models.py`, used in `pipeline/classification.py`, `pipeline/executor.py`, `cli/commands/run.py` (three places) and `cli/commands/review_revise.py`
- [x] **17.2 Create `pipeline/pipeline_listing.py`** with `pipeline_document()`: it takes the name, description, source and params, and returns D9's object
  - [x] `params` keep the order of the file. A required one has `default` `null`
- [x] **17.3 Test it** in `tests/pipeline/test_pipeline_listing.py`: the order of the params, a required param, a default, and a pipeline without params
  - [x] `grep -rnE "(==|!=) \"required\"" src/squadron` finds nothing
  - Note: ran the grep; no match, exit 1.
- [x] **17.4 `list`**: `--json` prints the array sorted by name, and `--cwd DIR` takes project pipelines from `project_pipelines_dir(DIR)`, for the table too
- [x] **17.5 `show`**: `--json` prints one object, and `--cwd DIR` applies to the YAML and `--path` output too
  - [x] The name is resolved by `resolve_pipeline()`, as `show` does today; a path is not a name. A file that does not load prints an error that names it on stderr and exits 1, with nothing on stdout
  - [x] `--json` with `--path` is a usage error (exit 2)
- [x] **17.6 A `DIR` that is not an existing directory** is a usage error for both commands
- [x] **17.7 Test it** in `tests/cli/test_pipelines_command.py`
  - [x] `list --json --cwd` includes the project's pipelines with source `project`, and the same names as the table
  - [x] `show P4 --json`: name `p4`, source `built-in`, and `slice` the only required param
  - [x] A project pipeline that hides a built-in and is invalid YAML: exit 1, the file is named, stdout is empty
  - [x] `--cwd` with a missing directory: exit 2, for both. `--json --path`: exit 2
  - [x] The output without the new options is unchanged
  - Note: targeted run of `tests/cli/test_pipelines_command.py`: passed, including the existing list and show tests.

**Commit**: `feat: add JSON output and --cwd to sq pipelines`

## Task 18 — Documentation

- [x] **18.1 `docs/COMMANDS.md`**
  - [x] `runs wait`: each new key, the fields of an option, the four actions, what an empty list and `null` mean, `checkpoint.message` and `checkpoint.has_pause_command`. The closing sentence on when to resume points to `resume_options`
  - [x] `runs list`: the new keys and `--project`
  - [x] `pipelines list` and `pipelines show`: `--json` with its fields, and `--cwd`
- [x] **18.2 `docs/PIPELINES.md`**
  - [x] The table of markers gains `<directory unknown>`, `<directory gone>` and `<pipeline changed>`
  - [x] "Starting a command when a run pauses" names `checkpoint.has_pause_command` and says that a command configured after the pause is not started
  - [x] Sentences that quote the old end-of-run text match the new one
- [x] **18.3 `CHANGELOG.md`**, under `[Unreleased]`
  - [x] Added: the ways to continue a run in the JSON and at the end of a run; the project filter; the pipelines JSON and `--cwd`
  - [x] Fixed: a run's own project pipeline is found from any directory, so `max_rounds` is no longer `null` there, the listing no longer says `<pipeline unavailable>`, and a default `sq runs prune` keeps such finished runs. The message of a fresh run that loses its session names the run
- Note: `docs/AGENT-OVERVIEW.md` also points to `resume_options` and `has_pause_command`, since agents read that page first.

**Commit**: `docs: describe the new run and pipeline JSON`

## Task 19 — Validation

- [x] **19.1 Full checks**: `uv run ruff format --check`, `uv run ruff check`, `uv run pyright` and `uv run pytest` are clean, and `cf validate frontmatter` passes
  - Note: ran all five. Format, lint, types and frontmatter are clean; the full suite gave 13773 passed, 9 skipped, 4 deselected.
- [x] **19.2 Run the design's Verification Walkthrough**, steps 1 to 8, and replace the draft's expected output with the real output
  - [x] The design no longer calls the walkthrough a draft
  - [x] Step 8 removed the three demo runs and the scratch directory
  - Note: ran steps 1 to 8 as one script. Each gave the output in the design, `Removed 3 run(s).` included, and no `demo-481` run or scratch directory was left.
- [x] **19.3 Check the time limits**: `sq runs wait --json --timeout 0`, and `sq runs list --all --json` with at least 100 runs, each finish within 2 seconds. Record the figures in the design. The runs of the second one are copies of real ones under a temporary `HOME`, never the user's own directory
  - Note: timed three times each with copies of 100 real runs under a temporary `HOME`, on a busy machine: the listing took at most 1.09 seconds and `wait` 1.01. The design has the earlier figures.
- [x] **19.4 Read the design's Success Criteria** and confirm that each was met by the task that covers it. Note any difference in the design
  - Note: each criterion was compared with the walkthrough, the time limits and the tests that cover it. The differences are under Results in the design.
- [x] **19.5 Write the DEVLOG entry**: it lists each new key and its meaning, ready for the report to Amoeba
  - Note: the entry is in `DEVLOG.md` under 20261225 and describes each new key.

**Commit**: `docs: close slice 481 validation and walkthrough`
