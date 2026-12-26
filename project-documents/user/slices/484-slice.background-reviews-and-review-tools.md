---
docType: slice-design
slice: background-reviews-and-review-tools
project: squadron
parent: user/architecture/480-slices.agent-facing-interface.md
dependencies:
- 482
- 483
interfaces: []
dateCreated: 20261224
dateUpdated: 20261226
status: complete
turns: 46
promptTokens: 2274057
cachedTokens: 2002345
cacheWriteTokens: 271686
completionTokens: 43266
durationSeconds: 378.6
costUsd: 3.43978
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.4397800999999997
    completionTokens: 43266
---

# Slice Design: Background Reviews and Review Tools

## Overview

A review belongs to the process that started it, and nothing but that process knows about it. This slice adds
`--background` to the five `sq review` commands. A background review gets an id and a small record, so it can be
followed with `sq runs wait`, found with `sq runs list` and removed with `sq runs prune`, as a run can. The MCP
server gets one more tool, `start_review`.

## Value

- **Agents** can ask for a review of their work and carry on. If their session ends, another one finds the
  review and its result.
- **The Project Manager** can start a review and close the window.
- **Scripts** get the verdict, the finding counts and the file as JSON, without reading terminal text.

## Technical Scope

### Included

- `--background` for `sq review slice`, `tasks`, `arch`, `code` and `pr`.
- The record of a background review, and its log.
- `sq runs list` and `prune` with `--kind`; `sq runs wait` with the id of a review.
- A saved file for a background review that has no name to be saved under (D5).
- The MCP tool `start_review`; reviews in `list_runs` and `check_run`; `review-work` in the `instructions`.
- `docs/COMMANDS.md`, `docs/MCP.md`, `docs/AGENT-OVERVIEW.md` and `CHANGELOG.md`.

### Excluded

- Any change to a foreground review: what it prints, saves, returns and accepts. It writes no record.
- `--max` in the background. It commits to the checkout and is a pipeline in all but name; a pipeline already
  has a background form.
- Posting a saved review (`--from`) in the background. It runs no review and takes seconds.
- Resuming or cancelling a review. One that was cut off is started again.
- Any change to `sq stats`. A saved review holds its own usage. `sq stats reviews` reads the project's reviews
  directory, so it counts background reviews saved there and leaves out unnamed ones (D5).
- The Claude Code and Codex commands for reviews. They wait for their review.

## Dependencies

### Prerequisites

- Slices 482 and 483, and through them 480 and 481. No new package.

### Interfaces Required

- **482:** `start_worker()`, the worker and `StartHook`, `StartFailure`, `StartFailureKind`, the start document,
  `cli/background/start.py`, `run_log.py`, and `log_path` in the listing and the outcome document. This slice adds to
  `StartHook` (D1), to the start document (D1) and to `StartFailureKind` (D3). 482's tests change only in the
  document's new key.
- **481:** `kind`, `checkout_root()` and the project filter.
- **483:** the tool table, `sq_command.py`, the error form, the `tools` tables and `instructions.py`.
- **Existing:** `RunOwner` and `assess_liveness()`, `wait_for_run()`, `plan_prune()`, `CliPersist` and
  `SaveTarget`.

## Architecture

### Component Structure

| Component | Responsibility |
|---|---|
| `pipeline/owned_record.py` (new) | `RunOwner` and `RUNNING_STATUS`, moved from `state.py`; `OwnedRecord`, the base of both records: `status`, `updated_at`, `owner`, `heartbeat_at`, `progress_at`; `RecordKind` |
| `pipeline/background_review.py` (new) | `BackgroundReview`, an `OwnedRecord`, and `BackgroundReviewStore`: create, load, scan, change. `load()` raises what `StateManager.load()` does: `FileNotFoundError`, or one of `STATE_READ_ERRORS`. `scan()` returns the readable records and an `UnreadableRun` for each other file. Creating a record gives a `ReviewRecordWriter`, which holds it in memory and makes every later change |
| `pipeline/work_records.py` (new) | Finds which store has an id, and gathers the records of both for a listing. It builds no document |
| `pipeline/run_liveness.py`, `run_wait.py` | Take an `OwnedRecord`, and any store with `load()`, in place of `RunState` and `StateManager` |
| `pipeline/run_outcome.py`, `run_listing.py` | Stay the only builders of the outcome document and of a listing entry. Both take a `BackgroundReview` too (D7, D8) |
| `pipeline/run_prune.py` | `plan_prune()` takes the scan of the reviews as well. A review gets its categories from its status and liveness, and no pipeline is loaded for it. A candidate has a `kind`, `run` by default. `apply_prune()` gets the directory of each kind: a candidate's files are looked for, and may only be deleted, in the directory of its kind. For a review these are the record and `run_log_path()` in the records directory |
| `cli/background/start.py`, `start_hook.py`, `credentials.py` (new) | `start.py` takes over from `run_background.py` what a new run and a review share: the log, the start, and what follows when `go` had no answer. The hook gets D1's additions. `credentials.py` checks one profile |
| `cli/commands/review_progress.py` (new) | The call that marks the start (D2), and the calls by which a command tells the `ReviewJob` what it saved, posted and failed at. Without a job they do nothing |
| `cli/commands/review_start_checks.py` (new) | What only a background review checks, and the kind of each code host error (D3) |
| `core/limited_runner.py` (new) | A process runner whose calls can share a time limit (D2) |
| `cli/commands/review_background.py` (new) | What `run_background.py` is for `sq run`: refused options, the review's id, the contents of the start document. Also the decorator that the five commands get, which hands the end of the command to `ReviewJob` |
| `pipeline/review_job.py` (new) | `ReviewJob`, the worker's side: it gets the writer of the record that `review_progress.py` created, runs the heartbeat, notes saved files and the post, and decides `status` and `failure` by D6. The kinds of D6 are an enum here. It knows nothing of Typer or the terminal |
| `cli/commands/review.py`, `review_pr.py`, `review_recipe.py` | The option, the decorator, the call that marks the start (D2), and the name of the kind at each exit that D3 and D6 list. They decide nothing else about a record. The merge-step gate saves through `CliPersist` |
| `cli/commands/pr.py` | `resolve_and_fetch_pull_request()` becomes two functions, resolve and fetch, which it calls in turn. `sq pr show` and `sq review pr --from` keep calling it and behave as before |
| `review/save_target.py` | `UnnamedTarget` (D5) |
| `cli/commands/runs.py`, `cli/run_views.py` | `--kind`, and the text output for reviews |
| `mcp_server/start_tools.py`, `run_tools.py`, `instructions.py` | `start_review`, both kinds in the two read tools, the new text |
| `commands/sq/review.md`, `commands/agents/sq-review/SKILL.md` | How a session passes `--background` on and shows the result |

`StateManager.prune()`, `sq stats`, the search for a paused run and the replay reader keep reading runs only.
They read the runs directory, and review records are not in it.

### Data Flow

```
sq review slice 484 --background         (launcher, 482)
   ├────────> worker: the same command line
   │             target, documents, rules, reviewer, credentials
   │ <─ ready ── every check passed, no model called
   │ ── go ───>
   │             create the record, start the heartbeat
   │ <─ started ─
   └─> receipt, exit 0        review ─> save the file ─> post, if asked ─> end the record
                                                  │
        sq runs wait / list / prune, check_run ───┴── read the record
```

### State Management

One JSON file and one log per background review, `<id>.json` and `<id>.log`, in
`~/.config/squadron/background-reviews/`. The id is `review-<date>-<type>-<8 hex digits>`.

They are not in the runs directory. Every reader of that directory takes each JSON file for a run, and
`sq runs prune` of an older `sq` would delete them as unreadable.

| Field | Meaning |
|---|---|
| `schema_version` | 1. A record with another version is reported as a run with one is today |
| `run_id` | The review's id. It has the name that callers already pass and read |
| `status`, `owner`, `heartbeat_at`, `progress_at` | The shared part. `status` is `running`, `completed` or `failed`. `progress_at` stays unset |
| `started_at`, `updated_at` | As for a run. A heartbeat does not change `updated_at` |
| `review_type`, `target`, `named`, `model` | `slice`, `tasks`, `arch`, `code` or `pr`; the target and whether it is a name (D4); the alias or recipe of the reviewer, `null` when nothing names one or no model is called |
| `working_directory`, `project_root`, `log_path` | The directory the review works in, after `--cwd`; its checkout root; the log |
| `reviews` | One entry per saved file: absolute path, verdict, counts |
| `post` | `null` when no post was asked for, else `pending`, `posted` or `not_posted` |
| `failure` | `null`, or `kind` and `message` |

The plan asks for a small record. `target` is there for D4, `post` and `failure` for D6, and the rest is what D7 and D8
report.

Only the process that owns the record writes it after it is created. It keeps the record in memory and replaces the
file whole, through a temporary file. Its heartbeat thread and its main thread share one lock. A write that fails is
logged as a warning and the review goes on, as for a run; the next write has the missed change too. A record that was
pruned meanwhile is not created again. A temporary file that a killed process left is removed by a later start once it is
an hour old, like a log without a record (482, D9).

## Technical Decisions

### D1 — The same start as a run
Status: decided

`sq review ... --background` uses 482's launcher and worker unchanged: the worker runs the caller's own command
line, makes the checks, and records nothing before `go`. 482's bound, platforms, log and exit codes apply.

- **Receipt.** 482's document with `"kind": "review"`. `pipeline` is `null` and `resumed` is `false`. A new key
  `review` has `type` and `target`. In a run's document it is `null`. On a failure before the target is
  known, `target` is `null`, and so is `working_directory`.
- **How the launcher learns the target.** The worker works it out, with the directory, and sends both with its next
  `ready` or `failed`. The launcher repeats none of the worker's checks.
- **The id is generated.** There is no option to choose it. `sq run` has one for callers that must know the
  id before the start, which the receipt makes unnecessary.
- **The hook blocks.** The review commands are ordinary functions that enter an event loop several times, so
  the hook gets a blocking form of `ready()`, and the form that 482 awaits calls it in a thread.
- **The heartbeat is a thread**, for the same reason. `RunHeartbeat` is a task in one event loop, and a review has
  no loop that lasts from start to end. Like `RunHeartbeat`, it only calls `heartbeat()`, here that of the record's writer, at the
  interval of `pipeline.run_heartbeat_interval_s`.
  As with a run, it shows that the process is there and not that the model answers.

### D2 — When a review counts as started
Status: decided

After every check that needs no model, and before the first model call. These cases differ:

- **A pull request** starts after it is resolved and the reviewer is checked, and before its commits are
  fetched. A fetch may take up to 300 seconds (`GIT_FETCH_TIMEOUT_SECONDS`) and the scratch worktree comes after
  it, so neither fits in the start's 20 seconds. Before the start the worker checks the options, `git`, the pull
  request, the rules, the reviewer and the credentials. The rules are loaded once for this without the changed
  files, and again after the fetch to add the language rules, as today. After the start come the fetch, the
  discussions, the check that the range has something to review, and the worktree.
- **The host calls before the start** share 15 seconds, a named constant that a test holds below the start's bound.
  A single call may take 30 today, so a silent host would otherwise end as `start_timeout`. The resolve half of
  `resolve_and_fetch_pull_request()` takes a runner that limits each call to what is left. A call that is cut off
  is `host_failed`.
- **A task file with a merge step** gets its FAIL without a model. The review starts before that result is saved.
- **Split task files** are one review with one id. It starts before the first part.

**Credentials** are checked as in 482 (D6), for each profile the review uses, a recipe's models and the judge
included. The part of `_run_review_command()` that resolves the reviewer becomes a function. A background pull
request review also calls it before the start, where there is no diff yet: it says that there will be one, and
searches for recipes in the checkout. A foreground review calls it only where it is called today.

### D3 — Failures before the start
Status: decided

The exits in this table raise 482's `StartFailure`. A foreground review prints and exits as it does now. A
condition has the same kind for every type of review. Where a pull request review meets it only after the start,
the kind is the record's `failure.kind` (D6).

| Kind | When |
|---|---|
| `target_not_found` (new) | No such slice, initiative, document or task file, or it cannot be read; the slice has no design or task file; no such pull request |
| `nothing_to_review` (new) | The diff range is empty, or none is found for the slice |
| `review_running` (new) | D4 |
| `missing_parameter` | `--against`, or what a code review looks at, is missing; a `pr` review has no target or a blank one |
| `invalid_parameter` | An option that is refused below; an unknown `--output`, or `--output file` without a path; a slice number that is not one; `--inline` without `--post`; a `--diff` or `--commit` that git does not know; a bad rules file or judge setting; a pull request target that cannot be parsed |
| `classification_failed` | Unknown model, or a recipe that cannot do this review |
| `cf_missing`, `cf_failed` | A slice number, and Context Forge is not installed or refuses |
| `git_missing` | A `pr` review, or a `code` review of a diff, and there is no `git` on `PATH` |
| `git_failed` | After the start only: the fetch or the scratch worktree of a pull request failed |
| `gh_missing` (new) | `GitHubCliMissingError` |
| `host_failed` (new) | The code host cannot be reached, times out, or refuses |
| `missing_credential`, `unsupported_platform`, `log_failed`, `start_timeout`, `start_unconfirmed`, `start_failed` | As in 482 |

- **Errors of the code host**, other than in the fetch and the worktree (`git_failed`) and in posting (D6), are mapped
  by their exact type: `GitHubCliMissingError` is `gh_missing`,
  `HostUnauthenticatedError` is `missing_credential`, `TargetSyntaxError` is `invalid_parameter`, and the errors
  that say which pull request or remote was not found or is ambiguous are `target_not_found`. So is a
  `HostRequestRejectedError` with status 404, which is what `gh` gives for a number that does not exist. Any other is
  `host_failed`. The message keeps the error's hint.
- **An empty range** is told from an unknown ref by the `case` of `EmptyScopeError`, since git checks an explicit range
  such as `nosuch..HEAD` only there. `NO_CHANGES` and `ALL_EXCLUDED` are `nothing_to_review`. The others are
  `invalid_parameter`, or `git_failed` for a range that was just fetched.
- **A missing key of a verifier or the judge** is found by the model checks, before the credential check. It raises an
  error of its own there, so it is `missing_credential` too.
- **An `--output` that cannot work** fails today after the model has answered and before the review is saved. In the
  background it is refused before the start.
- **A `pr` review in the background needs a target.** In the foreground none means the current branch's pull
  request, and nobody is there to see which one was taken.
- **Refused with `--background`:** `--max`, `--revise-model`, `--no-save`, `--from`, `--drop` and `--dry-run`.
  The first two are excluded above. The others leave nothing to find afterwards.
- Every other option means what it means today, and what it prints goes to the log. With `--json` the saved file is
  JSON, which `read_review` cannot read.
- `holder` has the running review's process and id for `review_running`. `paused_run` is always `null`.

### D4 — One live review per target
Status: decided

Two reviews of one slice write the same file. If both ran at once, the second would replace the file that the
first one's record names, and two saves at the same moment could lose one. So a background review is refused
with `review_running` while a live or stale background review has the same type, target and project root. For `pr`
the project root does not count, because two checkouts of a repository can share a reviews directory.

- **The target** is the identity and not the text the caller typed: the slice index for `slice`, `tasks` and
  `code`, the initiative index for `arch`, and `host/owner/repo#number` for `pr`. A review with no such name has
  the path, the diff or the file pattern as its target. It is never refused, because its file is its own (D5).
- **A document path** is matched as in the foreground. For `slice` and `tasks`, Context Forge says which slice the
  file belongs to. Without Context Forge, or without a match, the review is unnamed. For `arch` a path is always
  unnamed; only an index gives the project's file. The receipt shows which it is: `review.target` is the index or
  the path.
- The check and the creation of the record happen together, under a lock on `create.flock` in the records
  directory. It is tried for up to 2 seconds, then the start fails with `start_failed`. So of two starts at the
  same moment, one is refused.
- **A record that cannot be read** is skipped in this check, with a warning. Refusing would stop every background
  review on the machine over one bad file. If it was a live review of the same target, the later of the two files
  replaces the earlier, which goes to `archive/`, as with two foreground reviews.
- **No run lock.** The architecture says why, where it describes the background start.
- **A stale review** can be pruned by id, as a stale run can, and its target is then free. This is the way out when
  another program has the process id of a review that is gone. The message of `review_running` gives the command and
  says to end the process first. If it was still working, the later of the two files replaces the earlier, which
  goes to `archive/`.
- A foreground review is not counted. It behaves as today, also beside a background one.
- **Later reviews** of a target replace its file. The record of an earlier one keeps its own verdict and counts.

### D5 — Every completed review has a file
Status: decided

In the foreground, `sq review code --diff main` without a slice number, or a review of a document that belongs to
no slice, saves nothing and shows the result in the terminal. In the background nobody sees the terminal, so
the findings would be lost.

Such a review is saved as `~/.config/squadron/reviews/unnamed/<id>.md`. That is the per-user directory where pull
request reviews of other repositories already go, so nothing appears in a project that did not ask for it.
`UnnamedTarget` gives the file its name and `targetKind: unnamed`. Pruning never removes it. It is always one file:
only a slice number gives split task files, and then the review has a name.

- Everywhere else the file is the one a foreground review writes for the same settings, in the same place.
- Refusing these reviews was the alternative. It would rule out the plain request "review my changes against
  `main`" in a project without Context Forge.

### D6 — How a review ends
Status: decided

| What happened | `status` | `failure.kind` |
|---|---|---|
| Every part has a verdict and is saved, and the post, if asked for, was made | `completed` | |
| A verdict is `UNKNOWN` | `failed` | `no_verdict` |
| A file could not be written, whatever the verdict | `failed` | `not_saved` |
| The reviewer's provider failed | `failed` | `provider_error` |
| The review is saved, and the judge failed for any reason, its provider included. Nothing is posted | `failed` | `judge_failed` |
| The review is saved, and posting it failed | `failed` | `post_failed` |
| A pull request review meets a condition of D3 after its start | `failed` | the kind in D3 |
| Anything else | `failed` | `null` |

- **`completed` says that there is a review, not that it passed.** A FAIL verdict is `completed`, and
  `sq runs wait` exits 0 for it. The verdict is in `reviews`. This is what the exit code means for a run, whose
  reviews may have failed too.
- The status comes from what was saved and posted, not from the exit code: a FAIL that could not be saved
  exits 2 today and would look finished.
- `message` is the error, or the last 20 lines of the log when there is none.
- **Two failures in one review.** `not_saved` counts first, then the kind that ended the review, then `no_verdict`. A
  review whose command did not reach its end is never `completed`, even if all its files so far were saved.
- **A recipe that ends without a usable answer** is saved with the verdict `UNKNOWN`, so it is `no_verdict`. The message
  names the stages that failed.
- **`post`** becomes `not_posted` when a review ends without having posted.
- **Where it is noted.** Every review with findings or a verdict is saved through `CliPersist.run()`, once the
  merge-step gate uses it too, and that is where it is added to `reviews`. Exit codes do not tell the failures apart,
  so each place that ends a review with one of these kinds sets it on the `ReviewJob`. The decorator catches
  whatever ends the command and writes the end, with `null` when no kind was set. In a foreground review there is
  no `ReviewJob` and nothing is noted.
- **A provider failure** is not a review, so nothing is added to `reviews`, and `failure.message` is the provider's
  error. A review that is named after a slice or an initiative also writes a failure file, as today, and the message
  names it. A pull request review and an unnamed one write none.
- If the end cannot be written, the error is in the log and the record reads as orphaned once the process is gone.
- An orphaned review lists the parts that were saved before it was cut off. If its `post` is `pending`, the post may
  or may not have been made. Starting the review again with `--post` is safe: it updates squadron's comment and does
  not repeat a thread.

### D7 — The outcome document
Status: decided

`sq runs wait <id>` looks for a run with the id and then for a review. A review has the outcomes `completed`,
`failed`, `timed_out`, `orphaned`, `unreadable` and `unknown_status`, with the exit codes a run has.

A review's document has every key of a run's, so one reader serves both:

| Key | For a review |
|---|---|
| `kind` | `review`. A document for `not_found` or `unreadable` keeps its two keys and has neither this nor `review` |
| `review` | New: `type`, `target`, `model` and `post`. `null` for a run |
| `reviews` | One entry per saved file, in the shape a run's reviews have. `template` is `code` for a pull request, `step` and `round` are `null` |
| `failure` | `kind` and `message` as in D6; `step` and `agent_text` are `null` |
| `untrusted_text` | `["failure.message"]` |
| `pipeline`, `checkpoint`, `unfinished_pause`, `resume_options` | `null` |

### D8 — Listing and pruning both kinds
Status: decided

- **`sq runs list --kind run|review|all`**, with `run` as the default. Amoeba and `/sq:monitor` call
  `sq runs list --json` without a filter. Amoeba requires a pipeline name in every entry, and one entry without it
  makes it reject the whole list.
- The table then prints one line on stderr when reviews were left out: how many, and `--kind all`. `--json` does not, and neither does a list with `--pipeline`, which has no reviews either way.
- An entry for a review has a run's keys, with `pipeline`, `params`, `active_step`, `checkpoint`,
  `unfinished_pause` and `resume_options` as `null`, an empty `untrusted_text`, and the key `review` of D7 with `verdict` added, the
  worst one of its files. Both kinds are sorted together, newest first.
- Without `--all`, a review is listed until it has completed. `--project` works as for runs. `--pipeline` leaves
  reviews out.
- **`sq runs prune --kind`** has the same values and default, so a command that prunes runs today removes
  nothing else. Ids are looked up in both kinds, and `--kind` with ids is a usage error, as `--status` is. The
  rules are those of runs, with the categories a review can have: `failed`, `orphaned` and `unreadable`, which are
  selected by default, and `completed`, `stale` and `unsupported-schema`, which are not. A review has no pipeline to
  load, so it is never `unavailable`.
- Pruning a review deletes its record and its log. Both paths are built from the id. The paths in `reviews` are
  never used for deleting.
- Nothing else removes a record. `docs/COMMANDS.md` says that finished ones stay until they are pruned.

### D9 — `start_review`
Status: decided

One tool for the five types, since an agent chooses by the request and not by the type. It runs
`sq review <type> --background` in `directory`, with the bound and error form of `start_pipeline`.

| Argument | Used by | Meaning |
|---|---|---|
| `directory`, `review_type` | all | Required |
| `target` | all | A slice or initiative index, a document path, or a pull request. Required for `slice`, `tasks` and `arch` |
| `against` | `slice`, `tasks` | The parent document, when `target` is a path |
| `diff` | `code` | A git ref or range |
| `model` | all | A model alias or a recipe |
| `post`, `inline` | `pr` | Both default to `false` |

- **No value can become an option.** The command is built as in 483 (D9): every value as `--name=value`, then `--`,
  then `target`. A `target` of `--post` is then the name of a branch or a file. Without `--`, `sq review pr` would
  read it as its option and post.
- The tool checks only this table: an argument that the type does not have, or a missing one that its command
  requires, is `invalid_arguments`. The rest is left to `sq`, so a shell caller gets the same answer: `inline`
  without `post`, a `pr` without a target, and a `code` with nothing to look at (D3).
- **Posting** happens only with `"post": true`; `--post` is added for nothing else. The tool's description says that
  this publishes to the pull request under the user's account.
- Hints: destructive and open world, because it replaces the previous review file and can publish.
- The other options stay in the shell.
- `list_runs` shows both kinds, as 483 announced, so from this slice on it is `sq runs list --kind all --json`, and
  its parity test compares it with that. Its `limit` counts both. With `pipeline` it has runs only, as the command.
  `check_run` takes either id. Neither gets a new argument.
- `resume_run` with a review's id gives `run_not_found`.

**Texts.** The capability file gets one new sentence and two changed ones:

| Tool | Sentence |
|---|---|
| `start_review` | Starts a review of a document, code or a pull request in the background and returns its id. |
| `list_runs` | Lists running and resumable runs, and background reviews, for one project or for all. |
| `check_run` | Reports where a run or a review stands: its status, pause, failure and reviews. |

`instructions` get the sentences of `review-work`, a first line that names reviews, and this after the order of
calls. They stay under 2,000 characters.

```
Follow a review with check_run too, then read its file with read_review.
A review never pauses and cannot be resumed: start it again.
```

## Implementation Details

### API Contracts

The receipt:

```json
{
  "kind": "review",
  "started": true,
  "run_id": "review-20261224-slice-1a2b3c4d",
  "pipeline": null,
  "resumed": false,
  "review": {"type": "slice", "target": "484"},
  "working_directory": "/path/to/app",
  "log_path": "<home>/.config/squadron/background-reviews/review-20261224-slice-1a2b3c4d.log",
  "pid": 4242,
  "failure": null
}
```

The parts of the outcome document that differ from a run's:

```json
{
  "run_id": "review-20261224-slice-1a2b3c4d",
  "outcome": "completed",
  "kind": "review",
  "review": {"type": "slice", "target": "484", "model": "haiku-xhigh", "post": null},
  "reviews": [
    {
      "path": "/path/to/app/project-documents/user/reviews/484-review.slice.example.md",
      "paths": null, "template": "slice", "verdict": "CONCERNS", "step": null, "round": null,
      "counts": {"fail": 0, "concern": 2, "note": 1, "pass": 0}
    }
  ]
}
```

### Migration Plan

`RunOwner` and `RUNNING_STATUS` move from `state.py` to `owned_record.py`, and five fields of `RunState` move to
its base class. Importers are updated and nothing is re-exported. The keys of the run-state file stay the same,
so older files load, and an older `sq` reads new ones. A test loads a state file written before the change and
compares every value.

## Integration Points

### Provides to Other Slices

- No planned slice depends on this one.
- **Amoeba** sees two additions, both `null` in what it reads today: `review` in the outcome document and in
  each listing entry. Its models ignore unknown keys.

### Consumes from Other Slices

- See Interfaces Required. The start document's key `review` and the five failure kinds marked new in D3 extend
  482's contract. 483 passes both through, and its output schemas get the new top-level key.

## Success Criteria

### Functional Requirements

- A review started with `--background` finishes and saves its file after its terminal is closed and every process under
  the caller is killed, within the limit of 482 (D2). Shown for `slice` in a test and for `arch` live.
- For each of the five types, with a stubbed model answer, a background review writes the file that a foreground
  review writes for the same settings: same path, and same content apart from dates and durations. This is for
  reviews that the foreground saves; the others follow D5.
- Each kind in D3 comes back for its cause, with no record, log or worker left. Each row of D6 gives its status.
- `sq runs list` and `sq runs prune` without `--kind` print and remove what they do now when there are background
  reviews, except for the one line on stderr that the table of `list` adds.
- `start_review` for a pull request makes no write to the host unless `post` is `true`. A test with a fake host
  covers both cases and the default. The live check is walkthrough step 5.

### Technical Requirements

- A foreground review leaves the records directory untouched, and its existing tests pass unchanged except for
  imports.
- Existing keys of the outcome document, the listing and the start document keep their names and values for runs.
  The test of a listing entry's exact keys in `test_runs_command.py` gains `review`.
- Every background start prints its receipt or failure within 35 seconds, for all five types (482, D3).
  `start_review` answers within the 45 seconds of 483.
- The parity, decoy-directory and schema tests of 483 cover `start_review`, and `list_runs` and `check_run` with a review.
- The start tests use real processes, a temporary `HOME` and 482's stub model server. No test calls a real model.
- `ruff format`, `ruff check`, `pyright` and the full test suite are clean.
- `docs/COMMANDS.md` has the option, the three kinds, the ends of D6, the records directory and `--kind`.
  `docs/MCP.md` has the tool. The overview page says how to start and follow a review in the background, within its
  word limit. The CHANGELOG has an entry.

### Integration Requirements

- From a session with only the MCP server, an agent starts a review, and a second session finds it and reads its
  findings.

### Verification Walkthrough

Run on 2026-12-26 on macOS, from the squadron checkout, in one shell for all steps. It needs `jq`, `cf`, `claude` with a
login, and for step 5 `gh` with one. Each review is one short haiku call. Ids, verdicts and the scratch directory
(here `$demo`) differ from run to run. `sq runs wait` and `sq runs list` also write lines to stderr, which are left out here.

**1. A scratch project.**

```bash
repo=$PWD; export SQ="$PWD/.venv/bin/sq"; demo=$(cd "$(mktemp -d)" && pwd -P); cd "$demo" && git init -q .
mkdir -p project-documents/user/architecture
printf -- '---\ndocType: architecture\n---\n\n# Architecture: Demo\n\nOne command prints the time.\n' \
  > project-documents/user/architecture/100-arch.demo.md
git add -A && git -c user.name=t -c user.email=t@t commit -qm init
```

**2. Close the terminal and kill everything under it.**

```bash
python3 - > receipt.json <<'EOF'
import os, pty, signal
shell, terminal = pty.fork()
if shell == 0:
    os.execvp("bash", ["bash", "-c", "$SQ review arch 100 --model haiku --background; sleep 60"])
seen = b""
while b"\n}" not in seen:
    seen += os.read(terminal, 4096)
os.killpg(shell, signal.SIGKILL); os.close(terminal); os.waitpid(shell, 0)
print(seen.decode().replace("\r", ""))
EOF
id=$(jq -r .run_id receipt.json); jq -c '[.kind, .started, .review.target]' receipt.json
$SQ runs wait $id --json --timeout 0 | jq -c '[.status, .liveness]'
$SQ runs wait $id --json | jq -c '[.kind, .status, .reviews[0].verdict, .reviews[0].path]'
```

```
["review",true,"100"]
["running","live"]
["review","completed","CONCERNS","$demo/project-documents/user/reviews/100-review.arch.demo.md"]
```

The file exists, although the terminal and every process under the shell were killed right after the receipt.

**3. A review without a name, and a second one of the same target.**

```bash
doc=project-documents/user/architecture/100-arch.demo.md
u=$($SQ review arch $doc --model haiku --background | jq -r .run_id)
a=$($SQ review arch 100 --model haiku --background | jq -r .run_id)
$SQ review arch 100 --model haiku --background | jq -c '[.failure.kind, .failure.holder.run_id]'
$SQ runs wait $a --json | jq .status; $SQ runs wait $u --json | jq -r '.reviews[0].path'
```

The second id is the one in `$a`:

```
["review_running","review-20261226-arch-aaf37ca0"]
"completed"
/Users/manta/.config/squadron/reviews/unnamed/review-20261226-arch-cd1634b5.md
```

**4. Listing and pruning.**

```bash
$SQ runs list --all --json --project "$demo" | jq length
$SQ runs list --all --json --project "$demo" --kind all | jq -c '.[] | [.kind, .review.target, .review.verdict]'
$SQ runs prune $id $a $u --yes; ls project-documents/user/reviews ~/.config/squadron/reviews/unnamed/$u.md
```

```
0
["review","100","CONCERNS"]
["review","project-documents/user/architecture/100-arch.demo.md","FAIL"]
["review","100","CONCERNS"]
Removed 3 review(s).
/Users/manta/.config/squadron/reviews/unnamed/review-20261226-arch-cd1634b5.md

project-documents/user/reviews:
100-review.arch.demo.md
archive
```

`prune` prints a table of the three before it removes them. The saved files stay. Without `--json` and `--kind`, `sq runs list
--all --project "$demo"` says `3 reviews are not listed: add --kind all.` on stderr before the prune. Remove the unnamed file by hand
when done.

**5. Posting only when asked.** The slice plan asks for a live check on a test pull request. The step opens a draft
one for this, from a worktree of its own, and closes it.

```bash
cd "$repo"; git fetch -q origin main; tree=$(mktemp -d)/pr; branch=scratch/484-post-$$
git worktree add -q -b $branch "$tree" origin/main; cd "$tree"
printf 'def mean(values):\n    return sum(values) / len(values)\n' > scratch_mean.py
git add scratch_mean.py; git commit -qm "chore: add scratch file for the slice 484 check"; git push -q origin $branch
url=$(gh pr create --draft --base main --head $branch --title "scratch: slice 484 check (do not merge)" \
  --body "Opened and closed by the check of slice 484."); n=${url##*/}
for post in "" --post; do
  p=$($SQ review pr $n --model haiku $post --background | jq -r .run_id)
  $SQ runs wait $p --json | jq -c '[.status, .review.post]'
  gh api "repos/{owner}/{repo}/issues/$n/comments" --jq length; $SQ runs prune $p --yes
done
gh pr close $n; git push -q origin --delete $branch
cd "$repo"; git worktree remove --force "$tree"; git branch -D $branch
```

Apart from the messages of `git`, `gh` and `prune`:

```
["completed",null]
0
["completed","posted"]
1
```

The first review made no comment, the second one. The saved review is in the worktree and goes with it. The pull request
of this run was #432. It is closed, and its branch is deleted.

**6. The tool.** The server comes from a wheel, and each `ask` is a new session that has only this server.

```bash
out=$(cd "$(mktemp -d)" && pwd -P); uv build --wheel -o "$out"
uv venv -q "$out/env" && VIRTUAL_ENV="$out/env" uv pip install -q "$out"/*.whl
jq -n --arg c "$out/env/bin/sq-mcp" '{mcpServers: {squadron: {command: $c}}}' > "$out/mcp.json"
ask() { (cd "$out" && claude -p "$1" --model haiku --no-session-persistence --setting-sources "" \
  --strict-mcp-config --mcp-config mcp.json --tools "" --allowedTools "mcp__squadron" < /dev/null); }
ask "Start a review of the architecture document 100 in $demo with the model haiku. Reply with its id and stop."
sleep 30
ask "Which squadron reviews are there in $demo, finished ones included? Give the verdict and the first finding."
rm -rf "$demo" "$out"
```

The wording is the agent's own. What counts is that both name the same review, and that the finding is from its file:

```
Review id: `review-20261226-arch-f65a14d4`
...
- **Review:** architecture review of initiative 100 (`review-20261226-arch-f65a14d4`), run on 2026-12-26, status completed.
- **Verdict:** FAIL (2 fail, 3 concern, 2 note, 0 pass).
- **First finding (F001, FAIL):** "No interface is defined for the one command." ...
```

The record of this review stays until `sq runs prune <id> --yes`.

**7. The tests.** `uv run pytest tests/cli tests/pipeline tests/mcp_server -q` passes: 6,874 tests, in about 15 minutes. Some of
them start real processes and can fail when several test runs share the machine.

### Test Cases

- A foreground review of each type: no record, and no records directory is created.
- `sq review slice 484 --max 2 --background`, and each other refused option: `invalid_parameter`, and no worker.
- An unknown model for a pull request review: `classification_failed`, before anything is fetched.
- A missing key for one reviewer of a recipe: `missing_credential`, naming the reviewer.
- `sq review code --diff HEAD --background`: `nothing_to_review`. With a ref that does not exist: `invalid_parameter`.
- A pull request that does not exist: `target_not_found`. `gh` is not signed in: `missing_credential`. No `gh`:
  `gh_missing`. The host does not answer: `host_failed`, before the start's bound.
- No `git` on `PATH`, for `pr` and for `code` with a diff: `git_missing`, and no receipt.
- A rules file that does not exist, for `code` and for `pr`: `invalid_parameter`, and nothing is fetched.
- `sq review pr --background` without a target, and with a blank one: `missing_parameter`.
- The fetch of a pull request takes longer than the start's bound: a receipt, then the review goes on.
- The fetch fails: a receipt, then `failed` with `git_failed`.
- A pull request with nothing to review: a receipt, then `failed` with `nothing_to_review`.
- A task file with a merge step: `completed` with FAIL, and no model call.
- Split task files where the provider fails on the second: `failed` with `provider_error`, and `reviews` has only
  the first file.
- A FAIL verdict: `completed`, and `sq runs wait` exits 0. An UNKNOWN verdict: `failed`, `no_verdict`, exit 1.
- The reviews directory is not writable and the verdict is FAIL: `failed`, `not_saved`.
- The review is saved and the post is refused by the host: `post_failed`, `post` is `not_posted`, and `reviews` has
  the file.
- The judge's provider fails: `judge_failed`, `post` is `not_posted`, and `reviews` has the file.
- `--judge` drops the finding behind a FAIL: `reviews` has the verdict of the saved file.
- The worker is killed during the model call: `orphaned`, and a new review of the same target starts.
- The process is stopped until its heartbeat is overdue: `stale`, and a new review of the same target is refused.
- Two background starts for one slice at the same moment: one receipt, one `review_running`.
- Slice 484 by number, and then its design by path: `review_running`. Without Context Forge, the path alone: a
  receipt with the path as its target.
- The same slice number in another project or worktree, or another review type: not refused. The same pull request
  from two checkouts: `review_running`.
- Two reviews of `--diff main` at the same time: both run, each with its own file `reviews/unnamed/<id>.md` with
  `targetKind: unnamed`. `UnnamedTarget` passes the checks in `test_save_target.py`. Pruning both keeps the files.
- The provider fails for a pull request review and for an unnamed one: `provider_error` with the provider's error, and
  no file.
- `sq runs list --json` with a running review: no entry for it. `sq runs prune --yes` with a failed review: it stays.
- `sq runs prune --kind review --yes` with a completed, a failed and a stale review: only the failed one goes.
- A background review while a run holds the run lock: it starts.
- `sq runs prune <id>` of a live review: refused, as for a run. Of a finished one whose saved file was moved:
  record and log are removed.
- A damaged record: `sq runs wait` exits 6, the list with `--kind all` shows the other entries, a new review starts,
  and `sq runs prune --kind review` selects it as `unreadable`. One with a newer schema version: only with
  `--status unsupported-schema`.
- A stale review is pruned by id while its process goes on, and a new review of the target starts: both save, the
  earlier file is in `archive/`, and the pruned record does not come back.
- The write that adds a saved file to the record fails once: the record has the file after the next write.
- The worker is killed during the post: `orphaned`, `post` is `pending`, and `reviews` has the file.
- `start_review` with `post` for `code`, or `slice` without `target`: `invalid_arguments`, and `sq` is not started.
  With `inline` and no `post`: `invalid_parameter` from `sq`.
- `start_review` with `review_type` `pr`, `target` `--post` and `post` `false`: `sq` gets `--post` after `--`, the answer is
  `target_not_found`, and nothing is posted.
- `list_runs` with more runs and reviews than `limit`: the newest of both kinds, and `omitted` has the rest.

## Risk Assessment

### Technical Risks

- Every pipeline author and session uses `sq review`, and the slice puts a wrapper around its five commands and
  changes how some of their exits are raised.

### Mitigation Strategies

- The wrapper does nothing without `--background` or a hook, and the existing tests of the review commands run
  unchanged. A prototype of the wrapper kept Typer's options, usage errors and exit codes.

## Implementation Notes

### Development Approach

1. `owned_record.py`, and liveness and wait over it, with the tests of runs unchanged but for imports.
2. The record, its store and `work_records.py`; then `--kind` and the review form in `sq runs`.
3. `StartFailure` in the review commands, the reviewer function and the split of the pull request fetch, with the
   foreground tests unchanged.
4. `ReviewJob` and `--background`, first for `slice`, then the others, `pr` last.
5. `UnnamedTarget`.
6. `start_review`, the two read tools, the sentences and `instructions`.
7. The docs, the CHANGELOG and the walkthrough.

Relative effort: 3/5.

### Special Considerations

- `review.py` has 1,662 lines. It gets the option, the decorator and the converted exits; everything new is in
  its own module.
- The log can hold text from a pull request and from the model. `failure.message` can quote it, which is why it is
  in `untrusted_text`.
