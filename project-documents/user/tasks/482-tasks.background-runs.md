---
docType: tasks
slice: background-runs
project: squadron
lld: user/slices/482-slice.background-runs.md
dependencies:
- 480
- 481
projectState: 0.26.2 released; initiative 480 has its architecture, slice plan, all
  five designs and the tasks of slices 480 and 481; both are built before this slice
dateCreated: 20261225
dateUpdated: 20261225
status: complete
turns: 48
promptTokens: 2994583
cachedTokens: 2694342
cacheWriteTokens: 300209
completionTokens: 53044
durationSeconds: 426.7
costUsd: 4.001935
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.0019348
    completionTokens: 53044
---

# Tasks: Background Runs

## Context Summary

- `sq run --background` starts or resumes a run in a process of its own, prints one JSON document and exits. The run goes on after the caller is gone.
- The slice design (`lld` above) governs; a task that implements a decision cites it (D1–D9). Read that part first.
- Needs slices 480 (its page) and 481 built. Names taken from 481's task file: `run_outcome()` with `runs_dir` and `unrecorded_directory`, `resume_options()`, `ResumePoint`, `checkout_root()`, `run_checkout_root()`, `RunState.project_root`, and `paused_run()` in `tests/pipeline/pause_support.py`. Where the built code differs, use the built name.
- Order: the log, the record and the prunes (1–3), the claim (4), the lock holder (5), the project limit (6), failure kinds and the exits of `run.py` (7–8), test support (9), messages, launcher and worker (10–11), the hook calls (12), the worker's own checks (13), the command (14–17), paused work (18), load test (19), docs (20), validation (21).
- Until Task 15 no option starts a worker. Everything before it is tested through the hook, the worker module or the functions, and changes nothing a user sees, except the race of D8 and two JSON keys.
- **Decided here, with the design updated to match:**
  - `StepClassification` gains `run_profiles`. Its `profile` is empty for a review recipe and a `fan_out` list, and for a review it is not always the profile the review runs with. The check of D6 would have missed the reviewer it is meant for (D6).
  - A profile that does not exist is `missing_credential` too (D6).
  - Errors from loading a new run's pipeline are reported where they are raised. The decorator cannot tell an `OSError` of the pipeline file from any other (D4).
  - `--from` with a step the pipeline does not have is refused in the background. A plain run records a failed run for it, and keeps doing so (D8).
  - An empty `resume_options` list is not `needs_terminal`: every entry of an empty list has the flag set, so the check asks for at least one entry (D8).
  - When git cannot name the caller's project, paused runs of every project count (D5).
  - After locking a log, the launcher checks that the file is still the one at that path. Otherwise a start that is just cleaning up could remove the log of the next one (D9).
  - A failed resume leaves its log where it is. It goes with the run when that is pruned (D9).
  - The worker watches the socket from its first moment and ends itself and its children when the launcher goes away before `go`. A `cf` call has no time limit, so waiting until `ready()` to notice would leave the worker behind (D3).
  - A new run removes logs that have had no record for an hour, which only a killed launcher leaves (D9).
  - What a failure document has in `pipeline`, `resumed`, `working_directory` and `log_path` (D4).
  - New small modules: `start_hook.py`, `messages.py`, `run_background_checks.py`, `run_holder.py` (Component Structure). `run_background.py` is for the launcher only.
  - `docs/PIPELINES.md` is updated too: it describes the start by another program and what a prune removes.
- **What a killed start leaves:** before `go`, at most a log without a record. A start with the same id uses it, and otherwise a later new run removes it (D9). After `go`, a run that reads as orphaned, which `--resume` continues and `sq runs prune` removes.
- **Existing tests:** mechanical updates (a changed signature, a moved name, a patch target, a pinned set, count or text) are made in the task that makes the change, as the design's Technical Requirements allow. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- **Every task** ends with `uv run ruff format`, `uv run ruff check`, `uv run pyright` (zero errors) and the touched area's tests passing.
- Next: slice 483, MCP Server for Pipelines. It calls the command and reads `StartFailureKind`.

## Task 1 — The log file (`src/squadron/pipeline/run_log.py`)

- [x] **1.1 Create the module** (D9). It imports nothing from `state.py`, which will import it
  - [x] `run_log_path(runs_dir, run_id) -> Path`: `<runs_dir>/<run_id>.log`
  - [x] `locked_run_log(runs_dir, run_id)`, a context manager: opens the log for appending, without emptying it, takes an exclusive lock with `lock_exclusive_nowait()` (`core/file_lock.py`) and yields that handle, which holds the lock and is used only to empty the file. A held lock raises `RunLogHeldError`
  - [x] After it has the lock, it compares the inode of the open file with that of the path. When they differ or the path is gone, it closes the file and opens the path again
  - [x] `remove_run_log(runs_dir, run_id) -> None`: a missing file is fine; any other `OSError` propagates
  - [x] `remove_stray_logs(runs_dir, has_record)`: removes each `*.log` that was last changed more than an hour ago (a named constant) and has no record, while it holds that log's lock. A held lock is skipped, and an `OSError` is logged as a warning. `has_record` is a function, since the module cannot import `state.py`
- [x] **1.2 Test it** in `tests/pipeline/test_run_log.py`
  - [x] An existing log keeps its content when it is locked
  - [x] A second lock on the same id, from the same process and from another one, raises `RunLogHeldError`. After the first closes, it works
  - [x] The log is removed and created again between open and lock: the lock is on the new file
  - [x] A directory that is not writable raises `OSError`
  - [x] Stray logs: an old one without a record goes. A recent one, a locked one, one with a record and `claim.flock` stay

**Commit**: `feat(pipeline): add the log file of a run`

## Task 2 — The log and the id in the run record

- [x] **2.1 `pipeline/state.py`**
  - [x] `RunState.log_path: str | None = None`. The schema version stays 5
  - [x] `init_run()` takes `log_path: str | None = None` and writes it with the owner
  - [x] `new_run_id(pipeline_name) -> str`, taken out of `init_run()`, which calls it when it is given no id
  - [x] `StateManager.has_record(run_id) -> bool`: whether the state file exists, readable or not. `init_run()` uses it
- [x] **2.2 The JSON key**: `log_path` in `run_outcome()` and in each entry of `listing_document()`, `null` for a run that was never in the background
  - [x] A `not_found` or `unreadable` outcome keeps its two keys
- [x] **2.3 Test it**
  - [x] `test_state.py`: the path is saved in the first write; a file without the key loads and reads `None`; two calls of `new_run_id()` differ and pass `check_run_id()`; `has_record()` is true for a file that cannot be parsed
  - [x] `test_run_outcome.py` and `test_run_listing.py`: the key with a path and with `null`. The exact key set in `test_runs_command.py` gains `log_path`
  - Decided: the listing's key, with a path and with `null`, is tested in `test_runs_command.py`, through the JSON that `sq runs list` prints, not in `test_run_listing.py`

## Task 3 — Prunes remove the log (D9)

- [x] **3.1 `apply_prune()`** (`pipeline/run_prune.py`) adds `run_log_path()` of each candidate to the files it deletes, under the same rules as the reports
- [x] **3.2 `StateManager.prune()`** removes the log of each run it deletes. An `OSError` there is logged as a warning and does not stop the new run
- [x] **3.3 Neither reads the path from the record**. `init_run()` calls `remove_stray_logs()` with `has_record()` after its prune
- [x] **3.4 Test it** in `test_run_prune.py` and `test_state.py`
  - [x] A pruned run's log is gone, and another run's log is not. A run without a log is pruned as before
  - [x] The eleventh finished run of a pipeline: the oldest one's log goes with its record
  - [x] A record whose `log_path` names a file elsewhere: that file stays
  - [x] A log that cannot be deleted: `sq runs prune` counts the run as failed and exits 1; the automatic prune logs a warning
  - [x] A new run removes an old log without a record

**Commit**: `feat: record a run's log and remove it with the run`

## Task 4 — One claim at a time (D8)

- [x] **4.1 Create `pipeline/run_claim.py`**
  - [x] `RunLiveError(RuntimeError)`, with the run id and, when it is known, the owner
  - [x] Decided: `claim_lock()` also takes the run id, so that the error it raises can name the run
  - [x] `claim_lock(runs_dir)`, a context manager on `<runs_dir>/claim.flock`. It tries `lock_exclusive_nowait()` again until 2 seconds have passed, then raises `RunLiveError`. The time and the pause between tries are named constants
- [x] **4.2 `StateManager.claim()`**
  - [x] It reads, checks and writes inside `claim_lock()`, and raises `RunLiveError` for a live owner
  - [x] It takes `log_path: str | None = None`. A path is written in the same write; `None` keeps the one that is recorded
  - [x] Its docstring no longer says that two resumes can both succeed
- [x] **4.3 `RunHeartbeat`** takes `log_path: str | None = None`, passes it to the claim and awaits the claim in a thread
- [x] **4.4 `_run_pipeline_sdk()`** catches `RunLiveError`, prints the error that `_refuse_live_run()` prints and exits 1. One function builds that text for both. When only the lock was held, the text says that another resume is claiming the run
  - [x] This covers `--resume`, the question at a terminal and the item resumes, which print it and then report the item as not finished
- [x] **4.5 Test the claim** in `tests/pipeline/test_run_claim.py`, `test_state.py` and `test_run_heartbeat.py`
  - [x] Two processes claim one paused run at the same moment, twenty times over: one succeeds each time
  - [x] `claim.flock` is held: `RunLiveError` after 2 seconds, the record is unchanged, and an event loop that waits on the heartbeat still runs other tasks
  - [x] A claim with a path and one without, over a record that has one
  - [x] `sq runs list` and `sq runs prune` ignore `claim.flock`
- [x] **4.6 Test the plain resume** in `tests/cli/commands/test_run_resume_live.py`: the claim is refused, with an owner and without: exit 1, one error line, no traceback, and the record is not finalized
- Changed: one existing assertion in `test_state.py` expects `RunLiveError` and its new wording where it expected `RuntimeError` with "already running"

**Commit**: `fix: let only one of two simultaneous resumes take a run`

## Task 5 — Who holds the checkout (D7)

- [x] **5.1 `pipeline/run_lock.py`**
  - [x] After it has the lock, `project_run_lock()` empties the file and writes its process id, flushed. An `OSError` there is a warning, and the run goes on
  - [x] `RunLockHeldError` gets `holder_pid: int | None`, read from the file after the refusal. A file that cannot be read, or does not hold one positive number, gives `None`
  - [x] `GitMissingError(GitEnvironmentError)`, raised by `_git_dir()` when git gave no answer and `shutil.which("git")` finds nothing. The message stays as it is
- [x] **5.2 Create `pipeline/run_holder.py`**
  - [x] A frozen `Holder(pid, run_id: str | None)` with a method that returns it as a dict
  - [x] `lock_holder(holder_pid, state_manager) -> Holder | None`: `None` without an id, or when `process_alive()` says the process is gone. `run_id` is that of the `running` run on this host whose owner has the id, else `None`
  - [x] `run_holder(run_id, owner) -> Holder | None`, from the run's owner record. Decided: not from the whole state, because `RunLiveError` carries only these two
- [x] **5.3 Test the lock** in `test_run_lock.py`
  - [x] The file holds only the new id after a second holder. A longer id left by an earlier one does not show through
  - [x] The refused side gets the holder's id. An empty file, text and an unreadable file give `None`
  - [x] The write fails: a warning, and the lock is held
  - [x] No `git` on `PATH`: `GitMissingError`. Outside a repository, and with git that times out: `GitEnvironmentError` and not that subclass
- [x] **5.4 Test the holder** in `tests/pipeline/test_run_holder.py`: a run, a process without a run, an id whose process is gone, a run of another host with the same id

**Commit**: `feat(pipeline): record which process holds the run lock`

## Task 6 — A paused run of the same project (D5)

- [x] **6.1 `find_matching_run()`** takes `project_root: Path | None = None`. With a root, a run counts when `run_checkout_root()` gives that root or `None`. Without one, as today. `run_project.py` is imported inside the function, as `run_liveness.py` is in `claim()`
- [x] **6.2 Test it** in `test_state.py`
  - [x] The newest match is in another project and an older one is in this one: the older one is found
  - [x] A separate worktree does not match. A run that cannot be placed does
  - [x] Without a root, the existing tests pass unchanged

**Commit**: `feat(pipeline): limit the search for a paused run to one project`

## Task 7 — Failure kinds and the hook

- [x] **7.1 `pipeline/start_failure_kind.py`**: `StartFailureKind`, a `StrEnum` with every kind of D4's first table
- [x] **7.2 `cli/background/start_failure.py`**: `StartFailure(typer.Exit)` with `kind`, `message`, the exit code, and optional `holder` and `paused_run` dicts
- [x] **7.3 `cli/background/start_hook.py`** (D3)
  - [x] `StartHook` with `run_id`, `log_path`, `async ready()`, `started()` and `failed(failure)`. It is built on a small protocol defined here: `send(message)`, `wait_for_go() -> bool` and `close()`. Task 10's worker and a test's fake implement it
  - [x] `ready()` sends `ready` and awaits `wait_for_go()` in a thread. The hook never reads the socket. `False` means that the other side is gone, and `ready()` raises `StartFailure` with `start_failed`
  - [x] `started()` sends and closes. After that, and after a first `failed()`, every call of `failed()` does nothing: a run that has started reports through its record
  - [x] A send to a side that is gone is not an error. After `go` the run goes on
  - [x] `current_start_hook() -> StartHook | None` reads Click's context object; `None` without a context
  - [x] `reports_start_failure`, a decorator for a command that keeps its signature: it gives the hook a `StartFailure`, or the kind of an exception whose exact type is in the small mapping it is given, and raises the same exception again. Without a hook it changes nothing. `run()` passes three types and no others: `typer.BadParameter`, and Task 8's `MissingTargetError` and `PipelineInvalidError`
  - [x] `report_start_failure(kind, exc)` for a place that lets its own exception through
- [x] **7.4 Test it** in `tests/cli/background/test_start_hook.py`, with a fake for the other side
  - [x] Only the first failure is sent, and none after `started()`
  - [x] The other side is gone before `go`, and after it
  - [x] A decorated Typer command keeps its options, help, usage errors and exit codes, with a hook and without
  - [x] A plain `typer.Exit`, a `RuntimeError`, a `ValueError` and an `OSError` are not reported
- Decided: `messages.py` (10.1) is written here, because the hook sends its messages. Its tests stay in Task 10.
- Decided: `printed_failure()` in `start_failure.py` prints the error and builds the exit, so that no exit words its message twice.

## Task 8 — The exits before the start raise `StartFailure` (D4)

- [x] **8.1 `run.py`**: `run()` gets the decorator, and each exit in D4's second table first prints what it prints today, to the same stream, and then raises `StartFailure` with today's exit code. This holds for 8.2 to 8.4 too
  - [x] `_load_run_definition()`, `_check_cf()`, `_refuse_live_run()` with `run_holder()`, Task 4.4's exit, `_resume_params()`, the classification exit and "Nothing to resume" (exit 0)
  - [x] `_take_run_lock()`: `checkout_locked` with `lock_holder()`, `git_missing`, `git_failed`. A `RunLockError` of any other type stays a plain exit
  - [x] The two option checks of `run()` that a background start can reach: `--resume` with `--from`, and `--verdict` without `--step-done`
  - [x] `_resolve_target()` raises `MissingTargetError`, a subclass of `typer.BadParameter`, with the same message
- [x] **8.2 A pipeline that is not valid**: `PipelineInvalidError(ValueError)` in `pipeline/loader.py`, raised by `_run_pipeline()` and `_run_pipeline_sdk()` in place of `ValueError`
  - [x] The new-run path of `run()` raises `StartFailure` for it and for `FileExistsError`. Any other `ValueError` stays a plain exit
- [x] **8.3 A new run's pipeline that does not load**: `FileNotFoundError` raises `StartFailure`. For `ValidationError`, `YAMLError`, `OSError` and `UnicodeDecodeError`, `run()` calls `report_start_failure()` and lets the exception through, as today
- [x] **8.4 The helpers**: `enter_run_directory()`, `_error_exit()` in `run_producer_only.py`, and `check_item_flags()` in `run_item.py`
- [x] **8.5 Test it** in `tests/cli/commands/test_run_start_failures.py`
  - [x] One case for each row of D4's second table that this task converts, with a fake hook: the kind, and the exit code, stdout and stderr of the plain command, which are those from before this task
  - [x] The holder is filled for a locked checkout and for a live run
  - [x] The existing tests of `sq run` pass with what they assert unchanged
- Decided: four more exits that a background start can reach get their kind: `run_not_found` and `run_unreadable` on the resume path, `invalid_run_id`, and `--resume` with `--run-id`.
- Decided: the holder of a locked checkout is looked up only with a hook. The lookup reads every run record and warns of unreadable ones, which a plain command never did here.
- Checked: the plain-command cases of `test_run_start_failures.py` also pass on the code from before this task.

**Commit**: `refactor(cli): give every failure before a run starts a kind`

## Task 9 — Test support: real processes without a real model

- [x] **9.1 Create `tests/cli/background/support.py`** and its fixtures in `tests/cli/background/conftest.py`
  - [x] A stub model server on localhost, in a thread of the test. It answers `chat/completions` as `providers/openai/agent.py` reads it, a stream of server-sent events, and can hold an answer back until the test releases it. It counts its requests
  - [x] A temporary `HOME` with a profile for that server in `providers.toml` and an alias in `models.toml`. An address on localhost needs no key
  - [x] A stand-in `cf` first on `PATH`, which answers `cf get --json`, and can be told to fail or to hang. The fixture sets `PATH` itself, because CI's `hermetic` job has no `cf`
  - [x] It builds on the autouse `hermetic_environment` fixture in `tests/conftest.py`, which pins `HOME` and `COLUMNS` and removes keys, `CLAUDECODE` and `FORCE_COLOR`. The processes inherit that
  - [x] Scratch projects with small pipelines: one model call; one that takes the run lock; one that pauses; one that needs `cf`. A git repository where the lock needs one
  - [x] `run_sq(*arguments)` runs the `sq` beside `sys.executable` as a process, with a time limit, and returns its output and exit code. Not with `python -c`: that puts the current directory on the import path
  - [x] A cleanup that kills every worker the test started, so a failing test leaves none
  - [x] One smoke test: a plain `sq run` of the one-call pipeline completes with one request to the server; with the answer held back it reads `running` and `live`
  - Decided: the fixtures are in `tests/cli/conftest.py`, because the `test_run_background*.py` files in `tests/cli/` use them too

**Commit**: `test: add real-process support for background runs`

## Task 10 — Messages, and the worker (`cli/background/`)

- [x] **10.1 `messages.py`**: both sides send and receive one JSON object per line over the socket
  - [x] The messages are `ready`, `go`, `started` and `failed`, the last with `kind`, `message`, `holder` and `paused_run`. Their names are one enum
  - [x] Receiving takes an optional deadline and joins partial reads, since `paused_run` can be larger than one. A closed socket, a line that is not a known message and a passed deadline are three different results
- [x] **10.2 `worker.py`**, run with `python -m` (D1)
  - [x] Its first argument is a JSON object with the descriptor, the run id and the log path. It marks the descriptor as not inheritable before anything else
  - [x] Next, before it imports the `sq` app, it starts a daemon thread, the only reader of the socket (D3). On `go` the thread sets the event that `wait_for_go()` waits on, and stops: the launcher sends nothing after `go`. When the socket closes or brings anything else first, it kills the worker's own process group with SIGKILL, so that a `cf` or a model session that hangs ends too
  - [x] It takes that argument off `sys.argv` and calls the `sq` app with the rest, `prog_name` `sq` and the `StartHook` as Click's `obj`
- [x] **10.3 Test the messages** in `test_messages.py`: a large message in pieces, two messages in one read, each of the three results
- [x] **10.4 Test the worker** in `test_worker.py`, started as a process in a session of its own, as the launcher does, with a socket of the test
  - [x] `run nosuch`: `failed` with `unknown_pipeline`, and the worker ends
  - [x] A command that ends without the hook, such as `--version`: the socket closes without a message
  - [x] A `json.py` in the current directory that raises when it is imported: the worker is not affected
- Decided: `squadron/cli/__init__.py` no longer imports the `sq` app, which nothing used. Otherwise the app would load before the worker watches its socket.

## Task 11 — The launcher (`cli/background/launcher.py`)

- [x] **11.1 `start_worker(arguments, run_id, log_file)`** starts the worker and returns a result: started with the process id, a failure with its payload, the bound passed, or the worker is gone. It also says whether `go` was sent. It knows nothing about runs
  - [x] The command line is `sys.executable -u -P -m squadron.cli.background.worker` with the JSON argument, then `arguments`. One function builds it, so that a test can put a stand-in there
  - [x] `start_new_session=True`, input from `/dev/null`, output and errors to `log_file`, and only the worker's end of the socket pair passed on (D2)
  - [x] The three times of D3 are named constants: 20 seconds to `ready`, 5 to `started`, 5 from SIGTERM to SIGKILL
- [x] **11.2 Stopping a worker** (D3): close the socket, SIGTERM to its group, wait, SIGKILL after the bound. It always waits on the process, then sends SIGKILL to what is left of the group. `ProcessLookupError` and, on macOS, `PermissionError` mean that nothing is left
  - [x] Every way out except a receipt stops the worker, a `KeyboardInterrupt` included, which is then raised again
- [x] **11.3 Test it** in `test_launcher.py` with stand-in scripts, with the constants shortened where a test waits for one
  - [x] A receipt: the id is that of a process in a session of its own, without a terminal and with input from `/dev/null`
  - [x] The caller's end of the output closes when the caller exits, while the worker still runs
  - [x] No `ready`; `ready` and no `started`; the worker ends before each; a line that is not a message: the result, and no process of the group is left, a child of the worker included
  - [x] A worker that ignores SIGTERM is killed
  - [x] A process that the stand-in starts after `started` does not hold the socket
- Decided: a worker that said `failed` or closed its socket gets 1 second to end before SIGTERM. The socket closes a moment before the process ends, and a SIGTERM in between replaced its exit code. The longest case is then about 32 seconds, and D3 says so.
- Decided: Ctrl-C raises `StartInterruptedError`, a `KeyboardInterrupt` that says whether `go` was sent and which process it was. Task 15.3 needs both.

**Commit**: `feat(cli): start a worker that outlives its caller`

## Task 12 — `sq run` calls the hook (D3)

- [x] **12.1 Pass the hook** from `run()` through `_run_pipeline_sdk()` to `_run_pipeline()`, an optional argument on both, on the paths of a new run and of `--resume`. The question at a terminal and the item paths pass nothing
- [x] **12.2 In `_run_pipeline()`**
  - [x] A new run takes the hook's run id and log path for `init_run()`; a resume gives the log path to `RunHeartbeat`
  - [x] `ready()` is awaited once, directly before `init_run()` or the claim. Everything that reads git, `cf` or a config file for the record comes before it, such as `record_first_head()` and the project root of 481. After `go` only local files are left: the record, and for a new run the prune that `init_run()` ends with
  - [x] `started()` is the first statement in the body of `async with heartbeat:`. The claim of a resume runs when that block is entered, so a refused claim is reported and never follows a receipt
- [x] **12.3 Test it with a fake hook** in `tests/cli/commands/test_run_start_hook.py`
  - [x] The order for a new run and for a resume: no record, or the old one, at `ready()`; the new record, with owner and log path, at `started()`
  - [x] The run lock is held at `ready()` when the pipeline needs it
  - [x] The other side is gone at `ready()`: exit 1, no record, and a paused run is unchanged
  - [x] `init_run()` finds the id taken after `go`: `run_exists`. A refused claim after `go`: `run_live`
- [x] **12.4 Test it with the real worker** in `test_worker.py`, driven by a socket of the test
  - [x] The socket is closed instead of `go`, and while `cf` hangs: the worker ends, `cf` too, and there is no record
  - [x] It is closed right after `go`: the run is recorded and completes

**Commit**: `feat(cli): report the start of a run to a launcher`

## Task 13 — The worker's own checks: credentials (D6) and a pause that needs a terminal (D8)

- [x] **13.1 `StepClassification.run_profiles: tuple[str, ...] = ()`** (`pipeline/classification.py`): the profiles the step will run with. `profile` and what `--explain` prints do not change
  - [x] A review: what `resolve_review_profile()` gives for the step's explicit profile, the alias and the template, as in `_alias_model()` of the review action. A review recipe: the profile of every member alias
  - [x] A `fan_out` list: the profile of every alias in it. A pool: nothing
  - [x] A dispatch: the alias's profile. When that is not Claude and the run names a `profile`, that one, as `_agent_profile_name()` does
  - [x] A summary or a compact: the alias's profile
- [x] **13.2 Create `cli/commands/run_background_checks.py`** for what only the worker checks
  - [x] `check_credentials(classification, definition, from_step)`: for each step from `from_step` on, or from the first, `get_profile()` for each profile name, then `is_valid()` on what `resolve_auth_strategy_for_profile()` gives for that profile. The first that is not valid raises `missing_credential`, and the message names the step, the profile and the setup hint. A name that does not exist (`KeyError` from `get_profile()`) and an unknown auth type (`ProviderAuthError`) are `missing_credential` with that error's text
  - [x] `check_from_step(definition, from_step)`: a name that is not a top-level step raises `invalid_parameter` with the names there are
- [x] **13.3 Call both in `_run_pipeline_sdk()`** after the classification, only with a hook
- [x] **13.4 Test the profiles** in `test_classification.py`: an alias, a recipe with members of two providers, a list, a pool, a review with an explicit profile, one with a template's, and a `profile` parameter on a dispatch
- [x] **13.5 Test the checks** in `tests/cli/commands/test_run_background_checks.py`
  - [x] No key for a dispatch, for a review recipe's verifier, and for a step inside a loop
  - [x] A missing key for a step that was already completed: the resume is not refused
  - [x] A Claude profile, a pool and a server on localhost pass
  - [x] The same pipeline without a hook starts, as today. So does a plain run with an unknown `--from`, which fails as today
  - Decided: a recipe verifier without its own key is refused by the classification itself, before this check and in a plain run too. That refusal is now a `MissingCredentialError`, so a background start reports `missing_credential` with the plain command's text, which names the key variable
  - Decided: `resolve_auth_strategy_for_profile()` now passes the profile's URL. Without it a server on localhost counted as not signed in, also in `sq auth status` and `sq doctor`
  - Decided: a review step has no `profile` key of its own, so its explicit profile is always the run's
- [x] **13.6 `check_terminal_not_needed(state, step_name)`** in `run_background_checks.py`: `needs_terminal` when the run's `resume_options()` has at least one entry and every entry has `needs_terminal` set. The message has the command of the first one
- [x] **13.7 Call it in `run()`** on the `--resume` path when the step to resume at is known, only with a hook
- [x] **13.8 Test it** with 481's `paused_run()`: every `CheckpointKind`; only `interactive_checkpoint` is refused, and its record is unchanged. A `not_converging` pause over the size limit, which has an empty list, is not refused. Without a hook nothing is

**Commit**: `feat(cli): check credentials and pauses before a background start`

## Task 14 — What every background command shares (`cli/background/start.py`)

- [x] **14.1 The platform check**: `unsupported_platform` unless macOS or Linux, from one constant (D2)
- [x] **14.2 The message of a failed start**: the last 20 lines of the log from a given offset, so a resume does not quote an earlier start. When the worker wrote nothing, a sentence with its exit code
- [x] **14.3 Printing the start document**: one function that takes the command's own keys and prints one JSON object, indented by 2, on stdout and nothing else there. It adds `started`, `pid` and `failure` and raises the exit, 0 or 1 (D4)
- [x] **14.4 Test it** in `tests/cli/background/test_start.py`: another platform; an offset, fewer than 20 lines, more, none, and bytes that are not UTF-8; the keys and exit codes of a receipt and of a failure

## Task 15 — `sq run --background` for a new run (`cli/commands/run_background.py`)

- [x] **15.1 The checks before a worker is started** (D1, D8), in this order. Each raises `StartFailure`, and the module turns it into the document
  1. [x] The platform
  2. [x] The options D8 refuses, from one table, and no pipeline: `invalid_parameter`, naming the option. `--resume` is in the table until Task 17
  3. [x] The id of `--run-id` with `check_run_id()`, before a path is built from it: `invalid_run_id`
  4. [x] The runs directory can be created: `log_failed`
- [x] **15.2 The log** (D9). A new run gets `new_run_id()` when it was given no id
  - [x] No record has the id, lock the log, no record has the id still, empty the log. A record or a held lock is `run_exists`. An `OSError` is `log_failed`. The launcher keeps the lock until it exits
  - [x] The lock has a handle of its own, which the worker never gets. `start_worker()` gets a second open of the same path, for appending
- [x] **15.3 The start**: `start_worker()` with `sys.argv[1:]` unchanged, then the document
  - [x] When `go` was sent and there is no receipt, read the record. If its owner is the worker on this host, the failure is `start_unconfirmed` with the run id and the log, and both files stay
  - [x] Any other failure removes the log, after the message was read from it and while the lock is held. A `KeyboardInterrupt` follows the same two rules
  - [x] The keys of a failure are those D4 lists: `run_id` and `log_path` are `null`, except for `start_unconfirmed`
  - Decided: Ctrl-C and a worker process that cannot be created also print a document, `start_failed` with exit 1. The lock on the log ends just before the document is printed, so that a caller whose output is closed cannot be mistaken for a log that cannot be written
- [x] **15.4 The option in `run()`**: `--background`. It asks for the hook first. With the option and no hook it calls `run_background.py`, before any other check, and never comes back. With a hook it goes on as an ordinary run
- [x] **15.5 Test it** in `tests/cli/test_run_background.py`. In all but the first, `start_worker()` is replaced by one that fails the test
  - [x] With real processes: a receipt with every key of D4; the record exists with the same id, directory, log and process; the run completes, and its output is in the log. After the launcher has exited and while the run goes on, its log can be locked. `sq runs wait <id> --json` needs no new argument
  - [x] Each refused option, one by one: `invalid_parameter`, exit 1. An unknown option and `--max-cost 0`: exit 2, nothing on stdout
  - [x] `--run-id ../x`: `invalid_run_id`, and nothing is read or created
  - [x] An existing run id, with a log and without one: `run_exists`, and that run's record and log are untouched. The same while another start holds the log
  - [x] A runs directory that is not writable: `log_failed`

**Commit**: `feat: start a pipeline in the background with sq run --background`

## Task 16 — Background starts with real processes

- [x] **16.1 Test a new run** in `tests/cli/test_run_background.py`
  - [x] The caller and its whole process group are killed after the receipt, with a pseudo-terminal that is closed: the run completes
  - [x] Exactly one worker process, though its command line has `--background`
  - [x] A caller that captures the output gets it while the model's answer is still held back
  - [x] `cf` hangs: the launcher is killed with SIGKILL, and the worker and its `cf` end without a record. The log that is left does not stop a new start with the same id
  - [x] `cf` hangs: Ctrl-C ends the launcher, with no worker, record or log left
  - [x] Two starts of a pipeline that takes the lock, at the same moment: one receipt, one `checkout_locked` with the other's process. A third start after the receipt gets its process and its run id
  - [x] The lock is held by a process that is no run, as with `sq review --max`: `run_id` is `null` in `holder`
  - [x] `--until` with a valid step stops there. `--producer-only` on a pipeline without a producer step, and with `--until`: `invalid_parameter`
  - [x] `--from` with a step the pipeline does not have: `invalid_parameter`, and no record
  - [x] A run that pauses with a pause command configured: the command starts
- [x] **16.2 Every kind has a case**: a table from each `StartFailureKind` to how it is caused. Each case checks the document, exit 1, that no worker is left and, except for `start_unconfirmed`, that a new start leaves no record and no log. A test requires a case for each member. The kinds of a resume and `paused_run_exists` are left out, by name, until Tasks 17 and 18 add them
  - [x] `start_timeout`, `start_unconfirmed` and a worker that dies after `ready` or after `go` use a stand-in worker, with `sys.argv` set and the constants shortened
  - [x] An exception before `ready`: `start_failed`, with the exception in `message`
  - Decided: the tests of 16.1 are in `tests/cli/test_run_background_processes.py` and the table is in `tests/cli/background/test_failures.py`, to keep the files small

**Commit**: `test: cover background starts with real processes`

## Task 17 — Resuming in the background

- [x] **17.1 The checks** in `run_background.py`: `--resume` leaves the table of refused options, and `--resume` with `--run-id` joins it
  - [x] The id with `check_run_id()`: `invalid_run_id`
  - [x] Its record: `run_not_found`; `run_unreadable`; `prompt_only_run`; `run_live` with the holder for a run that `assess_liveness()` calls live or stale; `directory_unknown`, with the plain command to use in the project's directory
- [x] **17.2 The log and the document**: a resume appends to the log and takes no lock. A failed one leaves the log, and its document has the keys D4 gives a resume
- [x] **17.3 Test the checks** in `tests/cli/test_run_background_resume.py`, with `start_worker()` replaced by one that fails the test
  - [x] `--resume ../x` while `../x.json` exists: `invalid_run_id`, and nothing is read. `--resume` with `--run-id`: `invalid_parameter`
  - [x] A record that is missing, unreadable, prompt-only, live, stale, or without a directory. The plain resume of the last one works as today
- [x] **17.4 Test it with real processes**, in the same file
  - [x] A paused run with `--decision accept`, one with `--instructions`, one with `--model`, and a failed one: the receipt has `resumed` `true` and the run's own directory, also from another directory
  - [x] After the receipt, `sq runs wait <id> --json` without `--after` never returns the old pause
  - [x] The log has what both starts wrote, and a plain resume keeps `log_path`
  - [x] A run killed with SIGKILL reads as orphaned, and is resumed in the foreground and in the background
  - [x] A second resume right after the first: `run_live`. Two at the same moment on a pipeline without a lock, both in the background or one of them plain: one gets the run. The other is refused, with `run_live` or with exit 1
  - [x] `claim.flock` is held for more than 2 seconds: `run_live`
  - [x] The recorded directory was deleted: `directory_missing`. Every step is done: `nothing_to_resume`, exit 1
  - [x] Every failed resume leaves the record as it was, byte for byte, and what earlier starts wrote is still in the log. The message does not quote it
  - [x] `start_unconfirmed` for a resume, with a stand-in worker: the run reads as orphaned and offers the options of its old pause
  - [x] A resumed run that pauses again with a pause command configured: the command starts
  - [x] The kinds of a resume join Task 16.2's table
  - Decided: the cases of the table are in `failure_cases.py` and `resume_failure_cases.py` in `tests/cli/background/`; `test_failures.py` runs both
  - Decided: the message for a stale run also names the plain resume, which takes it over
  - Found: `--resume --model` does not reach a step whose model is `"{model}"`, in a plain resume too. Filed as #429; the test here uses a step that names no model
  - Close-out: the case of a paused run with `--model` was missing, and two receipts were not checked for the run's directory. Both are tested now

**Commit**: `feat: resume a run in the background`

## Task 18 — A paused run of the same work (D5)

- [x] **18.1 `check_no_paused_run()`** in `run_background_checks.py`: it calls `find_matching_run()` with the recorded name, `_run_record_identity(pipeline)[0]` as the question at a terminal does, which `run()` passes in, and with `checkout_root()` of the current directory. A match raises `paused_run_exists`. `paused_run` is the `run_outcome()` document of that run. The message names the run and `--new`
  - [x] When `checkout_root()` gives `None`, runs of every project count
- [x] **18.2 The option `--new`** in `run()`. Without `--background` it is a usage error, exit 2. With `--resume` it is `invalid_parameter`
- [x] **18.3 Call the check in `run()`** for a new run, only with a hook and without `--new`. It goes after the parameters are complete (`apply_until()`) and before `if sys.stdin.isatty():`, not inside it: a worker has no terminal. That is also before the lock
- [x] **18.4 Test it** in `test_run_background.py`
  - [x] `failure.paused_run` equals what `sq runs wait --json` prints for that run, also with a question longer than 64 KB. The case joins Task 16.2's table, which now has every kind and leaves out none
  - [x] A pipeline given as a file path with a paused run: `paused_run_exists`
  - [x] The check comes before the lock: a paused run and a locked checkout give `paused_run_exists`
  - [x] Paused in another project, in a separate worktree, or with another parameter: the start is not refused
  - [x] `--new`: a second run starts, and the paused one is untouched
  - [x] A plain `sq run` without a terminal over a paused run starts a second one, as today
  - [x] `--new` alone: exit 2, nothing on stdout
- Decided: the tests are in `tests/cli/test_run_background_paused.py`, to keep the files small.

**Commit**: `feat: refuse a background start over a paused run of the same work`

## Task 19 — Load test

- [x] **19.1 The time to a failure** in `tests/load/test_background_start.py`, with the real constants (D3)
  - [x] `sq run --background` with a `cf` that hangs: `start_timeout` within 35 seconds
  - [x] `start_worker()` with a stand-in that sends no `ready` and ignores SIGTERM: it returns within 35 seconds, and the process is gone
  - [x] The same with a stand-in that sends `ready` just before the bound, never sends `started` and ignores SIGTERM
- [x] **19.2 CI needs no change**. The `test` job in `.github/workflows/ci.yml` runs these tests on Linux. The `hermetic` job runs them too, through `scripts/test-hostile-env`. Task 21.1 runs that script
- Decided: `scratch_project()` in `tests/cli/background/support.py` makes the project, so that the load test can use it too.

**Commit**: `test: hold background starts to their time limit`

## Task 20 — Documentation

- [x] **20.1 `docs/COMMANDS.md`**: a section `## run --background` above `## runs list`
  - [x] The two options, what can be combined and what is refused; the document with every key; exit codes; every kind with its cause; the log; that it works on macOS and Linux; and the limit in D2
  - [x] `log_path` in the tables of `runs list` and `runs wait`; `runs prune` removes logs. The text on `--after` says that a background resume does not need it
  - [x] A test compares the kinds in the section with `StartFailureKind`
- [x] **20.2 `docs/PIPELINES.md`**: "Launching from another program" names `--background` and links to the section; what a prune removes; "Run lock" says that the file holds the process id
- [x] **20.3 `docs/AGENT-OVERVIEW.md`**: how to start and resume a run that outlives its session, in "Following a run", and the limit on runs that end with their window now names `--background`. The page keeps its word limit, and its examples parse (480's tests)
- [x] **20.4 `CHANGELOG.md`**, under `[Unreleased]`
  - [x] Added: `sq run --background` and `--new`; `log_path` in both JSON documents
  - [x] Fixed: of two resumes of one run at the same moment, only one gets it
- Decided: the help text of `sq runs wait --after` changes with its row in COMMANDS.md. The overview page was at its word limit, so other lines of it were shortened. The CHANGELOG also names the localhost change of Task 13.

**Commit**: `docs: describe background runs`

## Task 21 — Validation

- [x] **21.1 Full checks**: `uv run ruff format --check`, `uv run ruff check`, `uv run pyright` and `uv run pytest` are clean, `cf validate frontmatter` passes, and so does `scripts/test-hostile-env`
- [x] **21.2 Run the design's Verification Walkthrough**, steps 1 to 5, and replace the draft's expected output with the real output
  - [x] The design no longer calls the walkthrough a draft
  - [x] The demo runs and the scratch directory are removed
- [x] **21.3 Measure the time to a receipt** for step 2's pipeline, which opens a Claude session before `ready`, and for a pipeline that needs `cf`. Record both in D3 beside the bound
- [x] **21.4 Read the design's Success Criteria** and confirm that each was met by the task that covers it. Note any difference in the design
- [x] **21.5 Write the DEVLOG entry**: it names `log_path` in both documents, for the report to Amoeba that the slice plan asks for after 481 and 482
- Result: the full suite 14,151 passed, `scripts/test-hostile-env` 14,120 passed, `cf validate frontmatter` found nothing. Receipt times, five starts each: 1.7 to 1.8 s with a Claude session, 1.9 to 2.2 s with `cf` too.
- Decided: every success criterion holds as the design states it, so the design has no difference to note. The Linux run of the process tests comes with CI, after the push in Phase 7.

**Commit**: `docs: close slice 482 validation and walkthrough`
