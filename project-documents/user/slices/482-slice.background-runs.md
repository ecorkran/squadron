---
docType: slice-design
slice: background-runs
project: squadron
parent: user/architecture/480-slices.agent-facing-interface.md
dependencies:
- 480
- 481
interfaces:
- 483
- 484
dateCreated: 20261224
dateUpdated: 20261225
status: complete
turns: 34
promptTokens: 1662573
cachedTokens: 1464051
cacheWriteTokens: 198498
completionTokens: 44641
durationSeconds: 385.5
costUsd: 2.774105
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 2.7741051999999993
    completionTokens: 44641
---

# Slice Design: Background Runs

## Overview

A pipeline dies with the window or session that started it. This slice adds `sq run --background`, for a
new run and for a resume. It starts the run in a process of its own, waits until the run is recorded,
prints one JSON document and exits. The run goes on after the caller is gone.

## Value

- **The Project Manager** can start a build, close the window and look at it later.
- **Agents and scripts** get a receipt for a run that exists, or a failure whose cause they can read.
  Today they get formatted text and an exit code.
- **Architectural enablement.** 483 starts and resumes runs with this command. 484 starts reviews with
  the same process start.

## Technical Scope

### Included

- `sq run ... --background` and `sq run --resume <run id> ... --background`.
- `--new`, which starts a run although one of the same work is paused.
- The start document: a receipt or a failure with a kind.
- A log file per background run, named in the run record, `sq runs wait --json` and `sq runs list --json`,
  and removed with the run.
- The project run lock records which process holds it.
- `docs/COMMANDS.md`, `docs/PIPELINES.md`, `CHANGELOG.md`, and the lines of `docs/AGENT-OVERVIEW.md` that say how
  to start a run.

### Excluded

- MCP tools (483) and background reviews (484).
- `--item` and `--flagged` in the background (D8).
- Any change to what a plain `sq run` accepts, prints or returns, and to what it does about a paused run of the
  same work. The one exception is two resumes of a run at the same moment (D8).
- Windows. The option refuses there (D2).
- Queueing behind a locked checkout, and restarting a run after a reboot.

## Dependencies

### Prerequisites

- Slices 480 (its page) and 481. No new package.

### Interfaces Required

- From 481: `RunState.project_root`, `checkout_root()`, `run_checkout_root()`, which places an older run in a project,
  and `run_outcome()` with `resume_options`.
- `project_run_lock()` (`pipeline/run_lock.py`), `RunHeartbeat` and `StateManager.claim()`.
- `resolve_auth_strategy_for_profile()` (`providers/auth.py`).

## Architecture

### Component Structure

| Component | Responsibility |
|---|---|
| `cli/background/launcher.py` (new) | `start_worker()`: starts a worker for a command line, exchanges the messages of D3, stops it at the bound. Knows nothing about runs |
| `cli/background/messages.py` (new) | The messages of D3, one JSON object per line. Both sides use it |
| `cli/background/worker.py` (new) | The worker's entry point, run with `python -m`. Runs the same `sq` command line and gives it a `StartHook` (D3) |
| `cli/background/start_hook.py` (new) | `StartHook`, how a command finds it, and the decorator that reports a failure to it (D4) |
| `pipeline/start_failure_kind.py` (new) | `StartFailureKind`, outside `cli/` so that 483 can import it |
| `cli/background/start_failure.py` (new) | `StartFailure`, a `typer.Exit` that also carries a kind and a message |
| `cli/background/start.py` (new) | What is the same for every background command: the platform check, the message from the log of a failed start, printing the start document |
| `cli/commands/run_background.py` (new) | What is particular to `sq run`: the refused options, the run id, the record of a run to resume, the log, the contents of the start document. Calls `start.py` and `start_worker()`. Launcher only |
| `cli/commands/run_background_checks.py` (new) | What only the worker checks: a paused run of the same work (D5), credentials (D6), a pause that needs a terminal and the step of `--from` (D8) |
| `cli/commands/run.py` | The two options; calls `run_background.py` only when there is no hook; the exits in D4's second table raise `StartFailure`; `_run_pipeline_sdk()` and `_run_pipeline()` take the optional hook and call it |
| `cli/commands/run_directory.py`, `run_producer_only.py`, `run_item.py` | Their exits in D4's second table raise `StartFailure` |
| `pipeline/loader.py` | `PipelineInvalidError` (D4) |
| `pipeline/classification.py` | `StepClassification.run_profiles` (D6) |
| `pipeline/run_heartbeat.py` | `RunHeartbeat` passes `log_path` to the claim and awaits the claim in a thread |
| `pipeline/run_claim.py` (new) | `claim_lock(runs_dir, run_id)` (D8) and `RunLiveError`, a `RuntimeError` |
| `pipeline/run_log.py` (new) | `run_log_path(runs_dir, run_id)`, opening and locking a log, removing one, and removing those without a record (D9) |
| `pipeline/state.py` | `RunState.log_path`; `new_run_id()`, which `init_run()` still calls when it is given no id; `find_matching_run()` can be limited to a project; `has_record()`; `init_run()` and `claim()` take an optional `log_path` (D9); `claim()` checks and writes inside `claim_lock()`; the automatic prune removes the log |
| `pipeline/run_prune.py` | Removes the log with the state file and the reports |
| `pipeline/run_lock.py` | Writes the holder's process id into the lock file; `RunLockHeldError.holder_pid`; `GitMissingError`, a `GitEnvironmentError`, when `shutil.which("git")` finds nothing |
| `pipeline/run_holder.py` (new) | `Holder`: from the process id in the lock file, or from a run's owner (D7) |
| `pipeline/run_outcome.py`, `pipeline/run_listing.py` | The `log_path` key |

### Data Flow

```
caller ─> sq run ... --background            (launcher)
             │  new session, stdin from /dev/null, output to the log
             ├────────────> worker: the same command line
             │                 load pipeline, params, paused run, lock,
             │                 models, credentials, cf
             │ <── ready ───── every check passed, nothing recorded yet
             │ ─── go ───────>
             │                 record the run (new) or claim it (resume)
             │ <── started ───
             └─> receipt, exit 0                 worker runs the pipeline
```

A failed check sends `failed` with its kind instead of `ready`. So does a claim that is refused after `go`.

### State Management

- `RunState` gains the optional `log_path`. The schema version stays 5, as for 481's fields. Older files
  and runs that were never in the background read `null`.
- The log is `<runs directory>/<run id>.log`.

## Technical Decisions

### D1 — The worker runs the ordinary command and makes the checks
Status: decided

The worker runs the caller's own command line through the same `run()` as a plain `sq run`. The only
differences are that it knows its run id and log, reports its start or failure, and applies D5 and D6.

- **One set of checks.** The launcher does not repeat them. Checking in both would load everything twice
  and could give two answers. The architecture describes the command as checking and then starting a
  worker; what a caller sees is the same.
- **What `run_background.py` does first:** the platform, the options D8 refuses, the run id, that no record has
  the id of a new run, and the record of a run to be resumed: that it exists, names a directory, and is neither
  live nor stale. `run()` calls it before
  anything else, so every other check happens in the worker.
- **The worker starts no worker.** Its command line still has `--background`. When `run()` finds the hook in
  Click's context, it is the worker, and it goes past `run_background.py` to the ordinary run.
- **Arguments.** The worker module's first argument is a JSON object with the socket's descriptor, the run id
  and the log path. The rest is `sys.argv[1:]`, unchanged. The module takes its own argument off and hands the
  hook to `run()` in Click's context object. `sq` gets no hidden option, and no environment variable is used,
  since the pipeline's agents would inherit it.
- **Directory.** The worker starts where `sq` was called. A resume then moves to the directory the run
  recorded, as today. A record without one is refused with `directory_unknown`, as the architecture requires.
  The message asks for a plain `sq run --resume` from the project's directory, which works as today.
- **Interpreter.** `sys.executable -u -P -m squadron.cli.background.worker`. That is the `sq` that was
  called, not the one on `PATH`. `-P` keeps the project's own Python files from being imported, and `-u`
  keeps the log current.

### D2 — A process nothing of the caller's can close
Status: decided

- `start_new_session=True` gives the worker its own session and process group with no terminal, so closing
  the window or killing the caller's group does not reach it. When the launcher exits, the worker is no
  longer under any of the caller's processes.
- It holds none of the caller's files: input is `/dev/null`, output and errors go to the log. A caller that
  reads the launcher's output to its end therefore gets it at once.
- Launcher and worker talk over a socket pair. The worker marks its end as not inheritable at once and
  closes it after `started`, so no agent it starts holds it.
- **Platforms.** macOS and Linux. Elsewhere the option refuses with `unsupported_platform`, because
  `start_new_session` has no effect on Windows.
- **Known limit, documented.** A Linux system that ends every process of a login or a service together
  (systemd's `KillUserProcesses=yes`, a stopped container) ends the worker too. The run reads as orphaned
  and can be resumed.

### D3 — Nothing is recorded until the launcher says go
Status: decided

After its last check the worker sends `ready` and waits. It records the run only when it reads `go`. If the
launcher's end closes first, the worker ends with nothing recorded.

- This covers a bound that passes, and a launcher that is killed while it waits. Without it, a caller that
  gave up and tried again could get two runs.
- **The hook.** `StartHook` has `await ready()`, `started()`, `failed(failure)` and the run id and log path.
  `_run_pipeline()` calls `ready()` when the lock is held (if the pipeline needs it) and the model session is
  open, just before `init_run()` or the claim. What the record needs from git, `cf` or a config file is read before
  that. It calls `started()` as the first thing in the heartbeat's block, after the claim of a resume. After `started()` the hook reports nothing more.
  `ready()` waits off the event loop. Without a hook, as in a plain run, nothing is called.
- **A closed or failing socket** means the other side is gone. The launcher then stops what is left of the
  worker and reports `start_failed`. The worker ends if it has not read `go`; after `go` the run goes on.
- **The worker watches the socket from its start,** in a thread, its only reader. `ready()` waits for that thread. A `cf` call has no time
  limit, and with the launcher killed nothing else would end it. When the launcher's end closes before `go`, the thread
  kills the worker's process group, which holds what the worker started. Nothing is recorded yet, so nothing is lost.
- A prototype of the exchange worked on macOS, with the launcher killed before `go` too.

**The bound** is 20 seconds from the start of the worker to `ready`. Measured on the development
machine, from the call to the receipt, five starts each: 1.7 to 1.8 seconds for the walkthrough's `essay` pipeline,
which opens a Claude session before `ready`, and 1.9 to 2.2 seconds for a pipeline that also needs `cf`. When the bound passes, the launcher closes its end, sends SIGTERM to the
worker's group, and SIGKILL 5 seconds later if it is still there. Whenever the launcher stops a worker, it
waits on the process before it reports, since a process nobody waited on still looks alive. It then kills what is
left of the worker's group. After `go` only local files are left, the record
and for a new run the prune of old runs and logs, and
`started` has 5 seconds to arrive. A worker that said `failed` or closed its socket gets 1 second to end by itself
before SIGTERM, so that its exit code and log are complete. The longest case is 20 + 5 + 1 + 5 seconds and the
launcher's own start-up of about one: the command returns within 35 seconds. The MCP TypeScript SDK gives a call 60 by default
(`DEFAULT_REQUEST_TIMEOUT_MSEC`). The values are named constants in the launcher.

**After `go`.** If the worker dies or is stopped before `started` arrives, `run_background.py` reads the
record. If the worker owns it, the run exists: it and its log are kept, and the failure is
`start_unconfirmed` with the run id. The run reads as orphaned and is resumed as usual. A resumed run then
offers the options of its old pause again (481). If the worker does not own the record, nothing was started,
and the failure is handled like one before `go`.

### D4 — The start document
Status: decided

One JSON object on stdout, indented like the other `--json` output, always with these keys:

```json
{
  "kind": "run",
  "started": true,
  "run_id": "<run id>",
  "pipeline": "p6",
  "resumed": false,
  "working_directory": "<directory the run works in>",
  "log_path": "<runs directory>/<run id>.log",
  "pid": 4242,
  "failure": null
}
```

- On a failure, `started` is `false`, `pid` is `null` and `failure` holds `kind`, `message`, `holder` and
  `paused_run`. `run_id` and `log_path` are `null` for a run that was to be new, since this start made neither,
  except for `start_unconfirmed`. A failed resume has the run's id as it was given, and the path of its log when that file
  exists. `pipeline` and `working_directory` come from the record for a resume, and are `null` when it cannot be read.
  For a new run they are the name it would be recorded under, `null` if none was given, and the current directory.
  `resumed` says whether `--resume` was given.
- `holder` is `{"pid", "run_id"}` for `checkout_locked` and `run_live`, else `null` (D7).
- `paused_run` is the outcome document of the paused run for `paused_run_exists`, else `null` (D5).
- **Exit codes.** 0 for a receipt and 1 for every failure in the table, whatever the plain command uses for the
  same cause (2 for a locked checkout, 0 for nothing to resume). The plain command keeps its codes. Only an
  option or value that `sq` cannot parse has no document: it is a usage error as today, with exit 2, text on
  stderr and nothing on stdout.

| `failure.kind` | When |
|---|---|
| `unsupported_platform` | D2 |
| `run_not_found`, `run_unreadable` | The run to resume has no record, or one that cannot be read |
| `invalid_run_id` | The id given to `--run-id` or `--resume` fails `check_run_id()`, which runs before any path is built from it |
| `run_exists` | `--run-id` names a run that already exists, or one that is being started (D9) |
| `prompt_only_run` | The run to resume is driven by a session through `/sq:run`; no process claims it |
| `run_live` | The run to resume is being worked on or may be, or another resume claimed it first (D8) |
| `needs_terminal` | The run to resume can only be continued at a terminal (D8) |
| `nothing_to_resume` | Every step is done |
| `directory_missing`, `directory_unknown` | The directory the run recorded no longer exists; the run recorded none (D1) |
| `unknown_pipeline`, `invalid_pipeline` | No such pipeline; or it does not load or validate |
| `missing_parameter`, `invalid_parameter` | A required parameter is absent; a `--param`, a `--decision`, an option (D8) or a combination of options cannot be used |
| `classification_failed` | A model alias or review template is unknown |
| `missing_credential` | D6 |
| `paused_run_exists` | D5 |
| `checkout_locked` | D7 |
| `git_missing` | The pipeline needs the run lock, and there is no `git` on `PATH` |
| `git_failed` | The same, but `git` is there and failed or timed out. `message` has its error, for example that the directory is not a repository |
| `cf_missing`, `cf_failed` | The pipeline needs Context Forge, and it is not installed or refuses the project |
| `log_failed` | The log cannot be created or opened |
| `start_timeout`, `start_unconfirmed` | D3 |
| `start_failed` | Anything else. `message` is the last 20 lines of what the worker wrote. Ctrl-C in the launcher and a worker process that cannot be created have a message of their own |

**How a kind gets there.** Every place that prints an error and exits before the start, in `run.py` or in a
helper it calls, raises `StartFailure`. It is a `typer.Exit` with the same code, so a plain `sq run` prints and
exits as it does now. A decorator on `run()` passes it to the hook when there is one. The decorator also maps
`typer.BadParameter`, its new subclass and `PipelineInvalidError` by their exact type, never by `RuntimeError` or
`ValueError`. The errors from loading a new run's pipeline end a plain run with a traceback today, and still do.
`run()` tells the hook where they are raised, since an `OSError` could come from anywhere.

| Exit or exception | Kind |
|---|---|
| `load_pipeline()` and `_load_run_definition()`: `FileNotFoundError` | `unknown_pipeline` |
| The same: `ValidationError`, `YAMLError`, `OSError`, `UnicodeDecodeError`, a pipeline that changed shape. `validate_pipeline()` errors, raised as the new `PipelineInvalidError`, a `ValueError` | `invalid_pipeline` |
| `_resolve_target()`: a new subclass of `typer.BadParameter` | `missing_parameter` |
| Every other `typer.BadParameter` in `run()`; `check_item_flags()`, `_resume_params()`, and `_error_exit()` in `run_producer_only.py`; `--resume` with `--from`; `--verdict` without `--step-done` | `invalid_parameter` |
| `enter_run_directory()` | `directory_missing` |
| `_refuse_live_run()`, and `RunLiveError` from the claim | `run_live` |
| No step left to resume | `nothing_to_resume` |
| `ClassificationError` | `classification_failed` |
| `_take_run_lock()`: `RunLockHeldError`, `GitMissingError`, any other `GitEnvironmentError` | `checkout_locked`, `git_missing`, `git_failed` |
| `_check_cf()`: `ContextForgeNotAvailable`, `ContextForgeError` | `cf_missing`, `cf_failed` |
| `init_run()`: `FileExistsError` | `run_exists` |
| `OSError` from creating the runs directory, or from opening or locking the log | `log_failed` |

The checks of D5, D6 and D8 and those of `run_background.py` raise `StartFailure` with their kind directly.
Anything else is `start_failed`: the worker ends without `ready`, and the launcher reads the log.

### D5 — A paused run of the same work
Status: decided

Before a new background run takes the lock, it looks for a paused run with the same pipeline and the same
parameters, which is the rule the question at a terminal uses. It is refused with `paused_run_exists`.

- **Same project only.** Today's search covers every project, so slice 152 paused in one project would
  block slice 152 in another. The background form compares `project_root`. A separate worktree is a
  different project. An older run that cannot be placed counts as the same, since `--new` gets past it. When git cannot
  name the caller's own project, runs of every project count, for the same reason.
- **Ways forward.** `failure.paused_run` is the document `sq runs wait --json` prints for that run. It has
  `resume_options` and `checkpoint.has_pause_command`, so the caller also learns when to leave it alone. The
  message names the run and `--new`.
- `--new` works only with `--background` and not with `--resume`.
- Only paused runs are looked for. The lock covers a run that is still going, if it changes files.

### D6 — Credentials are checked before the start
Status: decided

The classification lists the steps that call a model. Its `profile` is empty for a review recipe and for a `fan_out`
list, and a review can run with another profile than its alias has. A new field, `run_profiles`, holds every profile a
step will run with, a recipe's members included. What `--explain` prints does not change. Before a background
start, each profile of a step the run will still execute is checked with the call `sq auth status`
uses. A missing one is `missing_credential`; the message names the step, the profile and the setup hint.

- An unattended run would otherwise write a design and only then find that its reviewer has no key.
- A profile that does not exist is `missing_credential` too, with the names there are.
- A recipe's verifier without its own key is refused even earlier, by the classification, and in a plain run too. A
  background start reports that as `missing_credential` when nothing else is wrong.
- A server on localhost needs no key. `sq auth status` and `sq doctor` now say so too.
- A step whose model is picked from a pool at run time is not checked.
- A Claude profile uses the session's own sign-in and has no credential to check, so it always passes. A run
  that is not signed in to Claude starts and then fails at its first step, and its outcome says so.
- A plain `sq run` does not get this check.

### D7 — Who holds the checkout
Status: decided

After taking the lock, the holder empties the lock file and writes its process id into it, so the file holds
one id at most. A refused worker reads the id and looks for a live run on this host with that owner.

- `holder.run_id` is `null` when the holder has not recorded its run yet, or is not a run: `sq review --max`
  takes the same lock.
- The lock itself still decides. An id is read only after the lock was refused. If its process is gone, it was
  left by an earlier holder and `holder` is `null`.
- If the id cannot be written, a warning is logged and the run goes on. If it cannot be read, `holder` is
  `null`.
- `run_live` fills `holder` from the run's own owner record.

### D8 — Resuming in the background
Status: decided

- `--instructions`, `--decision`, `--model`, `--max-cost` and `--io-dir` work as in a plain resume, and the
  pause command starts under the same rules (481).
- The receipt follows the claim. The claim writes the status, the new owner and `log_path` in one write, so
  whoever holds the receipt can no longer see the old pause.
- A failure before `go` leaves the record as it was, with its pause.
- **A stale run is refused** with `run_live`, because its process may still be working and nobody is watching
  this resume. `is_live()` does not count stale runs, so `run_background.py` calls `assess_liveness()` and
  refuses both. A plain `sq run --resume` still takes a stale run over, as today.
- **Two resumes at once.** The claim reads, checks and writes the record while it holds an exclusive lock on
  one file in the runs directory, `claim.flock`. Plain and background resumes both claim this way, so only the
  first gets the run. The other one gets `RunLiveError`, which the background form reports as `run_live`. The
  lock is held for one read and one write. A claim tries for up to 2 seconds, off the event loop, and then
  raises `RunLiveError` too. This changes a plain resume in that one race: where both could run before, the
  second now prints the error that a live run gives today and exits 1.
- **A pause that needs a terminal** is refused with `needs_terminal`: the run has at least one of its `resume_options`,
  and every one has `needs_terminal` set (481). Otherwise the run would only pause again. The message has the command to use
  at a terminal.
- **`--item` and `--flagged` are refused** with `invalid_parameter`. They run one item at a time, and between two
  items the record reads as finished, so `sq runs wait` would stop after the first. They stay foreground
  commands.
- The other forms that run nothing or drive a session are refused too: `--dry-run`, `--validate`,
  `--explain`, `--status`, `--prompt-only`, `--next` and `--step-done`. So are `--resume` with `--run-id` or
  `--new`, and neither a pipeline nor `--resume`.
- **Every other option is accepted**, for a new run and a resume, and means what it means to a plain `sq run`.
  That includes `--from`, `--until`, `--producer-only`, `--strict`, `--no-pause-hook` and `--verbose`, whose
  output goes to the log. The worker checks them before `ready`, in the order `run()` does today.
- **`--from` with a step that the pipeline does not have** is `invalid_parameter`. A plain run finds this out only
  after it is recorded, and leaves a failed run. That stays.

### D9 — The log
Status: decided

- One file per run. `init_run()` writes `log_path` together with the owner. A background resume appends to the
  log. A plain resume writes to its terminal and gives the claim no path, and then the claim keeps the one that
  is recorded.
- **While a new run starts,** `run_background.py` holds an exclusive lock on its log, through an open of its own
  that the worker does not inherit. The order is: check that the id has no record, open the log without emptying
  it, take the lock, check for a record again, and only then empty the log. A record or a held lock gives
  `run_exists`, and no worker is started. When the run is not recorded, `run_background.py` takes the message
  from the log and removes it, still holding the lock. After taking a lock it therefore checks that the file is the one
  now at that path, and opens it again if not.
- **A failed resume** leaves the log. It goes with the run.
- **A log without a record** is left only when the launcher is killed. The next start with that id uses it. Otherwise
  the next new run, of any pipeline, removes it once it is an hour old and nobody holds its lock.
- `sq runs prune` (`apply_prune()`) removes the log with the run. So does the automatic prune that keeps the last
  ten finished runs of a pipeline (`StateManager.prune()`). Both get the path from `run_log_path()` and never
  delete a path read from the record.

## Integration Points

### Provides to Other Slices

- **483:** the command, its start document and exit codes. The server sets the directory of the `sq` process
  to the project's. A completed batch's `retry_flagged` option (481) has no background form, so a resume tool
  leaves it to the shell.
- **484:** `start_worker()`, the worker, `start.py` and `StartFailure` work for any `sq` command. `sq review` supplies what
  `run_background.py` and the two hook calls supply here: its id, record, log and document. `kind` in the start
  document tells a review from a run. 484 adds its own failure kinds.
- **Amoeba:** `log_path` is one more key in both documents 481 extends. Its parsers of them set `extra="ignore"`
  (`upstream/squadron/run_outcome.py`, `run_list.py`), so nothing breaks.

### Consumes from Other Slices

- **481:** see Interfaces Required.
- **480:** the page's text on following a run and on what ends with its window changes to name
  `--background`. The page stays within its word limit.

## Success Criteria

### Functional Requirements

- A run started with `--background` finishes after its terminal is closed and every process under the caller
  is killed, unless the system itself ends all processes of the login or service (D2). Shown live and in a test.
- Each kind in D4's table comes back for its cause, and no worker process is left. Except for
  `start_unconfirmed`, a failed new start leaves no run record and no log, and a failed resume leaves the
  record unchanged.
- The run is recorded before the receipt is printed. After a background resume, `sq runs wait` never returns
  the old pause, without `--after`.
- A worker killed with SIGKILL reads as orphaned, and `sq run --resume <run id>` continues it, in the
  foreground or the background.
- `sq runs wait` needs no new argument for a background run.

### Technical Requirements

- A plain `sq run` prints the same text and exits with the same codes, except in the race of D8. What its
  existing tests assert changes only where they pin the exact keys of a listing entry or an outcome document.
  Mechanical updates, such as a changed signature, a patch target or the wording of an internal exception, are allowed.
- A caller that captures the launcher's output gets it when the launcher exits, not when the run ends.
- The command returns within 35 seconds in every case.
- Tests of the start use real processes, with a temporary `HOME`, a stand-in `cf` on `PATH`, and a local stub
  model server whose answer can be held back. No test calls a real model.
- `ruff format`, `ruff check`, `pyright` and the full test suite are clean. CI runs the process tests on
  Linux.
- `docs/COMMANDS.md` describes the options, the document, every kind, the log and the limit in D2.

### Integration Requirements

- 483 can start and resume with this command alone, and needs no text from the terminal.

### Verification Walkthrough

Run on macOS on 20261225; the output below is from that run, with the id `demo-482-48721`. Steps 2 to 4 make four
short haiku calls and need a Claude login and `jq`. Run from the squadron checkout, and keep the shell for all steps.
`sq runs wait` also prints a line on stderr when a run is not completed; it is left out here.

**1. Set up a scratch project.**

```bash
export SQ="$PWD/.venv/bin/sq"; demo=$(mktemp -d); id=demo-482-$$
mkdir -p "$demo/project-documents/user/pipelines" && cd "$demo" && git init -q .
cat > project-documents/user/pipelines/essay.yaml <<'EOF'
description: One model call that takes a few seconds
params:
  word: required
  model: haiku
steps:
  - dispatch:
      model: "{model}"
      prompt: "Write 600 words about {word}. Use no tools."
EOF
cat > project-documents/user/pipelines/pause-demo.yaml <<'EOF'
description: Pauses after one short model call
params:
  word: required
  model: haiku
steps:
  - loop:
      name: rounds
      max: 1
      until: review.pass
      on_exhaust: checkpoint
      steps:
        - dispatch:
            model: "{model}"
            prompt: "Reply with the word {word} and nothing else."
EOF
```

**2. Close the terminal and kill everything under it.** The script opens a terminal, starts the run in it,
and kills the terminal's processes as soon as the receipt is there.

```bash
python3 - $id <<'EOF'
import os, pty, signal, sys
shell, terminal = pty.fork()
if shell == 0:
    os.execvp("bash", ["bash", "-c", f"$SQ run essay rivers --run-id {sys.argv[1]} --background; sleep 60"])
seen = b""
while b"\n}" not in seen:
    seen += os.read(terminal, 4096)
os.killpg(shell, signal.SIGKILL); os.close(terminal); os.waitpid(shell, 0)
print(seen.decode())
EOF
$SQ runs wait $id --json --timeout 0 | jq -c '[.status, .liveness]'
$SQ runs wait $id --json | jq -c '[.status, .log_path]'
```

Output. The run is still live after its terminal is gone, and completes:

```
{
  "kind": "run",
  "started": true,
  "run_id": "demo-482-48721",
  "pipeline": "essay",
  "resumed": false,
  "working_directory": "/private/var/folders/…/T/tmp.wsXHpDJZid",
  "log_path": "/Users/manta/.config/squadron/runs/demo-482-48721.log",
  "pid": 48890,
  "failure": null
}

["running","live"]
["completed","/Users/manta/.config/squadron/runs/demo-482-48721.log"]
```

The log ends with the summary a plain `sq run` prints. It also has one line that `HEAD cannot be read`, because
the scratch repository has no commit.

**3. A pause, a refusal and a background resume.**

```bash
$SQ run pause-demo hello --run-id $id-p --background | jq .started
$SQ runs wait $id-p --json 2>/dev/null | jq -c '[.status, .checkpoint.kind]'
$SQ run pause-demo hello --background | jq -c '[.failure.kind, .failure.paused_run.run_id]'
$SQ run --resume $id-p --decision accept --background | jq -c '[.started, .resumed]'
$SQ runs wait $id-p --json | jq .status
```

Output. The last line is not the old pause, although `--after` was not given:

```
true
["paused","loop_exhausted"]
["paused_run_exists","demo-482-48721-p"]
[true,true]
"completed"
```

**4. A worker that is killed, and the clean-up.**

```bash
kill -9 $($SQ run essay lakes --run-id $id-k --background | jq .pid); sleep 1
$SQ runs wait $id-k --json --timeout 0 2>/dev/null | jq .liveness
$SQ run --resume $id-k --background | jq .started; $SQ runs wait $id-k --json | jq .status
$SQ runs prune $id $id-p $id-k --yes
cd - && rm -r "$demo"
```

Output, without the table that `prune` prints before its last line. The three logs are gone too:

```
"orphaned"
true
"completed"
Removed 3 run(s).
```

**5. Every failure kind, the bound and the lock's holder.** From the checkout. These tests use real processes and take
a few minutes:

```bash
uv run pytest tests/cli/background tests/cli/test_run_background*.py tests/load/test_background_start.py -q
```

Output: `195 passed`. `tests/cli/background/test_failures.py` has at least one case for every `StartFailureKind` and fails when
one is missing.

### Test Cases

- The worker's command line has `--background`: exactly one worker process is started.
- The launcher is killed before `go`, also while `cf` hangs: the worker ends, with no run record. The log that is left
  does not stop a new start with the same `--run-id`. A new run more than an hour later removes it.
- The launcher is interrupted with Ctrl-C while it waits: the worker is stopped, with no run record and no log.
- The worker ignores SIGTERM at the bound: it is killed, and the document says `start_timeout`.
- `go` was sent, the record was written and `started` does not arrive: `start_unconfirmed` with the run id. The
  record and log exist, and the run reads as orphaned and resumes. For a resume, it offers the old pause's options.
- `go` was sent and the worker dies before it writes the record: `start_failed`, with no record and no log.
- The worker is killed after `ready` and before `go`: `start_failed`, with no record and no log.
- The launcher is killed after `go`: the run goes on and `sq runs list` shows it.
- The runs directory is not writable: `log_failed`, and no worker is started.
- A worker that raises an exception before `ready`: `start_failed`, with the exception in `message`.
- `--run-id` of an existing run, with a log or without one: `run_exists`, no worker is started, and that run's
  record and log are untouched.
- `--resume ../x` while `../x.json` exists, and `--run-id ../x`: `invalid_run_id`. Nothing is read or created.
- The checkout is locked by a background run: `holder` has its process and run id. Locked by
  `sq review --max`: `run_id` is `null`.
- The lock file holds the id of an earlier holder that is gone, and the new holder has not written its own yet:
  `holder` is `null`. After it has written, the file holds only the new id.
- Two background starts of one mutating pipeline at the same time: one receipt, one `checkout_locked`.
- A second background resume right after the first: `run_live`.
- Two resumes of a run whose pipeline takes no lock, at the same moment, both in the background or one of them
  plain: one gets the run and the other is refused, in the background with `run_live`, plain with exit 1.
- `claim.flock` stays held for more than 2 seconds: a background resume gives `run_live`.
- A plain `sq run --resume` of a background run: `sq runs wait --json` still shows its `log_path`.
- A background resume of a record without a directory: `directory_unknown`. The plain resume works as today.
- A background resume of a run whose directory was deleted: `directory_missing`.
- A mutating pipeline with no `git` on `PATH`: `git_missing`. Outside a repository, or when git times out:
  `git_failed`.
- A background resume of a stale run: `run_live`, with its owner in `holder`.
- A background resume of a run paused as `interactive_checkpoint`: `needs_terminal`, and the record is unchanged.
- A failed resume of a paused run: the pause and its options are unchanged, and the log keeps what earlier
  starts wrote.
- The same work is paused, and the pipeline is given as a file path: `paused_run_exists`.
- The same work is paused in another project, or in a separate worktree: the start is not refused.
- The same work is paused and `--new` is given: a second run starts and the paused one is untouched.
- A plain `sq run` without a terminal over a paused run: starts a second run, as today.
- A missing key for a step that was already completed: a resume is not refused.
- A missing key for one member of a review recipe: `missing_credential`.
- `--from` with a step the pipeline does not have: `invalid_parameter`, and no record.
- A background resume of a `not_converging` pause over the size limit, which has no options: it is not refused.
- A background run that pauses with a pause command configured: the command starts.
- The caller's directory has a `json.py`: the worker is not affected.
- The eleventh finished run of a pipeline: the oldest one's log goes with its record.
- `--background` with each option D8 refuses: a document with `invalid_parameter`, exit 1.
- `--new` without `--background`, and `--background` with an unknown option: exit 2, nothing on stdout.
- `--producer-only` on a pipeline without a producer step, in the background: `invalid_parameter`.
- `--producer-only` with `--until` in the background: `invalid_parameter`.
- `--until` with a valid step in the background: the run stops after that step, as in the foreground.

## Risk Assessment

### Technical Risks

- Process handling differs between macOS and Linux, and a mistake shows up as a lost or doubled run.

### Mitigation Strategies

- D3 leaves one moment at which a run comes into being, and both sides agree on it. The tests kill each side
  before and after that moment, on macOS during development and on Linux in CI.

## Implementation Notes

### Development Approach

1. `log_path`, `new_run_id()`, the prunes, the claim, the lock holder and the project limit of `find_matching_run()`.
2. `StartFailure` in `run.py`, with the plain command's tests unchanged.
3. The launcher and the worker, tested with a small stand-in command: go, bound, kill on either side.
4. The hook calls in `run.py`, D6 and the pause that needs a terminal.
5. `run_background.py` and `--background`, first for a new run, then for a resume. Then D5 with `--new`.
6. The docs, the CHANGELOG and the walkthrough.

Relative effort: 3/5.

### Special Considerations

- `run.py` and `state.py` are far over the size limit. `run.py` gets only the options, the converted exits and the
  two hook calls. `state.py` gets one field, optional arguments and calls into `run_claim.py` and `run_log.py`.
- The log holds what `sq run` prints today. It is not a transcript, and nothing in squadron parses it except
  for the message of `start_failed`.
