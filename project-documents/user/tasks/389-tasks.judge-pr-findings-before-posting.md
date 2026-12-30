---
docType: tasks
slice: judge-pr-findings-before-posting
project: squadron
lld: user/slices/389-slice.judge-pr-findings-before-posting.md
dependencies:
- 382
- 387
- 430
- 953
projectState: 0.26.1 released on main. 387 shipped `--post --inline`, `--from` and
  `--drop`; 382 the scratch worktree; 430 and 953 the comb call, its parser and the
  verifier alias checks. Design 389 is committed, all decisions decided.
dateCreated: 20261223
dateUpdated: 20261223
status: complete
turns: 38
promptTokens: 2803264
cachedTokens: 2526158
cacheWriteTokens: 277074
completionTokens: 43038
durationSeconds: 341.1
costUsd: 3.583101
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.5831008
    completionTokens: 43038
---

## Context Summary

- Working on slice **389, judge PR findings before posting**, in initiative 380 (pull-request
  workflow). It adds `--judge` to `sq review pr --post`: one model call between the review and the
  post reads each `concern` and `fail` finding against the code and answers keep or drop. Dropped
  findings are left out of the post, and the answers go to a record file beside the saved review.
- Delivers `recipes/pr_judge.py`, `cli/commands/review_pr_judge.py`, the config key
  `review.pr_judge_model`, and a measurement of the judge on the 50-PR benchmark.
- Next planned slice: **388**, watch and review open PRs, which calls `check_judge_options`,
  `run_judge` and `apply_judgement`.
- Decisions are cited as **D1**-**D10**; the LLD is the specification. Tasks reference it rather
  than repeating it.

### Decided in this breakdown (the LLD is updated to match)

- `persist.run(result)` stays where it is in `review_pr.py`. With `--judge` it is also called just
  before `run_judge`; `CliPersist` saves once and returns the first outcome again. Without
  `--judge` nothing moves.
- A review with nothing to judge makes no worktree, call or record, and prints
  `Judge (ALIAS): nothing to judge` (D8). The verdict rule for an incomplete review still applies
  (D5), because `--drop` may already have turned the verdict into PASS.
- `review_pr_from.py`'s private `_refuse` moves to `cli/commands/refusal.py`. The judge module
  needs it, and `review_pr_from.py` will import the judge module.
- The agent twin `commands/agents/sq-review/SKILL.md` gets the same text as `commands/sq/review.md`.

### Facts checked against the code (20261223)

- `CliPersist.paths` (`review_recipe.py`) holds the saved path, or is empty when nothing was saved.
  A recipe review saves inside `_run_review_command`; a single-model review saves in `review_pr`.
- `_run_review_command` exits 1 itself on an `UNKNOWN` recipe review, so a new review that reaches
  the judge while incomplete has the verdict FAIL.
- `ReviewResult.recipe` is `None` for a single-model review and else has `complete`.
  `to_dict()` writes neither `recipe` nor `complete`, so the new JSON key cannot collide.
- `PostableReview(...)` is constructed only in `postable_review.py` and `saved_pr_review.py`.
- `StructuredFinding.severity` is lower case; use `.level`. `SCORED_SEVERITIES` holds upper-case
  strings. A missing category is stored as `uncategorized`, which `map_historical_category` maps
  to `None`, as it does a missing one.
- `builtin_template` and `stage_model` are in `recipes/stage_config.py`; `StageModel`, `call_comb`
  and `ReviewCall` in `recipes/comb_call.py`. `resolve_model_alias` returns no profile for an
  unknown alias.
- `tests/cli/test_command_surface.py` compares the options `sq review pr` registers with the flags
  in `commands/sq/review.md`. The task that adds the option updates that file.
- With `FakeProcessRunner`, `ScratchWorktree` cannot run (`git worktree add` makes no directory).
  `tests/cli/test_review_pr_worktree.py` has the runner that uses real git and scripted `gh`.
- All 100 stored benchmark reviews and all 50 sandboxes are on this machine. `structured_findings`
  and `findings` are in the same order in every file, 527 findings would be sent, and none has the
  coverage category.

### Rules for every task

- **Existing tests.** Mechanical updates (a changed signature, a moved name, a pinned set, a count
  or a text) are made in the task that makes the change. A test may change what it asserts only
  where a named decision reverses what it pins; note each such test under the task. 387's post,
  inline and from tests and 953's verifier refusal tests must pass **unchanged**: both are design
  criteria.
- **Before each commit:** `ruff format`, `ruff check`, `pyright` (zero errors), and the tests of the
  touched area. No test calls a model, `gh` or the network.
- **Printing.** Escape every value put into Rich output (`test_rich_escape_guard.py`), and print
  paths and reasons with `soft_wrap=True` so they are not broken across lines.
- Source files ~300 lines, functions ~50. Every compared value is defined once.

---

## Task 1 — Share the real-worktree test scaffolding

- [x] **1.1 Move, no behavior change**
  - [x] Create `tests/cli/pr_worktree_support.py`. Move into it from
        `tests/cli/test_review_pr_worktree.py`: `_HybridRunner`, `_run_git`, `_rev_parse`, `_ok`, the
        two payload builders and `_patch_host_with_hybrid_runner`, with public names
  - [x] The patch helper takes extra scripted `gh` answers, appended after the two it has, so a
        test can script the reads and writes of a post
  - [x] Move the `real_checkout` fixture to `tests/cli/conftest.py`
        (`tests/load/test_worktree_concurrency.py` has its own fixture of that name; leave it)
  - [x] Effort: 1
- [x] **1.2 Verify**
  - [x] `tests/cli/test_review_pr_worktree.py` passes; only its imports and helper names changed

**Commit**: `test: share the real-worktree helpers of the PR review tests`

## Task 2 — `complete` on a postable and a saved review (D5)

- [x] **2.1 Implement**
  - [x] `review/postable_review.py`: `PostableReview` gains `complete: bool | None`, and one function
        gives it for a `ReviewResult`: `result.recipe.complete`, or true without a recipe.
        `from_result` uses it
  - [x] `_save_pr` in `cli/commands/review_pr.py` passes `json_fields` as `target.json_fields()` plus
        `complete` from the same function. `PrTarget.json_fields()` is unchanged
  - [x] `review/saved_pr_review.py`: the file model reads `complete` (absent → `None`), `load` sets
        it, and `drop_findings` carries it. The verdict rule of `drop_findings` does not change
  - [x] Effort: 2
- [x] **2.2 Tests**
  - [x] Through the command with `--json` (`tests/cli/test_review_pr_persistence.py`): the file has
        `complete: true` for a single-model review, and `false` for a result whose recipe is
        incomplete
  - [x] `tests/review/test_saved_pr_review.py`: `complete` true, false and absent load as `True`,
        `False` and `None`; `drop_findings` keeps the value; dropping every concern and fail of an
        incomplete review still gives PASS, 387's verdict
  - Note: the two fake `_Result` classes in `tests/cli/test_review_pr.py` gained `recipe = None`, since
    the save step now reads it. No assertion changed.

**Commit**: `feat: record whether a saved PR review is complete`

## Task 3 — One alias check for verifiers and the judge (D6)

- [x] **3.1 Implement** in `recipes/model_ref.py`
  - [x] A public function takes a role name and an alias and returns the reason it cannot work, or
        `None`: `tool_use` false; no provider profile; unknown profile; the profile's own key variable
        unset or empty. The texts are today's, with the role in place of the word `verifier`
  - [x] `_refuse_verifiers` calls it with the role `verifier` and wraps the reason with
        `_refuse(recipe, reason)`. `_refuse_unusable_profile` goes away
  - [x] Effort: 1
- [x] **3.2 Tests** (`tests/recipes/test_model_ref.py`)
  - [x] 953's verifier refusal tests pass unchanged
  - [x] The function with the role `judge`: one case per reason, each naming the alias (and the
        variable, for a missing key); `None` for a usable alias and for a profile with no key variable

## Task 4 — Config key `review.pr_judge_model` (D9)

- [x] **4.1 Implement** in `config/keys.py`
  - [x] `REVIEW_PR_JUDGE_MODEL_KEY = "review.pr_judge_model"` and its `CONFIG_KEYS` entry: type `str`,
        default `None`, a description that says `sq review pr --judge` refuses until it is set
  - [x] Effort: 1
- [x] **4.2 Tests** (`tests/config/`)
  - [x] Registered as a string with no default; unset reads as `None`
  - [x] `sq config set`, `get` and `unset` accept the key

## Task 5 — Recall findings from structured findings

- [x] **5.1 Implement** in `recipes/recipe_outcome.py`
  - [x] A second public function takes a sequence of `StructuredFinding` and returns recall findings
        that keep the review's own ids: summary as the title, severity upper case (`.level.value`)
  - [x] It and `recall_findings` share the field building in `_recall_finding`; no field logic is
        written twice. `recall_findings` keeps its signature and output
  - [x] Effort: 1
- [x] **5.2 Tests** (`tests/recipes/test_recipe_outcome.py`)
  - [x] For one `ReviewResult` with a located `fail`, a `concern` with a historical category and a
        `concern` with none, the new function over `result.structured_findings` returns the same
        recall findings as `recall_findings(result.findings)`, apart from the ids

**Commit**: `feat: add the PR judge's config key and the pieces it shares`

## Task 6 — `recipes/pr_judge.py`: the judge call (D2, D3, D5, D6)

- [x] **6.1 Implement**
  - [x] `judged_findings(review)`: findings whose level is in `SCORED_SEVERITIES` and whose category
        is not `COVERAGE_CATEGORY` (`review/coverage.py`), in the review's order. `comb_input` cannot
        serve: it takes recall findings, where the coverage category is already mapped to `other`
  - [x] `JudgeError(Exception)`, the one failure type
  - [x] `Judgement` (frozen): alias, model (the model id sent), decisions as review id →
        `CombDecision` in the review's order, `RunCost`, the duplicate and unknown-id counts, and
        `dropped_ids`
  - [x] Rename `RunCost._cost` (`review/run_cost.py`) to `cost_text` and use it here and in Task 11:
        `cost {cost_text()}`. No new cost helper
  - [x] `judge_review(...)` with the LLD's signature. Nothing to judge → a `Judgement` with no
        decisions and an empty `RunCost`, no call. Otherwise load `builtin_template(COMB_TEMPLATE_NAME)`
        with `asyncio.to_thread` (it reads a file), call `call_comb`, and map `F1..Fn` back with
        `decisions_by_finding` (`recipes/kept_findings.py`), which Task 5's ids make return review ids
  - [x] `ProviderError` → `JudgeError` with the provider's message and the cost text of
        `RunCost.from_error`. No finding sent is `KEEP` or `DROP` → `JudgeError` with the cost. Check the
        decisions themselves: `is_empty` misses an answer that names unknown ids only (D6). No other
        exception is caught
  - [x] No import from `squadron.codehost`, `squadron.cli` or `typer`
  - [x] Effort: 3
- [x] **6.2 Tests** (new `tests/recipes/test_pr_judge.py`, with `ScriptedReviewCall`,
      `decisions_text` and the provider error builders of `tests/recipes/support.py`)
  - [x] Notes, passes and the coverage finding are not in the text sent; a review with only those
        makes no call
  - [x] One call: the `comb` template, its three tools, `cwd` equal to the worktree, and the changed
        paths one per line
  - [x] Ids `F001`, `F004`, `F009` are sent as F1..F3; `F2: DROP` drops `F004`
  - [x] F1 and F3 of three answered → the second is `UNDECIDED` and not dropped
  - [x] `F1: KEEP` and `F9: DROP` → no error, `unknown_ids` is 1. `F1: KEEP` then `F1: DROP` → kept,
        `duplicate_decisions` is 1
  - [x] Only `F9: KEEP`, and prose with no decision line → `JudgeError` with the cost
  - [x] A provider error with spend → `JudgeError` whose text has the cost; one without → `cost not
        reported`. A `RuntimeError` from the call is not converted
  - [x] `tests/codehost/test_import_boundaries.py` gains one case for this file (nothing from
        `squadron.codehost` or `squadron.cli`); its existing cases are unchanged

## Task 7 — The judge record model and its path (D7)

- [x] **7.1 Implement** in `recipes/pr_judge.py`
  - [x] `JudgeRecord`, a Pydantic model with the LLD's keys. `judged_at` is UTC to the second and
        serializes with `Z`; `cost` is `RunCost.json_fields()` as it is
  - [x] `judge_record_path(review_file)`: the whole file name with the first `-review.` replaced by
        `-judge.`, plus `.json`, in the same directory
  - [x] Effort: 1
- [x] **7.2 Tests**
  - [x] Paths: `pr-42-review.code.md` → `pr-42-judge.code.md.json`; the `.json` review of the same PR
        gives a different path; a name with owner and repository keeps that segment; `saved.json` →
        `saved.json.json`
  - [x] A record path does not match `*-review.*`
  - [x] Dumped to bytes and validated back, a record is equal, with a null `reason` and null cost

**Commit**: `feat: judge a review's findings with the shipped comb`

## Task 8 — Share the refusal helper

- [x] **8.1 Move, no behavior change**
  - [x] Move `_refuse` from `cli/commands/review_pr_from.py` to a new `cli/commands/refusal.py` as
        `refuse` (WARNING log, red line on stderr, returns the `typer.Exit(1)` to raise).
        `review_pr_from.py` imports it
  - [x] Effort: 1
- [x] **8.2 Verify**
  - [x] `tests/cli/test_review_pr_from.py` passes unchanged

## Task 9 — `check_judge_options` (D6, first table)

- [x] **9.1 Implement** in new `cli/commands/review_pr_judge.py`
  - [x] `check_judge_options(*, judge, post, checkout_cwd) -> StageModel | None`: `None` without
        `--judge`. Refuse through `refuse`, in this order: no `--post`; the key unset or blank
        (name the key and `sq config set`); then Task 3's function with the role `judge`. Return
        `stage_model(alias)`
  - [x] The key is read with `get_config(REVIEW_PR_JUDGE_MODEL_KEY, cwd=checkout_cwd)`
  - [x] Effort: 2
- [x] **9.2 Tests** (new `tests/cli/test_review_pr_judge_options.py`)
  - [x] Each row: `typer.Exit` with code 1, one WARNING record, and the text the table asks for,
        including an unknown alias and an empty key variable. Test aliases are patched in as
        `tests/recipes/conftest.py` does
  - [x] Without `--judge` it returns `None` even with nothing configured
  - [x] A usable alias returns its `StageModel`, effort and output limit included
  - [x] The project config of `checkout_cwd` decides, not that of the process directory

**Commit**: `feat: check the PR judge's options and model before any call`

## Task 10 — `run_judge` (D4)

- [x] **10.1 Implement** in `review_pr_judge.py`, with the LLD's signature
  - [x] Nothing in `judged_findings(review)` → the empty `Judgement`, with no worktree
  - [x] The review call is `run_review_with_profile` with `convention_root=checkout_cwd` and
        `setting_sources_override=[]` bound, looked up when called so a test can patch the module's name
  - [x] With `worktree` given, run there. Without, make a `ScratchWorktree` from `runner`, `record`,
        `fetched.head_ref`, a run id made as `review_pr` makes its own, and `checkout_cwd`
  - [x] Turn `WorktreeError` and `ProcessTimedOutError` into `JudgeError` **only around entering the
        worktree** (the `ExitStack` pattern of `review_pr`). Leave the error's `fix_hint` out: it names
        `--no-tools`, which does not help the judge
  - [x] Run `judge_review` with `asyncio.run`, passing `fetched.changed_paths` as `changed_paths`
  - [x] Effort: 2
- [x] **10.2 Tests** (new `tests/cli/test_review_pr_judge_run.py`: Task 1's real checkout and runner,
      `run_review_with_profile` patched in `review_pr_judge` with a fake that records its arguments)
  - [x] The call carries `convention_root` equal to the checkout, `setting_sources_override=[]`, and a
        `cwd` that exists during the call, holds the PR head's `app.py` and is not the checkout. Its
        `changed_files` input is `fetched.changed_paths`, one per line
  - [x] That worktree is gone after success, after a provider error and after an answer with no
        decision; a given `worktree` is used and not removed, with no `git worktree add`
  - [x] `git worktree add` failing, and timing out → `JudgeError`, no call
  - [x] Nothing to judge → no `git worktree add`, no call

## Task 11 — `apply_judgement` and the failure exit (D5-D8)

- [x] **11.1 Implement** in `review_pr_judge.py`
  - [x] `apply_judgement(review, judgement, *, review_file, dry_run) -> PostableReview`, in this order:
        print D8's lines; write the record; print `Saved judge verdicts to PATH`; return the review
        without the dropped findings
  - [x] No decisions → only `Judge (ALIAS): nothing to judge`, no record and no warning. Dry run → no
        record and no warning. `review_file` `None` otherwise → a WARNING, logged and printed, that the
        verdicts were not saved, and go on
  - [x] The record: digest over the review file's bytes, then `archive_existing_review(record_path)`,
        then `write_new_file(..., force=True)`. A false return or an `OSError`, including from reading
        the review file → `JudgeError` naming the record's path
  - [x] Drop with `drop_findings(review, judgement.dropped_ids)`. When `review.complete` is false, set
        D5's verdict on what is returned, whether or not anything was dropped
  - [x] `judge_failure(error, *, retry) -> typer.Exit` for the two command paths: one WARNING log line
        and one red message through `refuse`: the error, that nothing was posted, and `retry`
  - [x] One function builds `retry` for a new review from the saved path or `None`, the PR's URL and
        `inline`. A `.json` review: where it is and the whole command, `sq review pr URL --post --from
        FILE --judge`, with `--inline` when it was given and FILE shell-quoted. A markdown one: where
        it is, and that a retry is a new review. None: that it was not saved. The `--from` path names
        FILE and says to run the same command again, so its `--drop` is not lost
  - [x] Effort: 3

  Decision: `new_review_retry` also takes `dry_run` and appends `--dry-run`, so a preview is not
  retried as a real post (LLD D6 says so now).

- [x] **11.2 Tests** (new `tests/cli/test_review_pr_judge_apply.py`)
  - [x] Two of five dropped: stderr has the counts and one line per dropped or undecided finding; the
        record validates through `JudgeRecord` from the bytes on disk, with ids, verdicts, reasons, alias,
        model, cost and the review file's digest; the review file is byte-identical; the returned review
        lacks the two and keeps `total_findings`
  - [x] No cost → `cost_usd` null and `cost not reported`
  - [x] Verdicts: an incomplete review with every concern and fail dropped → `UNKNOWN`; one of two
        concerns dropped → `FAIL`; nothing judged and a PASS left by `--drop` → `UNKNOWN`; the coverage
        finding beside two dropped concerns → `CONCERNS`
  - [x] Judged twice → the first record in `archive/`, the second beside the review. The review
        replaced by a new one → the old record's digest does not match it
  - [x] The `.md` and `.json` reviews of one PR, each judged → two records
  - [x] `os.replace` failing with an earlier record present → `JudgeError` naming the path, the earlier
        bytes unchanged, no temporary file left. `archive_existing_review` returning false → the same
        error
  - [x] Dry run → lines printed, no record. `review_file=None` → a WARNING, no record
  - [x] `judge_failure` exits 1. The three retry texts: the `.json` one has the URL, `--post`, the file
        name and `--judge`, and `--inline` only when given

**Commit**: `feat: run the PR judge and save its verdicts beside the review`

## Task 12 — `--judge` with `--from`

Tasks 12 and 13 share one commit: between them the option would exist and do nothing on a new
review.

- [x] **12.1 Implement**
  - [x] `review_pr` gains `--judge` (a flag). Call `check_judge_options` after `check_from_options` and
        `resolve_repo_cwd`, before the `--from` branch, and pass the `StageModel` to `post_saved_review`
  - [x] `post_saved_review` gains `judge_model: StageModel | None`. With it, in this order: load; apply
        `--drop`; refuse a file whose `complete` is `None` (say to save the review again), with no host
        call; fetch; the PR check; refuse when `fetched.head_sha` is not `reviewed_sha`, with or without
        `--inline`, naming both and saying to run a new review; `run_judge`; `apply_judgement` with
        `from_file`; `post_review`. The existing `--inline` refusal keeps its text when `--judge` is absent
  - [x] `JudgeError` from either call → `raise judge_failure(...) from exc`
  - [x] Add `--judge` to `## Subcommand: pr` in `commands/sq/review.md` and
        `commands/agents/sq-review/SKILL.md`: the option line; `--judge` among the flags passed only when
        the operator typed them; and D6's retry rule (a `--json` review is retried with `--post --from
        FILE --judge`, a markdown one only by a new review). The sentence "Do not re-run the review to
        retry the post" stays word for word (`test_command_gate_text.py` pins it). Beside it: after a
        failed judge, run either retry only when the operator asks for it
  - [x] Effort: 3
- [x] **12.2 Test support** (new `tests/cli/pr_judge_support.py`, fixtures in `tests/cli/conftest.py`)
  - [x] A configured judge: a test alias on a profile whose key variable is set to a dummy, and the
        config key written to the project config of `pr_review_repo`
  - [x] A scripted judge call patched into `review_pr_judge`, recording its arguments, and a fake
        `ScratchWorktree` patched in beside it that records each creation and removal
  - [x] A helper that saves a review with `complete`, through `save_review_result`
- [x] **12.3 Tests** (new `tests/cli/test_review_pr_judge_from.py`)
  - [x] `--inline --judge`: the dropped finding is in no thread, summary body or hidden list; the count
        line and verdict follow what is left; notes and the coverage finding are posted; one model
        call; FILE is byte-identical; the record is beside it; exit 0
  - [x] With `--drop F007` too: F007 is not in the text sent, and the count line covers both
  - [x] Every sent finding dropped, notes left → PASS, no inline threads; the summary is posted and
        lists the notes
  - [x] Only the coverage finding gating → no model call, verdict `CONCERNS`, posted, no record
  - [x] No `concern` or `fail` → the same writes as without `--judge`, no record
  - [x] Dry run: zero writes, no record, and stdout equal to a dry run with `--drop` of the same ids
  - [x] No `complete` key → exit 1 with no host built; without `--judge` the same file posts. Head
        moved → exit 1 naming both shas, no judge call, no write
  - [x] Worktree failure, worktree timeout, provider error, `F9: KEEP` only, and an unwritable
        record: each exit 1, zero writes, a WARNING, and FILE named
  - [x] The summary write fails → exit 1, and the record exists with the decisions
  - [x] A finding with an open thread from an earlier post is dropped → no call touches the thread and
        the finding is not in the new summary
  - [x] Each row of D6's first table with `--from` → exit 1, no host built, no judge call

## Task 13 — `--judge` on a new review

- [x] **13.1 Implement** in `cli/commands/review_pr.py`
  - [x] With a judge model, after `_run` returns and still inside the worktree block: `persist.run(result)`,
        build the `PostableReview`, and call `run_judge` with `worktree=worktree.path`. On the
        `--no-tools` path do the same with no worktree. One local helper serves both
  - [x] After the existing `outcome = persist.run(result)`: `apply_judgement` with the first of
        `persist.paths` or `None` and the command's `dry_run`, then `post_review` with the review it
        returns
  - [x] `JudgeError` from either call → `raise judge_failure(...) from exc`
  - [x] `_exit_on` gets the judged review's verdict when there was a judge, else `result.verdict`
  - [x] Nothing else in the file changes, and the judge logic stays in its own module
  - [x] Effort: 3
- [x] **13.2 Tests** (new `tests/cli/test_review_pr_judge_new.py`: Task 12's support for
      `--no-tools`, Task 1's real checkout for the tools path)
  - [x] Tools path: one `git worktree add` for the command; the judge's `cwd` is the review's
        worktree; the review file exists when the judge's call is made. The worktree is gone after
        success, after a provider error and after an answer with no decision
  - [x] `--dry-run`: the review is saved, zero writes, no record, the verdict lines on stderr, and the
        summary and thread bodies are those of a `--from` dry run with `--drop` of the same ids
  - [x] `--no-tools`: the review file exists when the judge's call is made; one worktree, for the judge
  - [x] The exit code follows the judged verdict, equal to the posted summary's: a FAIL review whose
        `fail` is dropped exits 0; an incomplete one with everything dropped exits 1 with `UNKNOWN`. The
        saved file keeps the reviewer's verdict
  - [x] Judge failure → exit 1 whatever the verdict, zero writes, the review on disk; the message names
        `--from` for `--json`, and a new review for markdown
  - [x] A `RuntimeError` from the judge on the tools path → the review is on disk, nothing is
        posted, the worktree is removed
  - [x] `--no-save --judge` → judged and posted, no record, a WARNING. A failed save → the same, and
        the exit code a failed save has today
  - [x] Each row of D6's first table → exit 1, no host built, and the review call is not made
  - [x] Without `--judge`, 387's post, inline and from test files pass unchanged, and so does
        `test_command_surface.py`

**Commit**: `feat: judge PR findings before posting with --judge`

## Task 14 — Benchmark script `judge_pr.py` (D10)

Folder: `project-documents/user/reference/review-recall-results/20261122-martian/` ("the folder").
Run its scripts with the slice branch's Python (`uv run python`), from the squadron checkout.

- [x] **14.1 Write `judge_pr.py ALIAS LABEL RUN[,RUN] [JOBS] [CASE]`**
  - [x] Input: the cases of `cases.json`, by `name`, as `out/{name}-lp-new-{run}.json`. A missing file is
        an error naming it, not a skip
  - [x] Build the `PostableReview` as D10 says: descriptions from `findings` by position, `reviewed_sha`
        from the sandbox's `HEAD`, `complete` true. Stop when the two lists differ in length or titles
  - [x] Check the alias with Task 3's function. Call `judge_review` with `run_review_with_profile`,
        `convention_root` equal to the sandbox and `setting_sources_override=[]` bound, the sandbox as
        the worktree, and changed files from `git diff --name-only {base_local} HEAD`, as `comb.py` does
  - [x] Write `comb/{LABEL}/{name}-lp-new-{run}.json` in `comb.py`'s shape. `kept` is every index in
        `findings` that D5 posts: `KEEP`, `UNDECIDED` and those not sent. `decisions` keeps the reasons.
        Write to a `.part` file and move it, and skip a case whose output exists, so a killed or failed
        run continues when started again. Failed calls are counted and named, and exit 1
  - [x] Effort: 2
- [x] **14.2 Check one case**
  - [x] With `OPENROUTER_API_KEY` loaded as `run_review.sh` loads it, run `sol-r` on one case of run 1.
        The output has a decision per finding sent, `kept` agrees with them, and `cost_usd` is not zero
  - [x] `git -C {sandbox} status --porcelain` is empty after

**Commit**: `docs: add the PR judge benchmark script`

## Task 15 — Judge and score the 50 PRs (D10)

- [x] **15.1 Judge** both runs with `sol-r` and the label `judge-sol-r`, in the background
  - [x] 100 output files. Start the script again for failed calls until none is left
- [x] **15.2 Score**
  - [x] Extend `../20261222-models56/judge.sh` so an entry may name a comb folder
        (`ENTRY=LABEL:RUN@COMB`), passed to `convert.py` in place of `-`. The old form does the same as
        before
  - [x] Score four entries, titles only, `CONCERN,FAIL`, without `--outside`: `sq-lpnew1-gate-t`,
        `sq-lpnew2-gate-t` (unjudged) and `sq-lpnew1-judged-t`, `sq-lpnew2-judged-t`. The stored
        `sq-lpnew1-t` and `sq-lpnew2-t` include findings outside the change, so they are not the
        unjudged entries
  - [x] `e14.py` over the four: 50 PRs each, 0 missing, 0 errors. The harness skips what it has
        done, so start `judge.sh` again after a failure
  - [x] Copy the three result files to `harness-results/claude-sonnet-5-5/`. Check first that they hold
        every entry the stored copies hold
  - [x] Effort: 2

**Commit**: `docs: judge and score the 50 public PRs with the PR judge`

## Task 16 — Analyse what the judge dropped (D10)

- [x] **16.1 Write `e16.py EVALUATIONS_JSON`** in the folder, matching titles as `e13.py` does
  - [x] Per run: findings sent, dropped, undecided, dropped `fail` counted separately, and the judge
        calls' cost
  - [x] Every dropped finding that matched a golden comment in the unjudged entry, with its severity,
        the golden comment's severity and category, and the judge's reason
  - [x] Effort: 2

  Decision: exact title matching misses the titles the harness's extract step rewords (45 and 56 of
  the golden matches), so `e16.py` takes the finding with the nearest title and prints the ratio.
  The two matches under 0.6 were read by hand; both are right.

- [x] **16.2 Verify**
  - [x] The dropped and undecided counts equal those counted from the files in `comb/judge-sol-r/`

**Commit**: `docs: add the analysis of what the PR judge dropped`

## Task 17 — Record the measurement (D10)

- [x] **17.1 `RESULTS.md`** of the folder: a dated section at the end
  - [x] The four entries (recall, precision, hits, false flags, critical and high, PRs), Task 16's
        counts and cost, and every dropped real finding with its reason
  - [x] Name the judge as `openai/gpt-6.2-sol` through `sol-r`, and say the earlier sol-r numbers are
        GPT-6.1 Sol. State no default for 388; its design decides that
- [x] **17.2 `../ANSWERS.yaml`**: one answer with the same numbers, confidence, caveats and evidence,
      and `meta.updated`. `other_models` maps `sol-r` to GPT-6.1 Sol, so the answer uses the model id
  - [x] The file parses as YAML
- [x] **17.3 The folder's `README.md`** lists `judge_pr.py` and `e16.py`

## Task 18 — Documentation

- [x] `docs/COMMANDS.md`, `sq review pr`: the `--judge` row, one example, and a paragraph on what is
      judged, what is printed, the record file, failures and the retry, and the exit code
- [x] `docs/COMMANDS.md`, Review keys: the `review.pr_judge_model` row, naming `sol-r` as the measured
      alias with Task 17's numbers
- [x] `README.md`, pull requests: one `--judge` line and the `sq config set` line it needs
- [x] `CHANGELOG.md`, `[Unreleased]`, in a new `### Added`: one entry for `--judge` and the key
- [x] The two command files (Task 12) agree with the final behavior and say the same thing
- [x] Every number quoted is in the `RESULTS.md` section

**Commit**: `docs: record the PR judge's result and document --judge`

## Task 19 — Full validation

- [x] `ruff format`, `ruff check` and `pyright` across the repo: zero errors. Full `pytest` passes
- [x] `git diff main --stat` shows none of 387's `test_review_pr_post*.py`, `test_review_pr_inline*.py`
      or `test_review_pr_from.py`
- [x] The three functions 388 calls and `JudgeError` have the LLD's signatures

Decided: the full suite ran in two parts (13,303 passed, 8 skipped). Two timing tests in `tests/benchmark/test_testbed_relay.py`, which this slice does not touch, failed once on a loaded machine and passed on rerun (19 of 19).

Nothing to commit unless this task changed a file. If it did, commit that change alone, typed by
what it is.

## Task 20 — Live run and DEVLOG (Verification Walkthrough)

- [x] **20.1 Scratch pull request**
  - [x] Note what `sq config get review.pr_judge_model` says now, to restore it later
  - [x] In a separate git worktree, make a branch `scratch/389-judge` from `origin/main`, not from the
        slice branch, so no slice commit is pushed. Change one `.py` file, with at least one planted
        fault. Push it and run `gh pr create --draft`. Record its number here: PR #426
- [x] **20.2 Run the LLD's walkthrough steps 1 to 9** on it with `uv run sq`, and check step 10
      against `RESULTS.md`
  - [x] Each step gives what the LLD says; record the counts here. When the judge drops nothing, step 7
        has nothing to check: write that. The CLI tests cover it
  - [x] When a step finds a bug in the slice's code, fix it with a test and run that step again
  - Run on PR #426: review 7 findings (FAIL), 6 sent; preview and post judged 6, dropped 0, so step 7
    had nothing to check; one-command run judged 4, dropped 0. Extra check: one false finding added to
    a copy of the saved review was dropped (7 judged, 1 dropped, `_Posted 7 of 8 findings._`, absent
    from the PR). Steps 1, 8, 9 and 10 as the LLD says. No slice bug found. `review.pr_judge_model`
    was unset before the run and is unset again.
- [x] **20.3 Clean up**
  - [x] Close the PR, delete the scratch branch local and remote, remove its worktree, and restore the
        config key
  - [x] Delete the run's `pr-<n>-review.*` and `pr-<n>-judge.*` files from
        `project-documents/user/reviews/` and its `archive/`. `git status` shows none of them
- [x] **20.4 Record**
  - [x] Refine the LLD's walkthrough to what was run, and check the success criteria the tests and the
        live run proved
  - [x] DEVLOG entry: the PR, the judged post's URLs and counts, the benchmark result in one line, and
        any deviation
  - [x] Effort: 3

**Commit**: `docs: record slice 389 live run and refine its walkthrough`
