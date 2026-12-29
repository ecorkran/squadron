---
docType: tasks
slice: merge-only-code-that-was-reviewed-and-checked
project: squadron
lld: user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md
dependencies:
- 196
- 197
- 954
projectState: 0.26.10 released on main. Slices 196, 197 and 954 are complete. Design
  204 is committed with every decision decided; no code of this slice exists yet.
dateCreated: 20261228
dateUpdated: 20261228
status: complete
turns: 36
promptTokens: 5374594
cachedTokens: 5127893
cacheWriteTokens: 246667
completionTokens: 57426
durationSeconds: 460.3
costUsd: 4.147571
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.147570599999999
    completionTokens: 57426
---

## Context Summary

- Working on slice **204, merge only code that was reviewed and checked**, in initiative 180. `branch: merge`
  starts to need two facts: the code is what the last code review read, and the project's own commands passed on
  it. A merge loop in the five code pipelines gets what is missing.
- Delivers `review/code_content.py`, `pipeline/checks.py`, `pipeline/merge_gate.py`,
  `pipeline/branch_update.py`, the `checks:` step, `sq _checks`, `branch: { op: update }`, `accept` on a merge,
  `round_scope: unreviewed`, `feedback: merge` and `when` on a `loop:`.
- Decisions are cited as **D1**-**D9**. The LLD is the specification; tasks refer to it rather than repeating
  it. R, B and T are D2's reviewed tree, branch and target.
- Next planned slice: see `180-slices.pipeline-intelligence.md`.

### Decided in this breakdown (the LLD is updated to match)

- **Excluded paths carry the project's prefix (D1),** for a project below the repository root.
- **The merge commit is found by its second parent (D5).** `_find_merge_commit` searches by message and also
  matches the catch-up merge `merge: main into slice N`.
- **A gate problem has a kind (D5, D6),** which the fix dispatch reads from the refused merge's outputs.
- **`CommandResult.started` (D4)** tells a program that could not start from one that timed out.
- **Files a check command writes (D4, D6).** An edit to an existing file is committed by the next round, so
  dirty code files at `merge` are a gate refusal. A created file goes to the fix dispatch.
- **`checks` is skipped once `update` found the branch merged (D4).** The checkout is then on the target.
- **`update` has no `accept` (D5).** The merge step's "already merged" return judges the verdict.
- **A run-state review matches the file (D2)** only when both carry the same reviewed tree.
- **Only a loop with a `branch: merge` in its body is rendered in prompt-only mode (D9).**
- **New code goes into new modules:** `branch_commits.py`, `branch_update.py`, `loop_rules.py`,
  `review_unreviewed.py` and `merge_feedback.py`. `executor.py`, `branch_ops.py`, `prompt_renderer.py`,
  `steps/loop.py`, `actions/review.py`, `actions/dispatch.py`, `cli/commands/review.py` and
  `review/persistence.py` are over the size guideline and get only calls, parameters and enum members.
- **`branch_commits.py` is on its own** because `branch_ops.py` needs it and `branch_update.py` needs both.

### Facts checked against the code (20261228)

- `_write_or_unknown` calls `verify_git_state`, which fails on tracked changes. After a refused commit the files
  are staged, so it would raise `GitStateUnknownError` and lose git's output.
- `open_check` reads `plan.earlier_end` only when the earlier result has findings at concern or above.
- A loop resumed above round 1 gets its own earlier rounds back, the last one included.
- `SubprocessRunner` logs its own WARNING on a timeout and a missing program. The failure table means the lines
  `pipeline/checks.py` logs.

### Rules for every task

- **Existing tests.** Mechanical updates (a changed signature, a moved name, a pinned set, count or text) are
  made in the task that makes the change. A test may change what it asserts only where a named decision reverses
  what it pins; note each such test under the task. The LLD's table under Technical Requirements names the ones
  known now. It is not the whole list.
- **Before each commit:** `ruff format`, `ruff check`, `pyright` (zero errors) and the tests of the touched area
  pass. No test calls a model or the network.
- Git comparisons, the gate and the branch steps are tested in real temporary repositories (`temp_git_repo`,
  `run_test_git`).
- git, cf and check commands run off the event loop (`asyncio.to_thread`).
- Source files ~300 lines, functions ~50. Every compared value is defined once.
- A test of a failure-table row that logs asserts the level, the logger and the text the row names.

---

## Task 1 — Comparing code (D1, D2)

- [x] **1.1 Make two names available**
  - [x] Rename `_snapshot_working_tree` in `review/git_utils.py` to `snapshot_working_tree`, with its caller and
        `tests/review/rounds/test_changed_lines.py`
  - [x] Move `DEVLOG_FILE` from `pipeline/commit_plan.py` to the new `review/code_content.py`. `commit_plan.py`
        imports and re-exports it, so `actions/devlog.py` is unchanged
- [x] **1.2 Implement the comparison in `review/code_content.py`**
  - [x] `project_prefix(cwd)`: `git rev-parse --show-prefix`, or `None` when git cannot say
  - [x] `is_code_path(repo_path, prefix)`: false for a path under `DOCS_ROOT` (from
        `integrations/context_forge.py`) and for `DEVLOG_FILE`, each after the prefix, true for any other
  - [x] `differing_code_files(tree_a, tree_b, cwd, *, also_exclude=())`: the paths, or `None` when git cannot
        answer (a pruned tree, a timeout), with one WARNING. Uses `git diff --name-only --no-renames -z` over
        `:(top)` with `:(top,exclude)` pathspecs. `also_exclude` adds patterns
  - [x] `same_code(tree_a, tree_b, cwd)`: true only for an empty list, so unknown counts as different
  - [x] `unreviewed_files(reviewed, branch, target, cwd)`: files in both R-against-B and T-against-B; `None`
        when either is unknown
- [x] **1.3 Implement the tree helpers in the same file**
  - [x] `tree_of(ref, cwd)`: `git rev-parse --verify {ref}^{tree}`, or `None`
  - [x] `range_end_tree(diff_range, cwd)`: `tree_of` of `range_end()`, for `a..b` and `a...b`
  - [x] `working_code_tree(cwd)`: `HEAD`'s tree when the checkout is clean, else `snapshot_working_tree`. Raises
        `DiffRangeUnresolvedError`; an `OSError` from copying the index propagates
  - [x] `difference_base_tree(branch, reviewed, files, cwd)`: B with each file put back to its version in R, or
        removed when R lacks it, built in a scratch index through `GIT_INDEX_FILE`. Run it at the repository
        root, remove paths before adding any, and return `None` with a WARNING on a git failure. The real index
        and the files are untouched
- [x] **1.4 Test in `tests/review/test_code_content.py`**
  - [x] Only `project-documents/` files and `DEVLOG.md` changed after the review: no unreviewed files
  - [x] The same for a project in a subdirectory; a root `DEVLOG.md` of another project counts as code
  - [x] A reviewed file is deleted: unreviewed. A file is renamed: both names are unreviewed
  - [x] A file is put back to the target's version: not unreviewed
  - [x] The target changed X and the slice did not: X is not listed, before and after the catch-up. Both changed
        X: X is listed
  - [x] A tree git does not have: `None`, `same_code` false, one WARNING. The same when `run_git` times out
  - [x] `difference_base_tree` against B lists exactly the given files, for a changed, an added and a deleted
        file and a path with a space; `git status` is the same before and after
  - [x] `range_end_tree` for a commit, a branch and a snapshot tree

**Commit**: `feat: compare code trees without project documents`

## Task 2 — `reviewedTree` in the review file and its reader (D1, D5)

- [x] **2.1 Write the key**
  - [x] `save_review_result`, `format_review_markdown` and `_review_frontmatter_lines` take `reviewed_tree: str
        | None = None`. It is written after `reviewedSha`, and only when supplied
  - [x] `ReviewResult` does not change
- [x] **2.2 Read the keys:** `SavedReview` gains `reviewed_tree` and `pm_accepted`, both `str | None`, from
      `reviewedTree` and `pmAccepted`. Move `PM_ACCEPTED_KEY` from `loop_accept.py` to `saved_review.py` and
      import it back, so `review/` does not import from `pipeline/`
- [x] **2.3 Test**
  - [x] `tests/review/test_persistence.py`: the key appears with a tree; without one the byte snapshot test
        passes unchanged
  - [x] `tests/review/test_saved_review.py`: both keys are read, an unquoted date included, and are `None` when
        absent. Pins of the `sq review show --json` keys gain the two
- Decided: no test pinned the full key list of `sq review show --json`, so none changed; `docs/COMMANDS.md` lists the two new keys.

## Task 3 — `sq review code` records the tree (D1)

- [x] **3.1 Implement in `cli/commands/review.py`**
  - [x] Only for a slice with no `--diff`, `--commit` or `--files`: where the command calls
        `resolve_slice_diff_range`, take `range_end_tree` at once, before the reviewer runs, and pass it through
        `_save_and_report` to `save_review_result`. That call also runs with `--files`, so the condition is
        checked separately
  - [x] When git cannot give the tree, the review is saved without it and one WARNING says so
- [x] **3.2 Test in `tests/cli/test_review_save.py`**
  - [x] A slice review has a `reviewedTree` equal to the tree the range ended at, also when a file changes while
        the reviewer runs
  - [x] `sq review code 105 --diff HEAD~1`: no `reviewedTree` in the file. The same with `--files`

**Commit**: `feat: record the reviewed tree in slice code reviews`

## Task 4 — The review action records the tree (D1)

- [x] **4.1 Decide the tree in `actions/review_rounds.py`**
  - [x] `REVIEWED_TREE_KEY = "reviewed_tree"`, a result metadata key
  - [x] A function that returns the tree to record, or `None`. It applies only to the `code` template, with the
        slice resolved and no `diff` or `files` in the step's params
  - [x] First round, or `round_scope: whole`: the range's end tree
  - [x] Later round: `None` when the earlier result has no tree. When a code file the template hides differs
        between the earlier tree and the end, or git cannot say, the earlier tree. Else the end tree. The hidden
        files are the difference of two `differing_code_files` calls, one with
        `also_exclude=template.diff_exclude_patterns`
- [x] **4.2 Carry it in `actions/review.py`**
  - [x] Call it in `_review` after the round plan and before any reviewer; keep the value in `_PartSettings`,
        also in the settings `_unreviewed_round` builds
  - [x] `_save_part` passes it to the slice save; `_part_result` puts it in the metadata
  - [x] A provider failure file gets no key
- [x] **4.3 Test in `tests/pipeline/actions/test_review_reviewed_tree.py`** (new)
  - [x] The review ran on uncommitted work and the round commit followed: no unreviewed files
  - [x] A later round that changed only `*.py`: its own tree. One that changed `pyproject.toml`: the earlier
        tree, also when nothing else changed and no reviewer ran
  - [x] A step with its own `diff`, and one with `files`: no tree
  - [x] An earlier result without a tree: the later round has none
- Decided: files outside the project's directory count as hidden too, because a diff with exclusions run there leaves them out. The test repository (`tests/pipeline/merge_support.py`, 11.1) starts here.

**Commit**: `feat: record the reviewed tree in pipeline code reviews`

## Task 5 — One skip marker (D6)

- [x] **5.1 Implement**
  - [x] Move `SKIPPED_KEY` from `actions/dispatch.py` to `pipeline/models.py`. Replace `SKIPPED_OUTPUT` of
        `branch_ops.py` with it. Update every importer
  - [x] `latest_review` in `actions/review_outputs.py` passes over a review result with a truthy marker
- [x] **5.2 Test in `tests/pipeline/actions/test_review_outputs.py`**
  - [x] A skipped review after a real one: the real one is returned. Only skipped ones: `None`

**Commit**: `refactor: use one skip marker for pipeline actions`

## Task 6 — Configured check commands (D3)

- [x] **6.1 Add the keys in `config/keys.py`:** `checks.commands` (type `list`, default `None`) and
      `checks.timeout_s` (int, default 1800)
- [x] **6.2 Add `read_check_commands(cwd)` in `config/manager.py`**
  - [x] It reads the project file and the user file separately and returns a `list[str]`, empty when unset
  - [x] `ValueError` naming the key and the file for: a value that is not a list of non-empty strings, a value
        in the user file, and a project file that `git check-ignore` reports as ignored ("commit it"). Only a
        set key is checked, so a project without commands never fails here
  - [x] When git cannot answer `check-ignore`, `ValueError` with git's message
- [x] **6.3 Test in `tests/config/test_manager.py`**
  - [x] A string, a list with a number, an empty string in the list: an error naming the key
  - [x] Set in a `.squadron.toml` that git ignores: an error saying to commit the file
  - [x] Set in the user file: an error naming that file
  - [x] `sq config set checks.commands x` is refused with "Unsupported config type"; `sq config list` prints the
        key
- Decided: `checks.commands` without quotes is a TOML table that no reader sees, so the reader refuses a `checks` table instead of finding no commands.

## Task 7 — Running the checks and their record (D3, D4)

- [x] **7.1 Implement `pipeline/checks.py`**
  - [x] `ChecksStatus`, `CommandResult` and `ChecksRecord` as in D4
  - [x] `run_checks(cwd, runner)`: takes the tree, runs every command in order through the `ProcessRunner`,
        takes the tree again and returns the record and its error text. Each entry is split with `shlex.split`;
        an entry that cannot be split counts as not started
  - [x] An output tail is a fixed number of lines, defined once
  - [x] A code file that differs afterwards makes the status `failed` and the error names the files. Those the
        tree taken before does not have go into the record's `created_files`
  - [x] No commands: `passed` with an empty list
  - [x] `write_record` and `read_record` on `{git dir}/squadron-checks.json`. Write a temporary file in the same
        directory and replace the target, so a kill leaves the old record or the new one. A missing, unreadable
        or invalid file reads as `None`
  - [x] `reusable(record, commands, tree, cwd)`: `passed`, the same commands and `same_code`
  - [x] Logs as in the failure table: WARNING for a non-zero exit and for a timeout, ERROR for a command that
        cannot start, naming the command and `checks.commands`
- [x] **7.2 Test in `tests/pipeline/test_checks.py`,** with real small commands in a temporary repository
  - [x] All commands run after one fails; exit codes and tails are recorded, and a WARNING names the failed
        command and its exit code
  - [x] A timeout: `started` true, `exit_code` `None`, the WARNING `timed out after N s`. A missing program:
        `started` false, the ERROR with the command and `checks.commands`
  - [x] A command writes to a tracked file: `failed`, naming the file. One that creates an untracked file: the
        same, and the file is in `created_files`. One that leaves only ignored files: `passed`
  - [x] Reuse: the same code after a commit of the same content is reusable; changed commands, changed code and
        a failed record are not
  - [x] A damaged record file reads as no record
- Decided: `run_checks` also takes the commands and the timeout, so the action reads the configuration once.

**Commit**: `feat: run the project's configured checks and record the result`

## Task 8 — The `checks` action, step and command (D4, D9)

- [x] **8.1 `actions/checks.py`:** `ActionType.CHECKS = "checks"`, registered in the executor's import list
  - [x] It returns a skipped result when the latest `branch` result in `prior_outputs` carries `MERGED_OUTPUT`;
        reuses a reusable record; else runs the commands and writes the record
  - [x] Outputs: status, tree, the command results as plain dicts, the created files, and whether the record was
        reused
  - [x] It fails, with the error in the result, on status `failed`, an invalid config, a snapshot failure
        (`DiffRangeUnresolvedError`, `OSError`) and a record that cannot be written, each logged at ERROR. On a
        snapshot failure it writes no record
  - [x] With no commands: success, and the WARNING `no checks configured (checks.commands)`
- [x] **8.2 `steps/checks.py`:** `StepTypeName.CHECKS = "checks"`, added to `bootstrap_step_types`. One `checks`
      action, no config keys, no Context Forge
- [x] **8.3 `cli/commands/checks_run.py`:** the hidden `sq _checks`, registered in `cli/app.py`. It runs the
      action as `branch_run.py` does. Prints `4 passed`, says when the record was reused, or prints `no checks
      configured (checks.commands)`; exits 1 with each failed command and its tail
- [x] **8.4 Test**
  - [x] `tests/pipeline/actions/test_checks_action.py`: each outcome of 8.1 with its log line
  - [x] `tests/pipeline/steps/test_checks.py`: `- checks:` in a loop body validates and expands; an unknown key
        is rejected. `test_known_keys.py` and the registry pins gain the type
  - [x] `tests/cli/test_checks_run.py`: passed, reused, not configured, failed
- Decided: `checks` is not in `run_lock.py`'s mutating steps, because it neither commits nor moves cf; a record a parallel run overwrites is only ever a repeated check. The failure reason is one property, `CommandResult.reason`.

**Commit**: `feat: add the checks step and sq _checks`

## Task 9 — Loop rules in the executor (D6, D7)

The decisions are functions in the new `pipeline/loop_rules.py` that take action results and the loop
config; `executor.py` calls them.

- [x] **9.1 `when` on a `loop:` step**
  - [x] Move `parse_when` from `actions/branch.py` to `steps/branch.py`, beside `WHEN_PARAM`; its message no
        longer says "branch"
  - [x] `steps/loop.py` accepts `when` with the type check the branch step makes
  - [x] `_execute_loop_body` reads it before anything else: `false` completes with no rounds and an INFO line;
        an invalid value gives a FAILED result naming it
  - [x] Test in `tests/pipeline/test_executor_loop_body.py`: `false`, `true`, absent, and an unresolved
        `{param}`
- [x] **9.2 A failed `branch` action ends the loop**
  - [x] Add `BranchFailure.GATE`. After the failed-dispatch rule, a failed `branch` action ends the loop with
        `_loop_failure_status`, unless its failure is `GATE`. An `awaits_human` result has already paused the
        loop by then
  - [x] Test: a conflict ends the round and the loop, as PAUSED or FAILED by `on_exhaust`; `GATE` goes on to the
        next round; unfinished tasks pause
- [x] **9.3 The message of an exhausted `action.success` loop** names the first failed action's error
  - [x] Test: a round with failed checks and a refused merge names the checks
- [x] **9.4 `--decision accept` on an `action.success` loop** stamps the review and runs the resumed round, in
      both loop paths. Loops that wait on a verdict are unchanged
  - [x] Test in `tests/pipeline/test_loop_accept.py`: the file gets `pmAccepted` and the round runs
- [x] **9.5 `_flag_kind`:** a failed `checks` action as the first failure gives `STEP_FAILED`, tested before
      `exhausted` and after the PAUSED test
  - [x] Test: that case, and a loop exhausted on a `GATE` refusal stays `REVIEW_UNRESOLVED`
- [x] Success: `tests/pipeline` passes. Note any test whose assertion these rules reverse
- Decided: an accept stamps the review and then asks whether it also completes the loop, in one helper both loop paths call. No existing test changed what it asserts.

**Commit**: `feat: let a loop drive a merge`

## Task 10 — The difference review (D2, D7)

- [x] **10.1 Accept the scope:** `RoundScope.UNREVIEWED = "unreviewed"`. `require_diff` covers it like
      `changes`, naming the scope in its messages. Without a resolved slice, `RoundScopeError`
- [x] **10.2 Implement `actions/review_unreviewed.py`,** which returns a skip, a later round or a whole review
  - [x] R comes from the slice's review file on disk, named by the existing `review_artifact_stems` for `code`.
        B is the end tree of the resolved range, T is `read_integration_target`. A missing or unreadable file
        means no R
  - [x] No unreviewed files: a skip. It comes before any plan, model resolution or save
  - [x] No usable R, no matching run-state review (same template, same reviewed tree), or no base tree: a
        first-round plan over the whole range, with a WARNING saying why
  - [x] Otherwise the `RoundPlan` of D2. `round_range` runs from the base tree to B, and `earlier_end` and
        `this_end` are its two ends
  - [x] When the file has `pmAccepted`, `earlier` is a copy with empty `findings`
- [x] **10.3 Call it from `_review`**
  - [x] A skip returns a successful result with `SKIPPED_KEY` and no verdict; no outcome record is opened
  - [x] A later round uses a copy of the template without `diff_exclude_patterns`, and drops that key from the
        inputs. The whole review keeps the template as it is
  - [x] The recorded tree is B in both cases
- [x] **10.4 Test in `tests/pipeline/actions/test_review_unreviewed.py`** (new)
  - [x] Skip: the file's bytes are unchanged, with and without `pmAccepted`, and no model is resolved
  - [x] Only a `*.toml` or `*.yaml` file changed: a difference review runs and its diff contains the file
  - [x] After a catch-up the range shows no target file, and a target change to a file with an earlier finding
        is not in what the open check measures
  - [x] `reviewedTree` names a tree git does not have: whole-slice review, WARNING, no crash. The same with no
        file, a provider-failure file, and a run-state review of another tree
  - [x] An accepted FAIL, then a code change: the prompt and the verdict hold none of the accepted findings.
        Without the acceptance both hold them
  - [x] git cannot build the base tree: whole-slice review and the WARNING
  - [x] The saved file has the new tree, and the old file is archived
- Decided: a round of this scope records the branch's own tree, because it shows every unreviewed file, those outside the project included. The review is also skipped once `update` found the branch merged, like `checks`. It is refused for another template than `code` or with the step's own `diff` or `files`, and beside a `findings-addressed` gate, as `changes` is.

**Commit**: `feat: review only the code no review has seen`

## Task 11 — The merge gate (D5)

- [x] **11.1 Test support:** `tests/pipeline/merge_support.py` with a slice repository on its branch (design,
      checked task file, code), a writer for a review file with a verdict, tree and optional `pmAccepted`, and a
      writer for a check record. Reuse the `_cf()` shape of `test_branch_merge.py`
- [x] **11.2 Implement `pipeline/merge_gate.py`.** It does not import `branch_ops`
  - [x] `GateProblemKind` (`StrEnum`: review, unreviewed, verdict, checks, behind) and `GateProblem(kind,
        message)`
  - [x] `merge_problems(slice, target, accept, cwd, cf_client)` lists D5's problems. B is the slice branch's
        tip. The file is named as in 10.2; the verdict is compared with `LoopCondition.met_by_verdict`.
        `accept=None` leaves the verdict out
  - [x] `GATE_PROBLEMS_OUTPUT`: the action output key that holds the kinds of a refused merge, as strings
  - [x] An unreadable review file (`SavedReviewError`), an invalid `checks.commands` (`ValueError`) and a
        comparison git cannot make are problems, not exceptions
  - [x] The unreviewed problem names up to three files and `sq review code <slice>`. The behind problem names
        `sq _branch update`
  - [x] `evidence_lines(slice, cwd, cf_client)`: the two lines of the merge commit, with `Checks: none
        configured` for an empty record and `, accepted by the PM` for a file with `pmAccepted`
- [x] **11.3 Test in `tests/pipeline/test_merge_gate.py`**
  - [x] No problem for a reviewed and checked branch, also after a commit of only documents
  - [x] One test per problem kind and per cause in 11.2, and several problems at once
  - [x] An accepted FAIL with unchanged code has no problem; with failed checks it has the checks problem
  - [x] The evidence lines for PASS, an accepted FAIL, and no commands

**Commit**: `feat: add the merge gate`

## Task 12 — `feedback: merge` (D6)

- [x] **12.1 Implement `actions/merge_feedback.py`:** `merge_prompt(context)`, the prompt or `None`
  - [x] It opens with one constant: the slice design and task file are binding, as the revise steps say
  - [x] Each failed command of the latest `checks` result, with exit code or timeout and its tail. A command
        that did not start is left out
  - [x] The files a check command created (`created_files`): ignore, remove or keep each one
  - [x] The latest review's findings when `GATE_PROBLEMS_OUTPUT` of the latest `branch` result includes the
        verdict, the review has findings, and its file has no `pmAccepted`
- [x] **12.2 Wire it in `actions/dispatch.py`**
  - [x] `DispatchFeedback.MERGE = "merge"`. With no prompt the action returns `SKIPPED_KEY` before it resolves a
        model or needs a session
  - [x] `_resolve_prompt` takes `merge_prompt` for `MERGE`. `_resolve_feedback_prompt`, which builds the
        review-revise prompt, stays for `REVIEW` only
  - [x] Two calls run only for `feedback: review`: `start_answer` in `DispatchAction._dispatch`
        (`actions/dispatch.py`), and `record_answers` in `executor.py`
  - [x] An explicit `prompt` comes first, as for `feedback: review`
- [x] **12.3 Test in `tests/pipeline/actions/test_merge_feedback.py`**
  - [x] No checks and no merge result: skipped, no model resolved
  - [x] Failed commands only, findings only, both; a command that did not start only: skipped
  - [x] A created file only: the prompt names it. An edited tracked file only: skipped
  - [x] The prompt has no "Revise … in place" line, and no earlier review is needed
  - [x] A FAIL whose file has `pmAccepted`: its findings are not sent, failed commands still are
  - [x] A provider failure as the latest review: nothing from it
  - [x] Results rebuilt from saved run state (plain dicts) give the same prompt
  - [x] No outcome record is written or changed for the reply
- Decided: the findings list moved from `actions/dispatch.py` to `actions/findings_block.py`, because both prompts use it. When the review file cannot be read, its findings are sent, with a WARNING.

**Commit**: `feat: send failed checks and findings to the fix dispatch`

## Task 13 — `branch: { op: update }` (D5, D6)

- [x] **13.1 Prepare**
  - [x] In `branch_ops.py`, make `_catch_up` and `_require_checked_tasks` public (no underscore)
  - [x] In `git_ops.py`, add `merge_commit_of(tip, target, cwd)`: from `git rev-list --merges --parents
        --ancestry-path {tip}..{target}`, the commit whose second parent is the tip, else `None`
  - [x] In `merge_gate.py`, add `merged_branch_problems(slice, accept, cwd, cf_client)`: `merge_problems` with
        that commit's first parent as `target`. No merge commit is a problem of kind review
- [x] **13.2 Implement the commits in `pipeline/branch_commits.py`.** It does not import `branch_ops`
  - [x] Sort the paths of `guarded_commit.changed_paths` into code files (`is_code_path`), the slice's code
        review with its archived copies (`subject_paths` for `CommitSubject.CODE`), and the rest. Any path in
        the rest raises `GitEnvironmentError` naming the paths, before anything is staged
  - [x] `changed_paths` returns git's error as a string when `git status` fails: raise `GitEnvironmentError`
        with that text
  - [x] Stage with `--literal-pathspecs`. Message with code files: `fix: update slice N before its merge`, with
        writer trailers. Review files only: `review: re-review slice N code (VERDICT)`
  - [x] A refused commit logs git's output at ERROR and raises `GitEnvironmentError` with it. Do not use
        `_write_or_unknown` (see Facts). A git timeout goes through `verify_git_state`
- [x] **13.3 Implement `update_slice_branch(slice, cwd, cf_client, writers)` in `pipeline/branch_update.py`,**
      in this order
  - [x] `MERGE_HEAD` joins the slice branch and the target, in either direction: `git merge --abort` with a
        WARNING. Another merge: `GitEnvironmentError`. A failed abort: `GitStateUnknownError`, logged at ERROR
  - [x] Already merged: a dirty tree raises `GitEnvironmentError`. Otherwise ask `merged_branch_problems` with
        `accept=None`. No problem: check out the target, and the outputs carry `MERGED_OUTPUT` with `ALREADY`. A
        problem: `MergeFailedError` with `OTHER`
  - [x] The checkout is on the target, which lacks the slice's work: check out the slice branch, when the tree
        is clean. On any other branch: `GitEnvironmentError`
  - [x] Commit as in 13.2, then `require_checked_tasks`, then `catch_up`
- [x] **13.4 Wire the op**
  - [x] `BranchOp.UPDATE`, run by `actions/branch.py`, which passes `writer_models(context.prior_outputs)`
  - [x] `sq _branch update --slice N`, with its case in `_describe`. It has no earlier results, so its commits
        have no writer trailers: in prompt-only mode squadron does not know which model wrote the code
- [x] **13.5 Test in `tests/pipeline/test_branch_update.py`** and the step and command tests
  - [x] Leftover code and a saved review are committed, with trailers; a clean tree makes no commit
  - [x] A stray planning document is dirty: the run stops and names it, and nothing is staged
  - [x] The commit is refused by a hook: `GitEnvironmentError` and an ERROR, both with the hook's output, target
        unchanged. `git status` fails: `GitEnvironmentError` with git's text
  - [x] Unchecked tasks: `awaits_human`, before the catch-up
  - [x] The target moved: merged in. A conflict: aborted, on the clean slice branch, `CONFLICT`
  - [x] Fixture killed during `git merge` on the target, and during the catch-up: aborted, back on the slice
        branch. A foreign merge is refused; a failed abort is `GitStateUnknownError` and an ERROR
  - [x] Fixture killed between the checkout of the target and the merge: back on the slice branch
  - [x] Merged with both facts, from the target and from the slice branch: success, on the target, no new
        commit, also when the target has moved on since
  - [x] Fixture where the agent merged the slice branch before the review: fails and says so. An agent's
        fast-forward of a branch with a catch-up merge: the same
- Decided: `checkout`, `is_in_target` and `require_clean_tree` in `branch_ops.py` are public too, because `branch_update.py` uses them. An interrupted merge is this slice's only when `MERGE_HEAD` is exactly the tip of the other branch; anything else is refused and kept.

**Commit**: `feat: add branch update`

## Task 14 — A merge with `accept` goes through the gate (D5, D6)

`accept` is optional until Task 16, so the pipelines keep working: without it a merge runs as today.

- [x] **14.1 Carry `accept`**
  - [x] `steps/branch.py`: `accept` becomes an allowed key, a verdict threshold or a `{param}`, never
        `action.success`, and refused on the other ops. `expand` forwards it
  - [x] `BranchAction.execute` reads it from the params as a `LoopCondition` before any git call, and passes it
        through `_run_op`. A value that is not a verdict threshold, such as an unresolved `{param}`, fails the
        action and names the value, as `parse_when` does. It never becomes `None`
  - [x] `sq _branch merge` gains `--accept`, and `_render_branch` renders it
- [x] **14.2 `merge_slice_branch(slice, cwd, cf_client, *, accept)`, when `accept` is given**
  - [x] The "already merged" return asks `merged_branch_problems` with `accept`, and fails with `OTHER` on a
        problem
  - [x] On the slice branch: commit the review file through 13.2's helper; dirty code files fail with `GATE`;
        any other dirty path raises as today
  - [x] After `require_checked_tasks`, `merge_problems` runs before the target is checked out. Problems raise
        `MergeFailedError` with `GATE`, all messages in the text
  - [x] `BranchAction` puts the gate kinds in the failed result's `GATE_PROBLEMS_OUTPUT`
  - [x] The merge message has the evidence lines below the subject, before any `Closes` lines
- [x] **14.3 Test** in `tests/pipeline/test_branch_merge.py` and the step, renderer and command tests
  - [x] Each gate kind refuses with the target unchanged and the checkout on the slice branch
  - [x] A FAIL review is refused through `BranchAction`; an unresolved `{param}` fails before any git call
  - [x] The exact merge message for PASS with four checks, an accepted FAIL and no commands
  - [x] A review file saved by the round is committed first; a hook that refuses it ends the run
  - [x] Dirty code files: `GATE`. A dirty planning document: `GitEnvironmentError`
- Decided: the gate's tests are in the new `tests/pipeline/test_gated_merge.py`, because `test_branch_merge.py` is already long. Uncommitted code is listed as a problem of kind checks beside the gate's own, so the next round still gets the review's findings.

**Commit**: `feat: ask the merge gate when a merge names accept`

## Task 15 — Prompt-only rendering (D9)

- [x] **15.1 Implement in `prompt_renderer.py`**
  - [x] A `loop:` with `until: action.success` and a `branch: merge` in its body renders the body's `branch` and
        `checks` steps once, in order. Its other steps are left out with one INFO line. With `when: false` it
        renders nothing. Every other loop keeps today's WARNING
  - [x] A builder for `checks` gives `sq _checks`; its text says to show the failure and stop, and after a fix
        to run the three commands again
- [x] **15.2 `commands/sq/run.md`:** add `### branch` and `### checks` sections and both names to the
      `action_type` list. `branch`: run the command; on exit 1 show the error and stop. For unreviewed files run
      the review the error names, then the merge command again
- [x] **15.3 Test** in `tests/pipeline/test_prompt_renderer.py` (the three commands in order, `when: false`, an
      ordinary loop unchanged) and `tests/cli/test_run_md_actions.py` (both sections exist)

**Commit**: `feat: render a merge loop in prompt-only mode`

## Task 16 — Every merge needs `accept` (D6)

One commit: a required `accept` breaks the five pipelines until they have the loop.

- [x] **16.1 Require `accept` on a merge**
  - [x] `steps/branch.py` rejects a merge without it, pointing to the merge loop in `docs/PIPELINES.md`.
        `BranchAction` fails without it, and `sq _branch merge` requires `--accept`
  - [x] Remove the ungated path from `merge_slice_branch`; `accept` has no default
  - Decided: the action parses `accept` when it runs a merge, so `sq _branch merge` without `--accept` exits 1 with the same text as the step's error; a merge with `when: false` still needs none. Validation of an `implement` without an enter now points to the merge loop too.
- [x] **16.2 The pipelines:** replace the merge step with D6's loop and add `merge-attempts: "3"`, one item per
      file
  - [x] `P6.yaml` (the loop goes before the summary)
  - [x] `P56.yaml`, with `{code-review-model}`
  - [x] `P456.yaml`, with `{code-review-model}`
  - [x] `implement.yaml`
  - [x] `implement-plan.yaml`: `slice: "{slice.index}"` on both branch steps and the review, `on_exhaust: fail`
  - [x] The branch comments in `example.yaml`
  - Decided: `sq review code --max N` takes P6's one loop to revise with and refused P6 once it had two. `review_revise.py` now leaves a merge loop out; `is_merge_loop` moved to `loop_rules.py` for it.
- [x] **16.3 `docs/PIPELINES.md`, `branch` section:** `update`, `accept`, what a merge needs, the merge loop as
      a block to copy, `merge-attempts`, and the break for custom pipelines that merge
- [x] **16.4 Update the existing tests** by the rule above. Known: the files in the LLD's table. `P6`'s
      end-to-end test needs the `checks` action in its registry and a fake review that writes `reviewedTree`.
      The test that a merged branch "succeeds without doing anything" now needs both facts (D5)
  - Decided: tests whose assertion changed, each by a named decision. D6, a required `accept` and the loop in place of the merge step: `test_builtin_pipelines.py` (params, body, loop thresholds, drift end, round scopes), `test_branch_when.py`, `test_code_pipelines_branching.py` (shape, summary position), `test_loader_integration.py` (P456's last step), `test_revise_artifact_kind.py` (skips the merge loop), `test_run_producer_only.py` and `test_run_until.py` (step name `merge`), `test_prompt_renderer.py` (`--accept`). D5, the merge commit's two lines: two message tests in `test_branch_merge.py`. D6, uncommitted code is a gate refusal: its dirty-tree test now dirties a document. Its conflict tests tell the gate to see no problem, since a branch behind the target never reaches the merge otherwise.
- [x] **16.5 Success:** a merge without `accept` is refused by the step, the action and the command.
      `tests/pipeline` and `tests/cli` pass, and `sq run P6 204 --dry-run` exits 0

**Commit**: `feat: merge only code that was reviewed and checked`

## Task 17 — The merge loop end to end

- [x] **17.1 Write `tests/pipeline/test_merge_loop.py`:** the loop run by `execute_pipeline` in a temporary
      repository, with the real branch, checks and review actions, a scripted dispatch and a scripted reviewer
      and open-check judge below `ReviewAction`. A defect found here is fixed here
  - [x] Unchanged code: one round, no dispatch or review call, one run of the commands, merged
  - [x] A code change committed after the review: reviewed alone, and the new file names the merged code
  - [x] A revise round edited `pyproject.toml`: that change is reviewed before the merge. One that edited only
        `*.py` files: no difference review runs
  - [x] First round fails its checks, second passes: one fix dispatch with the output, one merge commit
  - [x] A check command formats a tracked file: the next round commits it and merges with no fix dispatch
  - [x] A check command creates an untracked file: a fix dispatch names it, and once git ignores it the slice
        merges without it
  - [x] The difference review is FAIL, then PASS after a fix: merged, the earlier finding shown as closed
  - [x] The provider fails in the difference review: the next round reviews the whole slice and merges
  - [x] The target moved: the commands ran with it merged in, and its files were not reviewed
  - [x] No commands configured: merged, with the WARNING and the merge-commit line
  - [x] An accepted FAIL with unchanged code: the review is skipped, the file keeps `pmAccepted`, merged. With
        failing checks: not merged
  - [x] `merge=false`: no rounds, the slice branch stays checked out and unmerged
  - [x] Unchecked tasks: the run pauses before any command runs
  - Decided: the tests run the whole built-in P6, with only the dispatch text, the reviewer and the open-check judge scripted (`tests/pipeline/merge_loop_support.py`); after a revise round that touched `pyproject.toml` the difference review shows that round's `*.py` files too, because the revise review keeps the earlier tree when it hid a file. No defect was found.
- [x] **17.2 Resume cases in the same file,** split to `test_merge_loop_resume.py` if it passes ~300 lines
  - [x] After rounds ran out on failed checks: the run paused with the target unchanged, and the fix dispatch
        gets the saved output
  - [x] Killed between `--decision accept` and `update`: the accepted file is committed and the merge goes
        through
  - [x] Fixture killed between the catch-up and the merge: the target's files are not reviewed
  - [x] Killed between the difference review and the merge: the file is committed, no second review
  - [x] Killed during the merge, and just after it: exactly one merge commit
  - Decided: in `test_merge_loop_resume.py`; the accept case pauses in the merge loop, since the revise loop commits its own accepted file.
- [x] **17.3 Batch cases in `tests/pipeline/test_implement_plan.py`**
  - [x] A catch-up conflict: flagged `branch_conflict` after one round
  - [x] Checks still failing when the rounds run out: flagged `step_failed`, the target unchanged, the next item
        runs
  - [x] A review still below `accept`: flagged `review_unresolved`
  - Decided: added as slices 311 to 313 of the existing batch, which leaves the file at about 375 lines.

**Commit**: `test: cover the merge loop end to end`

## Task 18 — This repository's checks, docs and CHANGELOG (D3)

- [x] **18.1 `.squadron.toml`:** add D3's `checks.commands` and `checks.timeout_s`, keep the `metrology.*` keys,
      and remove the file's entry from `.gitignore`. If the checkout has no such file, create it with the
      `checks.*` keys only
- [x] **18.2 `docs/PIPELINES.md`:** the `checks` step in the step and action catalogs, its config keys and
      record, `round_scope: unreviewed`, `feedback: merge`, `when` on a loop, what `action.success` loops do on
      accept and on exhaustion, and the prompt-only section
- [x] **18.3 `CHANGELOG.md`, Unreleased,** from the user's point of view
  - [x] What a merge now needs, `checks.commands`, `merge-attempts`
  - [x] The break: a custom pipeline that merges needs `accept`, a `checks` step and a code review
  - [x] `--decision accept` and the exhaustion message of `action.success` loops
  - [x] A clone of this repository with its own untracked `.squadron.toml` must move it before pulling
- [x] Success: `uv run sq _checks` prints `4 passed`; the doc tests in `tests/docs` pass
- Decided: the config keys are also listed in `docs/COMMANDS.md`, where every other key is.

**Commit**: `docs: describe the merge loop and configure this project's checks`

## Task 19 — Validation

- [x] `ruff format --check`, `ruff check` and `pyright` are clean, and the full suite passes
      - Verified at close-out: `uv run sq _checks` printed `4 passed (reused the passing record of this code)`, exit 0.
- [x] Run the LLD's Verification Walkthrough steps 1 to 4 and 6. Correct the LLD where the real output differs
      from the text
      - Verified at close-out: the dry run exits 0, `sq _checks` as above, a repository without commands prints
        `no checks configured (checks.commands)` and exits 0, and step 6's five test files give `78 passed`.
- [x] Run walkthrough step 5 last, with the work committed. The review file it saves goes into the commit
      - Verified at close-out: the file in commit `2d4f496df` has `reviewedTree: 6bb94c02…` (one 40-character id). The
        pipeline's later review (CONCERNS, `dfc953449`) replaced it and has no `reviewedTree`.
- [x] Every line under the LLD's Test Cases has a test
      - Verified: all 39 lines were matched to tests, the last three to those added with the review fixes. Those four
        test files give `92 passed`.

Decided: the code review of step 5 was FAIL with four findings, and all four are fixed in this commit, each with
a test: a repeated whole-slice review shows hidden files that changed, an `UNKNOWN` review vouches for nothing,
`update` keeps an unfinished conflict resolution, and a dirty tree's message fits its caller. The LLD says so in D1,
D2, D5 and the failure table. The pipeline's own code review reads the fixes, so no second review was run here.

Decided: `tests/cli/test_review_save.py` names a plain model, because the default recipe started a real SDK process
and the scripted reviewer never ran.

**Commit**: `docs: record slice 204's walkthrough results`
