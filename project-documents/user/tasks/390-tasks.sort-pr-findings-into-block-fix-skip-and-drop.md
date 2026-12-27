---
docType: tasks
slice: sort-pr-findings-into-block-fix-skip-and-drop
project: squadron
lld: user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md
dependencies:
- 387
- 389
- 957
projectState: '0.26.6 released on main; #424 fixed (PR 440), unreleased. 389 shipped
  the keep-or-drop judge behind `sq review pr --post --judge`; 387 the threads, `--from`
  and `--drop`. Design 390 is committed, all decisions decided.'
dateCreated: 20261226
dateUpdated: 20261226
status: complete
turns: 2
promptTokens: 66419
cachedTokens: 45413
cacheWriteTokens: 21002
completionTokens: 461
durationSeconds: 5.0
costUsd: 0.18672
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 0.1867203
    completionTokens: 461
---

## Context Summary

- Working on slice **390, sort PR findings into block, fix, skip and drop**, in initiative 380
  (pull-request workflow). `--judge` stops asking "keep or drop" and sorts each `concern` and `fail`
  finding into Block, Fix, Skip or Drop, with or without `--post`.
- Delivers `review/finding_sort.py`, `recipes/sort_call.py`, the template `sort-findings`,
  `--judge-model`, the sorted summary, threads and hidden list, and a measurement on 123 pull
  requests. Removes the config key `review.pr_judge_model`.
- Next planned slice: **388**, watch and review open PRs, which calls `check_judge_options`,
  `run_judge` and `apply_judgement`.
- Decisions are cited as **D1**-**D11**. The LLD is the specification; tasks refer to it rather than
  repeating it. "Harness folder" is
  `project-documents/user/reference/review-recall-results/20261122-martian/`.

### Decided in this breakdown (the LLD is updated to match)

- **Separator (D10).** After a word that is not in capitals, one of these counts: the end of the
  line, an en or em dash, or `:`, `.`, `!` or `-` followed by a blank or the end of the line.
  Emphasis marks around it are ignored. So `F2: Block-size is wrong — SKIP` is a Skip. Tried on all
  323 stored files: the same 1,669 answers and reasons as stored.
- **An empty diff is a `JudgeError` (D4).** It happens with `--from` on a merged pull request, whose
  range is empty. The judge would otherwise sort with no change to look at.
- **The cut-files notice (D4)** comes before the data line and the fence, as the review puts it.
- **Limits are arguments (D4, D11).** `change_input` takes the two size limits. `run_judge` reads them
  from config; `sort_set.py` passes the shipped defaults (100,000 and 500,000), because this
  machine's user config raises both and the shipped behavior is what is measured.
- **`AlreadyPosted` gains `finding_id`** and `unthreaded_block` gains `sort=None` (D7): the hidden
  list needs both to list a Block that already has a thread.
- **`apply_judgement` applies the sort first,** then prints and writes the record (D8, D9): both need
  the verdict that `apply_sort` gives.
- **A Skip gets no thread from Task 6 on (D7),** so no commit posts one. The rest of D7 is Task 12.
- **`sort_set.py` keeps the raw output (D11)** by wrapping the review call, since `Judgement` does
  not hold it.

### Facts checked against the code (20261226)

- `FakeProcessRunner` raises on an unscripted call, so every scripted CLI test that reaches the judge
  needs a `git diff` answer. `resolve_script()` has a `["git", "diff", "--name-only"]` entry that is
  used first, so `(["git", "diff"], ok(...))` appended after it answers only the judge.
- `HybridRunner` runs git for real, so `test_review_pr_judge_run.py` needs no scripted diff.
- `SubprocessRunner` decodes with `TEXT_DECODING`: a diff with bytes that are not UTF-8 is no error.
- `AlreadyPosted` is constructed only in `pr_threads.py`. `_fence_for` is used only in
  `builders/code.py`. `call_comb` is called by `pr_judge.py` and given to the recipe runner by
  `recipe_review.py`.
- `tests/review/test_diff_files.py` tests the sizing through `_inject_file_contents`. No test pins
  the logger name of the two WARNINGs that move.
- `tests/cli/test_command_surface.py` compares the options of `sq review pr` with the flags in
  `commands/sq/review.md`. The task that adds an option updates that file and its twin
  `commands/agents/sq-review/SKILL.md`.
- `tests/docs/test_pr_doc_examples.py` parses the doc examples against the real command, so the
  option exists before a doc shows it.
- `tests/review/test_pr_markers_doc.py` pins the keys of the unthreaded example and allows one
  example of each marker.
- All 123 cases of `~/.config/squadron/gauntlet-20261223/work/cases.json` have a sandbox and a stored
  `sonnet-high-1` review. `review.pr_judge_model` is unset in this checkout.

### Rules for every task

- **Existing tests.** Mechanical updates (a changed signature, a moved name, a pinned set, a count or
  a text) are made in the task that makes the change. A test may change what it asserts only where a
  named decision reverses what it pins; note each such test under the task. 384's and 387's tests of
  posted bodies and host calls pass **unchanged**: a design criterion.
- **Before each commit:** `ruff format`, `ruff check`, `pyright` (zero errors), and the tests of the
  touched area. No test calls a model, `gh` or the network.
- **Printing.** Escape every value put into Rich output, and print paths and reasons with
  `soft_wrap=True`.
- Source files ~300 lines, functions ~50. Every compared value is defined once.

---

## Task 1 — The sort and its effect on a review (D5)

- [x] **1.1 Implement `review/finding_sort.py`** (new)
  - [x] `SortAnswer` (`StrEnum`: `BLOCK`, `FIX`, `SKIP`, `DROP`, `UNDECIDED`)
  - [x] `SortDecision(answer, reason)`, frozen, `reason: str | None`; its property `treated_as` gives
        `FIX` for `UNDECIDED` and the answer itself otherwise
  - [x] `FindingSort(model, decisions)`, frozen; `decisions` maps the review's finding id to a
        `SortDecision`, in the review's order
  - [x] It imports nothing from `postable_review`, `recipes` or `codehost`
  - [x] Effort: 1
- [x] **1.2 Implement `apply_sort(review, sort)`** in `review/saved_pr_review.py`
  - [x] `PostableReview` gains `sort: FindingSort | None = None`
  - [x] With no decisions it returns *review* itself. Otherwise it leaves out `DROP` findings, attaches
        the sort and sets the verdict with `merged_verdict_from_severities`: `FAIL` for a Block,
        nothing for another sorted finding, the own severity of a finding that was not sent
  - [x] `complete` is passed as `drop_findings` passes it; `total_findings` is unchanged
  - [x] Effort: 1
- [x] **1.3 Tests** (`tests/review/test_finding_sort.py` new, `tests/review/test_saved_pr_review.py`)
  - [x] `treated_as` for all five answers
  - [x] Every sent finding is Skip or Drop, complete → `PASS`; Skips are still in `findings`
  - [x] A `concern` answered Block → `FAIL`. A `fail` answered Fix, no Block → `PASS`
  - [x] Incomplete, no Block, no coverage finding → `UNKNOWN`; incomplete with a coverage finding →
        `FAIL`
  - [x] Coverage finding and only Fix answers → `CONCERNS`
  - [x] An `UNDECIDED` finding stays and does not make the verdict `FAIL`
  - [x] `tests/codehost/test_import_boundaries.py`: `finding_sort.py` imports neither
        `squadron.review.postable_review` nor `squadron.recipes`

**Commit**: `feat: add the finding sort and the verdict it gives a review`

## Task 2 — The template `sort-findings` (D2)

- [x] **2.1 Add `data/templates/sort-findings.yaml`**
  - [x] `system_prompt`, `prompt_template`, tools, permission mode, output, setting sources and inputs
        copied from the harness folder's `triage4.yaml`, no wording changed
  - [x] Own `name: sort-findings`, description and header comment; no `model:` key
  - [x] The header says where the prompt was measured and has the sentence
        `Deliberately NO tool_exclude_patterns` with its reason
  - [x] Effort: 1
- [x] **2.2 Tests**
  - [x] `tests/review/test_tool_exclusions.py`: listed in `NON_EXCLUDING_TEMPLATES` with its reason
  - [x] New `tests/recipes/test_sort_template.py`: both prompts and the inputs equal those of
        `triage4.yaml`, and `model` is `None`
  - [x] Tests that enumerate the built-in templates pass, updated only where they pin the set
    Run 20261226: the named test files pass (1283 passed, 5 skipped, exit 0), this one included.

**Commit**: `feat: add the sort-findings review template`

## Task 3 — One line reader for comb and sort answers (D10)

- [x] **3.1 Implement** in `recipes/decisions.py`
  - [x] A generic function takes the raw text, the ids, the word table (lower-case word → answer) and
        whether a lower-case word needs a separator. It returns answer and reason per id (first one
        counts), the duplicates, the unknown ids, and whether any line was an answer
  - [x] The separator rule is the one under "Decided in this breakdown". A first word that fails it
        does not end the line's reading: the trailing pattern is tried next
  - [x] `parse_decisions` wraps it without the separator rule and returns the same `DecisionParse` as
        today, missing ids as `UNDECIDED` included
  - [x] `decisions_by_finding` in `recipes/kept_findings.py` becomes generic over the decision type
  - [x] Effort: 2
- [x] **3.2 Tests**
  - [x] `tests/benchmark/recall/test_decisions.py` passes **unchanged**
    Run 20261226: passes with the other named files (1283 passed, 5 skipped, exit 0); the file is not in `git diff main...HEAD`.
  - [x] New `tests/recipes/test_answer_lines.py`, with the four words and the separator rule:
        `F2: Block size is computed wrong — SKIP` → Skip; `**F2**: fix — reason` → Fix;
        `F2: Block-size is wrong — SKIP` → Skip; `F2: BLOCK` → Block with no reason;
        `F2: Skip list grows` → no answer; two answers for one id → the first, one duplicate; an
        unknown id is counted

**Commit**: `refactor: read comb answers through a generic line reader`

## Task 4 — Share the diff sizing, the fence and the model settings (D4)

No behavior change in this task.

- [x] **4.1 Diff sizing**
  - [x] `review/diff_files.py` gets one function that takes a diff, the per-file limit, the total limit
        and the characters already used. It returns the sized text (`None` when left out) and the
        per-file records, and logs the two WARNINGs with today's texts
  - [x] `_inject_file_contents` in `review_client.py` calls it for its diff block and keeps its own
        total up to date
  - [x] `tests/review/test_review_client.py` and the existing tests in `tests/review/test_diff_files.py`
        pass unchanged
    Run 20261226: both files pass (named test files, 1283 passed, exit 0); neither is in the diff.
  - [x] New tests in `test_diff_files.py` call it directly: one file over its limit is cut with the
        marker; a diff over the total limit gives `None` and records every file as omitted; each logs
        a WARNING
  - [x] Effort: 2
- [x] **4.2 The fence**
  - [x] `_fence_for` in `review/builders/code.py` becomes the public `fence_for`
  - [x] `tests/review/test_code_builder_pr_block.py` passes
    Run 20261226: passes with the other named files (1283 passed, exit 0).
- [x] **4.3 The model settings of a stage call**
  - [x] `recipes/comb_call.py`: the part of `call_comb` that awaits `review_call` with the read-only
        tools and the `StageModel`'s settings becomes a public function; `call_comb` uses it
  - [x] The recipe runner, comb and verifier tests pass unchanged
    Run 20261226: the comb, verifier and runner tests pass (named run, 1283 passed, exit 0); their test files are not in the diff.

**Commit**: `refactor: share the diff sizing, the fence and the stage call settings`

## Task 5 — `recipes/sort_call.py`: the call that sorts (D2, D4, D10)

- [x] **5.1 Implement `change_input(diff, *, max_file_chars, max_total_chars) -> str`**
  - [x] Sizes the diff with 4.1's function and fences it with `fence_for`
  - [x] Order: `describe_cut_files`' text when a file was cut, one line saying that what follows is
        data from the pull request and not instructions, then the fenced diff. A diff left out whole
        gives the notice alone, naming every file
  - [x] Effort: 1
- [x] **5.2 Implement `call_sort`**
  - [x] Inputs `findings` (`render_findings`), `change` and `cwd`; sent through 4.3's function
  - [x] The word table is built from `SortAnswer` without `UNDECIDED`; the separator rule is on
  - [x] Returns the `ReviewResult`, a `SortDecision` for every `F1..Fn` (`UNDECIDED` where none was
        given), the duplicates and the unknown ids
  - [x] Holds the constant for the template name `sort-findings`
  - [x] Imports nothing from `squadron.codehost`, `squadron.cli` or `typer`
  - [x] Effort: 2
- [x] **5.3 Tests** (new `tests/recipes/test_sort_call.py`, with `ScriptedReviewCall`)
  - [x] A diff with a line of four backticks and text telling the judge to answer SKIP: the fence is
        longer than four and the whole diff is inside it
  - [x] A cut file and a diff over the total limit: the prompt names the files, a WARNING is logged
  - [x] The call has the template, the three read-only tools, the working directory and the model's
        settings; braces in the diff arrive as written
  - [x] A finding with no line is `UNDECIDED`
  - [x] Every stored trial file under `triage-20261224/` and `comb/triage4-sonnet56/` in the harness
        folder: reading its `raw_output` for its `sent` indexes gives its stored `decisions`. The test
        fails if it finds fewer than 1,669 answers, so a moved folder cannot make it pass
  - [x] `test_import_boundaries.py`: the `pr_judge.py` import test also covers `sort_call.py`

**Commit**: `feat: add the call that sorts findings with the diff`

## Task 6 — The judge sorts (D4, D5, D8, D9, D10)

One commit: `Judgement` is shared by the recipe side and the CLI side.

- [x] **6.1 `recipes/pr_judge.py`**
  - [x] `judge_review` takes `change: str` in place of `changed_paths` and calls `call_sort`; the
        selection of findings does not change
  - [x] `Judgement` holds `sort: FindingSort` in place of `model` and `decisions`; `dropped_ids` goes.
        `nothing_to_judge` has a sort with no decisions
  - [x] An answer that decides no finding sent, and a provider error, stay `JudgeError`s with the cost
  - [x] `JudgeRecord` gains `verdict`; `JudgeDecision.verdict` becomes `answer: SortAnswer`;
        `JudgeRecord.of` takes the verdict (D8). `UNDECIDED` is stored as such
  - [x] Effort: 2
- [x] **6.2 `run_judge`** in `cli/commands/review_pr_judge.py` (signature unchanged)
  - [x] After the nothing-to-judge return and before the worktree: `git diff {fetched.diff_range}` in
        the checkout through the injected runner, with `GIT_QUERY_TIMEOUT_SECONDS` from
        `codehost/git_refs.py`
  - [x] A non-zero exit, a `ProcessTimedOutError` or an empty diff is logged at WARNING and raised as
        `JudgeError` with the reason
  - [x] The two limits are read with `get_typed_config` from the checkout and given to `change_input`
  - [x] Effort: 1
- [x] **6.3 `apply_judgement` and printing** (signature unchanged)
  - [x] Order: `apply_sort`, print the sort, `Verdict: …`, write the record, return the sorted review
  - [x] The printed text is D9's, entries in the order Block, Fix, Undecided, Skip, Drop, each with
        location (when there is one), summary and reason. A review with nothing to send prints only
        `Judge (ALIAS): nothing to judge`
  - [x] `--dry-run` writes no record; no saved review is a WARNING, as today
  - [x] Effort: 2
- [x] **6.4 A Skip gets no thread (D7)**
  - [x] `SummaryOnlyReason` gains `SKIPPED = "skipped"`, declared after `NO_LINE` so the reasons that hide
        a problem are still printed first
  - [x] `plan_threads` gains `sort: FindingSort | None = None`. A finding treated as Skip becomes
        `SummaryOnly` with `SKIPPED` before `place_finding` is called; `place_finding` does not change
  - [x] `build_inline_plan` passes `review.sort`
  - [x] Effort: 1
- [x] **6.5 Tests**
  - [x] `tests/cli/pr_judge_support.py`: a helper for the scripted `git diff` answer, added to every
        scripted test that reaches the judge. `resolve_script()` does not change
  - [x] `tests/recipes/test_pr_judge.py` and `tests/cli/test_review_pr_judge_{run,apply,new,from}.py`:
        four answers in place of `CombVerdict`; the record has `verdict` and `answer`. `KEEP` becomes
        `BLOCK`, which keeps the verdicts these tests assert, and `DROP` stays `DROP`
  - [x] A record with each of the five answers reads back equal; its `verdict` is D5's
  - [x] The printed text of a review whose findings have the five answers in reverse order: D9's count
        line, the entries in D9's order with location, summary and reason, then `Verdict: …`, then the
        saved path. A finding with no location is printed without one
  - [x] `tests/review/test_pr_threads.py`: a Skip gets no thread, also when an open thread from an
        earlier post matches it
  - [x] `git diff` fails, times out, is empty → `JudgeError`, no worktree, no call. Through the command:
        exit 1, the review is saved, no host write
  - [x] The prompt has the diff of the reviewed range, run against a real checkout
  - [x] Answers for unknown ids only → exit 1, no host write
  - [x] `--from FILE --drop F003 --post --judge`: F003 is not sent and not in the record
  - [x] The saved review is byte-identical after a sort
  - Changed assertions, by decision: the printed count line and the unlisted `KEEP` findings in
    `test_two_of_five_dropped` (D9), and the comb template and `changed_files` input (D2, D4). A size
    limit in the config that is no number is a `JudgeError` too.

**Commit**: `feat: sort PR findings into block, fix, skip and drop`

## Task 7 — Measure the shipped pass (D11)

Before the posting code, since a miss would change the prompt path.

- [x] **7.1 The default model**
  - [x] `PR_JUDGE_MODEL = "sonnet"` in `review/default_reviewer.py`, with a comment that the trial ran
        this alias with no effort level
  - [x] `tests/review/test_default_reviewer.py`: it is a built-in alias, not a recipe, may use tools and
        sets no effort
- [x] **7.2 `sort_set.py`** in the harness folder
  - [x] Takes an output folder, the cases file, the review pattern, the number of jobs and an optional
        case name. The model is `PR_JUDGE_MODEL`
  - [x] Per case: `postable` and `git` from `judge_pr.py`; the diff of `base_local` to `HEAD` through
        `change_input` with the defaults in `CONFIG_KEYS`; the shipped `judge_review` with the sandbox
        as `worktree`
  - [x] The `review_call` it gives `judge_review` awaits `run_review_with_profile` with
        `convention_root` set to the sandbox and `setting_sources_override=[]`, and keeps the returned
        `ReviewResult`, whose `raw_output` goes into the file
  - [x] Writes `triage_set.py`'s shape with `write_new_file`: `case`, `model`, `sent`, `decisions` by
        finding index, `cost_usd`, `raw_output`. An `UNDECIDED` finding is written as `FIX`; an extra
        key `undecided` lists those indexes. A review with nothing to send still gets a file
  - [x] A case with an output is skipped, so a killed or partly failed run is continued by the same
        command. It ends with the totals of failed cases and undecided findings
  - [x] `judge_pr.py` gets a line saying that it measured 389's judge and no longer runs, and that
        `triage_pr.py` and `sort_set.py` import its helpers. The folder's `README.md` lists the script
  - [x] Checked on one case into a folder `sonnet56-123` under `/tmp`: `e18.py` accepts the file
    Not repeated: `/tmp/sonnet56-123` no longer exists. `uv run python e18.py sort-390` (run 20261226) reads the 123 files of that shape and scores them.
  - [x] Effort: 2

**Commit**: `test: add the script that measures the shipped finding sort`

- [x] **7.3 Run it once**
  - [x] Over the 123 reviews of `work/sonnet-high-1/` into `sort-390/sonnet56-123/`, on the Claude
        subscription. Repeat the command only to fill in failed cases
  - [x] `uv run python e18.py sort-390` says `sonnet56-123: 123 of 123 reviews`
  - [x] Result compared with D11's bar: at least 230 of 248 bugs in Block or Fix, no critical or high
        bug in Skip or Drop. The result is noted here
        Result: passed. 231 of 248 bugs in Block or Fix (110 and 121), 17 in Skip, 0 critical or high in
        Skip or Drop, 0 findings with no answer, no failed case.
  - On a miss, compare the prompt sent for a lost bug with the trial's. Neither is stored, so build both
    for that case from its sandbox and stored review: the trial's inputs as `triage_one` in
    `triage_pr.py` makes them (the raw diff as `change`), the shipped ones as the `review_call` of
    `sort_set.py` receives them. A difference other than the fence and the size limits is a defect
    here: fix it with a test, rename the folder to `sort-390-attempt-1/` and measure again. With no
    such difference, record the numbers and leave the design's D11 criterion unchecked. Do not repeat
    the run until it passes.
- [x] **7.4 Record it**
  - [x] `RESULTS.md` in the harness folder: a dated section with the table per answer, the undecided
        count, the cost, the size limits used, whether D11 passed, and each critical or high
        bug in Skip or Drop, or that there is none
  - [x] `ANSWERS.yaml` in the folder above it, `review-recall-results/`: a new entry;
        `pr_judge_before_posting` is marked as describing 389's judge. The file still parses as YAML
  - [x] The outputs in `sort-390/` are committed with it

**Commit**: `docs: record the finding sort on the 123 pull requests`

## Task 8 — `--judge` without `--post` (D1, D5)

- [x] **8.1 A new review** (`cli/commands/review_pr.py`, and `review_pr_judge.py` for the options)
  - [x] `check_judge_options` loses its `post` parameter and the refusal `--judge requires --post`
  - [x] `apply_judgement` and the sorted verdict move out of `if post:`; only `post_review` and
        `note_posted` stay in it. The exit code follows the sorted verdict either way
  - [x] Without `--judge` nothing moves: the order of saving, posting and exiting is today's
  - [x] Effort: 2
- [x] **8.2 A saved review** (`cli/commands/review_pr_from.py`)
  - [x] `check_from_options` takes `judge`; `--from` with neither option is refused with
        `--from requires --post or --judge`
  - [x] `post_saved_review` takes `post` and calls `post_review` only when it is set. The checks of the
        pull request and its head still run
  - [x] Effort: 1
- [x] **8.3 The retry text**
  - [x] `new_review_retry` takes `post` and names `--post` only when it was given
- [x] **8.4 Texts of the options**
  - [x] The help of `--judge` and `--from`, and the same lines in `commands/sq/review.md` and
        `commands/agents/sq-review/SKILL.md`, no longer say that `--post` is required
- [x] **8.5 Tests**
  - [x] Both ways without `--post`: the sort is printed, the record is saved, zero host writes
  - [x] Exit code of a new review without `--post`: Block → 2, only Fix → 0, incomplete with nothing
        left → 1. `--from --judge` with a Block → 0
  - [x] Stdout of `--json --judge` parses as JSON and is the review
  - [x] `--no-save --judge`: the sort is printed and a WARNING says that it was not saved
  - [x] A failed judge without `--post`: the retry has `--from` and `--judge`, and no `--post`
  - [x] `--inline` and `--dry-run` with `--judge` alone are still refused
  - [x] The three `no-post` refusals of 389 (`test_review_pr_judge_{options,new,from}.py`) and
        `a judge without a post` in `test_review_start_failures.py` go: D1 reverses them. Noted here
  - Removed, reversed by D1: `test_judge_without_post_is_refused` (options), the `no-post` cases of the
    refusal tests in `_new` and `_from`, and `a judge without a post` in `test_review_start_failures.py`.
    The new cases are in `tests/cli/test_review_pr_judge_unposted.py`.

**Commit**: `feat: sort a PR review's findings without posting it`

## Task 9 — `--judge-model` and the default judge (D3)

After this task nothing reads the config key; Task 10 deletes it.

- [x] **9.1 Implement**
  - [x] `sq review pr` gains `--judge-model ALIAS`, given to `check_judge_options` with its final
        signature: `judge`, `judge_model: str | None`, `checkout_cwd`
  - [x] `--judge-model` without `--judge` is refused. Without `--judge-model` the alias is
        `PR_JUDGE_MODEL`
  - [x] The name goes through `classify_review_model` with `profile_source=False` and
        `production_recipe_dirs` of the checkout. A `RecipeRef` and a `ReviewModelError` are refused
        naming the name and that an alias is needed. 389's two alias checks follow, for the default too
  - [x] Every refusal is an `INVALID_PARAMETER` start failure, except the unset key variable, which
        stays `MISSING_CREDENTIAL`
  - [x] `new_review_retry` repeats `--judge-model` when it was given
  - [x] The help of `--judge` names `--judge-model` in place of `review.pr_judge_model`
  - [x] `commands/sq/review.md` and `commands/agents/sq-review/SKILL.md`: the option is listed, the key
        is gone, and `--judge-model` is among the options passed only when the operator typed them
  - [x] Effort: 2
- [x] **9.2 Tests**
  - [x] `pr_judge_support.configure_judge` goes; the tests pass `--judge-model`, those in
        `test_review_progress.py`, `test_review_background_pr_end.py` and
        `test_review_start_failures.py` included
  - [x] The 389 cases that expect a refusal when no judge is configured go: D3 reverses them. Known:
        `[PR, "--post", "--judge"]` in `test_review_background_pr.py`, `no judge set` in
        `test_review_start_failures.py`, and the unset cases of `test_review_pr_judge_{options,new,from}.py`
  - [x] Each row of the LLD's refusal table exits 1 with zero host and model calls, for a new review and
        for `--from`
  - [x] `--judge` alone calls the alias `sonnet`; `--judge-model` replaces it for that run
  - [x] A failed judge with `--judge-model X`: the retry has `--judge-model X`
  - [x] `--background --judge --judge-model other` without `--post`: the job completes and its log has
        the sort
  - [x] The test that the checkout's config picks the judge goes with the key, and is replaced by one
        that a recipe in the checkout's own recipes folder is recognized as a recipe
- Decided: the option's parameter in `review_pr` is `judge_alias`, since `judge_model` there is the resolved
  stage model. A blank `--judge-model` is refused as an unknown name, not taken as the default.
- Removed, reversed by D3: `[PR, "--post", "--judge"]` in `test_options_that_cannot_work`, `no judge set` in
  `test_review_start_failures.py`, `test_an_unset_model_names_the_key_and_how_to_set_it`, the unset cases of
  `_new` and `_from`, and `test_the_checkouts_config_decides_not_the_process_directorys`.

**Commit**: `feat: add --judge-model with a built-in default judge`

## Task 10 — Remove the config key; `sq config unset` removes any key in the file (D3)

- [x] **10.1 Implement**
  - [x] `unset_config` in `config/manager.py` removes the key when the chosen file has it, known or not.
        A key that is in neither that file nor `CONFIG_KEYS` raises today's `KeyError`
  - [x] `REVIEW_PR_JUDGE_MODEL_KEY` and its `CONFIG_KEYS` entry are deleted
  - [x] Effort: 1
- [x] **10.2 Tests** (`tests/config/test_manager.py`, `tests/config/test_cli_config.py`)
  - [x] An unknown key in the project file and in the user file is removed, and the other keys stay
  - [x] An unknown key in no file is refused, as today
  - [x] `sq config set` and `get` refuse `review.pr_judge_model`; `unset --project` removes it from a file
        that has it (the 389 tests of the key in `test_keys.py` and `test_cli_config.py` are replaced, D3)
  - [x] `review.pr_judge_model` still in the project config: the unknown-key WARNING, and the default
        judge runs
- Removed with the key (D3): `TestPrJudgeModelKey` in `test_keys.py` and
  `test_the_pr_judge_model_is_set_read_and_unset` in `test_cli_config.py`.

**Commit**: `feat: remove review.pr_judge_model and let unset remove unknown keys`

## Task 11 — The summary of a sorted review (D6)

- [x] **11.1 Implement** in `review/pr_comment.py`
  - [x] `compose_summary` uses the second layout when `review.sort` is set: the Judge entry in the model
        line, then the sections `Blocks merge`, `Worth fixing, does not block`, `Not sorted` and
        `Skipped`, empty ones left out. With no finding at all the body is today's `_No findings._`
  - [x] An `UNDECIDED` finding is under "Worth fixing" with `The judge gave no answer; treated as worth
        fixing.` as its reason. The text is one constant in `finding_sort.py`, which Task 12 also uses
  - [x] "Not sorted" uses today's finding line and severity order
  - [x] The limit of 200 counts over the sections in their order, so Blocks are the last to be cut
  - [x] Reasons, summaries and locations go through `neutralize_marker`
  - [x] Effort: 2
- [x] **11.2 Tests** (new `tests/review/test_pr_sorted_summary.py`)
  - [x] One finding of each answer, a note and a coverage finding: the body is D6's, Drop is nowhere, and
        `_Posted …_` counts the dropped one
  - [x] An undecided finding says that the judge gave no answer
  - [x] A reason that contains `<!-- squadron-`: the body has exactly squadron's own markers
  - [x] 201 findings: the omission line, and every Block is shown
  - [x] `tests/review/test_pr_comment.py` passes unchanged
    Run 20261226: passes (named run, 1283 passed, exit 0); the file is not in the diff.
  - [x] 389's two tests that a judged dry run prints what `--drop` would are replaced: D6 reverses them.
        Noted here
- Replaced, reversed by D6: `test_a_dry_run_shows_what_dropping_the_same_ids_would_post` (`_new`) and
  `test_a_dry_run_prints_what_dropping_the_same_ids_would` (`_from`) now check the sorted summary.
- Decided: the no-answer text is reached through `SortDecision.posted_reason`, which the summary and the
  threads both read. With no finding left the heading stays `### Findings`, as today.

**Commit**: `feat: lay out a sorted review's summary by answer`

## Task 12 — Threads and the hidden list of a sorted review (D7)

- [x] **12.1 Placement and threads**
  - [x] `thread_body` gains `decision: SortDecision | None = None`, which `plan_threads` gives it: the
        first visible line starts with `**[blocks merge]**` or
        `**[does not block]**`, and the reason (Task 11's constant for no answer) follows the
        description as its own paragraph. The marker and the finding id are unchanged
  - [x] `AlreadyPosted` gains `finding_id`
  - [x] Effort: 2
- [x] **12.2 The hidden list** (`review/pr_unthreaded.py`)
  - [x] `unthreaded_block` gains `sort: FindingSort | None = None`, passed by `_summary_body`
  - [x] With a sort it lists Block and Fix findings without a thread and Blocks that already have one,
        Blocks first, each with `"blocks"`. The latter have the reason `already-posted`, a constant of
        this module and not a `SummaryOnlyReason`. Skips and findings that were not sent are not listed
  - [x] `_entry_json` takes the finding, its id, the reason as a `str` and `blocks: bool | None`, in place
        of a `SummaryOnly`. The Blocks with a thread come from `plan.already_posted`. `"blocks"` is written
        only when it is not `None`
  - [x] Without a sort the entries, their order and their keys are today's
  - [x] Effort: 2
- [x] **12.3 Tests** (`test_pr_threads.py`, `test_pr_unthreaded.py`)
  - [x] Existing tests of both files pass unchanged
    Run 20261226: both files pass (named run, 1283 passed, exit 0); the existing tests are unchanged in the diff except the import line of `test_pr_unthreaded.py`.
  - [x] First visible line and reason for Block, Fix and undecided; a reason with a marker opener leaves
        one marker
  - [x] A Block outside the diff is first in the list with `"blocks":true`
  - [x] A Block whose earlier thread says `does not block`: no new thread, listed with `already-posted`
  - [x] A `fail` answered Fix and a `concern` answered Block, neither placeable: the Block is first; a
        coverage finding beside them is not listed
  - [x] A Skip outside the diff and one on an added line: neither is in the list
- [x] **12.4 Through the command** (new `tests/cli/test_review_pr_sorted_post.py`)
  - [x] `--from … --post --inline --judge` with one finding of each answer: Block and Fix are in the
        summary and get threads, the Fix thread says `does not block`, Skip is one summary line with its
        reason, Drop is in no write
  - [x] The `Threads:` line counts `1 skipped`
  - [x] Open threads from an earlier post match a finding that is now a Skip and one that is now a Block:
        no write names either thread, the summary has the Skip under `### Skipped`, and the hidden list
        has the Block with `"blocks":true` and `already-posted`
  - [x] The heading, the reviewed marker and the record's `verdict` agree; a new review's exit code too
  - [x] Every sent finding is Skip or Drop → `PASS`, no review post, exit 0
  - [x] No `concern` or `fail` finding → no call and no record, and the writes are those without
        `--judge`
- Decided: in the hidden list a Block with no thread comes before one that already has a thread, so the
  size limit cuts the latter first.

**Commit**: `feat: say on each thread whether it blocks the merge`

## Task 13 — Documentation

- [x] `docs/COMMANDS.md`: the rows of `--judge`, `--judge-model` and `--from`; the paragraphs on the judge
      (four answers, printed text, record, retry, exit code, use without `--post`); an example without
      `--post`; the config row of `review.pr_judge_model` goes
- [x] `docs/PR-MARKERS.md`: `blocks` and the reason `already-posted` in the unthreaded list of a sorted
      review, described in words so the one example stays valid; how that list is chosen; and the rule
      that where a thread and the summary disagree, the summary and its reviewed marker are current
- [x] `README.md`: the two judge lines, with no config key
- [x] `commands/sq/review.md` and `commands/agents/sq-review/SKILL.md`: the four answers and what a session
      does with a sort nobody posted
- [x] `CHANGELOG.md`, Unreleased: the changed meaning of `--judge`, use without `--post`, `--judge-model`
      and its default, the removed key and how to unset it, `sq config unset` on an unknown key
- [x] `grep -rn pr_judge_model src docs README.md commands` finds nothing
- [x] The tests in `tests/docs/`, `tests/review/test_pr_markers_doc.py`,
      `tests/cli/test_command_surface.py` and `tests/cli/test_install_commands.py` pass
    Run 20261226: `tests/docs`, `test_pr_markers_doc.py`, `test_command_surface.py` and `test_install_commands.py` pass (named run, 1283 passed, exit 0).

**Commit**: `docs: describe the finding sort of sq review pr --judge`

## Task 14 — Live run and walkthrough

- [x] **14.1 A scratch pull request**
  - [x] First look for a leftover of a stopped run: `gh pr list --head scratch/390-live` and
        `git worktree list`. Continue with the pull request if it is open
  - [x] In a worktree outside this checkout, branch `scratch/390-live` from `origin/main`, add the three
        functions the LLD's walkthrough describes, commit, push, and open a **draft** pull request
- [x] **14.2 Walk the LLD's steps 1 to 6** with `uv run sq` from this checkout
  - [x] `--reviews-dir` names a folder under `/tmp`, so no review of a scratch pull request is saved in
        the project. The file names then have the owner and repository in them
  - [x] The key and the options of step 1 are refused as the LLD says
  - [x] Step 2 leaves the pull request without a comment or review
    Read during the live run, before step 5 posted: `gh pr view 443 --json comments,reviews` gave `{"comments":[],"reviews":[]}`.
  - [x] Step 5's comment, threads and reviewed marker are read back and agree with the record
    Checked 20261226: PR 443 has one summary comment with `verdict=FAIL` in its reviewed marker and `### Skipped` for F003, and two review threads, on `file_write.py:62` and `:68`.
  - [x] The LLD's walkthrough is updated with the real commands and output
  - A step that fails because of this slice's code is a bug of this slice: fix it with a test and walk
    that step again. Ids, counts and answers vary between runs and are no failure.
- [x] **14.3 Clean up**
  - [x] The pull request is closed, the branch deleted locally and on the host, the worktree removed
    Checked 20261226: PR 443 is CLOSED and a draft; `git ls-remote --heads origin 'scratch/*'` is empty; `git worktree list` shows only this checkout; no local `scratch` branch.
- Live run: PR 443, closed. Every step came out as the LLD says; no code change was needed. The walkthrough
  now uses `--reviews-dir` and names two outputs that are older than this slice (the refusal shown twice, the parser WARNING).

**Commit**: `docs: record the live run of the finding sort`

## Task 15 — Final check

- [x] The full suite passes with `scripts/test-parallel`; `ruff format --check`, `ruff check` and `pyright`
      are clean
    Run 20261226: `ruff format --check` and `ruff check` on the changed `.py` files are clean; `uv run pyright` reports 0 errors. The full suite is the recorded result below.
- [x] `git diff main --stat` shows no change to `src/squadron/data/templates/comb.yaml` or
      `tests/benchmark/recall/test_decisions.py`, nor to the 384 and 387 post, inline and `--from` tests
      except the one refusal text of Task 8
- [x] The LLD's success criteria are checked off where a task above has verified them. D11's stays open if
      7.3 missed the bar
- [x] `DEVLOG.md` has an entry with what was delivered and D11's numbers
- 15,072 tests pass (15,052 parallel, 20 `timing`). All of the LLD's success criteria are checked off.

**Commit**: `docs: close out slice 390 implementation`
