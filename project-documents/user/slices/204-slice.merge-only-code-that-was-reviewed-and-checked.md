---
docType: slice-design
slice: merge-only-code-that-was-reviewed-and-checked
project: squadron
parent: project-documents/user/architecture/180-slices.pipeline-intelligence.md
dependencies:
- 196
- 197
- 954
interfaces:
- checks.commands
- reviewedTree
dateCreated: 20261228
dateUpdated: 20261228
status: complete
turns: 94
promptTokens: 7303811
cachedTokens: 6703953
cacheWriteTokens: 599762
completionTokens: 98363
durationSeconds: 827.5
costUsd: 8.107879
usageRounds: 4
pricedRounds: 4
usageByModel:
  claude-opus-5-6:
    rounds: 4
    costUsd: 8.1078797
    completionTokens: 98363
revision_number: 3
---

# Slice Design: merge-only-code-that-was-reviewed-and-checked

## Overview

`branch: merge` proves three things today: the right branch, a clean tree and checked-off tasks. It does not know which code the review read, and no pipeline runs the project's lint, types or tests itself.

After this slice, a merge needs two facts about the code on the slice branch:

1. **Reviewed.** Every code file the branch would bring to the target is as it was when the last code review ran, and that review's verdict is good enough or accepted by the Project Manager (PM).
   "Reviewed" means what a code review shows. The code template hides some file types from the reviewer (`diff_exclude_patterns`: Markdown, YAML, TOML, JSON, lock files and others). In the first, whole-slice review those files are covered by the checks only, as they are today. Any later change to them is shown to a reviewer (D1, D2).
2. **Checked.** The project's configured commands passed on exactly this code, with the target's latest commits merged in.

When either fact is missing, the pipeline's merge loop gets it: it reruns the checks, reviews only the difference, and has the implementing model fix what they find, within a bounded number of attempts.

## Value

Code changed after its review, a red test suite the agent called green, and a slice that breaks only with the target's newer commits no longer reach the target.

## Technical Scope

### Included

- The reviewed tree in slice code reviews, the check commands and their record, and the comparison before a merge.
- A merge loop in the five pipelines that implement and merge a slice: `P6`, `P56`, `P456`, `implement`, `implement-plan`.
- The prompt-only equivalents, this repository's own `checks.commands`, `docs/PIPELINES.md` and the CHANGELOG.

### Excluded

- Signing, an evidence ledger, and the pull request path, where CI runs the checks.
- `fix` and `fix-reviewed`. They commit to the target or to a pull request branch and have no merge step.
- Guessing a project's commands from its files.
- Giving merge conflicts to a model. A conflict still leaves the branch unmerged for a person.

## Dependencies

### Prerequisites

- **196, 197** (complete): the branch steps, `_catch_up`, `git_ops`, the shared body of the code pipelines.
- **954** (complete): the later review round. It carries the open findings and saves over the same review file, which the difference review reuses. Its own range (`earlier end..this end`) would include the target's files after a catch-up, so the difference review supplies its own (D2).
- No new packages.

### Interfaces Required

- `review/git_utils.py`: `_snapshot_working_tree` (renamed `snapshot_working_tree`), `resolve_slice_diff_range`. `changed_paths` is not used: it follows renames and reads paths from the current directory. It stays as it is for its callers.
- `pipeline/actions/review_rounds.py`: `RoundPlan`, `later_round_inputs`; `review_round_finish.finish_later_round`.
- `pipeline/branch_ops.py`: `_catch_up` and `_require_checked_tasks` (both made public), `merge_slice_branch`.
- `core/process_runner.py`: `SubprocessRunner`.
- The `loop:` step (194), whose rounds already see earlier results and restore them on resume.

## Architecture

### Component Structure

```
review/
  code_content.py            NEW     the excluded paths; compare two trees; unreviewed files;
                                     the base tree of a difference review (D1, D2)
  repeat_review.py           NEW     what a repeated whole-slice review shows (D1)
  git_utils.py               CHANGED snapshot_working_tree is public
  persistence.py, saved_review.py
                             CHANGED reviewedTree in the file and in the reader (D1);
                                     the reader also gains pmAccepted (D5)
  rounds/scope.py            CHANGED RoundScope.UNREVIEWED (D2)
pipeline/
  checks.py                  NEW     run the configured commands; read and write the record (D3, D4)
  merge_gate.py              NEW     merge_problems(): the one answer to "may this branch merge?" (D5)
  actions/checks.py          NEW     ChecksAction
  steps/checks.py            NEW     `checks:` step, one checks action; used by the merge loop
  steps/branch.py            CHANGED `op: update`; merge requires `accept` (D6); parse_when moves here
  branch_ops.py              CHANGED merge_slice_branch() takes `accept` and calls the gate; merge message
  branch_commits.py          NEW     what `update` and `merge` commit (D6)
  branch_update.py           NEW     update_slice_branch(), around the catch-up
  loop_rules.py              NEW     the four loop rules, called by the executor (D6)
  actions/branch.py          CHANGED runs `update`; reads `accept` and passes it to the merge
  commit_plan.py             CHANGED imports DEVLOG_FILE from review/code_content.py
  actions/review.py, review_rounds.py, review_outputs.py
                             CHANGED the tree stamp; skipped reviews (D1, D2)
  actions/review_unreviewed.py
                             NEW     plans the difference review, or its skip (D2)
  actions/merge_feedback.py  NEW     the prompt of `feedback: merge` (D6)
  actions/dispatch.py        CHANGED `feedback: merge` (D6)
  models.py                  CHANGED SKIPPED_KEY (D6)
  executor.py, steps/loop.py CHANGED four loop rules; the flag of a failed check (D6)
  prompt_renderer.py         CHANGED renders one pass of the merge loop (D9)
config/keys.py, manager.py   CHANGED checks keys; the typed reader (D3)
cli/commands/checks_run.py   NEW     `sq _checks`
cli/commands/branch_run.py   CHANGED `update`; `merge --accept`
cli/commands/review.py       CHANGED stamps reviewedTree for `sq review code <slice>`
data/pipelines/              CHANGED the five pipelines; the branch comments in example.yaml
commands/sq/run.md           CHANGED how the harness runs `branch` and `checks` actions (D9)
.gitignore, .squadron.toml   CHANGED the config file is no longer ignored here and is committed (D3)
```

### Data Flow

One round of the merge loop on slice 105:

```
1 dispatch  feedback: merge     nothing to answer → skipped, no model call
2 branch    op: update          clear an interrupted merge; already merged? → gate now (D5)
                                commit what a fix or a stopped round left (D6)
                                tasks all checked? else pause, as today
                                target moved → merge target into the slice branch
3 checks                        a passing record for this code and these commands → reused
                                else run each command, write the record
4 review    round_scope:        no unreviewed files → skipped
            unreviewed          else review only the difference, save over the review file
5 branch    op: merge           commit the review file, then require a clean tree
                                merge_problems() empty → merge --no-ff, else refuse
```

A failed check does not end the round, so one fix gets the command output and the review findings together. The gate refuses the merge either way, and the next round's dispatch answers what failed.

The usual run makes one round: 1 and 4 are skipped, 3 runs the commands once, 5 merges.

### State Management

| Fact | Where | Read by |
|---|---|---|
| Reviewed content | `reviewedTree` in the slice's code review file, committed | the merge gate |
| Checked content | `{git dir}/squadron-checks.json`, one record per checkout, overwritten each run | the checks action, the merge gate |
| Both, per run | action results in run state | the fix dispatch, run output |

The git directory is per worktree, is never committed and does not make the tree dirty. The gate reads only the first two rows, so `sq run`, a resumed run and prompt-only mode give the same answer.

## Technical Decisions

### D1 — What "the same code" means
Status: decided

- A review and a check run each record a **git tree**: the whole working tree at that moment, from the scratch-index snapshot that reviews already take (#395), or the tree of the commit when nothing is uncommitted.
- Two trees hold the same code when `git diff --name-only --no-renames` between them lists nothing outside the excluded paths.
- **Excluded paths** (every other file is a *code file* below): everything under `project-documents/` (`DOCS_ROOT`) and `DEVLOG.md` (`DEVLOG_FILE`), both in the project's directory, which is the run's directory. The devlog step commits `DEVLOG.md` there after the review, so without it no merge would ever match. The set is defined in `code_content.py`. `DEVLOG_FILE` moves there and `commit_plan.py` imports it, so `review/` does not import from `pipeline/`. Two other lists stay separate because they answer other questions: `round_exclusions()` (what a round measures) and the template's `diff_exclude_patterns` (what a review is not shown, and what a later round does not measure).
- The comparison is a new function in `code_content.py`. It covers the whole repository, also for a project in a subdirectory. The two excluded paths are anchored with the project's prefix (`git rev-parse --show-prefix`), or such a project's own review file would count as unreviewed code.
- **A tree that git no longer has** (an uncommitted snapshot can be pruned by `git gc`), or a diff git cannot compute, counts as different and logs a WARNING. The cost is a repeated review or check, never a wrong merge.
- **How the tree is taken:** `git rev-parse <end>^{tree}`, where `<end>` is `range_end()` (`review/rounds/changed_lines.py`) of the review's range; it reads both `a..b` and `a...b`. That works for a commit, a branch and a snapshot tree. One helper in `code_content.py` does this for both callers. The `review_range_end` stamp of 954 is not used, because it is written after the review. The tree is taken when the range is resolved, not when the file is saved, so it is what the reviewer was sent: in `ReviewAction._review`, before the reviewer is called, for every slice code review, whatever its `round_scope`, and in `sq review code` where it calls `resolve_slice_diff_range`. It is passed to `save_review_result` as a parameter and kept in the action result's metadata. `ReviewResult` does not change: the 180 architecture keeps the review system's core models out of scope. `reviewedSha` is unchanged.
- **It is written only when the review covered the whole slice:** the range came from `resolve_slice_diff_range`, or the review is a later round and the earlier result's metadata has a reviewed tree. `_review` sees only a ready `diff` input, so the action tells the cases apart by its params: the slice was resolved and the step has no `diff` or `files` of its own. A review of an explicit `--diff` or of listed files does not get the key. Otherwise `sq review code 105 --diff HEAD~1` would mark the whole slice as reviewed.
- **A revise round that changed a hidden file does not vouch for it.** A `round_scope: changes` round leaves out the template's hidden file types. When such a code file differs between the earlier reviewed tree and the round's end, the round keeps the earlier `reviewedTree` instead of writing its own, so the merge loop's difference review reads everything since. That costs one more review and only then.
- **The first, whole-slice review is unchanged**, including the file types its template leaves out of the diff (`diff_exclude_patterns`). Its tree covers those files too: the gate proves that nothing changed since the review, not what a template shows.
- **A whole-slice review that replaces an earlier one shows a hidden file that changed since.** Otherwise it would vouch for a change nobody read: a difference review that falls back to the whole slice, a new run on a reviewed slice, and `sq review code <slice>`, which the gate tells the user to run. `review/repeat_review.py` decides it for the action and the command. When the saved review file exists, and a hidden code file differs between its tree and the range's end or that cannot be told, the review runs on a copy of the template that hides only the excluded paths.
- **A review with the verdict `UNKNOWN` vouches for nothing** unless the PM accepted it. The next merge round reviews the whole slice, and a later `changes` round after it records no tree.
- Rejected: hashing file contents ourselves. Git trees already do this and can be diffed, which D2 needs.

### D2 — Unreviewed files when the target has been merged in
Status: decided

Catching up brings the target's changes into the branch. They were reviewed with their own slices and must not count as unreviewed here.

- With R the reviewed tree, B the branch and T the target: **unreviewed = files that differ between R and B, and also differ between T and B**, without the excluded paths.
- A file that is identical on the target contributes nothing to the merge, so it needs no review. The rule gives the same answer before and after the catch-up, and after a resume between the two.
- A file that both sides changed is listed and reviewed. That is intended: nobody has read the combined version.
- **`round_scope: unreviewed`** is the difference review. It does not call `resolve_round`, whose range runs from R and would show the target's files. It builds its own `RoundPlan`: the earlier review, `reviewable_files` set to the unreviewed files, `round_range` from a synthetic tree to B, `earlier_end` and `this_end` set to the two ends of that range, and `whole_range` from `resolve_slice_diff_range`, which ends at B, so the existing gating and range stamp read it unchanged. The synthetic tree is B with each unreviewed file put back to its version in R (or removed if R lacks it), built in a scratch index, so the range shows exactly the unreviewed files. The open check measures from `earlier_end` to the working tree, which is B after `update`, so it does not take the target's changes for the slice's fixes. The rest of the later round is 954's.
- `ReviewAction._review` gets a branch for this scope that builds this plan in place of `resolve_round`. `require_diff` covers the scope as it does `changes`: the slice still resolves to a diff.
- **The reviewer sees every unreviewed file.** The difference review runs on a copy of the template with no `diff_exclude_patterns`, so a late change to a `*.yaml` or `*.toml` file is reviewed like any other.
- **The skip comes first.** With no unreviewed files the action returns a skipped result before it plans a round. It must not reach 954's `_unreviewed_round`, which saves a file and judges the carried findings again, and would lose a `pmAccepted`.
- **One outcome for each case:**

| Unreviewed files | What happens | Verdict |
|---|---|---|
| none | skipped, no file written | the saved review stands |
| any | review of the difference, file saved with the new tree | new findings and the earlier ones still open |

- After a PM acceptance there are no earlier findings in the last row (D7).
- With no usable `reviewedTree` (an older review file, a provider failure, an `UNKNOWN` verdict, a pruned tree), or no matching earlier review in run state, the whole slice is reviewed. A run-state review matches when it is of this template and its metadata has the file's `reviewedTree`; otherwise its findings are not the ones the file holds.

### D3 — Where the commands are configured
Status: decided

The project's `.squadron.toml`, committed, so every worktree and clone has it:

```toml
"checks.commands" = [
  "uv run ruff format --check",
  "uv run ruff check",
  "uv run pyright",
  "uv run scripts/test-parallel",
]
"checks.timeout_s" = 1800
```

- This repository ignores the file today. The slice removes that `.gitignore` entry and commits the file with its existing `metrology.*` keys, which are project settings. A list in a file that git ignores is an error, because other checkouts would silently have no checks.
- One ordered list. Separate lint, types and tests keys were rejected: this project alone needs two lint commands, and nothing reads the kind.
- Each entry is split like a shell line and run without a shell, in the run's directory, through the existing `SubprocessRunner`. It already bounds the call, stops the whole process group on timeout and tells a missing program from a timeout. A command that timed out has no output to show.
- All commands run even after one fails, so one fix round sees every failure.
- `checks.timeout_s` bounds each command. A timeout counts as failed.
- The list is edited in the file. `sq config set` refuses it with its existing "Unsupported config type" error.
- `load_config` does not check types and merges the files, so a new reader opens `project_config_path(cwd)` and `user_config_path()` itself and checks the value when the checks run. It asks `git check-ignore` whether the project file is ignored. Anything but a list of non-empty strings raises `ValueError` naming the key and file. So does a list in the user file, which would run in every project.
- The branch's own `.squadron.toml` applies. It is a code file (D1), so a change to it after the review is reviewed before the merge.

**A project with no commands** still merges, because a project without tests is legitimate and failing would stop every existing project at its next run. Its record is `passed` with an empty command list. That is made visible in two places: a WARNING from the checks action and the line `Checks: none configured` in the merge commit.

### D4 — What a check run records, and when it is reused
Status: decided

```python
class ChecksStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"

class CommandResult(BaseModel):
    command: str
    exit_code: int | None      # None: timed out or could not start; error says which
    started: bool              # False: the program could not be started, so no fix can help
    error: str | None
    output_tail: str           # last lines of stdout, then of stderr

class ChecksRecord(BaseModel):
    status: ChecksStatus
    tree: str
    commands: list[CommandResult]
    created_files: list[str]   # code files the commands created
```

- A missing, unreadable or invalid file means "no record".
- **Reused** only when it is `passed`, its commands equal the configured ones, and its tree holds the same code as the branch (D1). A failed record is never reused: the rerun may follow a fix outside the tree, such as a started service.
- **Commands must not change code.** The tree is taken before and after. If a code file differs (D1), the status is `failed` and the error names the changed files; otherwise the record would describe code that no command saw.
- The action fails when the status is `failed`. Subprocesses run off the event loop.
- In a pipeline the action is skipped when `update` found the branch already merged in this round (D5): the checkout is then on the target, and a failure there is not this slice's to fix.

### D5 — One gate decides
Status: decided

The gate finds the review with the lookup that saves it: the slice's name from Context Forge and `review/persistence.py`'s file name for the `code` template, so there is one path and no glob. It reads `reviewedTree`, `verdict`, `pmAccepted` and `providerFailure` through `saved_review.py`.

`merge_gate.merge_problems(slice, target, accept, cwd, cf_client)` returns the reasons the branch may not merge, empty when it may. Each is a `GateProblem`: a kind (`GateProblemKind`) and a message. A refused merge puts the kinds in the action's outputs. `target` is the ref on the target's side: the target branch, except for a merged branch (below). `merge_slice_branch` gains a required `accept` parameter and calls the gate just before the checkout of the target; nothing else decides. Its one production caller is `BranchAction`, which serves both the pipelines and `sq _branch merge`. It lists a problem when:

- the slice has no code review file, or the file cannot be read, records a provider failure or has no usable `reviewedTree`;
- unreviewed files remain (up to three are named);
- the review's verdict is below `accept` and the file has no `pmAccepted`;
- there is no check record for this code and these commands with status `passed`, or `checks.commands` is invalid;
- the target has commits the branch lacks. With none missing, the merge result equals the branch, so checks on the branch are checks of the merged result.

**A branch that is already merged** (an agent merged it itself, or a run died just after the merge) has no commits the target lacks. `update` tests this first, before any catch-up could hide it, and asks the gate at once, with the first parent of the merge commit as the target's side. It does not judge the verdict, since only the merge step has `accept`; that step's own "already merged" return does. That commit is the one on the target whose second parent is the branch's tip. It is not looked up by message: `_find_merge_commit` also matches the catch-up merge `merge: main into slice N`, whose first parent is an older slice tip. With nothing to report it checks out the target, leaves the checkout there and succeeds. The later steps find nothing to do, and `branch: merge` takes `merge_slice_branch`'s existing "already merged" return, which fires only on the target. With a problem, or no merge commit found, it fails, says the slice was merged without review or checks, and ends the loop, so no later step can supply the missing proof afterwards. The "already merged" return asks the gate in the same way, for `sq _branch merge` run on its own. The `Checks:` line of its merge commit proves the checks there, because later runs overwrite the check record. Nothing is reverted.

A merged branch with a dirty tree stops the run with the paths.

**An interrupted merge.** A kill during a merge leaves `MERGE_HEAD`. `update` runs `git merge --abort` and logs a WARNING when the merge is between this slice's branch and the target, in either direction, and returns to the slice branch. A person resolving a conflict leaves the same `MERGE_HEAD`, so it aborts only when the files are exactly what `git merge-tree` gives for that merge. Otherwise it is refused and kept, and the message says to commit or abort it. Any other merge in progress is refused, as today. A kill after the checkout of the target and before the merge leaves a clean target: `update` checks out the slice branch again.

**The merge commit** gets two lines below the subject, before any `Closes` lines:

```
Reviewed: PASS, tree 4f2a9c1
Checks: 4 passed, tree 4f2a9c1
```

The first reads `FAIL, accepted by the PM` for an accepted review.

### D6 — A merge loop gets the missing facts itself
Status: decided

```yaml
- loop:
    name: merge
    when: "{merge}"
    max: "{merge-attempts}"
    until: action.success
    on_exhaust: checkpoint
    steps:
      - dispatch: { name: fix, model: "{model}", feedback: merge }
      - branch: { op: update }
      - checks:
      - review: { template: code, model: "{review-model}", slice: "{slice}", round_scope: unreviewed }
      - branch: { op: merge, accept: "{accept-threshold}" }
```

- It is an ordinary `loop:` step, so rounds, pauses, resume and the feedback from round to round are the ones 194 built.
- **The review model** is each pipeline's code reviewer: `{review-model}` in `P6`, `implement` and `implement-plan`, `{code-review-model}` in `P56` and `P456`. `implement-plan` also passes `slice: "{slice.index}"` on both branch steps and the review, because `{slice}` is the whole item there, and uses `on_exhaust: fail`, as its revise loop does.
- New param `merge-attempts: "3"` in the five pipelines: one attempt and at most two fix rounds.
- **`accept` is required on a merge.** The gate cannot judge a verdict without it. Custom pipelines that merge fail validation until they add it, and need the `checks` step and a code review before the merge to pass the gate. The error points to the loop above in `docs/PIPELINES.md`. This is a deliberate break, as 196 made for `branch: enter`, and is called out in the CHANGELOG.
- **`feedback: merge`** builds the dispatch prompt from the last round: each failed command with its exit code and output tail, and the review's findings when the last gate refused the verdict (its kind is in the merge action's outputs, so the dispatch needs no `accept` of its own) and the review file has no `pmAccepted`, read as the gate reads it (D5). A review without findings, such as a provider failure, adds nothing. With neither, no model is called and the action is skipped. A command that could not start is left out, because no code change fixes it. One that timed out is sent with that error. Files a check command created are named too, for the model to ignore, remove or keep; left alone, the next `update` would commit them. An edit to an existing file is not sent: `update` commits it and the checks run again.
- **What the branch steps commit:** `update` commits code files and the slice's code review file with its archived copies, the two things a round produces, with the writer trailers other pipeline commits carry. `merge` commits only the review file, before `merge_slice_branch` makes its clean-tree check, so a round that saved a review does not trip it. Anything else that is dirty, planning documents included, stops the run with the paths, as today. One exception: when code files are dirty at `merge` (a check command such as a formatter changed them), the gate refuses, so the next round's `update` commits them and the checks and the review see them.
- The 180 architecture allows both steps to commit the review file. The review action itself keeps not committing.
- **`update` also refuses stray files.** Anything dirty that neither step commits stops the run in `update`, before the checks and the review are paid for.
- **A refused commit** (the pre-commit hook rejects the review file, for example) raises `GitEnvironmentError` with git's output. That ends the run, in a batch too: the next item could not leave the slice branch with the same file uncommitted.
- **No outcome records.** A `feedback: merge` reply does not go through `record_answers`: it may answer a failed command and not a finding.
- **A skipped action succeeds.** That holds for the dispatch, the checks and the review, so a round that had nothing to do meets `action.success`.
- **Four loop rules change in the executor:**
  1. `when` on a `loop:` step: `false` completes it with no rounds. `merge=false` then does nothing, as today.
  2. A failed `branch` action ends the loop at once, as a failed dispatch does, with two exceptions: a merge the gate refused (new `BranchFailure.GATE`) goes to the next round, and a result that waits on a person (`awaits_human`, unfinished tasks) pauses the run, as today. A conflict is not retried: the single-slice pipelines pause on the clean slice branch (`on_exhaust: checkpoint`), and the operator resolves it and resumes.
  3. When a loop that waits on `action.success` runs out of rounds, its message names the failed action's error, not a review verdict.
  4. `--decision accept` does not complete a loop that waits on `action.success` (D7).
- In a batch, `_flag_kind` gains one rule before its `exhausted` test: a failed `checks` action in the last round gives `step_failed`. The other kinds follow from the code as it is: `branch_conflict` for a conflict, `review_unresolved` for a loop that ran out on a refused merge.
- **The skip marker** is `SKIPPED_KEY` in the action's outputs. It moves from `actions/dispatch.py` to `pipeline/models.py` and replaces `SKIPPED_OUTPUT` in `branch_ops.py`, which has the same value.
- `latest_review` ignores a review result with that marker, so a skipped review does not hide the real one. Only `round_scope: unreviewed` skips a review. Two of its callers, `loop_resolve.py` and `parent_conflict.py`, serve the `resolve` and `on_parent_conflict` loop options, which the merge loop does not set, so nothing changes for them.
- Rejected: one `branch: merge` step that expands to all five actions. It needs its own way to pass results between rounds.
- Rejected: checks inside the revise loop. They would run every round, and the merge would still have to compare and rerun for a target that moved.
- Rejected: merging first and undoing on failure. The target must never hold unchecked code.

### D7 — What a PM acceptance covers
Status: decided

- `--decision accept` already stamps `pmAccepted` and `dateUpdated` on the review file (`loop_accept.py`). This slice reuses that unchanged. The executor commits the stamp only for a loop with `commit_each_iteration`; the merge loop has none, so its next `update` commits the file (D6). The file already has the `reviewedTree` its review wrote, so the acceptance covers **that review of that code**.
- Code that changes afterwards is unreviewed and gets a difference review. The accepted findings are closed: when the earlier review's file has `pmAccepted`, the difference review's `RoundPlan` holds a copy of the earlier result with empty `findings`. That is the field both the prompt (`later_round_inputs`) and the verdict (`finish_later_round`) carry findings from, so neither gets any. The file is read, not run state, because only the file records the acceptance.
- **An acceptance never covers checks.** Failed checks have no `accept`. The PM can fix the code, change `checks.commands`, or merge by hand.
- `--decision accept` on the paused merge loop stamps the review, then runs the resumed round. Today's rule would mark the loop complete, and the run would end as successful with nothing merged. The CLI already allows accept on any `loop:` step.

### D8 — Resume
Status: decided

- Nothing saved is trusted by age or run id, only by content. A resumed merge loop reuses a passing check record and the review file when the code is still the same, and redoes only what is not.
- Code edits left uncommitted during a pause are committed by `update`, then checked and reviewed as unreviewed code.

### D9 — Prompt-only mode
Status: decided

Prompt-only mode does not render loops (#145). Left alone, a merge inside a loop would never happen there. A loop that waits on `action.success` and has a `branch: merge` in its body is therefore rendered once, as a single attempt: `sq _branch update`, `sq _checks` and `sq _branch merge --accept …`. The fix dispatch and the difference review are left out. With `when: false` it renders nothing. Other loops stay unrendered. `commands/sq/run.md` gains a section for each of the `branch` and `checks` actions, since the harness runs an action by its section there.

- **Failed checks:** `sq _checks` exits 1 and prints each failed command with its output tail. The rendered instruction says to show that and stop. After a fix, the same three commands are run again.
- **Unreviewed files:** `sq _branch merge` exits 1, names them and says to run `sq review code <slice>`, which reviews the whole slice, and then the merge again.

### Failure modes

| What happens | Result | Signal |
|---|---|---|
| A command exits non-zero | the gate refuses, the next round's model fixes | WARNING with command and exit code |
| A command hangs | stopped at `checks.timeout_s`, counts as failed | WARNING `timed out after N s` |
| A command cannot start | the gate refuses, no fix dispatch for it | ERROR naming the command and `checks.commands` |
| The check record cannot be written | the action fails; the gate would find no record | ERROR with the path |
| The provider fails in the difference review | its failure file replaces the review file, which is archived; the gate refuses; the next round has nothing to fix and reviews the whole slice | ERROR, as today |
| `reviewedTree` is missing or not a tree, or git cannot build the synthetic tree | whole-slice review in the same round | WARNING |
| The review file's commit is refused (pre-commit hook) | `GitEnvironmentError` ends the run, nothing is merged | ERROR with git's output |
| `checks.commands` is invalid | the checks action fails before any command runs; the gate refuses; no fix dispatch for it | ERROR naming the key and file |
| git cannot snapshot the tree before or after the commands (`DiffRangeUnresolvedError`, or `OSError` from copying the index) | the checks action fails and writes no record; the gate refuses | ERROR with git's message |
| `update` cannot abort an interrupted merge | `GitStateUnknownError` ends the run | ERROR |
| An interrupted merge holds changes git did not make, or git cannot tell | `GitEnvironmentError` ends the run, the merge is kept | the error names both ways out |
| The review has no usable verdict (`UNKNOWN`) | the gate refuses; the next round reviews the whole slice | WARNING |
| git times out during a comparison | treated as different (D1) | WARNING |

## Integration Points

### Provides to Other Slices

- `checks.commands` as the one place a project names its commands.
- `reviewedTree` in slice code reviews.

### Consumes from Other Slices

- 954's later round. If the earlier review is not in run state, 954 already falls back to a whole review with a WARNING.
- 197's shared pipeline body, kept in step by an existing test that must now find the merge inside the loop (see the test table).

## Success Criteria

### Functional Requirements

1. A P6 run whose code does not change after its review makes one round, calls no extra model, runs the commands once and merges.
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
- These existing tests change with the behavior they pin:

| File under `tests/` | Change |
|---|---|
| `pipeline/test_branch_merge.py` | pass `accept`; the fixture gains a review file and a check record; the exact-message test gains the two lines; "already merged" needs both facts |
| `cli/test_branch_run.py` | the merge test passes `--accept` and gains the same two files |
| `pipeline/test_branch_composition.py` | the same, for its merge |
| `pipeline/steps/test_branch.py`, `pipeline/test_branch_when.py`, `pipeline/test_known_keys.py`, `pipeline/fixtures/pipelines/slice.yaml` | merge configs gain `accept` |
| `pipeline/test_builtin_pipelines.py` | `implement-plan`'s pinned params and body; the merge loop's review model; `_enter_through_merge` ends at the loop whose body has the merge, for all five pipelines |
| `pipeline/test_prompt_renderer.py` | the two pinned merge commands gain `--accept` |
| `pipeline/test_code_pipelines_branching.py`, `pipeline/test_implement_plan.py` | the merge is inside a loop; fakes for `checks` |
| `review/rounds/test_changed_lines.py` | imports `snapshot_working_tree` |
- `ruff format`, `ruff check` and `pyright` are clean, and the full suite passes.
- `docs/PIPELINES.md` describes the merge loop, the `checks` step and the custom-pipeline change.

### Verification Walkthrough

Run on the slice branch on 2026-12-28. Every step gave the output shown. Run them from the repository root.

1. The pipelines load and show the merge loop:
   ```bash
   uv run sq run P6 204 --dry-run
   ```
   Expected: exit 0, with the `merge` loop last before the summary. The end of the output:
   ```
     devlog-4 (devlog)
     merge (loop)
       max: 3, until: action.success, on_exhaust: checkpoint
       fix (dispatch)
       branch-1 (branch)
       checks-2 (checks)
       review-3 (review)
       branch-4 (branch)
     summary-6 (summary)
   ```

2. The checks run and leave a record:
   ```bash
   uv run sq _checks; echo "exit $?"
   python3 -m json.tool "$(git rev-parse --git-dir)/squadron-checks.json"
   ```
   Expected: `4 passed`, `exit 0`; the JSON has `"status": "passed"`, a tree and four commands with `"exit_code": 0`. The full suite is one of the commands, so this takes about 8 minutes (15,437 tests passed). When a passing record of the same code is there already, it prints what step 3 shows. Remove `squadron-checks.json` to make the commands run.

3. A second run reuses it:
   ```bash
   uv run sq _checks
   ```
   Expected: returns in about a second with `4 passed (reused the passing record of this code)`.

4. A project with no commands is told so:
   ```bash
   SQ="$PWD/.venv/bin/sq"; T=$(mktemp -d); git -C "$T" init -q
   git -C "$T" -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m init
   (cd "$T" && "$SQ" _checks; echo "exit $?")
   ```
   Expected: `no checks configured (checks.commands)`, twice (the WARNING on stderr and the result on stdout), and `exit 0`.

5. A review names the code it read. On the slice branch, with the work committed:
   ```bash
   uv run sq review code 204
   TREE=$(sed -n 's/^reviewedTree: //p' project-documents/user/reviews/204-review.code.*.md)
   git diff --name-only --no-renames "$TREE" HEAD -- ':(top)' ':(top,exclude)project-documents' ':(top,exclude)DEVLOG.md'
   ```
   Expected: `TREE` is one 40-character id and the last command prints nothing.

   Result at commit `6b7cf6769`: `6bb94c02d43c46101e98d8993180cc081594692e` and no output. The review calls a model (USD 2.41 here) and its exit code follows its verdict. This one was FAIL (exit 2) with four findings, all fixed in the commit that saved the review: the hidden files of a repeated review and the `UNKNOWN` verdict (D1), an operator's unfinished conflict resolution (D5), and the recovery text of a dirty tree. The last command therefore lists that commit's files until the next code review replaces the file.

6. The merge gate, end to end in temporary repositories with a scripted model:
   ```bash
   uv run pytest -q tests/pipeline/test_merge_gate.py tests/pipeline/test_merge_loop.py \
     tests/pipeline/test_merge_loop_resume.py tests/pipeline/test_code_pipelines_branching.py \
     tests/pipeline/test_implement_plan.py
   ```
   Expected: `78 passed`, in about two minutes. They cover functional requirements 1 to 8.

### Test Cases

- The review ran on uncommitted work and the round commit followed: no unreviewed files.
- Only `project-documents/` files and `DEVLOG.md` changed after the review: no unreviewed files.
- Only a `*.toml` or `*.yaml` file changed after the review: a difference review runs and its diff contains the file.
- A revise round edits `pyproject.toml`: the merge loop reviews that change before it merges. A revise round that edits only `*.py` files adds no difference review.
- An accepted FAIL on unchanged code: the review is skipped, the file keeps `pmAccepted`, and the merge goes through.
- Resume after a kill between `--decision accept` and `update`: `update` commits the accepted file and the merge goes through.
- An accepted FAIL, then a code change: the difference review's prompt and verdict hold none of the accepted findings.
- The review file's commit is refused by a hook: the run ends and the target is unchanged.
- A reviewed file is deleted after the review: it is unreviewed.
- A file is renamed after the review: both names are unreviewed.
- A file is put back to the target's version after the review: not unreviewed.
- The target changed file X and the slice did not touch it: X is not reviewed. Both changed X: X is reviewed.
- `reviewedTree` names a tree git no longer has: whole-slice review, WARNING, no crash.
- A `*.toml` file changed after the review and the whole slice is reviewed again, by the merge loop, a new run or `sq review code`: the reviewer is shown the file.
- The saved review's verdict is `UNKNOWN`: the whole slice is reviewed again. When the PM accepted it, it stands.
- `sq review code 105 --diff HEAD~1`: no `reviewedTree` in the file.
- A check command writes to a tracked file: status `failed`, naming the file.
- A check command leaves only ignored files such as caches: status `passed`.
- `checks.commands` changed since the record: the commands run again.
- `checks.commands` is a string or holds a number in `.squadron.toml`: an error naming the key.
- `checks.commands` is set in a `.squadron.toml` that git ignores: an error saying to commit the file.
- A project in a subdirectory of the repository commits its review file and `DEVLOG.md`: no unreviewed files.
- A check command formats a tracked file: the next round commits it, checks again, and merges with no fix dispatch.
- A check command creates an untracked file: the fix dispatch names it, and once git ignores it the slice merges without it.
- A kill between the checkout of the target and the merge: the resume returns to the slice branch and merges once.
- An agent fast-forwards the target to a slice branch that has a catch-up merge: the step fails and says so.
- A stray planning document is dirty when the merge loop resumes: the run stops and names it.
- First round fails its checks, second passes: one fix dispatch, one merge commit.
- The difference review is FAIL, then PASS after a fix: merged, with the earlier finding shown as closed.
- Resume after rounds ran out on failed checks: the fix dispatch gets the saved failure output.
- Resume after a kill between the catch-up and the merge: the target's files are not reviewed.
- Resume after a kill between the difference review and the merge: `update` commits the review file and no second review runs.
- Resume after a kill just after the merge, with the checkout on the target or on the slice branch: succeeds without a second merge commit.
- The agent merged the slice branch itself before the review: the step fails and says so.
- A kill during `git merge` on the target: the resume aborts it and merges once.
- An operator's conflict resolution is not committed yet when the run resumes: the run stops and keeps it.
- Unchecked tasks when the merge loop starts: the run pauses before any command runs.
- A catch-up conflict in `implement-plan`: the item is flagged `branch_conflict` after one round.
- Checks still failing when `implement-plan`'s rounds run out: the item is flagged `step_failed`.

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
3. The four loop rules from D6, each with its own test, before anything depends on them.
4. The difference review (`round_scope: unreviewed`) and `feedback: merge`.
5. `merge_gate.py`, the `update` op and the required `accept`, together with the five pipelines, which would fail validation otherwise.
6. Prompt-only rendering, `.squadron.toml`, docs and CHANGELOG.

### Special Considerations

- `commit_plan.py` re-exports `DEVLOG_FILE` for `actions/devlog.py`. `DOCS_ROOT` comes from `integrations/context_forge.py`.
- `sq _branch merge` requires `--accept`, and `branch_run.py`'s `_describe` gains the `update` case.
- `feedback: merge` opens with the revise loop's rule that the slice design and task file are binding. The text is one constant in code. The five pipelines' revise steps keep their own copies: they are YAML that users read and copy, and changing them is not part of this slice.
