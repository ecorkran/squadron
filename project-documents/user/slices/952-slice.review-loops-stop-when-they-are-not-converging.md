---
docType: slice-design
slice: review-loops-stop-when-they-are-not-converging
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies:
- 438-pause-a-review-loop-on-a-parent-conflict
- 915-loop-checkpoint-pause-resume-correctness
interfaces: []
dateCreated: 20261213
dateUpdated: 20261213
status: complete
turns: 35
promptTokens: 2751590
cachedTokens: 2566099
cacheWriteTokens: 185439
completionTokens: 55663
durationSeconds: 529.8
costUsd: 5.707538
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-fable-5-2:
    rounds: 3
    costUsd: 5.707537200000001
    completionTokens: 55663
revision_number: 2
---

# Slice Design: review-loops-stop-when-they-are-not-converging

## Overview

A review-and-revise loop that is not getting closer to passing keeps spending rounds, then pauses as `loop_exhausted` and offers another round. In run `run-20261212-p4-6ed8e585` a slice design of about 470 lines was reviewed at FAIL three times with 27, 24 and 31 findings. Each revise fixed the last review's findings and the next review found as many new ones (slice plan entry 952).

This slice makes a loop compare its two latest reviews before it spends a revise round, and again when it runs out of rounds. When the later review is no better than the earlier one, the run pauses with its own checkpoint kind, `not_converging`. The pause reports the finding counts of both reviews and the size of the document against a configured limit, and says to split the document when it is over the limit.

## Value

- A run stops spending rounds on a document that revising is not improving. The motivating run would have stopped one revise and one review earlier.
- The pause says why the loop stopped and, when the document is too big, that the fix is a split. Today it says only `loop exhausted at FAIL`.
- `/sq:monitor` can tell this pause from an ordinary exhausted loop and does not resume it.

## Technical Scope

Included: the loop option `on_not_converging: checkpoint`, the check, the `not_converging` checkpoint kind and its record, the config key `pipeline.document_max_lines`, the `sq run` pause text, the `/sq:monitor` branch, and the docs. The Component Structure table lists every file.

Excluded:

- Review models, review defaults and review templates.
- Splitting a document automatically.
- The single-step `loop:` sub-field form, and loops nested in `each` or `fan_out`.
- Tasks loops and code loops in the shipped pipelines (D3).
- Any new resume flag (D6).
- Amoeba. It reads `checkpoint.kind`; this slice documents the new kind and changes nothing in that repository.

## Dependencies

### Prerequisites

- Slice 438 (parent-conflict pause), complete. This slice follows its shape: a loop key, a pause before a round, flat fields on `CheckpointState`, a `CheckpointKind`.
- Slice 915 (loop pause and resume), complete: `StepState.iteration` and `_seed_resume_outputs`.

### Interfaces Required

- `ActionResult.findings` of a review action: `StructuredFinding` dicts whose `severity` is lowercase (`fail`, `concern`, `note`, `pass`; `review/models.py`). Run state stores the same dicts.
- `review_input_files`, `review_file`, `latest_review` in `pipeline/actions/review_outputs.py`.
- `LoopCondition.met_by_verdict` in `pipeline/loop_config.py`.
- `split_document` in `documents/frontmatter.py`.
- `get_config` and `check_positive_int` in `config/manager.py`.

## Architecture

### Component Structure

| Component | Change |
|---|---|
| `pipeline/convergence.py` (new) | Severity counts, the convergence decision, the document size, the `NotConvergingPause` dataclass. Facts only: no message text, no executor or state imports. |
| `pipeline/loop_config.py` | `NOT_CONVERGING_KEY`, `LoopConfig.on_not_converging`. `ParentConflictBehavior` is renamed `LoopPauseBehavior` (one name, no alias), and one parser takes the key name and serves both keys. The three test modules that import the old name are updated: `tests/pipeline/test_builtin_pipelines.py`, `test_loop_validation.py`, `test_review_revise.py`. |
| `pipeline/steps/loop.py` | `NOT_CONVERGING_KEY` joins `_KNOWN_KEYS`; the existing choice check covers both keys; the D4 errors. |
| `pipeline/loader.py` | `parent_conflict_key_errors` keeps its name and checks both keys. |
| `pipeline/executor.py` | `_run_loop_rounds` tracks the previous review and calls the check in two places; `StepResult.not_converging`; `_seed_resume_outputs` restores a not-converging pause's rounds at any round (D6). |
| `pipeline/state.py` | `CheckpointState.compared_reviews`, `.document_path`, `.document_lines`, `.max_lines`, property `not_converging`; `RunState.paused_not_converging(step)`; the pause write reads `step_result.parent_conflict or step_result.not_converging` for verdict, review file and resume round. |
| `pipeline/run_outcome.py` | `CheckpointKind.NOT_CONVERGING`; `checkpoint_document` reads round, review file and verdict from the record for this pause too, and adds `convergence`; each `reviews` entry gains `counts` (D5). |
| `pipeline/review_revise.py` | Removes `on_not_converging` from the composed loop, beside `on_parent_conflict`. |
| `replay/outcome.py`, `benchmark/replay_outcome.py`, `stats/producer_units.py` | The two replay readers treat this pause as an exhausted loop, and `loop_rounds` stops counting a round that did not run (D3). |
| `config/keys.py` | `pipeline.document_max_lines`. |
| `cli/commands/run.py` | `_display_recovery` prints the pause from the in-memory `StepResult.not_converging`, with the command lines (D8), which it formats with one helper shared with `_print_parent_conflict`; the implicit-resume branch tests either pause; `_confirm_new_run_over_conflict` takes the text to print and loses its `question` assert. |
| `data/pipelines/P4.yaml`, `P45.yaml`, `P456.yaml` | Design loops set `on_not_converging: checkpoint`. |
| `commands/sq/monitor.md`, `commands/agents/sq-monitor/SKILL.md` | A branch for `kind` `not_converging`. |

## Technical Decisions

### D1 — The convergence rule
Status: decided

The check compares the loop's two latest reviews, `earlier` and `later`. If their `review_input_files` differ they are reviews of different documents and it returns `None`.

A finding's severity is read as `Severity(str(value).upper())`, the way `parent_conflict.py` reads it. `fail` is the number of FAIL findings and `concern` the number of CONCERN findings. NOTE and PASS findings do not enter the rule. Findings are never matched between reviews by id or text.

The loop is not converging when all of these hold:

- both verdicts fall short of the accept condition, which is `accept_if` when the loop sets it and `until` otherwise;
- `later.fail >= earlier.fail`;
- `later.fail + later.concern >= earlier.fail + earlier.concern`.

A round that lowers either number is converging, however many findings remain.

A review with no verdict, or one that falls short with `fail + concern == 0`, cannot be compared, and the check returns `None`.

By the slice plan's numbers for the motivating run, the first two reviews count FAIL 2 and 2, FAIL plus CONCERN 10 and 12, so the loop pauses before its second revise.

Rejected:

- Using the findings-addressed judge. `P4`, `P45` and `P456` do not run it, and by the slice plan's account each revise in the motivating run did fix the previous findings.
- A rule over three or more reviews. It would spend at least one more round before it could stop a loop the two-review rule already stops.

### D2 — Where the check runs
Status: decided

Two places in `_run_loop_rounds`, both only when `on_not_converging` is set. The earlier review is `latest_review` of `prior_outputs` at loop entry; after each round that round's review becomes the later one and the one before it the earlier. Resume re-inserts restored results so the latest review is last.

- **Before a round**, after the parent-conflict check, and never before the first round this process runs (`iteration == start_iteration`). A fresh loop has at most one review of its document at round 1. On a resume the resumed round runs unchecked: it is the round the Project Manager chose to run, or one an earlier process had already checked.
- **At exhaustion**, after the parent-conflict check and before `_loop_exhaust_result`. A final review that meets the accept condition makes the check return `None` (D1), so `_loop_exhaust_result` accepts as it does today. Otherwise a not-converging loop pauses as `not_converging` in place of its `on_exhaust` behavior, with `exhausted=True`.

The parent-conflict check goes first in both places because a ruling is new information a revise round has not had.

On a pause the loop reads the document size with `asyncio.to_thread`, logs one WARNING with the reason, and returns a `PAUSED` `StepResult` carrying the pause. The pause before round N records `iteration=N`, so a resume re-enters at round N, as a parent-conflict pause does. Round N-1 is already committed, because D4 requires `commit_each_iteration`.

### D3 — A loop option, set on the shipped design loops only
Status: decided

`on_not_converging: checkpoint` is a loop key with one valid value. Absent means no check, so every existing pipeline behaves as before.

`P4`, `P45` and `P456` set it on their design loops. Tasks loops and code loops do not: the split advice and the single size limit are written for design documents (a task file is long by nature), and a code loop reviews a diff that has no document size.

Callers that run P4's loop without a resume path:

- `sq review <kind> --max` copies P4's loop and writes no resumable state. `build_review_revise_definition` removes the key, as it removes `on_parent_conflict`.
- The replay runner regenerates designs with P4, and a pause ends the replay. Both readers treat this pause, before a round or at exhaustion, as an exhausted loop: `read_outcome` passes `_decide` whether `state.paused_not_converging(loop step)`, and `_decide` then returns `EXHAUSTED`; `benchmark/replay_outcome.py` returns `COMMITTED` for the kind when HEAD moved. A pause before a round records its finished rounds as `prior_round_results` and no `action_results`, so `loop_rounds` (`stats/producer_units.py`) returns the loop's `iteration` when `action_results` is not empty and `iteration - 1` otherwise. That also corrects the count for a parent-conflict pause.

Rejected: applying the check to every review loop. It would change user pipelines without their asking.

### D4 — Validation
Status: decided

Load-time errors, each naming the step and the key:

- the key on a `loop:` sub-field, or on a loop inside another step (same rule and reason as `on_parent_conflict`: the container builds its own result and would lose the pause record);
- the key on a loop whose `until` is absent or is `action.success`, or whose `accept_if` is `action.success`;
- the key on a loop without `commit_each_iteration: true` (the same rule `resolve` has);
- the key on a loop whose body has a gate: the gate decides `until`, and D1 reads reviews;
- a value other than `checkpoint`.

### D5 — The pause record and the checkpoint JSON
Status: decided

There is one pause type, `NotConvergingPause`, a frozen dataclass in `convergence.py` like `ParentConflictPause`: `review_file`, `resume_round`, `verdict` (the later review's), `compared_reviews` (the two reviews of D1, each with its verdict and its count of every severity), `document_path` and `document_lines` (the later review's input file, the first when it lists several, and its line count), `max_lines`, and a property `split_advised`: `max_lines` and `document_lines` are both set and the count is greater than the limit.

`CheckpointState` stores it flat, as it stores a parent conflict: the existing `review_file`, `resume_round` and `verdict` fields, plus four new optional fields, `compared_reviews`, `document_path`, `document_lines` and `max_lines`. `CheckpointState.not_converging` is `compared_reviews is not None`; `question` stays unset, so `parent_conflict` stays false. A state file from before this slice has none of the four and loads unchanged. `reason` holds `loop <step> is not converging (paused before round N)`, or `(exhausted at round N)`.

`_checkpoint_kind` returns `NOT_CONVERGING` when `recorded.not_converging`, after the parent-conflict test and before `step.exhausted`.

`checkpoint_document` adds `convergence` (`null` for every other kind) from the record:

```yaml
convergence:
  compared_reviews:   # the two reviews the rule compared, earlier first
    - { verdict: FAIL, fail: 2, concern: 8, note: 15, pass: 2 }
    - { verdict: FAIL, fail: 2, concern: 10, note: 11, pass: 1 }
  document: { path: <project-relative path>, lines: <int or null> }
  max_lines: <int or null>
  split_advised: <bool>
```

The counts of every round are reported in the top-level `reviews` of the same JSON, which already lists every review of the run with its round: each entry gains `counts`, the same four numbers.

### D6 — Resume
Status: decided

No new flag. `sq run --resume <id>` runs one more round: the round the pause stopped before, or at an exhaustion pause the loop's last round again. The check is skipped before that round and runs again after it. `--decision accept` and `--instructions` do what they do for any paused loop.

`_seed_resume_outputs` restores the paused loop's rounds at any round when `state.paused_not_converging(step)`, as it does for a parent-conflict pause. Without that, a `max: 1` loop resumed at round 1 would revise from, and accept on, the review from before the loop.

Splitting is manual. The Project Manager replaces the slice's entry in its slice plan with one entry per part, each with its own index, and starts `sq run P4 <index>` for each. The paused run is not resumed: a resume would revise from, or accept on, a review of the unsplit document.

An interactive `sq run` that finds this paused run shows the pause and asks `Start a new run instead?` (default no), as it does for a parent conflict.

### D7 — Document size and its config key
Status: decided

`pipeline.document_max_lines`: int, default `None`. When `on_not_converging` is set the loop reads it once at loop entry with `get_config`, passing the run's working directory (the executor's `effective_cwd`, as `read_cost_cap` gets it), never the default `"."`: `None` means unset, and any other value goes through `check_positive_int`, so a bad value fails the step before any round is spent. `sq run` also reads it before it creates or claims a run whose loop sets the key, so a bad value is refused with the run untouched: a paused run stays paused.

The document's size is the number of lines in the body `split_document` returns (the whole text when it returns `None`). The document path resolves against the same run directory. The read catches `OSError` and `UnicodeDecodeError`.

### D8 — What `sq run` prints
Status: decided

`_display_recovery` finds `StepResult.not_converging` on the result, as it finds a parent conflict, and a `_print_not_converging` helper in `cli/commands/run.py` builds all of the text, command lines included. No state file is read. Shape:

```
Loop <step> is not converging (paused before round 2).
  verdict  FAIL  CONCERN  NOTE  PASS
  FAIL     2     8        15    2
  FAIL     2     10       11    1
Document: <path>: 250 lines (limit 300).
Review: <review file>
Run one more round anyway:  sq run --resume <run-id>
Accept the document as is:  sq run --resume <run-id> --decision accept
```

With the key unset the document line ends `(no limit set: pipeline.document_max_lines)`. When `split_advised` is true the two command lines are not printed, and the document line is followed by:

```
Over the limit. Split this slice into smaller slices in its slice plan and run each one; do not resume this run.
```

### D9 — `/sq:monitor`
Status: decided

A new branch under exit 3, placed before the generic `review_file` branch so that branch's resume never applies:

- `kind` is `not_converging`: do not resume the run and do not edit the document. Report the two reviews' counts, the document size and the limit. If `convergence.split_advised` is true, recommend the split. Otherwise evaluate the latest review as in Step 4, say which findings are valid and important, and give the plain resume and `--decision accept` commands. Go to Step 7.

## Integration Points

### Provides to Other Slices

- `checkpoint.kind: not_converging` and `checkpoint.convergence` in the run JSON.
- `on_not_converging` as a loop key any pipeline can set.

### Consumes from Other Slices

- Slice 438's pause path (`StepResult` pause field, `CheckpointState` record, the loader's top-level-loop rule).
- Slice 915's resume round (`StepState.iteration`, `_seed_resume_outputs`).

## Success Criteria

### Functional Requirements

- Each line under Test Cases holds, and a loop without the key behaves exactly as before.
- `P4`, `P45` and `P456` carry the key on their design loops and pass strict validation (`tests/pipeline/test_builtin_pipelines.py`, which validates every shipped pipeline with `strict=True`).
- Both monitor files have the `not_converging` branch.

### Technical Requirements

- `ruff format`, `ruff check`, `pyright` clean; `convergence.py` under 300 lines.
- One test asserts the WARNING logged at the pause, and one the WARNING for a pair that cannot be compared.

### Integration Requirements

- `docs/COMMANDS.md` lists the new kind, the `convergence` object and `counts` on each `reviews` entry, and says a consumer must not resume a paused run whose `kind` it does not know.
- `docs/PIPELINES.md` documents the key, the rule and the config key, and its recovery table gets a `not_converging` row above "Any other checkpoint": when `split_advised`, split the slice in its slice plan and run each new slice; otherwise `--decision accept` or a plain resume.

### Verification Walkthrough

Step 1 was run on 20261213 at the end of Phase 6, from the repository root. Step 2 has not been run: it needs a real design loop that stops converging.

1. Validation:

   ```bash
   .venv/bin/sq run P4 952 --validate --strict
   ```

   ```
   Pipeline 'p4' is valid.
   ```

   Exit 0. `P45` and `P456` report valid the same way.

   Then validate a scratch copy of `P4.yaml`, outside the repository, with the loop's `until` set to `action.success`:

   ```bash
   scratch=$(mktemp -d)
   sed -E 's/^(      until: ).*/\1action.success/' src/squadron/data/pipelines/P4.yaml > "$scratch/P4-scratch.yaml"
   .venv/bin/sq run "$scratch/P4-scratch.yaml" 952 --validate --strict
   ```

   ```
   Validation errors for 'p4-scratch':
     on_not_converging: loop step 'loop-1': 'on_not_converging' needs a review 
   threshold in 'until', got: 'action.success'
   ```

   Exit 1.

2. A live pause, when one occurs on a real `sq run P4 <slice>`. Set a limit first if split advice is wanted:

   ```bash
   sq config set pipeline.document_max_lines 300
   sq runs wait <run-id> --json
   ```

   Exit code 3; `checkpoint.kind` is `not_converging`; `checkpoint.convergence.compared_reviews` has two entries. `sq run` printed the D8 text when it paused. `/sq:monitor <run-id>` reports the pause and does not resume it.

   Unverified on a live run. The pause, the run JSON and the `sq run` text are covered without an LLM by `tests/pipeline/test_convergence_loop.py`, `tests/pipeline/test_run_outcome.py` and `tests/cli/commands/test_run.py`. The `/sq:monitor` branch is only checked as text (`tests/cli/test_install_commands.py`).

### Test Cases

- First two reviews count (FAIL 2, CONCERN 8) and (FAIL 2, CONCERN 10): pause before round 2, with one revise dispatched.
- Counts are read from findings built by the real `structured_findings` (lowercase severities): same result.
- One review of the document so far: no pause.
- Previous review is of a different file (tasks loop after a design loop): no pause.
- Later review meets `accept_if` but not `until`: no pause; at exhaustion the loop completes as accepted.
- FAIL count drops, FAIL plus CONCERN rises: no pause.
- FAIL count rises, FAIL plus CONCERN drops: no pause.
- Both counts equal: pause.
- NOTE findings rise while FAIL and CONCERN drop: no pause.
- Later review falls short with no FAIL or CONCERN findings: no pause, WARNING logged.
- Earlier review falls short with no findings parsed: no pause, WARNING logged.
- A review in the pair has no verdict: no pause, WARNING logged.
- Not converging at exhaustion: kind is `not_converging`, not `loop_exhausted`.
- Parent conflict and non-convergence both true before a round: the run pauses as `parent_conflict`.
- Resume of a pause before round N: round N runs without a check; a non-converging round N then pauses before round N+1, or at exhaustion when N is the last round.
- `max: 1` loop paused at exhaustion, then resumed: round 1 revises from the review that paused and is compared with it.
- `--decision accept` on the pause: zero rounds, loop completes, `resolve` does not run.
- Producer stats for a loop accepted by decision: the rounds and usage from before the pause are still counted.
- State record: the four new fields round-trip; a state file without them loads and its kind is unchanged.
- Reviewed path is missing, is a directory, or is not UTF-8 at pause time: `lines` is null, WARNING logged, pause still recorded.
- `pipeline.document_max_lines` unset: the loop starts; the size is printed, `split_advised` false, no split advice.
- `pipeline.document_max_lines` set to 0 or a negative number: the loop step fails at entry with an error naming the key.
- The same under `sq run`, fresh or resumed: refused with that error before any run state is written; a paused run stays paused.
- A review in the pair has a finding that cannot be counted (not a mapping, or an unknown severity): no pause, WARNING logged.
- Document's body line count equal to the limit: `split_advised` is false.
- Each D4 error: the key on a sub-field loop, on a nested loop, with `until: action.success`, with `accept_if: action.success`, without `commit_each_iteration`, with a gate in the body, with a value other than `checkpoint`.
- `accept_if` placeholder that resolves to `action.success`: the loop step fails at entry, no round run.
- `sq run` at the pause (pattern: `tests/cli/commands/test_run.py`, the parent-conflict print test): prints both reviews' counts, the document line, and both commands; with `split_advised` it prints the split line and no resume command.
- The loop `sq review slice --max` composes from P4 has no `on_not_converging` key.
- `replay/outcome.py`: a not-converging pause before a round, and one at exhaustion, both read as `EXHAUSTED`; the pause before round 2 reports 2 rounds.
- Run JSON: every `reviews` entry carries `counts` for the four severities.
- Document line count unreadable (null): `split_advised` is false.
- `benchmark/replay_outcome.py`: a `not_converging` pause with commits is `COMMITTED`.
- Interactive `sq run` over a run paused this way: shows the pause and asks about a new run; it does not offer a resume.

## Implementation Notes

### Development Approach

Suggested order:

1. `convergence.py` with unit tests (rule, counts, sizes).
2. `LoopConfig`, the shared behavior type and parser, loop step validation and loader rules.
3. Config key.
4. Executor: the two check positions, `_not_converging_result`, the resume restore.
5. State, `CheckpointKind`, `checkpoint_document`.
6. `sq run` output and implicit resume; `review_revise.py`; the two replay readers.
7. Shipped pipelines, monitor text (both files), docs, CHANGELOG.

Relative effort: 3/5.

### Special Considerations

- `_run_loop_rounds` is already long. The decision, the size read and the result builder live outside it; it gains the previous-review variable and the two calls.
- The run state file of `run-20261212-p4-6ed8e585` is not on this machine, so the motivating numbers in tests come from the slice plan entry.
