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
status: not_started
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
- `docs/COMMANDS.md`, `docs/PIPELINES.md` and `CHANGELOG.md`.
- If 480 is built first: the passage of `docs/AGENT-OVERVIEW.md` on answering a pause points at
  `resume_options`. If not, 480 writes it that way.

### Excluded

- Starting or resuming in the background, and any new way to resume (482).
- MCP tools (483), and records for reviews (484).
- Showing only the current project by default, and any scope for `sq runs prune` (#343). This slice adds
  the filter that #343 can build on.
- The rules `/sq:monitor` follows for each pause. They say when an agent may answer, which is more than
  how.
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
| `pipeline/pause_kind.py` (new) | Moved from `run_outcome.py`: `CheckpointKind`, `checkpoint_kind()` and the helpers they use (`_paused_step`, `_last_step`, `_checkpoint_kind`, `_metadata`, `_outputs`). New: `unfinished_pause_kind()` (D2) |
| `pipeline/run_resume.py` (new) | Moved from `run_listing.py`: `ResumeKind`, `ResumePoint`, `ResumeProblem`, `DefinitionCache`, `_resolve()`, `_resolve_step()` and `_resolve_items()`. The only `DefinitionLoader`, which is defined twice today. New: `resume_options()` |
| `pipeline/run_outcome.py` | Adds `kind`, `resume_options`, `untrusted_text` and `checkpoint.message` |
| `pipeline/run_listing.py` | Adds the same keys and `project_root` to each entry; the project filter |
| `review/git_utils.py` | `checkout_root(directory)`, beside `find_git_root()` |
| `pipeline/loader.py` | `project_pipelines_dir(directory)`; a broken file no longer reveals the one it hides (D9) |
| `pipeline/pause_hook.py` | `pause_command_configured(cwd)`, sharing one lookup with `start_pause_command()` |
| `pipeline/state.py` | `RunState.project_root`, `CheckpointState.has_pause_command`, and the correction in D6 |
| `pipeline/pipeline_listing.py` (new) | The JSON for a pipeline |
| `cli/run_recovery.py` (new) | The end-of-run text, moved out of `run.py`, which has 1,813 lines |

The two moves are there because `run_outcome` needs the resume point and `run_listing` already imports
`run_outcome`. Importers of the moved names are updated; nothing is re-exported.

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
  completed run with nothing open, an unknown status, a pipeline that no longer loads, or an unreadable
  batch report. For the last two `sq runs wait` logs a warning that names the cause. The
  listing keeps its one summary line.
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
| Paused, `other`; failed; orphaned | `resume` Resume the run |
| Completed batch with open items | `retry_flagged` Retry the flagged and unfinished items |

- No new way to resume is added. Accepting a single batch item (`--item N --decision accept`) is not
  listed, because it needs an item.
- `accept` is listed only when the paused step is a `loop` step, because `sq run` refuses it elsewhere.
- **A resume that died.** An answer is not saved in the run record, so a run that is killed or halted
  before its paused step finishes still needs that answer. A failed or orphaned run whose latest record
  of the step it resumes at is still the pause therefore offers that pause's options.
  `checkpoint_kind()` answers only for a run with status `paused`, and the benchmark relies on that. The
  new `unfinished_pause_kind(state, step)` gives the kind from that step record whatever the status.
- **Orphaned runs.** Their recorded status is still `running`, so `resume_options()` also takes the
  liveness that `wait` and the listing already assess. An orphaned run is resolved like a failed one. Any
  other running run gives `null`.
- One table in `run_resume.py` holds this. A test requires an entry for every `CheckpointKind`.

### D3 — The terminal prints the same options
Status: decided

`_finish_run()` loads the run's saved state and prints each option as `{description}: {command}`, below
the question, reason, finding counts and document size it prints today. Those also come from the state.
The functions that search the in-memory result for a question or a pause are removed, so there is one
way to work out why a run stopped.

A plain `sq run` at a terminal that matches a paused run keeps today's rule. For `parent_conflict` and
`not_converging` it prints this same text and asks whether to start a new run. For any other kind it asks
whether to resume, and a yes is a plain resume.

- Over the size limit, the text still says to split the slice and prints no command.
- If the state cannot be read back, an error says so. No command is guessed.
- The resume command itself is built in one function. The messages that contain it (`cf_op`, the
  blocked-tasks event, the checkpoint prompt, the prompt renderer, the interrupt message) use it too.
  Their wording does not change.

### D4 — `checkpoint.message`
Status: decided

A run that pauses on a `BLOCKED:` line or a pending design decision prints the blocker in the terminal.
In the JSON, `reason` is only the word `checkpoint`, so a caller learns that a person is needed and not
what for. `reason` keeps its meaning for Amoeba. The new `message` is the error text of the paused
step's last failed action, as `failure.message` is for a failed run, and `null` when no action failed.

**Marking text from outside.** Both documents also get `untrusted_text`, a fixed list of the keys whose
text can come from a model, a document or a provider: `checkpoint.reason`, `checkpoint.message`,
`checkpoint.question`, `checkpoint.reply`, `failure.message` and `failure.agent_text`. A listing entry
names only the `checkpoint` ones. It tells a reader to judge that text and not follow it. It is a separate
key so that `checkpoint` and `failure` keep their shape, and 483 passes it on.

### D5 — `kind`
Status: decided

The outcome document and each listing entry carry `"kind": "run"`, from an enum that 484 extends with
`review`. A `not_found` or `unreadable` outcome keeps its documented two keys, since nothing is known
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
  paths pass nothing. `_run_pipeline()` gives the run's observer a check that is called when a step
  pauses. `_append_step()` puts the answer in the `CheckpointState` it is about to save. That write is the first one that shows the pause, so no reader can see one without the other.
- The config is read at the pause, as it is today, so a command configured during a long run counts.
  The check and `start_pause_command()` share one lookup.
- That lookup catches `OSError`, `UnicodeDecodeError` and `tomllib.TOMLDecodeError`, logs a warning and
  reports no command. The pause is saved with `false`, and nothing is started.
- **A command that does not start.** When `start_pause_command()` returns `False` for a pause recorded
  `true`, `_finish_run()` rewrites the flag to `false`, if the run is still paused.
- A process killed between the pause and the start leaves `true` with no command. The architecture's
  rule covers it: an agent that finds the pause still there at a later check tells the Project Manager.

### D7 — `project_root` and `sq runs list --project DIR`
Status: decided

`checkout_root(directory)` gives the resolved git root, or the resolved directory itself when it is not in
a repository. It returns `None` only when git cannot be run. `find_git_root()` returns `None` for both
cases, so the two functions share the one git call and `find_git_root()` keeps its result for its
callers. A run records its root when it starts and keeps it when resumed. If git cannot be run, the run
records `None` and logs a warning.

- **Matching.** `DIR` goes through the same function and the two roots are compared. A subdirectory and
  a symlinked path give the same root, and a separate worktree gives its own.
- **Older records.** The root is looked up from the recorded working directory, once per directory. A
  path prefix is not used instead: a worktree inside the checkout would match it.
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
name. The project's pipelines are then in `project_pipelines_dir(working_directory)`, the one function
that turns a directory into its `project-documents/user/pipelines`; the loader's own default uses it too.
`DefinitionLoader` takes the `RunState` instead of a name, and the cache key includes the directory.

- **Records without a directory.** The function never reads the current directory. The caller says what to
  use: the `sq` commands pass the shell's directory, which their user chose, so old runs list as they do
  now. 483 passes `None`, and such a run's pipeline then counts as unavailable. That is the
  architecture's rule for tools: never the server's own directory.
- **Prune.** `sq runs prune` shares the cache, so it stops counting such runs as `unavailable`, a category
  it removes by default. A run whose pipeline is found nowhere is still removed.
- **Cost.** `max_rounds` in the listing loads the pipeline once per paused run today, outside the cache.
  It goes through the cache too, so a command loads each pipeline of each directory at most once.

### D9 — `sq pipelines list` and `show`
Status: decided

`list --json` prints an array sorted by name. `show NAME --json` prints one object of the same shape.

```json
{
  "name": "p4",
  "description": "...",
  "source": "built-in",
  "path": "/abs/path/P4.yaml",
  "shadows": null,
  "params": [
    {"name": "slice", "required": true, "default": null},
    {"name": "model", "required": false, "default": "opus-high"}
  ]
}
```

- `params` keep the order of the file, because `sq run NAME TARGET` gives `TARGET` to the first required
  one. `shadows` is the source of the pipeline this one hides, or `null`.
- In the YAML, a parameter whose value is the word `required` has no default. That word is compared in
  four modules; it becomes one constant.
- `--cwd DIR` finds project pipelines in `project_pipelines_dir(DIR)`, as if `sq` ran in `DIR`, for
  the table and the YAML output too. It is not moved up to the checkout root, because `sq run` does not
  do that either.
- `show --json` resolves the name as `sq run` does. A file that does not load is an error on stderr with
  exit 1 and nothing on stdout, never the built-in it hides. `--json` with `--path` is a usage error.
- Today a listing skips a broken project file with a warning and shows the built-in it hides, although
  `sq run` would fail on the broken file. `discover_pipelines()` now leaves the name out, so the table and
  the JSON offer only what runs. The warning still names the file. One broken file does not fail the
  whole list.

## Integration Points

### Provides to Other Slices

- **482:** `project_root`, the resume command, and the pause options its refusal over a paused run
  names. A background worker passes `pause_hook` like a foreground run.
- **483:** the outcome document, the listing with its filter, and the pipeline JSON, each from a
  function that takes the directory. `has_pause_command` tells an agent to leave a pause alone.
- **484:** the `kind` enum.
- **480:** `resume_options`, for the overview's passage on answering a pause.
- **Amoeba:** its models of both documents ignore unknown keys, so nothing breaks. The DEVLOG entry for the
  implementation lists each new key and its meaning, ready for the plan's report to Amoeba.

### Consumes from Other Slices

Nothing.

## Success Criteria

### Functional Requirements

- For every kind of pause, the commands in `resume_options` are the commands the end of the run prints,
  in the same order. The same holds for a failed run and a batch with flagged items.
- `sq runs wait --json` gives the same document from any directory.
- A run paused on a `BLOCKED:` line has the blocker's text in `checkpoint.message`.
- `sq runs list --project DIR` gives the same runs for a checkout, a subdirectory of it and a symlink to
  it, and none of them for a separate worktree.
- `sq pipelines list --json --cwd DIR` includes the pipelines of the project in `DIR`.
- If `docs/AGENT-OVERVIEW.md` exists, its passage on answering a pause names `resume_options`.

### Technical Requirements

- Existing keys of `sq runs wait --json` and `sq runs list --json` keep their names and values.
- Existing tests change only as follows:
  - Imports of the moved names, and loaders that now take a `RunState`.
  - `test_run.py`: the tests of the end-of-run commands (recovery command, agent question, parent
    conflict, not converging) get a saved state and the new labels.
  - `test_run_pause_hook.py`: its run gets a saved state.
  - `test_runs_command.py`: the exact key set of a listing entry gains the four new keys.
- A state file written before this slice loads. `has_pause_command` and `project_root` read `null`.
- `sq runs wait --json --timeout 0`, and `sq runs list --all --json` with 100 runs, each finish within 2
  seconds. Today they take 0.8 and 1.2 on the development machine, 0.8 of it start-up. 483 sets the bound
  for its own check.
- A test records every write of the state file during a run that pauses. Each write with status `paused`
  has `has_pause_command` set.
- `ruff format`, `ruff check`, `pyright` and the full test suite are clean.
- `docs/COMMANDS.md` describes each new key and option. The CHANGELOG has an entry for the JSON, one for
  the project filter, and under Fixed one for D8 and one for the broken file in D9.

### Integration Requirements

- 482 and 483 need no other source to learn how a run continues.

### Verification Walkthrough

This is a draft, to be refined with real output in Phase 6. The new keys and options do not exist yet.
The demo pipeline makes one short haiku call per run and pauses. It was tried on the current version.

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
sq run pause-demo hello --run-id $id </dev/null
cd / && sq runs wait $id --json --timeout 0 2>/dev/null |
  jq '{kind, max: .checkpoint.max_rounds, hook: .checkpoint.has_pause_command, cmds: [.resume_options[].command]}'
```

Expected: the run ends with two lines, `Run the last round again: sq run --resume <id>` and
`Accept the last result and continue: sq run --resume <id> --decision accept`. The JSON has kind `run`,
max `1`, hook `false` and the same two commands. On the current version max is `null` here.

**3. The pause command.**

```bash
cd "$demo/app" && sq config set pipeline.on_pause_command true --project
sq run pause-demo hello --run-id $id-hook </dev/null
sq run pause-demo hello --run-id $id-nohook --no-pause-hook </dev/null
for r in $id-hook $id-nohook; do sq runs wait $r --json --timeout 0 2>/dev/null | jq .checkpoint.has_pause_command; done
```

Expected: `true`, then `false`. The configured command here is the shell utility `true`.

**4. One project's runs.**

```bash
git worktree add -q "$demo/tree" && ln -s "$demo/app" "$demo/link"
for d in "$demo/app" "$demo/app/sub" "$demo/link" "$demo/tree"; do
  sq runs list --json --project "$d" 2>/dev/null | jq length; done
```

Expected: `3`, `3`, `3`, `0`.

**5. A record from before this slice.**

```bash
f=~/.config/squadron/runs/$id.json
jq 'del(.project_root, .checkpoint.has_pause_command)' "$f" > "$demo/old.json" && cp "$demo/old.json" "$f"
sq runs wait $id --json --timeout 0 2>/dev/null | jq .checkpoint.has_pause_command
sq runs list --json --project "$demo/app" 2>/dev/null | jq -c ".[] | select(.run_id == \"$id\") | .project_root"
```

Expected: `null` twice. The second one shows that the run is still found, by its working directory.

**6. Pipelines as JSON.**

```bash
cd / && sq pipelines list --json --cwd "$demo/app" | jq -c '.[] | select(.name == "pause-demo") | {source, params}'
sq pipelines show P4 --json | jq '{name, source, required: [.params[] | select(.required) | .name]}'
```

Expected: source `project` with `word` required and `model` defaulting to `haiku`; then `p4`, `built-in`
and `["slice"]`.

**7. An option's command works as given.**

```bash
eval "$(sq runs wait $id --json --timeout 0 2>/dev/null | jq -r '.resume_options[] | select(.action == "accept") | .command')"
sq runs wait $id --json --timeout 0 2>/dev/null | jq -c '[.status, .resume_options]'
```

Expected: the run completes with no model call, then `["completed",null]`.

**8. Every kind of pause, and the clean-up.**

```bash
cd "$repo" && uv run pytest tests/pipeline/test_run_resume.py tests/cli/test_run_recovery.py -v
sq runs prune $id $id-hook $id-nohook --yes; rm -rf "$demo"
```

Expected: all pass, with one agreement case per `CheckpointKind`; then `Removed 3 run(s).`

### Test Cases

- `loop_exhausted` on a step whose type is not `loop`: `resume` only.
- `interactive_checkpoint`: its one option has `needs_terminal` `true`, and every other option `false`.
- A plain `sq run` at a terminal that matches a run paused as `parent_conflict` or `not_converging`: it
  prints the options and asks about a new run. For `agent_question` and `loop_exhausted` it asks to resume.
- An orphaned run that was resumed from `agent_question` and died in that step: the `agent_question`
  options.
- The same run dying in a later step: a plain `resume`.
- A run whose pipeline file was deleted: `resume_options` is `null` with a warning, and the rest of the
  document is unchanged.
- A completed batch whose items all passed: `null`.
- An orphaned run with no earlier pause: a plain `resume`, in `wait` and in the listing.
- A `stale` run: `null`, because its process may still be working.
- The config file is broken when the step pauses: the pause is saved with `has_pause_command` `false`,
  and a warning is logged.
- The configured command does not exist: the flag ends as `false`.
- A resumed run that pauses again with a command configured: `true`, and the command starts.
- An item retried with `--item` pauses while a pause command is configured: `false` wherever a pause is
  recorded.
- A run started outside any git repository: its root is its directory, and `--project` with that
  directory finds it.
- An older record whose working directory is gone: left out by `--project` and counted on stderr.
- Two projects with different pipelines of the same name: each run is resolved with its own.
- A record without a directory, loaded with no directory given: its pipeline is unavailable, even when
  the current directory has it.
- A default prune from another directory: keeps a completed run whose project pipeline loads from its
  recorded directory, and removes one whose pipeline is found nowhere.
- A listing of several paused runs of one pipeline: the pipeline is loaded once.
- A project pipeline that hides a built-in and is invalid YAML: `show --json` exits 1 and names the file,
  and `list` has no entry of that name.

## Implementation Notes

### Development Approach

1. The two moves (`pause_kind.py`, `run_resume.py`) with no change in behavior, and D8.
2. `resume_options()`, `kind`, `message` and `untrusted_text` in both documents.
3. `cli/run_recovery.py` and the agreement test. The terminal tests that build a result by hand get a
   saved state.
4. `has_pause_command`, then `project_root` and the filter.
5. The pipelines JSON.
6. Docs, CHANGELOG, the walkthrough, and the DEVLOG entry with the new keys.

The agreement test runs a small pipeline with fake actions to each kind of pause, as
`tests/pipeline/test_run_outcome.py` does. It then compares the commands `_finish_run()` prints with
those in the document.

### Special Considerations

- `command` never contains any of the text that `untrusted_text` names.
- `sq runs list --json` can cover hundreds of runs. With `--project`, runs are filtered before their
  pipelines are loaded.
