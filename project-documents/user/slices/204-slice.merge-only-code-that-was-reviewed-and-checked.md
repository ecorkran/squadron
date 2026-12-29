---
docType: slice-design
slice: merge-only-code-that-was-reviewed-and-checked
project: squadron
parent: project-documents/user/architecture/180-slices.pipeline-intelligence.md
dependencies:
- 196
- 197
- 954
interfaces: []
dateCreated: 20261228
dateUpdated: 20261229
status: not_started
turns: 47
promptTokens: 3308147
cachedTokens: 3022324
cacheWriteTokens: 285785
completionTokens: 48958
durationSeconds: 424.2
costUsd: 3.870449
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.8704492999999998
    completionTokens: 48958
---

# Slice Design: merge-only-code-that-was-reviewed-and-checked

## Overview

`branch: merge` proves three things today: the right branch, a clean tree and checked-off tasks. It does not know which code the review read, and no pipeline runs the project's lint, types or tests itself.

After this slice, a merge needs two facts about the code on the slice branch:

1. **Reviewed.** Every code file the branch would bring to the target is as the last code review read it, and that review's verdict is good enough or accepted by the Project Manager (PM).
2. **Checked.** The project's configured commands passed on exactly this code, with the target's latest commits merged in.

When either fact is missing, the merge step gets it: it reruns the checks, reviews only the difference, and has the implementing model fix what they find, within a bounded number of attempts.

## Value

- Code that changed after its review (a close-out edit, a hand edit during a pause) no longer merges unread.
- A red test suite no longer merges because the agent said it was green.
- A slice that is green alone but red with the target's newer commits is caught before the merge.
- The merge commit states what was reviewed and checked.

## Technical Scope

### Included

- `reviewedTree` in the frontmatter of slice code reviews.
- `checks.commands` and `checks.timeout_s` config keys, a `checks` action and a `checks` step type.
- The merge step: catch-up with the target, checks, review of the difference, fix attempts, comparison, merge.
- The five pipelines that implement and merge a slice: `P6`, `P56`, `P456`, `implement`, `implement-plan`.
- Prompt-only equivalents: `sq _checks` and `sq _branch update`.
- This repository's own `checks.commands` in `.squadron.toml`.
- `docs/PIPELINES.md`, the config reference and the CHANGELOG.

### Excluded

- Signing, an evidence ledger, and the pull request path, where CI runs the checks.
- `fix` and `fix-reviewed`. They commit to the target or to a pull request branch and have no merge step.
- Guessing a project's commands from its files.
- Giving merge conflicts to a model. A conflict still leaves the branch unmerged for a person.

## Dependencies

### Prerequisites

- **196, 197** (complete): the branch steps, `_catch_up`, `git_ops`, the shared body of the code pipelines.
- **954** (complete): the later review round. It reviews `earlier end..this end`, carries the open findings and saves over the same review file. This is the "review only the difference" the merge needs.
- No new packages.

### Interfaces Required

- `review/git_utils.py`: `_snapshot_working_tree` (made public), `changed_paths`, `resolve_slice_diff_range`.
- `pipeline/actions/review_rounds.py`: `resolve_round`, `stamp_range_end`.
- `pipeline/branch_ops.py`: `_catch_up`, `_require_checked_tasks`, `merge_slice_branch`.
- `pipeline/executor.py`: `_execute_loop_step`, the `loop:` sub-field any step may carry.

## Architecture

### Component Structure

```
review/
  code_content.py            NEW     which files count as code; compare two trees; unreviewed paths;
                                     the base tree of a difference review (D1, D2)
  git_utils.py               CHANGED snapshot_working_tree is public
  models.py, persistence.py, saved_review.py
                             CHANGED reviewedTree on the result, in the file and in the reader (D1)
pipeline/
  checks.py                  NEW     run the configured commands; read and write the record (D3, D4)
  merge_gate.py              NEW     merge_problems(): the one answer to "may this branch merge?" (D5)
  actions/checks.py          NEW     ChecksAction
  steps/checks.py            NEW     `checks:` step type, one checks action
  steps/branch.py            CHANGED merge takes review, accept and fix; expands to five actions (D6)
  branch_ops.py              CHANGED update_slice_branch(); merge_slice_branch() calls the gate;
                                     merge message lines
  actions/branch.py          CHANGED `update` op
  actions/review.py, review_rounds.py, review_outputs.py
                             CHANGED `unreviewed_only`; range end stamped on every slice code review;
                                     accepted findings are not carried (D2, D7)
  actions/dispatch.py        CHANGED `feedback: merge` (D6)
  executor.py                CHANGED `when` on any action; a step's `loop:` rounds see earlier rounds;
                                     exhaust reason; accept on a merge step; flag kind (D6, D7)
  prompt_renderer.py         CHANGED renders the merge step's commands (D9)
config/keys.py, manager.py   CHANGED checks keys; list-of-strings type (D3)
cli/commands/checks_run.py   NEW     `sq _checks`
cli/commands/branch_run.py   CHANGED `update`
cli/commands/review.py       CHANGED stamps reviewedTree for `sq review code <slice>`
data/pipelines/              CHANGED the five pipelines
```

### Data Flow

One attempt of the merge step on slice 105:

```
1 dispatch  feedback: merge     nothing to answer → skipped, no model call
2 branch    op: update          commit what the fix left uncommitted
                                tasks all checked? else pause, as today
                                target moved → merge target into the slice branch
3 checks                        a passing record for this code and these commands → reused
                                else run each command, write the record
                                any failure → the attempt ends here
4 review    unreviewed_only     no unreviewed files → skipped
                                else review only the difference, save over the review file
5 branch    op: merge           commit the review file
                                merge_problems() empty → merge --no-ff, else the attempt fails
```

A failed attempt starts the next one. Its dispatch then has the failed command's output, or the review's findings, to answer.

The usual run makes one attempt: actions 1 and 4 are skipped, action 3 runs the commands once, action 5 merges.

### State Management

| Fact | Where | Read by |
|---|---|---|
| Reviewed content | `reviewedTree` in the slice's code review file, committed | the merge gate, `sq review show --json` |
| Checked content | `{git dir}/squadron-checks.json`, one record per checkout, overwritten each run | the checks action, the merge gate |
| Both, per run | action results in run state | the fix dispatch, run output |

The git directory is per worktree, is never committed and does not make the tree dirty. The gate reads only the first two rows, so `sq run`, a resumed run and prompt-only mode give the same answer.

## Technical Decisions

### D1 — What "the same code" means
Status: decided

- A review and a check run each record a **git tree**: the whole working tree at that moment, from the scratch-index snapshot that reviews already take (#395), or the tree of the commit when nothing is uncommitted.
- Two trees hold the same code when `git diff --name-only --no-renames` between them lists nothing outside the excluded paths.
- **Excluded paths:** everything under `project-documents/` (`DOCS_ROOT`) and the root `DEVLOG.md` (`DEVLOG_FILE`). The slice plan named only the first, but the devlog step commits `DEVLOG.md` at the repository root after the review, so without the second no merge would ever match. The list is defined once, in `code_content.py`.
- Pathspecs are anchored at the repository root, so a project in a subdirectory compares the whole repository.
- **A tree that git no longer has** (an uncommitted snapshot can be pruned by `git gc`), or a diff git cannot compute, counts as different and logs a WARNING. The cost is a repeated review or check, never a wrong merge.
- **`reviewedTree` is written only when the review covered the whole slice:** its range came from `resolve_slice_diff_range`, or it is a later round that follows such a review. A review of an explicit `--diff` or of listed files does not get the key. Otherwise `sq review code 105 --diff HEAD~1` would mark the whole slice as reviewed.
- The tree is taken when the range is resolved, not when the file is saved, so it is what the reviewer was sent. `reviewedSha` is unchanged.
- Rejected: hashing file contents ourselves. Git trees already do this and can be diffed, which D2 needs.

### D2 — Unreviewed files when the target has been merged in
Status: decided

Catching up brings the target's changes into the branch. They were reviewed with their own slices and must not count as unreviewed here.

- With R the reviewed tree, B the branch and T the target: **unreviewed = files that differ between R and B, and also differ between T and B**, without the excluded paths.
- A file that is identical on the target contributes nothing to the merge, so it needs no review. The rule gives the same answer before and after the catch-up, and after a resume between the two.
- A file that both sides changed is listed and reviewed. That is intended: nobody has read the combined version.
- **The difference review's range** runs from a synthetic tree to B. The synthetic tree is B with each unreviewed file put back to its version in R (or removed if R lacks it), built in a scratch index. The diff then shows exactly the unreviewed files, and the rest of the review code needs no path filter.
- With no usable `reviewedTree` (an older review file, a provider failure, a pruned tree) the whole slice is reviewed.
- Files that the code template hides from the reviewer (`*.md`, `*.yaml`, `*.toml`, lock files) take the existing "nothing reviewable changed" path: no reviewer runs and the new tree is recorded. The checks still cover them.

### D3 — Where the commands are configured
Status: decided

`.squadron.toml`, which is committed and therefore the same in every worktree:

```toml
"checks.commands" = [
  "uv run ruff format --check",
  "uv run ruff check",
  "uv run pyright",
  "uv run scripts/test-parallel",
]
"checks.timeout_s" = 1800
```

- One ordered list. Separate lint, types and tests keys were rejected: this project alone needs two lint commands, and nothing reads the kind.
- Each entry is split like a shell line and run without a shell, in the run's directory, as `pipeline.on_pause_command` is.
- All commands run even after one fails, so one fix round sees every failure.
- `checks.timeout_s` bounds each command. On timeout the whole process group is stopped and the command counts as failed.
- Config gains a list-of-strings type. `sq config set checks.commands` takes a TOML array; a value that is not a list of non-empty strings raises an error naming the key.
- The branch's own `.squadron.toml` applies. A slice that weakens it changes a code file, so the change is in the diff.

**A project with no commands** still merges, because a project without tests is legitimate and failing would stop every existing project at its next run. It is made visible in four places: a WARNING before the first step spends anything, a WARNING from the checks action, the status `not_configured` in the action's outputs and record, and the line `Checks: none configured` in the merge commit.

### D4 — What a check run records, and when it is reused
Status: decided

```python
class ChecksStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    NOT_CONFIGURED = "not_configured"

@dataclass(frozen=True)
class CommandResult:
    command: str
    exit_code: int | None      # None: timed out or could not start; error says which
    error: str | None
    duration_s: float
    output_tail: str           # last lines of stdout and stderr together

@dataclass(frozen=True)
class ChecksRecord:
    status: ChecksStatus
    tree: str
    commands: tuple[CommandResult, ...]
```

- The file is read through a Pydantic model. A missing, unreadable or invalid file means "no record".
- **Reused** only when it is `passed`, its commands equal the configured ones, and its tree holds the same code as the branch (D1). A failed record is never reused: the rerun may follow a fix outside the tree, such as a started service.
- **Commands must not change code.** The tree is taken before and after. If the code differs, the status is `failed` and the error names the changed files; otherwise the record would describe code that no command saw.
- The action fails when the status is `failed`. Subprocesses run off the event loop.

### D5 — One gate decides
Status: decided

`merge_gate.merge_problems(slice, accept, cwd, cf_client)` returns the reasons the branch may not merge, empty when it may. `merge_slice_branch` calls it just before the checkout of the target; nothing else decides. It lists a problem when:

- the slice has no code review file, or the file records a provider failure or has no usable `reviewedTree`;
- unreviewed files remain (up to three are named);
- the review's verdict is below `accept` and the file has no `pmAccepted`;
- there is no check record for this code and these commands with status `passed` or `not_configured`;
- the target has commits the branch lacks. With none missing, the merge result equals the branch, so checks on the branch are checks of the merged result.

**A branch that is already merged** (an agent merged it itself, or a run died just after the merge) succeeds only if the gate has nothing to say. The target's side is then the merge commit's first parent. If there is no merge commit, or a problem is found, the step fails and says the slice was merged without review or checks. Nothing is reverted.

**The merge commit** gets two lines below the subject, before any `Closes` lines:

```
Reviewed: PASS, tree 4f2a9c1
Checks: 4 passed, tree 4f2a9c1
```

The first reads `FAIL, accepted by the PM` for an accepted review.

### D6 — The merge step gets the missing facts itself
Status: decided

```yaml
- branch:
    op: merge
    when: "{merge}"
    accept: "{accept-threshold}"
    review: { template: code, model: "{review-model}" }
    fix: { model: "{model}" }
    loop: { max: "{merge-attempts}", until: action.success, on_exhaust: checkpoint }
```

- The step expands to the five actions in Data Flow. The two branch ops make the commits themselves, on the slice branch only, with the writer trailers other pipeline commits carry; a separate commit action would refuse to run on a branch that is already merged (D5). `loop:` is the existing sub-field, so rounds, pauses and resume are the executor's.
- New param `merge-attempts: "3"` in the five pipelines: one attempt and at most two fix rounds. `implement-plan` uses `on_exhaust: fail`, as its revise loop does.
- **`review` and `accept` are required on a merge.** Without them the step cannot review a difference. Custom pipelines that merge fail validation until they add both; the error shows the lines to add. This is a deliberate break, as 196 made for `branch: enter`, and is called out in the CHANGELOG. `fix` and `loop` are optional: without them there is one attempt.
- **`feedback: merge`** builds the dispatch prompt from the last attempt: each failed command with its exit code and output tail, and the review's findings when its verdict is below `accept` and not accepted. With neither, the action succeeds as skipped and no model is called. A command that could not start is left out, because no code change fixes it.
- **Existing behavior that has to change:**
  - A step's `loop:` rounds do not see each other's results today. They now do, in execution order, as the rounds of a `loop:` step already do. A resume above round 1 restores them too.
  - The exhaust message for a loop that waits on `action.success` names the failed action's error, not a review verdict.
  - `when` is honored by the executor for any action, so `merge=false` skips all five. The step then does nothing, as today.
  - `latest_review` ignores a skipped review result, so a skipped action 4 does not hide the real review.
  - In a batch, a conflict stays `branch_conflict` and failed checks are `step_failed`, both decided before `review_unresolved`. The batch report format is unchanged.
- A conflict, or a target that moved again during the checks, uses up an attempt without a model call.
- Rejected: checks inside the revise loop. They would run every round, and the merge would still have to compare and rerun for a target that moved.
- Rejected: merging first and undoing on failure. The target must never hold unchecked code.

### D7 — What a PM acceptance covers
Status: decided

- `--decision accept` stamps `pmAccepted` on the review file, which also names `reviewedTree`. The acceptance covers **that review of that code**.
- Code that changes afterwards is unreviewed and gets a difference review. The accepted findings are closed: they are not carried into it, and its verdict comes from the difference alone.
- **An acceptance never covers checks.** Failed checks have no `accept`. The PM can fix the code, change `checks.commands`, or merge by hand.
- `--decision accept` on a paused merge step stamps the review, then runs the attempts. Today it would mark the loop complete, and the run would end as successful with nothing merged.

### D8 — Resume
Status: decided

- Nothing saved is trusted by age or run id, only by content. A resumed merge step reuses a passing check record and the review file when the code is still the same, and redoes only what is not.
- Uncommitted edits made during a pause are committed on the slice branch by action 2, then checked and reviewed as unreviewed code.

### D9 — Prompt-only mode
Status: decided

Prompt-only mode does not render loops (#145), so it gets one attempt and no fix dispatch. The step renders `sq _branch update`, `sq _checks` and `sq _branch merge --accept …`. When unreviewed files remain, `sq _branch merge` exits 1, names them and says to run `sq review code <slice>` and commit its file first.

### Failure modes

| What happens | Result | Signal |
|---|---|---|
| A command exits non-zero | attempt fails, model fixes | WARNING with command and exit code |
| A command hangs | process group stopped at `checks.timeout_s`, counts as failed | WARNING `timed out after N s` |
| A command cannot start | attempt fails, no fix dispatch for it | ERROR naming the command and `checks.commands` |
| The check record cannot be written | the action fails; the gate would find no record | ERROR with the path |
| git times out during a comparison | treated as different (D1) | WARNING |
| Catch-up or merge times out or leaves an unknown state | `GitStateUnknownError` ends the run, as today | ERROR |

## Integration Points

### Provides to Other Slices

- The `checks` step type, usable in any pipeline, and `checks.commands` as the one place a project names its commands.
- `reviewedTree` in slice code reviews and in `sq review show --json`.

### Consumes from Other Slices

- 954's later round. If the earlier review is not in run state, 954 already falls back to a whole review with a WARNING.
- 197's shared pipeline body. The test that keeps the five pipelines in step covers the new merge step.

## Success Criteria

### Functional Requirements

1. A P6 run whose code does not change after its review makes one attempt, calls no extra model, runs the commands once and merges.
2. A code change committed after the review is reviewed alone before the merge. The new review file names the merged code.
3. A failing command goes to the implementing model with its output. The merge happens only after the commands pass.
4. When fix attempts run out, the single-slice pipelines pause and `implement-plan` flags the item. The target is unchanged.
5. When the target moved, the commands run on the branch with the target merged in, and the target's own files are not reviewed again.
6. A project with no commands merges, with the warnings and the merge-commit line of D3.
7. An accepted FAIL merges when the code is unchanged and the checks pass, and does not merge when the checks fail.
8. `merge=false` behaves as it does today.

### Technical Requirements

- The gate, the comparison and the synthetic tree are tested against real temporary git repositories.
- Tests assert the log line of each row in the failure table that logs.
- `ruff format`, `ruff check` and `pyright` are clean, and the full suite passes.
- `docs/PIPELINES.md` describes the merge step, the `checks` step and the custom-pipeline change.

### Verification Walkthrough

The `sq` commands with a leading underscore, the config keys and the test files named here do not exist until this slice is built.

1. The pipelines load and show the new merge step:
   ```bash
   uv run sq run P6 204 --dry-run
   ```
   Expected: exit 0, with the merge step last before the summary.

2. The checks run and leave a record:
   ```bash
   uv run sq _checks; echo "exit $?"
   python3 -m json.tool "$(git rev-parse --git-dir)/squadron-checks.json"
   ```
   Expected: `4 passed`, `exit 0`; the JSON has `"status": "passed"`, a tree and four commands with `"exit_code": 0`.

3. A second run reuses it:
   ```bash
   uv run sq _checks
   ```
   Expected: returns at once and says the passing record was reused.

4. A project with no commands is told so:
   ```bash
   SQ="$PWD/.venv/bin/sq"; T=$(mktemp -d); git -C "$T" init -q
   git -C "$T" -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m init
   (cd "$T" && "$SQ" _checks; echo "exit $?")
   ```
   Expected: `no checks configured (checks.commands)` and `exit 0`.

5. A review names the code it read. On the slice branch, with the work committed:
   ```bash
   uv run sq review code 204
   TREE=$(sed -n 's/^reviewedTree: //p' project-documents/user/reviews/204-review.code.*.md)
   git diff --name-only "$TREE" HEAD -- ':(top)' ':(top,exclude)project-documents' ':(top,exclude)DEVLOG.md'
   ```
   Expected: `TREE` is one 40-character id and the last command prints nothing.

6. The merge gate, end to end in temporary repositories with a scripted model:
   ```bash
   uv run pytest -q tests/pipeline/test_merge_gate.py tests/pipeline/test_merge_step.py \
     tests/pipeline/test_code_pipelines_branching.py tests/pipeline/test_implement_plan.py
   ```
   Expected: all pass. They cover functional requirements 1 to 8.

7. The next slice that a pipeline implements with this code installed shows the lines in its merge commit:
   ```bash
   git log -1 --merges --format=%B
   ```
   Expected: a `Reviewed:` line and a `Checks: 4 passed` line. This happens when that slice runs, not as part of this one.

### Test Cases

- The review ran on uncommitted work and the round commit followed: no unreviewed files.
- Only `project-documents/` files and `DEVLOG.md` changed after the review: no unreviewed files.
- A reviewed file is deleted after the review: it is unreviewed.
- A file is renamed after the review: both names are unreviewed.
- A file is put back to the target's version after the review: not unreviewed.
- The target changed file X and the slice did not touch it: X is not reviewed. Both changed X: X is reviewed.
- `reviewedTree` names a tree git no longer has: whole-slice review, WARNING, no crash.
- `sq review code 105 --diff HEAD~1`: no `reviewedTree` in the file.
- A check command writes to a tracked file: status `failed`, naming the file.
- A check command leaves only ignored files such as caches: status `passed`.
- `checks.commands` changed since the record: the commands run again.
- `checks.commands` is a string or holds a number in `.squadron.toml`: an error naming the key.
- First attempt fails its checks, second passes: one fix dispatch, one merge commit.
- The difference review is FAIL, then PASS after a fix: merged, with the earlier finding shown as closed.
- Resume after attempts ran out on failed checks: the fix dispatch gets the saved failure output.
- Resume after a kill between the catch-up and the merge: the target's files are not reviewed.
- Resume after a kill just after the merge: succeeds without a second merge commit.
- The agent merged the slice branch itself before the review: the step fails and says so.
- Unchecked tasks at the merge step: the run pauses before any command runs.
- A catch-up conflict in `implement-plan`: the item is flagged `branch_conflict`.

## Risk Assessment

### Technical Risks

- **Every implementing pipeline goes through the new gate.** A wrong "different" costs a review or a check run; a wrong "same" merges unread code.
- **A flaky test can use up the attempts** and pause a run that would have merged before.

### Mitigation Strategies

- Every unknown counts as different, and the comparison is tested on real repositories.
- A failed record is never reused, so a resume reruns the commands.

## Implementation Notes

### Development Approach

Effort: 3/5. Each step leaves the pipelines working:

1. `code_content.py` and `reviewedTree` in both review paths. Nothing reads it yet.
2. Config keys, `checks.py`, the `checks` action and step, `sq _checks`.
3. Executor changes from D6, each with its own test, before anything depends on them.
4. The difference review (`unreviewed_only`, the synthetic tree, accepted findings) and `feedback: merge`.
5. `merge_gate.py`, the `update` op and the merge step's expansion, together with the five pipelines, since the new required keys would break them otherwise.
6. Prompt-only rendering, `.squadron.toml`, docs and CHANGELOG.

### Special Considerations

- The run that implements this slice merges with the installed `sq`, not the new code.
- `executor.py`, `actions/review.py` and `actions/dispatch.py` are already far over the file size guideline. New logic goes into the new modules, with only calls added there.
- The merge step's dispatch carries the revise loop's rule that the slice design and task file are binding. The prompt text is one constant, not a copy in each pipeline.
- Check output goes into run state and into a model prompt. Only the tail is kept, and the record stays in the git directory.
