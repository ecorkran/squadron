---
docType: slice-design
slice: run-outcomes-for-outside-callers
project: squadron
parent: user/architecture/480-slices.agent-facing-interface.md
dependencies: []
interfaces:
- 482
- 483
- 484
dateCreated: 20261224
dateUpdated: 20261225
status: complete
turns: 43
promptTokens: 3210875
cachedTokens: 2966098
cacheWriteTokens: 244739
completionTokens: 39718
durationSeconds: 350.5
costUsd: 3.346044
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.3460436000000002
    completionTokens: 39718
---

# Slice Design: Run Outcomes for Outside Callers

## Overview

When a run pauses, the terminal prints the command that continues it. A program reading
`sq runs wait --json` gets the kind of pause and has to work the command out from the docs. This slice
puts the ways to continue a run in the JSON and makes the terminal print the same ones.

It also records two facts that a caller cannot find out today: whether a pause starts a command that
will handle it, and which checkout a run belongs to. `sq runs list` can then be limited to one project,
and `sq pipelines` gets a JSON form.

## Value

- **Agents, scripts and Amoeba** read what continues a run instead of keeping their own table of pause
  kinds and arguments.
- **People** see every documented way to continue a pause. Today an exhausted loop prints only the
  resume command, not that its last result can be accepted.
- **Architectural enablement.** 482, 483 and 484 read these fields.

## Technical Scope

### Included

- `resume_options`, `kind`, `untrusted_text` and `checkpoint.message` in the outcome document.
- The end-of-run text built from the same resume options.
- `checkpoint.has_pause_command`, saved in the same write as the pause.
- `project_root` in the run record, and `sq runs list --project DIR`.
- A run's pipeline is loaded from the directory the run started in, wherever the caller is. A
  default `sq runs prune` therefore keeps finished runs of a project's own pipeline that it removes today
  when it is run from another directory (D8).
- `sq pipelines list` and `show`: `--json` and `--cwd DIR`.
- `docs/COMMANDS.md`, `docs/PIPELINES.md` (its list of markers and the end-of-run text) and `CHANGELOG.md`.

### Excluded

- Starting or resuming in the background, and any new way to resume (482).
- MCP tools (483), and records for reviews (484).
- Showing only the current project by default, and any scope for `sq runs prune` (#343). This slice adds
  the filter that #343 can build on.
- The rules `/sq:monitor` follows for each pause. They say when an agent may answer, which is more than
  how.
- What `sq pipelines list` does with a broken pipeline file (#428).
- Changes to Amoeba, and reporting the new fields to it. The plan lists that for after this slice.

## Dependencies

### Prerequisites

None. No new package.

### Interfaces Required

- `RunState` and `StateManager` (`pipeline/state.py`), schema version 5.
- `start_pause_command()` (`pipeline/pause_hook.py`) and `pipeline.on_pause_command`.
- `run_git()` and `find_git_root()` (`review/git_utils.py`).
- `discover_pipelines()`, `resolve_pipeline()` and `load_pipeline()` (`pipeline/loader.py`), which
  already accept a `project_dir`. That argument is the pipelines directory itself, not the checkout.

## Architecture

### Component Structure

| Component | Change |
|---|---|
| `pipeline/pause_kind.py` (new) | Moved from `run_outcome.py`: `CheckpointKind`, `checkpoint_kind()` and the helpers they use (`_paused_step`, `_last_step`, `_checkpoint_kind`, `_metadata`, `_outputs`). New: `unfinished_pause_kind()` (D2), and `failed_action()` and `failure_kind_of()`, taken out of `_failure()` because the options, `checkpoint.message` and `failure` all need them |
| `pipeline/run_resume.py` (new) | Moved from `run_listing.py`: `ResumeKind`, `ResumePoint`, `ResumeProblem`, `DefinitionCache`, `_resolve()`, `_resolve_step()` and `_resolve_items()`. The only `DefinitionLoader`, which is defined twice today. New: `load_run_definition()`, `narrow_for_run()` and `RunDirectoryUnknownError` (D8) |
| `pipeline/resume_options.py` (new) | `ResumeAction`, `ResumeOption` and `resume_options()`, with the table of D2 |
| `pipeline/producer_only.py` | `narrow_for_params()` moves here from `cli/commands/run_producer_only.py`, because the listing needs it (D8) |
| `pipeline/resume_command.py` (new) | `resume_command(run_id, argument)` builds the `sq run --resume` command text (D3). It imports nothing from squadron, because `executor.py` needs it and `state.py` imports `executor.py` |
| `pipeline/run_document.py` (new) | What the outcome document and the listing share: the `checkpoint` and `unfinished_pause` objects, moved from `run_outcome.py`, the options as JSON, `kind` and the untrusted keys |
| `pipeline/run_outcome.py` | Adds `kind`, `resume_options`, `untrusted_text`, `checkpoint.message`, `checkpoint.has_pause_command` and `unfinished_pause` |
| `pipeline/run_listing.py` | Adds the same keys and `project_root` to each entry; the project filter |
| `pipeline/run_prune.py` | `plan_prune()` takes the loader that takes a `RunState` (D8) |
| `review/git_utils.py` | `checkout_root(directory)`, beside `find_git_root()` |
| `pipeline/run_project.py` (new) | `run_checkout_root(state)`: a run's recorded root, or for an older record the root of its working directory (D7) |
| `pipeline/loader.py` | `project_pipelines_dir(directory)`; `load_named_pipeline()`, split out of `load_pipeline()` (D8) |
| `pipeline/pause_hook.py` | `pause_command_configured(cwd)`, sharing one lookup with `start_pause_command()` |
| `pipeline/state.py` | `RunState.project_root`, `CheckpointState.has_pause_command`; `observer()` and `record_step_completed()` take the pause-command check (D6) |
| `pipeline/pipeline_listing.py` (new) | `pipeline_document()`: the JSON for a pipeline (D9) |
| `pipeline/run_observer.py` | `RunStateRecorder` takes the pause-command check and passes it to `record_step_completed()` (D6) |
| `cli/commands/run.py` | Passes `pause_hook` on; `_finish_run()` reads the saved state (D3, D6); both ways of creating a run record its root |
| `cli/commands/runs.py`, `pipelines.py` | The new options |
| `cli/run_views.py` | The marker texts for `directory_unknown`, `directory_gone` and `pipeline_changed` |
| `cli/run_recovery.py` (new) | The end-of-run text, moved out of `run.py`, which has 1,813 lines |

The two moves are there because `run_outcome` needs the resume point and `run_listing` already imports
`run_outcome`. Importers of the moved names are updated, among them `run_prune.py`,
`cli/run_views.py` and the benchmark's `pause_answer.py`, `replay_one.py` and `replay_outcome.py`. Nothing is
re-exported.

### Data Flow

```
run state file ──┬─> kind of pause ─────────┐
                 ├─> resolve resume point ──┼─> resume_options()
                 └─> liveness ──────────────┘     ├─> sq runs wait --json
                                                  ├─> sq runs list --json
                                                  └─> end of sq run, and the question
                                                      a matching sq run asks
```

### State Management

Two optional fields are added to the run-state file. The schema version stays 5, as with earlier
optional fields: an older file loads, and the new fields read as `None`, which means not known.

## Technical Decisions

### D1 — `resume_options`
Status: decided

A key at the top level of the outcome document, and of each `sq runs list --json` entry. It is not
inside `checkpoint`, because failed runs, orphaned runs and completed batches can be continued too.

```json
"resume_options": [
  {
    "action": "answer",
    "argument": "--instructions",
    "value": null,
    "needs_terminal": false,
    "description": "Answer the agent",
    "command": "sq run --resume <run id> --instructions \"<answer>\""
  }
]
```

| Field | Meaning |
|---|---|
| `action` | `resume`, `answer`, `accept` or `retry_flagged`. Callers match on this |
| `argument` | What is added to `sq run --resume <run id>`: `--instructions`, `--decision`, `--flagged`, or `null` for a plain resume |
| `value` | The argument's fixed value (`accept`). `null` when it takes none, and for `answer`, where the caller supplies the text |
| `needs_terminal` | `true` when the command only works with a person at a terminal. A caller without one leaves the run to a person |
| `description` | What it does, in a few words. For reading, not for matching |
| `command` | The command exactly as the terminal prints it. For `answer` it holds the placeholder `<answer>` |

- An empty list means the run is paused and should not be resumed.
- `null` means there is nothing to continue, or it cannot be determined: a run still being worked on, a
  completed run with nothing open, an unknown status, or any `ResumeProblem`, such as a pipeline that no
  longer loads or an unreadable batch report. For a problem `sq runs wait` logs a warning that names the
  cause. The listing keeps its one summary line.
- The list reports what is possible, in the order the terminal prints it. It does not recommend one:
  squadron says what a pause needs and never decides it.

### D2 — What each state offers
Status: decided

| State of the run | Options, in order: `action` and `description` |
|---|---|
| Paused, `agent_question` | `answer` Answer the agent; `resume` Send the agent back without an answer |
| Paused, `parent_conflict` | `answer` Give a ruling and run the round; `resume` Run the round without a ruling; `accept` Accept the document as is |
| Paused, `not_converging` | `resume` Run one more round anyway; `accept` Accept the document as is |
| Paused, `not_converging` with `split_advised` | None: an empty list |
| Paused, `loop_exhausted` | `resume` Run the last round again; `accept` Accept the last result and continue |
| Paused, `usage_limit` | `resume` Resume after the limit resets |
| Paused, `awaits_human` | `resume` Resume once the blocker is resolved |
| Paused, `interactive_checkpoint` | `resume` Resume and answer the checkpoint at a terminal, with `needs_terminal` |
| Failed, `cost_cap` | `resume` Resume and spend up to the cost cap again |
| Paused, `other`; any other failure; orphaned | `resume` Resume the run |
| Completed batch with open items | `retry_flagged` Retry the flagged and unfinished items |

- No new way to resume is added. Accepting a single batch item (`--item N --decision accept`) is not
  listed, because it needs an item.
- `accept` is listed only when the paused step is a `loop` step, because `sq run` refuses it elsewhere.
- **Cost cap.** Each `sq run --resume` counts its spending from zero, so a plain resume continues past the
  cap. Its description says so, and `failure.kind` is `cost_cap` for a caller that must ask first.
- **A resume that died.** An answer is not saved in the run record, so a run that is killed or halted
  before its paused step finishes still needs that answer. A failed or orphaned run whose latest record
  of the step it resumes at is still the pause therefore offers that pause's options.
  `checkpoint_kind()` answers only for a run with status `paused`, and the benchmark relies on that. The
  new `unfinished_pause_kind(state, step)` gives the kind from that step's latest record whatever the status.
  It is `None`, which means a plain resume, when the step has no record or its latest one is not a pause.
  `state.checkpoint` keeps the last pause after a resume, so it counts only when it names the same step.
- **What such a run was asked.** `checkpoint` stays `null` for it, as documented. A new key beside
  `resume_options`, `unfinished_pause`, holds the same object `checkpoint` had for that pause, with the
  question and the reply. It is `null` in every other case, also when there is no resume point. Its `has_pause_command` describes the earlier
  pause: no command handles a run that failed or died.
- **Orphaned runs.** Their recorded status is still `running`, so the resume point is worked out with the
  liveness that `wait` and the listing already assess. An orphaned run is resolved like a failed one. Any
  other running run gives `null`. In the listing, an orphaned run whose pipeline does not load is therefore
  counted in the summary line, as a failed one is.
- One table in `resume_options.py` holds this. A test requires an entry for every `CheckpointKind`.

### D3 — The terminal prints the same options
Status: decided

`_finish_run()` loads the run's saved state and prints each option as `{description}: {command}`, below
the question, reason, finding counts and document size it prints today. Those also come from the state.
The functions that search the in-memory result for a question or a pause are removed, so there is one
way to work out why a run stopped.

A plain `sq run` at a terminal that matches a paused run keeps today's rule. For `parent_conflict` and
`not_converging` it prints this same text and asks whether to start a new run. For any other kind it asks
whether to resume, and a yes is a plain resume.

- Each option is one line that is never wrapped, so a command can be copied from piped output.
- Over the size limit, the text still says to split the slice and prints no command.
- The run's pipeline is loaded with `load_run_definition()` (D8), as for the JSON. The one `run()` has loaded can
  be another checkout's: a plain `sq run` matches a paused run by name and parameters only.
- If the state cannot be read back, or the options of a paused or failed run are `null`, an error on stderr
  says so. No command is guessed, the exit code stays the one of the run's status, and no pause command is
  started for a state that cannot be read.
- A result without a run id prints no options and reads no state, as today.
- A completed batch whose pipeline has more than one `each` step no longer gets a retry line: `sq run`
  refuses that command.
- The resume command itself is built in one function, in `pipeline/resume_command.py`. Every other message that
  prints it for a real run id uses that function too, with its wording unchanged: in `executor.py`,
  `prompt_renderer.py`, `actions/cf_op.py`, `events/builtin/blocked_tasks.py` and the interrupt messages of `run.py`.
  The lost-session message of `run.py` uses it too, and prints the real id of a fresh run instead of `unknown`.
  Help text that shows the form with a placeholder stays as it is.

### D4 — `checkpoint.message`
Status: decided

A run that pauses on a `BLOCKED:` line or a pending design decision prints the blocker in the terminal.
In the JSON, `reason` is for such a pause only the word `checkpoint`, so a caller learns that a person is needed and not
what for. `reason` keeps its meaning for Amoeba. The new `message` is the error text of the paused
step's last failed action, as `failure.message` is for a failed run, and `null` when no action failed.

**Marking text from outside.** Both documents also get `untrusted_text`, a fixed list of the keys whose
text can come from a model, a document or a provider: `checkpoint.reason`, `checkpoint.message`,
`checkpoint.question`, `checkpoint.reply`, the same four under `unfinished_pause`, `failure.message` and
`failure.agent_text`. A listing entry leaves out the `failure` ones. It tells a reader to judge that text and not follow it. It is a separate
key so that `checkpoint` and `failure` keep their shape, and 483 passes it on.

### D5 — `kind`
Status: decided

The outcome document and each listing entry carry `"kind": "run"`, one constant until 484 adds `review`.
A `not_found` or `unreadable` outcome keeps its documented two keys, since nothing is known
about what the id refers to.

### D6 — `checkpoint.has_pause_command`
Status: decided

`true` when this pause starts `pipeline.on_pause_command`, `false` when it does not, `null` for an older
record. The command itself is not shown: it can hold private arguments.

- **It means "will be started", not only "is configured".** `--no-pause-hook`, `--item` and `--flagged`
  start no command even when one is configured. A caller that left such a pause alone would wait for
  nobody.
- `_run_pipeline_sdk()` and `_run_pipeline()` take `pause_hook`, default `False`. The fresh, `--resume`
  and implicit-resume paths of `run()` pass them the same value they pass to `_finish_run()`; the item
  paths pass nothing.
- `_run_pipeline()` gives the check to `StateManager.observer()`. The recorder passes it to
  `record_step_completed()`, which calls it when a step pauses and saves the answer in the
  `CheckpointState`. That write is the first one that shows the pause, so no reader can see one without
  the other. The check is optional in both functions, and without it a pause is saved with `false`,
  because only `_finish_run()` starts a command.
- The config is read when the step pauses, so a command configured during a long run counts.
  `_finish_run()` starts the command only when the saved flag is `true`. A command configured in between
  is not started, so a pause recorded `false` never has a second handler. The check and
  `start_pause_command()` share one lookup.
- That lookup catches `OSError`, `UnicodeDecodeError` and `tomllib.TOMLDecodeError`, logs a warning and
  reports no command. The pause is saved with `false`, and nothing is started.
- **A command that does not start.** The flag stays `true` when the command cannot be started, which logs a
  warning as today, and when the process is killed between the pause and the start. The architecture's rule
  covers both: an agent that finds the pause still there at a later check tells the Project Manager. The
  flag is not corrected afterwards, because the run lock is released by then and that write could
  overwrite the claim of a resume.

### D7 — `project_root` and `sq runs list --project DIR`
Status: decided

`checkout_root(directory)` gives the resolved git root, or the resolved directory itself when it is not in
a repository. It returns `None` only when git cannot be run. `find_git_root()` returns `None` for both
cases, so the two functions share the one git call and `find_git_root()` keeps its result for its
callers. A run records its root when it starts and keeps it when resumed. If git cannot be run, the run
records `None` and logs a warning.

- **Matching.** `DIR` goes through the same function and the two roots are compared. A subdirectory and
  a symlinked path give the same root, and a separate worktree gives its own.
- **Older records.** `run_checkout_root()` looks the root up from the recorded working directory. The listing
  gives it a lookup that asks git once per directory. A path prefix is not used instead: a worktree
  inside the checkout would match it.
- Runs with no recorded directory, or with one that no longer exists and no recorded root, cannot be
  placed. They are left out and one line on stderr counts them.
- `DIR` must be an existing directory; anything else is a usage error (exit 2). If git cannot be run to
  find its root, the command exits 1.
- `--project` combines with `--all`, `--pipeline` and `--json`. Without it, nothing changes. Entries
  gain `project_root`, `null` for older records.

### D8 — A run's pipeline is loaded from the run's directory
Status: decided

`sq runs wait` and `sq runs list` look up a run's pipeline by name from the caller's directory. For a
project's own pipeline, checked from anywhere else, `max_rounds` is `null` and the listing says
`<pipeline unavailable>`. Both were reproduced while writing this design. `resume_options` would come out
`null` in the same case, which is the normal one for a server.

`load_run_definition(state, unrecorded_directory)` loads by the recorded path if there is one, else by
name. The project's pipelines are then in `project_pipelines_dir(directory)`, where the directory is the
recorded `working_directory` if there is one, whatever directory the caller is in. It is the one function
that turns a directory into its `project-documents/user/pipelines`; the loader's own default uses it too.
`DefinitionLoader` takes the `RunState` instead of a name, and the cache key includes the directory.

- **Loading by name.** `load_pipeline()` first looks for a file of that name in the current directory. The
  part after that check becomes `load_named_pipeline()`, and `load_run_definition()` looks for such a file in
  the run's directory instead, as a resume there would.
- **Records without a directory.** The function never reads the current directory. The `sq` commands pass
  the shell's directory as `unrecorded_directory`, so old runs list as they do now. A caller that passes
  `None`, as 483 does, gets `RunDirectoryUnknownError`, whose message asks for the directory. It is not
  treated as a missing pipeline: `DefinitionCache` lets it through. `run_outcome()` raises it and returns no
  document, so 483 can refuse as the architecture requires and accept a directory instead. The listing
  catches it per run and records a new `ResumeProblem`, `directory_unknown`, so one old run does not fail
  the list. That run's `max_rounds` and `resume_options` are `null`.
- **A recorded directory that is gone**, such as a removed worktree, gives way to `unrecorded_directory` when
  the caller passes one. Without this a default prune would delete finished runs that it keeps today.
  `sq run --resume` refuses such a run, so where it would have a resume point it gets the new `ResumeProblem`
  `directory_gone`, and its `resume_options` are `null`.
- **Signatures.** `run_outcome()` and `list_run_summaries()` take `unrecorded_directory`, with `None` as the
  default, and hand it to `load_run_definition()`. A loader passed in by a test replaces that function.
  `run_outcome()` also takes a required `runs_dir`, where the batch report behind `retry_flagged` lies.
  `plan_prune()` keeps its required loader argument, and `sq runs prune` passes one with the shell's
  directory. `list_run_summaries()` also takes `project_root`, the root to filter by, or `None` for every
  project.
- **Runs cut short on purpose.** A run started with `--producer-only` or `--until` has fewer steps than its
  file, and every resume narrows the pipeline again. `narrow_for_run(definition, params)` does both, and the
  resume point is worked out on its result, so the options agree with what `sq run --resume` does.
  `_load_run_definition()` in `run.py` keeps its loader and its error messages and calls the same function.
  When the file no longer fits (`ProducerOnlyError`, `UntilError`), the run gets the new `ResumeProblem`
  `pipeline_changed`. The cache holds the whole pipeline and the narrowing is done per run after it, so
  `sq runs prune` does not count such a run as `unavailable`.
- **Resuming needs no change.** `sq run --resume` already moves to the run's recorded directory before it reads
  anything (`cli/commands/run_directory.py`, #398), so an option's `command` works from any directory.
  It exits 1 when that directory is gone, which is why such a run has no options.
- **Prune.** `sq runs prune` shares the cache, so it stops counting such runs as `unavailable`, a category
  it removes by default. A run whose pipeline is found nowhere is still removed.
- `RunListing.unavailable` stays keyed by pipeline name, so the summary line counts as it does today. Two
  projects whose pipeline of the same name fails to load share one entry.
- **Cost.** `max_rounds` in the listing loads the pipeline once per paused run today, outside the cache.
  `checkpoint_document()` takes the definition the cache already returned instead of a loader, so a command
  loads each pipeline of each directory at most once. The cache also treats `UnicodeDecodeError` as a
  pipeline that does not load, as the `max_rounds` lookup does today.

### D9 — `sq pipelines list` and `show`
Status: decided

`list --json` prints an array sorted by name. `show NAME --json` prints one object of the same shape.

```json
{
  "name": "p4",
  "description": "...",
  "source": "built-in",
  "params": [
    {"name": "slice", "required": true, "default": null},
    {"name": "model", "required": false, "default": "opus-high"}
  ]
}
```

- `params` keep the order of the file, because `sq run NAME TARGET` gives `TARGET` to the first required
  one.
- Every default is a string. The pipeline schema refuses an unquoted number or date, so none needs converting.
- In the YAML, a parameter whose value is the word `required` has no default. That word is compared in
  four modules; it becomes one constant.
- `--cwd DIR` finds project pipelines in `project_pipelines_dir(DIR)`, as if `sq` ran in `DIR`, for
  the table and the YAML output too. It is not moved up to the checkout root, because `sq run` does not
  do that either. A `DIR` that is not an existing directory is a usage error, as for `--project`.
- `show --json` resolves the name as `sq run` does. A file that does not load is an error on stderr with
  exit 1 and nothing on stdout, never the built-in it hides. `--json` with `--path` is a usage error.
- `list --json` has the same pipelines as the table. Both show the built-in that a broken project file
  hides, which #428 fixes separately.

## Integration Points

### Provides to Other Slices

- **482:** `project_root`, `run_checkout_root()`, the resume command, and the pause options its refusal over a paused run
  names. A background worker passes `pause_hook` like a foreground run.
- **483:** the outcome document, the listing with its filter, and the pipeline JSON, each from a
  function that takes the directory (D8, D9). `has_pause_command` tells an agent to leave a pause alone.
- **484:** the `kind` key.
- **Amoeba:** its models of both documents ignore unknown keys, so nothing breaks. The DEVLOG entry for the
  implementation lists each new key and its meaning, ready for the plan's report to Amoeba.

### Consumes from Other Slices

Nothing.

## Success Criteria

### Functional Requirements

- For every kind of pause, the commands in `resume_options` are the commands the end of the run prints,
  in the same order. The same holds for a failed run and a batch with flagged items.
- `sq runs wait --json` gives the same document from any directory for a run whose recorded one
  still exists. For any other run, project pipelines are looked up in the shell's directory, as today.
- A run paused on a `BLOCKED:` line has the blocker's text in `checkpoint.message`.
- `sq runs list --project DIR` gives the same runs for a checkout, a subdirectory of it and a symlink to
  it, and none of them for a separate worktree.
- `sq pipelines list --json --cwd DIR` includes the pipelines of the project in `DIR`.

### Technical Requirements

- Existing keys of `sq runs wait --json` and `sq runs list --json` keep their names. A value
  changes only where it was `null` because the pipeline was looked up in the wrong directory (D8). The
  CHANGELOG entry says so.
- An existing test changes what it asserts only where a decision here reverses the behavior it pins. The
  mechanical changes, such as an import, a signature or a pinned set, are made wherever they are needed. Known
  changes:
  - Imports of the moved names, and loaders that now take a `RunState`.
  - `test_run_outcome.py`: its runs record a working directory, because `run_outcome()` with its defaults
    refuses a run without one.
  - `test_run.py`: the tests of the end-of-run commands (recovery command, agent question, parent
    conflict, not converging) move to `test_run_recovery.py` and get a saved state and the new labels. Tests
    that mock `StateManager` give the result a saved state too, or no run id.
  - `test_run_pause_hook.py`: its run gets a saved state with the flag set.
  - `test_runs_command.py`: the exact key set of a listing entry gains the five new keys.
  - `test_run_listing.py`: the exact member set of `ResumeProblem` gains `DIRECTORY_UNKNOWN`,
    `DIRECTORY_GONE` and `PIPELINE_CHANGED`.
    `test_running_rows_load_no_definition_or_report` uses an orphaned run, which D2 now resolves.
- A state file written before this slice loads. `has_pause_command` and `project_root` read `null`.
- `sq runs wait --json --timeout 0`, and `sq runs list --all --json` with 100 runs, each finish within 2
  seconds. Today they take 0.8 and 1.2 on the development machine, 0.8 of it start-up. 483 sets the bound
  for its own check.
- A test records every write of the state file during a run that pauses. Each write with status `paused`
  has `has_pause_command` set.
- `ruff format`, `ruff check`, `pyright` and the full test suite are clean.
- `docs/COMMANDS.md` describes each new key and option. The CHANGELOG has an entry for the JSON, one for
  the project filter, and one under Fixed for D8.

### Integration Requirements

- 482 and 483 need no other source to learn how a run continues.

### Verification Walkthrough

Run on 20261225 with the code of this slice; the output below is what it printed. The demo pipeline makes
one short haiku call per run and pauses, so it needs a signed-in Claude. It also needs `jq` and zsh or bash.
Run ids and paths differ on each run.

**1. Set up a scratch project.** Run from the squadron checkout, and keep the shell for all steps.

```bash
repo=$PWD; demo=$(cd "$(mktemp -d)" && pwd -P); id=demo-481-$$
sq() { uv run --project "$repo" sq "$@"; }
mkdir -p "$demo/app/project-documents/user/pipelines" "$demo/app/sub" && cd "$demo/app"
git init -q . && git -c user.name=t -c user.email=t@t commit -q --allow-empty -m init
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

**2. The terminal and the JSON agree, from any directory.**

```bash
sq run pause-demo hello --run-id $id --no-pause-hook </dev/null
cd / && sq runs wait $id --json --timeout 0 2>/dev/null |
  jq '{kind, max: .checkpoint.max_rounds, hook: .checkpoint.has_pause_command, cmds: [.resume_options[].command]}'
```

```
run_id=demo-481-12919

Pipeline 'pause-demo' — paused
  Steps: 1
    rounds: paused
Run the last round again: sq run --resume demo-481-12919
Accept the last result and continue: sq run --resume demo-481-12919 --decision accept
{
  "kind": "run",
  "max": 1,
  "hook": false,
  "cmds": [
    "sq run --resume demo-481-12919",
    "sq run --resume demo-481-12919 --decision accept"
  ]
}
```

Before this slice, max was `null` here. Caveat: `--no-pause-hook` is there because your own configuration
may have a `pipeline.on_pause_command`. Without it, that command is started for the demo run and hook is
`true`, which is what happened on the first try.

**3. The pause command.**

```bash
cd "$demo/app" && sq config set pipeline.on_pause_command true --project
sq run pause-demo hello --run-id $id-hook </dev/null
sq run pause-demo hello --run-id $id-nohook --no-pause-hook </dev/null
for r in $id-hook $id-nohook; do sq runs wait $r --json --timeout 0 2>/dev/null | jq .checkpoint.has_pause_command; done
```

Both runs end with the two lines of step 2. The loop then prints:

```
true
false
```

The configured command here is the shell utility `true`. The project's setting replaces your own.

**4. One project's runs.**

```bash
git worktree add -q "$demo/tree" && ln -s "$demo/app" "$demo/link"
for d in "$demo/app" "$demo/app/sub" "$demo/link" "$demo/tree"; do
  sq runs list --json --project "$d" 2>/dev/null | jq length; done
```

```
3
3
3
0
```

The last one is a separate worktree. Without `2>/dev/null`, a line on stderr counts the older runs that
cannot be placed, here `60 runs were left out: no project root is recorded and the working directory is
unknown or gone.`

**5. A record from before this slice.**

```bash
f=~/.config/squadron/runs/$id.json
jq 'del(.project_root, .checkpoint.has_pause_command)' "$f" > "$demo/old.json" && cp "$demo/old.json" "$f"
sq runs wait $id --json --timeout 0 2>/dev/null | jq .checkpoint.has_pause_command
sq runs list --json --project "$demo/app" 2>/dev/null | jq -c ".[] | select(.run_id == \"$id\") | .project_root"
```

```
null
null
```

The second one shows that the run is still found, by its working directory.

**6. Pipelines as JSON.**

```bash
cd / && sq pipelines list --json --cwd "$demo/app" | jq -c '.[] | select(.name == "pause-demo") | {source, params}'
sq pipelines show P4 --json | jq '{name, source, required: [.params[] | select(.required) | .name]}'
```

```
{"source":"project","params":[{"name":"word","required":true,"default":null},{"name":"model","required":false,"default":"haiku"}]}
{
  "name": "p4",
  "source": "built-in",
  "required": [
    "slice"
  ]
}
```

**7. An option's command works as given.**

```bash
eval "$(sq runs wait $id --json --timeout 0 2>/dev/null | jq -r '.resume_options[] | select(.action == "accept") | .command')"
sq runs wait $id --json --timeout 0 2>/dev/null | jq -c '[.status, .resume_options]'
```

The command is started from `/` and moves to the run's directory. No model is called:

```
Resuming demo-481-12919 in /private/var/folders/.../app, where it started.
loop accept: no review in scope, so no file is stamped pmAccepted

Pipeline 'pause-demo' — completed
  Steps: 1
    rounds: completed
["completed",null]
```

**8. Every kind of pause, and the clean-up.**

```bash
cd "$repo" && uv run pytest tests/pipeline/test_resume_options.py tests/cli/test_run_recovery.py -v
sq runs prune $id $id-hook $id-nohook --yes; rm -rf "$demo"
```

```
tests/cli/test_run_recovery.py::test_a_pause_prints_the_options_of_the_json[loop_exhausted] PASSED
...
============================== 57 passed in 6.54s ==============================
  Run ID                 Pipeline    Status     Reason     Age
  ─────────────────────  ──────────  ─────────  ─────────  ───
  demo-481-12919         pause-demo  completed  completed  9s
  demo-481-12919-hook    pause-demo  paused     paused     24s
  demo-481-12919-nohook  pause-demo  paused     paused     21s
Removed 3 run(s).
```

`test_a_pause_prints_the_options_of_the_json` has one case for each of the eight values of `CheckpointKind`.
Afterwards no `demo-481` file is left under `~/.config/squadron/runs/` and the scratch directory is gone.

### Results

Checked on 20261225.

- **Time limits.** Each figure is the slowest of three runs of the installed `sq`, with copies of real runs
  under a temporary `HOME`. `sq --version` alone takes 0.78 seconds.

  | Command | Seconds |
  |---|---|
  | `sq runs wait --json --timeout 0`, runs of every status, the largest file 1 MB | 0.81 |
  | `sq runs list --all --json`, 99 runs | 0.87 |
  | `sq runs list --all --json`, 198 runs (each of the 99 twice) | 0.92 |
  | The same with `--project` | 0.98 |

- **Existing keys.** The listing of the 99 runs by the code before and after this slice, from the checkout and
  from `/`: the same runs in the same order, and no existing key changed its value. The outcome documents of 16
  of them, of every status, gave the same result, and each was the same from both directories.
- **Success criteria.** All are met. Three points differ from the text above or add to it:
  - The listing entry's five new keys are `kind`, `project_root`, `resume_options`, `unfinished_pause` and
    `untrusted_text`. `checkpoint` gained `message` and `has_pause_command`.
  - A saved pause whose resumed run died shows as one line at the end of the run, `Step <step> paused earlier:
    <message or reason>`, when it asked no question.
  - `docs/AGENT-OVERVIEW.md` names `resume_options` and `has_pause_command` too.

### Test Cases

- `loop_exhausted` on a step whose type is not `loop`: `resume` only.
- `interactive_checkpoint`: its one option has `needs_terminal` `true`, and every other option `false`.
- A plain `sq run` at a terminal that matches a run paused as `parent_conflict` or `not_converging`: it
  prints the options and asks about a new run. For `agent_question` and `loop_exhausted` it asks to resume.
- An orphaned run that was resumed from `agent_question` and died in that step: the `agent_question`
  options.
  Its `unfinished_pause` has the question, and `checkpoint` is `null`.
- The same run dying in a later step, with and without a record of that step: a plain `resume`, and
  `unfinished_pause` is `null`. The same after a pause of kind `parent_conflict`.
- A `--producer-only` run and an `--until` run that failed: the resume point is a step the run has.
- The same `--until` run after its step was removed from the file: `resume_options` is `null`, the listing
  still prints. A default prune keeps a completed one.
- A run whose pipeline file was deleted: `resume_options` is `null` with a warning, and the rest of the
  document is unchanged.
- A completed batch whose items all passed: `null`. So is one whose pipeline has two `each` steps, and the
  end of the run prints no retry line.
- An orphaned run with no earlier pause: a plain `resume`, in `wait` and in the listing.
- A `stale` run: `null`, because its process may still be working.
- The config file is broken when the step pauses: the pause is saved with `has_pause_command` `false`,
  and a warning is logged.
- The configured command does not exist: a warning is logged, the flag stays `true`, and the state file is
  not written again.
- A command configured after the pause was saved and before the run ends: not started, and the flag stays
  `false`.
- A pause recorded through `record_step_completed()` with no check given: `false`.
- A resumed run that pauses again with a command configured: `true`, and the command starts.
- An item retried with `--item` pauses while a pause command is configured: `false` wherever a pause is
  recorded.
- A run started outside any git repository: its root is its directory, and `--project` with that
  directory finds it.
- An older record whose working directory is gone: left out by `--project` and counted on stderr.
- Two projects with different pipelines of the same name: each run is resolved with its own.
- A record without a directory, loaded with no directory given: `RunDirectoryUnknownError`, even when the
  current directory has the pipeline. In a listing, the other runs are still returned.
- A default prune from another directory: keeps a completed run whose project pipeline loads from its
  recorded directory, and removes one whose pipeline is found nowhere.
- A default prune from the project, of a completed run whose recorded worktree was removed: kept when the
  project has the pipeline.
- A paused run whose recorded directory was removed: `resume_options` is `null`, with a warning in `wait`.
- A plain `sq run` that resumes a matching run of another checkout, whose pipeline of the same name differs: the
  end of the run prints the commands of `sq runs wait --json`.
- A fresh run that loses its session: the message has the run's real id.
- A listing of several paused runs of one pipeline: the pipeline is loaded once.
- `sq pipelines list --cwd` with a directory that does not exist: exit 2.
- A project pipeline that hides a built-in and is invalid YAML: `show --json` exits 1 and names the file.

## Implementation Notes

### Development Approach

1. The two moves (`pause_kind.py`, `run_resume.py`) with no change in behavior.
2. D8.
3. `resume_options()`, `kind`, `message` and `untrusted_text` in both documents.
4. `cli/run_recovery.py` and the agreement test. The terminal tests that build a result by hand get a
   saved state.
5. `has_pause_command`, then `project_root` and the filter.
6. The pipelines JSON.
7. Docs, CHANGELOG, the walkthrough, and the DEVLOG entry with the new keys.

The agreement test runs a small pipeline with fake actions to each kind of pause, as
`tests/pipeline/test_run_outcome.py` does. It then compares the commands `_finish_run()` prints with
those in the document.

### Special Considerations

- `command` never contains any of the text that `untrusted_text` names.
- `sq runs list --json` can cover hundreds of runs. With `--project`, runs are filtered before their
  pipelines are loaded.
