---
docType: tasks
slice: inline-review-threads-on-the-pr
project: squadron
lld: user/slices/387-slice.inline-review-threads-on-the-pr.md
dependencies: [381, 384, 904, 954]
projectState: "381-386 shipped on main: the code-host adapter, `sq review pr` with `--post` (one summary comment), PR-keyed persistence, `sq pr create`. 954's `compute_changed_lines` and 904's structured locations are in place. Design 387 is committed (D1-D15, all decided). The architecture and the 380 slice plan already carry D1's edits (commits c6680c94, fd439584)."
dateCreated: 20261222
dateUpdated: 20261222
status: complete
---

## Context Summary

- Second of two task files for slice **387, inline review threads on the PR**. Part 1
  (`387-tasks.inline-review-threads-on-the-pr-1.md`) holds Tasks 1-12: the post-step move, the
  added-lines diff, the thread modules (`pr_markers`, `pr_thread_placement`, `pr_threads`,
  `pr_unthreaded`), the postable shape, and the two adapter operations with their fixtures.
  This file holds Tasks 13-20: `--inline` in the CLI, the prompt filter, the saved JSON,
  `--from`/`--drop`, the documentation, validation and the live run.
- Complete Part 1 first. Every task here builds on it.
- Part 1's **Module layout**, **Facts checked against the code**, **Precondition** and **Rules
  for every task** apply here unchanged. Read them before starting. In particular: every task
  that adds a `sq review pr` option updates `commands/sq/review.md` in the same task
  (`tests/cli/test_command_surface.py`), and 384's two post test files keep their assertions
  unchanged.
- Next planned slice: **388**, watch and review open PRs.

---

## Task 13 — `--inline` in the CLI (D1, D2, D3, D9, D11, D12)

- [x] **13.1 Option and refusal**
  - [x] `--inline` flag on `review_pr`, passed to `post_review`. Help text names `--post`
  - [x] `--inline` without `--post` exits 1 with `--inline requires --post`, before
        `resolve_repo_cwd` and any host call, beside the existing `--dry-run` check
  - [x] Add `--inline` to `## Subcommand: pr` in `commands/sq/review.md` (drift test)
  - [x] Effort: 1
- [x] **13.2 Shared test support**
  - [x] Move the helpers 384's post tests define and the new tests need (`_resolve_script`,
        `patched_host`, `fake_result`, `_runner_of`, the `_ok`/`_fail`/`_fixture` builders,
        the sha constants) into new `tests/cli/pr_post_support.py`, as
        `tests/cli/pr_create_support.py` does for `sq pr create`. Both 384 files import them
        from there. Their assertions do not change
  - [x] Every new CLI test module requests `pr_review_repo` through an autouse fixture, as
        384's files do, so it never reads the surrounding checkout's refs
  - [x] 384's two post test files pass
  - [x] Effort: 1
- [x] **13.3 Reads, plan, summary body, dry run** (`review_pr_post.py`; if it passes ~300 lines,
      the inline step moves to `cli/commands/review_pr_inline.py`)
  - [x] `post_review` gains `inline` and the `FetchedRange`. Without `inline`, the call sequence
        and output are exactly 384's
  - [x] Reads, all before any write: 384's three reads, then
        `list_marked_threads(record, marker=thread_marker_query(record.key))`, then
        `compute_changed_lines(fetched.diff_range, cwd, added_only=True)`. `None` logs a WARNING
        naming the range and exits 1 with no write
  - [x] Split the threads by `operator.login`. The operator's go to `plan_threads`. Print one line
        with the count of the others
  - [x] Summary body: the visible text (`compose_summary`), `"\n"`, the unthreaded block when
        there is one, `"\n"`, then `reviewed_marker(record.key, fetched.head_sha)` as the last
        line. The block's budget is `HOST_COMMENT_MAX_CHARS` minus the visible text, the
        reviewed marker and the two joining newlines. `UnthreadedBudgetError` logs a WARNING
        and exits 1 with no write
  - [x] `--dry-run`: D11's stdout and stderr, from the same `ThreadPlan` and strings the writes
        will use. Until 13.5, a real `--inline` post writes the summary only
  - [x] Effort: 3
- [x] **13.4 Tests** (new `tests/cli/test_review_pr_inline.py`. The repo's diff adds
      `src/a.py:1`)
  - [x] A concern at `src/other.py:5` and a note at `src/a.py:1` → summary only. The counts line
        names the reasons (`1 outside-diff, 1 note`). The hidden list holds the concern and not
        the note, and parses from the exact body
  - [x] With no unthreaded concern, the body has no `squadron-unthreaded` block
  - [x] The body's last line parses with `parse_reviewed_marker` to the PR key and the fetched
        head. The body contains `f"{REVIEWED_MARKER_PREFIX} {record.key} "`, the substring
        `find_marked_comments` matches
  - [x] Host limit (design test case): enough long unthreaded concerns to overflow → body length
        ≤ `HOST_COMMENT_MAX_CHARS`, the body starts with the full `compose_summary` output (the
        visible list is whole), fails come first, `omitted=` is correct. Visible text too long
        to leave room for the empty block → exit 1, zero writes, the WARNING
  - [x] `--dry-run` → zero writes; D11's stdout layout and stderr counts
  - [x] `compute_changed_lines` `None` (patched at its import site in the post module),
        `list_marked_threads` failure and truncation, and each of 384's three reads failing
        (parametrized) → exit 1, zero writes, the WARNING (D9 rows 1-2)
  - [x] `--inline` without `--post` → exit 1, zero runner calls
  - [x] `test_command_surface.py` passes

**Commit**: `feat: plan inline review threads and preview them with --dry-run`

- [x] **13.5 Writes and counts**
  - [x] Write 1: update or create the summary. Write 2, after write 1 returns, since its body
        links write 1's URL: `post_review_threads(commit_sha=fetched.head_sha, body=one line
        naming the sha and linking the summary URL, threads=…)`, only when the plan has a thread
  - [x] Print the summary URL, the review URL, and the counts in the API Contracts format
        (reasons in `SummaryOnlyReason` order, zero counts left out)
  - [x] Failures per D9's table, each through `render_code_host_error` and exit 1
  - [x] Effort: 2
- [x] **13.6 Tests** (`test_review_pr_inline.py` and new `test_review_pr_inline_failures.py`)
  - [x] A concern at `src/a.py:1` → one review post. Its payload's `commit_id` is the fetched
        head and `event` is `COMMENT`. Its comment body's marker parses back to the PR key, full
        sha and id
  - [x] `commit_id` cases (design criterion): the operator is the PR author (the scripted
        `gh api user` login equals the PR's author); the live head read returns a different sha
        (still the fetched head, and the summary has the staleness line). The record-differs
        case cannot arise through the command (Part 1 Facts), so call `post_review` directly
        with a `FetchedRange` whose `head_sha` differs from `record.head_sha`
  - [x] Summary's last line is the reviewed marker. A second run finds and updates that comment
  - [x] An existing operator thread with the same id → one write (the summary), no review post.
        A resolved one → same, and no call edits a thread. A person's unmarked thread on that
        line → a new thread. A marked thread by another login → a new thread and the count line
  - [x] Partial match: two concerns on `src/a.py:1`, one matching an existing thread by id only.
        The existing thread is outdated (`line` null), so D6's same-path rule cannot also match
        the other concern → the review holds exactly the other
  - [x] The successful post and the 422 case read Task 12's captures (`review-post.json`,
        `review-post-422-pending.json`); these tests cannot pass before Task 12 is done
  - [x] After a push: an open operator thread with a different id, host-reported at
        `src/a.py:2` → no thread for a concern at `src/a.py:1`
  - [x] Every finding summary-only, and no findings at all → one write, no review post. The
        reviewed marker is present
  - [x] `--dry-run` stdout summary and thread body equal the stdin of a real run over the same
        `ReviewResult`
  - [x] D9 rows 3-5: summary write fails → 0 writes; 422 pending → 1 write, the host's message
        and errors, the hint; the review post failing by timeout, unreachable host, a 5xx, a
        rate limit and lost auth (parametrized) → 1 write. Each asserts exit 1 and its WARNING
  - [x] Without `--inline`: 384's two post test files pass, and no reviewed marker is written
  - Decided: the review-post and matching tests live in `test_review_pr_inline_threads.py` (the inline file passed 250 lines); shared builders are in `pr_inline_support.py`, the `set_result` fixture in `tests/cli/conftest.py`. "1 write" in the D9 rows counts the summary write that succeeded; the failing write is attempted once and never retried.

**Commit**: `feat: post review findings as inline threads with --inline`

## Task 14 — Leave squadron's threads out of the prompt (D13)

- [x] **14.1 Implement**
  - [x] `assemble_pr_metadata` skips a discussion whose body starts with
        `THREAD_MARKER_PREFIX`, any author
  - [x] Effort: 1
- [x] **14.2 Tests** (`tests/cli/test_review_pr.py`)
  - [x] A marked thread is absent from "Unresolved discussions". A person's thread on the same
        line is present. Only marked threads → no heading

**Commit**: `feat: leave squadron's own threads out of the PR review prompt`

## Task 15 — PR identity, reviewed sha and descriptions in the saved JSON (D14)

- [x] **15.1 Implement**
  - [x] `ReviewResult.to_dict()` adds `description` to each `structured_findings` entry. This is
        the one serializer, so every review's JSON gains the key. It is additive, and
        `findings[]` already carries `description`
  - [x] `save_review_result` gains keyword `json_fields: Mapping[str, object] | None = None`,
        merged into the JSON payload only (the markdown branch ignores it). A key `to_dict()`
        already has raises `ValueError` rather than being overwritten. No other caller passes it,
        so slice, arch and step JSON is unchanged apart from `description`
  - [x] `PrTarget.json_fields()` returns `pr` (host, owner, repository, number, url, from the
        same helper `frontmatter_fields` uses) and `reviewed_sha` (`self.reviewed_sha()`). The
        JSON key is exactly `reviewed_sha`. `_save_pr` passes it
  - [x] Effort: 2
- [x] **15.2 Tests**
  - [x] A `--json` PR review's file carries `pr`, `reviewed_sha` equal to the record's head,
        and a `description` per structured finding (`tests/cli/test_review_pr_persistence.py`)
  - [x] A slice-target JSON save has no `pr`, `reviewed_sha`, `targetKind` or `slice` key
  - [x] A colliding `json_fields` key raises
  - [x] Existing JSON tests in `tests/review/test_models.py` and `tests/cli/test_review_save.py`
        pass, or get mechanical updates only

**Commit**: `feat: save PR identity, reviewed sha and descriptions in PR review JSON`

## Task 16 — `saved_pr_review.py`: load and drop (D14)

- [x] **16.1 Implement** in new `src/squadron/review/saved_pr_review.py` (no `codehost` import)
  - [x] Parse the file with Pydantic models (the project's rule for file boundaries):
        `pr` (host, owner, repository, number, url), `reviewed_sha`, `model`, `verdict` (as
        `Verdict`), `structured_findings`. Return `SavedPrReview`: the `pr` fields as read, and
        a `PostableReview`. No PR key is formatted here
  - [x] `SavedReviewError(ValueError)` for a missing file, invalid JSON, missing keys, or a
        Pydantic validation error (converted inside the loader, never raised past it). The
        message names each missing or invalid key and says to save with `sq review pr --json`
        from this version on
  - [x] `drop_findings(review, ids) -> PostableReview`. An unknown id raises `SavedReviewError`
        naming it. Kept findings keep their ids. When at least one is dropped, the verdict is
        `verdict_from_severities` over the kept findings' `level` (Part 1 Task 4). With none
        dropped, the saved verdict is kept. `total_findings` stays the file's count
  - [x] The file is only read
  - [x] Effort: 2
- [x] **16.2 Tests** (new `tests/review/test_saved_pr_review.py`. Fixtures are written by
      `save_review_result` with a PR target, not by hand)
  - [x] Round trip: a saved PR review loads to the same findings, model, verdict and sha
  - [x] A file saved before this slice (no `pr`, no `reviewed_sha`) → error naming both. Write
        it as `json.dumps(result.to_dict())`, which is what the JSON branch wrote before this
        slice
  - [x] `number` as a non-numeric string → `SavedReviewError` naming `number`
  - [x] Dropping two ids: both gone, the rest keep their ids. Dropping every concern and fail →
        PASS. Dropping all → no findings, `total_findings` unchanged. Unknown `F099` → error
        naming it

**Commit**: `feat: load saved PR reviews and drop findings by id`

## Task 17 — `--from` and `--drop` in the CLI (D14)

- [x] **17.1 Options and refusals**
  - [x] `--from FILE` and `--drop` (repeatable, comma-separated values split and stripped).
        Add both to `commands/sq/review.md`'s `## Subcommand: pr` (drift test)
  - [x] Before any host call: `--from` without `--post`; `--drop` without `--from`; `--from`
        with any option that only shapes a review run or its output and save: `--model`,
        `--profile`, `--rules`, `--rules-dir`, `--no-rules`, `--no-tools`, `--output`,
        `--output-path`, `--reviews-dir`, `--json`, `--no-save`. Nothing is reviewed or saved
        under `--from`, so each would be silently ignored. The message names the option
  - [x] The list is one constant in `review_pr_from.py`. "Was it passed" is read with
        `ctx.get_parameter_source(name)` (not `ParameterSource.DEFAULT`), so no option's default
        is repeated
  - [x] Effort: 2
- [x] **17.2 The `--from` flow** (new `cli/commands/review_pr_from.py`, keeping `review_pr.py`
      from growing)
  - [x] Branch point: in `review_pr`, after the option checks, `resolve_repo_cwd` and
        `code_host_logging`, and **before** the `try` that resolves and calls
        `assemble_pr_metadata`: with `--from`, call the flow and return. Scope checks, rules,
        the review and the save never run
  - [x] Order inside the flow: load the file and apply `--drop` (no host call), then
        `resolve_and_fetch_pull_request`. Refuse when the file's PR is not the record's,
        comparing host, owner, repository and number. With `--inline`, refuse when
        `fetched.head_sha` is not the file's `reviewed_sha`, naming both and saying to run a new
        review or post without `--inline`
  - [x] Both keys in the PR refusal come from one formatter: move the format into
        `codehost/models.py` as `pr_key(host, owner, repository, number)`, which
        `PullRequestRecord.key` returns. The CLI calls it for the file's fields
  - [x] Catch `SavedReviewError` around the load and the drop: print its message in red on
        stderr and exit 1. `CodeHostError` is rendered as `review_pr` renders it
  - [x] Then `post_review` with the loaded `PostableReview`, unchanged otherwise
  - [x] Decided: `--from` exits 0 after a successful post. No review ran, so the verdict exit
        codes (`_exit_on`) do not apply. Refusals and post failures exit 1. Add this as one
        line to the LLD's D14
  - [x] Effort: 3
- [x] **17.3 Tests** (new `tests/cli/test_review_pr_from.py`)
  - [x] Equality: save a review with `--json`, then `--post --from` that file (nothing dropped)
        sends the same summary stdin, and with `--inline` the same thread bodies, as the direct
        post. `_run_review_command` is never called, the script has no discussions query (an
        unscripted call fails the test), and the file is byte-identical after
  - [x] `--drop` of two ids: absent from the summary, threads and hidden list. The count line
        reads `Posted {kept} of {total}`. The verdict follows what remains
  - [x] `--drop` of every concern and fail → verdict PASS, no review post. `--drop` of every
        finding → "No findings" and the count line
  - [x] D14 table: each row exits 1 with zero writes. The flag rows (each of the eleven options,
        parametrized) and the bad-file row make zero runner calls. The bad-file output names the
        missing keys; an unknown `--drop` id's output names it. PR #7 file with TARGET #8 names
        both keys. `--inline` after a push names both shas; the same without `--inline` posts
        with the staleness line
  - [x] A successful `--from` post of a FAIL verdict exits 0
  - [x] `test_command_surface.py` passes

**Commit**: `feat: post a saved PR review with --from and drop findings with --drop`

## Task 18 — Documentation (D4, D12, D15; Technical Scope)

- [x] **18.1 `docs/PR-MARKERS.md`** (new)
  - [x] The four markers as a contract: 384's summary marker, the thread marker, the unthreaded
        list, the reviewed marker. For each: the exact shape, where it sits, and its match rule
        as the code applies it: the thread marker, the first comment's raw `body` **starts
        with** it (D4); 384's summary marker and the reviewed marker, the comment's raw `body`
        **contains** it (`find_marked_comments`); the unthreaded block, inside the summary
        comment, found by its first-line prefix. Rendered forms drop all four
  - [x] Also: ignoring unknown fields/keys, `\u003c`/`\u003e` escaping, `omitted=`, "a reply
        must not copy the marker", and that a plain `--post` (no `--inline`) rewrites the summary
        without the unthreaded block and the reviewed marker
  - [x] One example of each in a fenced block
  - [x] Effort: 2
- [x] **18.2 Test** (`tests/review/test_pr_markers_doc.py`, new)
  - [x] Each example in `docs/PR-MARKERS.md` parses: `parse_thread_marker`,
        `parse_reviewed_marker`, the unthreaded JSON with `json.loads`, and the summary marker
        equal to `marker_for` of a record with the example's key
- [x] **18.3 Command docs and the LLD**
  - [x] `docs/COMMANDS.md` `sq review pr` table and examples: `--inline`, `--from`, `--drop`,
        their requirements, the options `--from` refuses, the counts line, the `--from` exit
        code
  - [x] README PR examples: one `--post --inline` line, one `--from … --drop …` line
  - [x] `commands/sq/review.md` and its agent twin `commands/agents/sq-review/SKILL.md`
        (`## Subcommand: pr`): the three options in the option list and prose under the existing
        `--post` rules (pass `--inline` only when the operator typed it; never retry)
  - [x] LLD: the module split (Part 1, Module layout) in Component Structure, and in D12 that a
        plain `--post` clears the reviewed marker and the hidden list. Reword the criterion and
        the Migration Plan line that say 384's two post test files pass "unchanged": their
        assertions are unchanged, their helper imports move to `pr_post_support.py` (Task 13.2)
  - [x] Confirm the 380 architecture and slice plan still match what was built (D1 edits are
        in already). Edit only where the implementation diverged
- [x] **18.4 CHANGELOG** under `[Unreleased]`, in a new `### Added` section: `--inline`,
      `--from`, `--drop`

**Commit**: `docs: document inline review threads, saved-review posting and PR markers`

## Task 19 — Full validation

- [x] `ruff format`, `ruff check`, `pyright` across the repo: zero errors
- [x] Full `pytest`. `tests/codehost/test_import_boundaries.py` passes with no edit
- [x] `pr_markers.py`, `pr_thread_placement.py`, `pr_threads.py`, `pr_unthreaded.py` and
      `saved_pr_review.py` import neither `codehost` nor `pr_comment`
- [x] No source file this slice created passes ~300 lines without the split noted under its task

Nothing to commit unless this task changed a file. If it did, commit that change alone, typed by
what it is (`style:` for formatting, `test:` for a test).

## Task 20 — Live run and DEVLOG (Verification Walkthrough)

Needs the Precondition PR. Writes only to it. Steps run in the order below: step 9 reads the
hidden list before step 6's plain `--post` rewrites the summary without it.

- [x] **20.1 Run the walkthrough** on the scratch PR, recording each command's output
  - [x] Step 1: `--post --inline --dry-run` → zero new comments or reviews (`gh pr view
        --json comments,reviews`)
  - [x] Step 2: `--post --inline` → summary URL, review URL, counts. Threads sit on their lines
  - [x] Step 3: the first thread's first line parses as the marker
  - [x] Step 4: post again → same summary URL; no thread duplicates one from step 2
  - [x] Step 9: read the hidden list when the review had a concern outside the diff. When it
        had none, write that under this task
        — The review had no concern outside the diff (its one summary-only finding was a `note`),
        so there was no hidden list; the summary carried only the reviewed marker.
  - [x] Step 6: `--post` alone → summary updated, no new review, and the summary no longer has
        the hidden list or the reviewed marker
  - [x] Step 7: `--inline` alone → exit 1
  - [x] Step 8, on the same scratch PR: `--json`, then `--from … --inline --drop …` dry run and
        post → same summary in both, without the two findings and with the count line; the
        file's checksum unchanged. The summary is updated in place, so the PR need not be empty
  - [x] Step 5 needs a push and is not run live. Task 13's CLI test (an open thread moved within
        the margin) and Task 5's unit test cover posting after a push
  - [x] In the LLD's walkthrough: replace step 5 with that note, move step 9 before step 6, run
        step 8 on the same PR, and refine the other steps to what was run
  - [x] Effort: 3
- [x] **20.2 Record**
  - [x] DEVLOG entry: the PR, the summary and review URLs, the counts of both posts, any
        deviation found
  - [x] Check the LLD's success criteria that the tests and the live run proved

**Commit**: `docs: record slice 387 live run and refine its walkthrough`
