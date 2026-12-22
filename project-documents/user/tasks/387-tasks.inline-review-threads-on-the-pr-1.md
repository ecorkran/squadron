---
docType: tasks
slice: inline-review-threads-on-the-pr
project: squadron
lld: user/slices/387-slice.inline-review-threads-on-the-pr.md
dependencies: [381, 384, 904, 954]
projectState: "381-386 shipped on main: the code-host adapter, `sq review pr` with `--post` (one summary comment), PR-keyed persistence, `sq pr create`. 954's `compute_changed_lines` and 904's structured locations are in place. Design 387 is committed (D1-D15, all decided). The architecture and the 380 slice plan already carry D1's edits (commits c6680c94, fd439584)."
dateCreated: 20261222
dateUpdated: 20261222
status: not_started
---

## Context Summary

- Working on slice **387, inline review threads on the PR**, in initiative 380 (pull-request
  workflow). It adds `--inline`, `--from` and `--drop` to `sq review pr --post`.
- With `--inline`, each `concern`/`fail` finding that can be placed on an added line becomes one
  thread in one comment-type review, after 384's summary comment is posted or updated. The summary
  still lists every finding and gains two hidden parts: the unthreaded list (D15) and the reviewed
  marker as its last line (D12). Without `--inline`, nothing 384 does changes.
- `--from FILE` posts a review saved earlier with `--json`; `--drop` leaves findings out (D14).
- Delivers: the thread modules below, `review/saved_pr_review.py`, two adapter operations with
  the `gh` implementation, `cli/commands/review_pr_post.py`, `docs/PR-MARKERS.md`.
- Next planned slice: **388**, watch and review open PRs, which posts through `--post --inline`.
- **Two task files.** This one (Part 1) holds Tasks 1-12. `387-tasks.inline-review-threads-on-the-pr-2.md`
  holds Tasks 13-20 and relies on this file's Facts, Precondition and Rules.
- Decisions are cited as **D1**-**D15**; the LLD is the specification. Tasks reference it rather
  than repeating it.

### Module layout (decided)

The LLD lists one `review/pr_threads.py`. Six concerns in one file would pass ~300 lines, so the
work is split by concern from the start. None of these imports `codehost`, directly or through
another module:

- `review/pr_markers.py` (Task 3): the marker prefixes, builders and parsers, `finding_id`, and
  `neutralize_marker` (moved out of `pr_comment.py`, which then imports it from here).
- `review/pr_thread_placement.py` (Task 4): `SummaryOnlyReason` and the placement rule.
- `review/pr_threads.py` (Task 5): the thread body, already-posted matching, `ThreadPlan`,
  `plan_threads`.
- `review/pr_unthreaded.py` (Task 6): the hidden unthreaded block.
- `review/postable_review.py` (Task 7): `PostableReview`, the one shape the post step takes. It
  is not in `pr_comment.py`, which imports `codehost.models`; `saved_pr_review.py` (Task 16)
  returns this shape and must not import `codehost` through it.

Task 18 records this split in the LLD's Component Structure.

### Facts checked against the code (20261222)

- `cli/commands/review_pr.py` is 541 lines. The post step is `_UNUSED_REMOTE_NAME`,
  `_resolve_live_head` and `_post_review` (lines 204-305). Tests patch only
  `review_pr._run_review_command`, `review_pr.save_review_result` and
  `review_pr.assert_reviewable_scope`, all of which stay in `review_pr.py`.
- `tests/cli/test_command_surface.py` compares the options `sq review pr` registers with the
  `--flags` in `commands/sq/review.md` under `## Subcommand: pr`. **Every task that adds an
  option updates that section in the same task**, or the commit is red.
- `compute_changed_lines(diff_range, cwd, exclude)` runs real git through `run_git` and logs at
  DEBUG on failure. Its one caller is `review/rounds/gating_scope.py`. `parse_hunk_headers`
  turns a deletion-only hunk into `(c, c + 1)`.
- `REVIEW_THREADS_QUERY` (`codehost/github_queries.py`) selects `isResolved` and the first
  comment's `path line author{login} body url`; no thread `id`, no `isOutdated`.
  `list_unresolved_discussions` pages it inline (`github_cli.py` 399-436) and warns at
  `MAX_DISCUSSION_PAGES`. `tests/codehost/test_github_cli.py` pins that warning.
- `github_cli.py` is 697 lines. `_classify_http_status` keeps only `message`; a 422's
  `errors[]` is lost there, so the review post reads it from the failed result's stdout itself,
  the way `open_pull_request` special-cases its 422.
- The fake runner answers the first scripted entry whose prefix matches, then removes it. Both
  thread reads are `gh api graphql`, so the script order is the call order.
  `write_calls()` already counts `-X POST`.
- `verdict_from_findings` (`review/parsers.py`) takes `ReviewFinding`s, whose severities are
  the upper-case `Severity` enum. `StructuredFinding.severity` is lower case
  (`f.severity.value.lower()`). Comparing the two as strings never matches.
- `ReviewResult.to_dict()` writes `structured_findings` without `description`. The JSON branch
  of `save_review_result` ignores the target, so the JSON has no `pr` and no `reviewed_sha`.
- The PR review's head sha: `fetched.head_sha` always equals `record.head_sha`. Head
  resolution only ever reviews the exact API head (`head_resolution.py`). Only the base ref can
  advance. D8's "differs" case cannot occur through the real path today. The code still uses
  `fetched.head_sha` where D8 says to, and `PrTarget.reviewed_sha()` (the record's head) is the
  value the JSON records. They are the same sha.
- `review/pr_comment.py` imports `codehost.models` and is the one `review` module allowed to.
  The import-boundary test checks direct imports only, so a module that imports `pr_comment`
  would load the host's models without the test noticing. The thread modules must not import
  `pr_comment`.

### Precondition (not a task)

**A scratch pull request** for fixture capture (Task 12) and the whole live run (Task 20, step 8
included). It must be an open draft PR on `ecorkran/squadron`, opened by the operator from a
throwaway branch, that changes at least one `.py` file in at least two separate hunks. Pushing
that branch is the Project Manager's action. No task here pushes. Tasks 1-11 and 13-19 need no
host write. But Task 12's captures are the fixtures for the tests of Task 13.5 onward, so
implementation stops at Task 12 until the scratch PR is open. Open it before implementation
starts, and record its number here: _scratch PR: #420, draft, branch `scratch/387-review-threads`, opened 2026-12-22 on the Project
Manager's instruction. It changes `src/squadron/pipeline/commit_message.py` in two hunks with
planted faults. Never merge it; close it and delete the branch when Task 20 passes_.

### Rules for every task

- **Existing tests.** Mechanical updates (a changed signature, a moved name, a pinned set, a
  count or a text) are made in the task that makes the change. A test may change what it
  asserts only where a named decision reverses what it pins; note each such test under the task.
  384's two post test files (`tests/cli/test_review_pr_post.py`,
  `tests/cli/test_review_pr_post_failures.py`) and 954's changed-lines and gating tests must
  pass with **their assertions unchanged** throughout. Each is a design criterion. Task 13 moves
  384's shared test helpers into a support module. That changes those files' imports only.
- **Before each commit:** `ruff format`, `ruff check`, `pyright` (zero errors), and the tests of
  the touched area. No test needs `gh`, the network or auth.
- **Size.** Source files ~300 lines, functions ~50. If a new module still passes ~300 lines,
  split it by concern and write one line under the task naming the split.
- Every comparison value (reason strings, marker prefixes, limits) is defined once and
  referenced. No silent defaults.

---

## Task 1 — Move the post step to `review_pr_post.py` (Migration Plan)

- [ ] **1.1 Move, no behavior change**
  - [ ] Create `src/squadron/cli/commands/review_pr_post.py`. Move `_UNUSED_REMOTE_NAME`,
        `_resolve_live_head` and `_post_review` into it with their comments, renaming
        `_post_review` to `post_review` (it now crosses a module boundary)
  - [ ] `review_pr.py` imports `post_review`. Remove the imports only the moved code used
  - [ ] Effort: 1
- [ ] **1.2 Verify**
  - [ ] `tests/cli/test_review_pr_post.py`, `test_review_pr_post_failures.py` and
        `test_review_pr.py` pass with no edits
  - [ ] `git status --short` shows `review_pr.py` modified, `review_pr_post.py` new, and
        nothing else

**Commit**: `refactor: move sq review pr post step to review_pr_post`

## Task 2 — Added lines only in `compute_changed_lines` (D3)

- [ ] **2.1 Implement**
  - [ ] `parse_hunk_headers` gains keyword `added_only: bool = False`. When true, a hunk with new
        count 0 adds no range. When false, output is byte-for-byte what it is today
  - [ ] `compute_changed_lines` gains the same keyword and passes it through. `paths` is
        unaffected: a file whose only hunks are deletions stays listed, with no ranges
  - [ ] Rewrite the `ChangedLines` docstring to name both modes: by default a listed path with
        no ranges has no hunk and is wholly changed; with `added_only` it may also be a path
        whose hunks only delete, which has no added line
  - [ ] `gating_scope.py` is not edited
  - [ ] Effort: 1
- [ ] **2.2 Tests** (`tests/review/rounds/test_changed_lines.py`, added beside the existing ones)
  - [ ] A deletion-only hunk with `added_only=True` gives no range. The same diff with the
        default still gives `(c, c + 1)`
  - [ ] A file with one deletion-only hunk and one added hunk keeps only the added range
  - [ ] `compute_changed_lines(..., added_only=True)` on the existing git fixture lists
        `DELETION_PATH` in `paths`, with no ranges for its deletion-only hunk
  - [ ] Every existing test in the file and in `test_gating_scope.py` passes unchanged

**Commit**: `feat: let compute_changed_lines leave deletion-only hunks out`

## Task 3 — `pr_markers.py`: markers and finding id (D4, D5, D12)

- [ ] **3.1 Implement** in new `src/squadron/review/pr_markers.py`. It imports nothing from
      `codehost` and not `pr_comment`
  - [ ] `THREAD_MARKER_PREFIX = "<!-- squadron-finding:"` and `REVIEWED_MARKER_PREFIX =
        "<!-- squadron-reviewed:"`, each the only place its shape is written. Neither contains
        `pr_comment.MARKER_PREFIX`
  - [ ] Move `pr_comment._neutralize_marker` here as public `neutralize_marker`. `pr_comment.py`
        imports it and its two call sites use it. One rule for breaking `<!--`
  - [ ] `thread_marker(pr_key, sha, finding_id)` gives
        `<!-- squadron-finding: {key} sha={sha} id={id} -->`
  - [ ] `thread_marker_query(pr_key)` is the marker up to and including the space after the key
  - [ ] `parse_thread_marker(body) -> ThreadMarker | None` (frozen dataclass: `pr_key`, `sha`,
        `finding_id`). The marker counts only on the **first line**, and only when the body
        starts with the prefix. Fields are `name=value`, split on runs of whitespace. Unknown
        names are ignored. A missing `sha` or `id` gives `None`
  - [ ] `reviewed_marker(pr_key, sha)` gives `<!-- squadron-reviewed: {key} sha={sha} -->`.
        `parse_reviewed_marker(line) -> ReviewedMarker | None` (`pr_key`, `sha`) reads it with
        the same field rules. This is the reader 388 uses to tell a reviewed head
  - [ ] `finding_id(path, summary)` is the first 12 hex characters of SHA-256 over the path and
        the summary, the summary lower-cased with whitespace runs collapsed and stripped. Join
        the two with a separator that cannot occur in a path (e.g. `\n`) so `("a","b c")` and
        `("a b","c")` differ
  - [ ] Effort: 2
- [ ] **3.2 Tests** (new `tests/review/test_pr_markers.py`)
  - [ ] Round trip: `parse_thread_marker(thread_marker(k, sha, id) + "\nbody")` returns all three.
        `parse_reviewed_marker(reviewed_marker(k, sha))` returns both
  - [ ] Unknown `name=value` field and extra spaces parse, for both markers (design test case)
  - [ ] A body whose first line is not a marker but quotes one later gives `None`
  - [ ] `thread_marker_query("…/r#4")` is not a prefix of a `…/r#42` marker
  - [ ] Neither new prefix contains, or is contained in, `MARKER_PREFIX`
  - [ ] `finding_id`: same path and summary differing only in case and spacing give the same
        id. A different path gives a different id. Category is not an input
  - [ ] `tests/review/test_pr_comment.py` passes after the move (mechanical only)

Commits with Task 4.

## Task 4 — `pr_thread_placement.py`: placement (D3)

- [ ] **4.1 Implement** in new `src/squadron/review/pr_thread_placement.py`
  - [ ] `StructuredFinding` gains a read-only property `level -> Severity`, defined as
        `Severity(self.severity.upper())`. An unknown severity raises `ValueError`. It is the
        one conversion: placement, the unthreaded block and `--drop` (Task 16) all use it
  - [ ] `SummaryOnlyReason(StrEnum)`: `not-a-problem`, `note`, `no-location`, `outside-diff`,
        `no-line`
  - [ ] A placement function taking one `StructuredFinding` and the added-only `ChangedLines`,
        returning either `(diff_path, line)` or a `SummaryOnlyReason`. It applies D3's table
        rows **in order**, comparing `finding.level` with `Severity` members
  - [ ] Path: `location_path`, then `paths_match` against `ChangedLines.paths`. Zero or more
        than one match → `outside-diff`. The result uses the diff's path
  - [ ] Line: `location_span`. `None` → `no-line`. The first cited line that is an added line
        wins. Otherwise the added line nearest the span, if within `CHANGED_LINES_MARGIN`. On a
        tie, the earlier line. Otherwise `outside-diff`. A path with no ranges (binary, mode
        change) has no added line
  - [ ] `location_verified` is not read
  - [ ] Effort: 3
- [ ] **4.2 Tests** (new `tests/review/test_pr_thread_placement.py`). One test per placement
      line of the design's Test Cases:
  - [ ] `path:40-50` with only 44 added → 44; cited 2 below the last added line → that line;
        10 away → `outside-diff`
  - [ ] Next to a deletion-only hunk → `outside-diff`. Build this case's `ChangedLines` from
        `parse_hunk_headers(diff_text, added_only=True)` over a `-U0` diff text, so it fails if
        the exclusion does not work
  - [ ] `foo.py` against `src/foo.py` and `lib/foo.py` → `outside-diff`; a listed path with no
        hunk → `outside-diff`
  - [ ] `pass` on an added line → `not-a-problem`; `note` → `note`; `src/foo.py#bar` →
        `no-line`; no location and `unverified` → `no-location`
  - [ ] `location_verified=False` on an added line of a file the PR adds → placed (the
        `--no-tools` case)
  - [ ] `level` maps each of the four lower-case severities and raises on an unknown one

**Commit**: `feat: add squadron PR markers and place findings on added lines`

## Task 5 — `pr_threads.py`: thread body, already-posted, `plan_threads` (D6, D10)

- [ ] **5.1 Thread body** in new `src/squadron/review/pr_threads.py`
  - [ ] `thread_body(...)` renders D10's layout exactly: the marker, the severity/category/summary
        line, the description, the `Cited:` line only when the cited location is a range or
        differs from the thread's line, and the footer naming the model. Summary, description
        and location go through `neutralize_marker`
  - [ ] Effort: 2
- [ ] **5.2 Already-posted and the plan**
  - [ ] `ExistingThread`: a structural `Protocol` with `path`, `line: int | None`, `resolved`,
        `outdated`, `body`, `url`, each declared as a read-only `@property` so the frozen
        `ReviewThread` dataclass satisfies it under pyright. `plan_threads` takes
        `Sequence[ExistingThread]`, not `list`, so a `list[ReviewThread]` is accepted
  - [ ] A thread matches a planned one under D6's two rules: same finding id from its parsed
        marker (any state); or same path, not outdated, `line` not `None`, within
        `CHANGED_LINES_MARGIN` of the planned line. Resolved threads match
  - [ ] `ThreadPlan` (frozen dataclass): `planned` (path, line, body, finding id, finding),
        `already_posted` (finding plus the URLs of its matching threads), `summary_only` (finding,
        reason, finding id)
  - [ ] A summary-only finding's id (D15): over the diff path when exactly one diff path matches
        the cited path, otherwise over the cited path, and over `""` when there is no location.
        A finding thus has the same id in the hidden list as it would have on a thread
  - [ ] `plan_threads(findings, added_lines, existing, pr_key, sha, model) -> ThreadPlan`.
        `existing` is the operator's threads only; the caller filters by author. Two findings
        on one line give two planned threads
  - [ ] Effort: 3
- [ ] **5.3 Tests** (new `tests/review/test_pr_threads.py`)
  - [ ] D10 body for a range citation, for a single line equal to the thread's line (no
        `Cited:`), and for a nearest-line placement (`Cited:` present)
  - [ ] A description containing `<!-- squadron-finding:` → the body holds exactly one marker,
        and it parses
  - [ ] Design test cases: outdated thread with the same id → no new thread; outdated, different
        id, same path → new thread; same path and summary, different category → same id, no new
        thread; two existing threads matching one finding → already posted, both URLs kept;
        resolved thread within the margin → no new thread; two findings on one line → two
        threads
  - [ ] After a push: an **open** thread with a **different** id whose host-reported line moved
        to within the margin of the planned line → no new thread (design criterion 3)
  - [ ] Partial match: two placeable findings, one matching an existing thread → `planned`
        holds only the other
  - [ ] Summary-only id: a `no-line` finding cited as `foo.py` on a diff that changes only
        `src/foo.py` gets the id over `src/foo.py`

Commits with Task 6.

## Task 6 — `pr_unthreaded.py`: the unthreaded block (D15)

- [ ] **6.1 Implement** in new `src/squadron/review/pr_unthreaded.py`
  - [ ] Name the host's limit once: `HOST_COMMENT_MAX_CHARS = 65536` in `pr_comment.py`,
        replacing the number in the `_MAX_RENDERED_FINDINGS` comment.
        `UNTHREADED_DESCRIPTION_MAX_CHARS = 600` in `pr_unthreaded.py`
  - [ ] `unthreaded_block(pr_key, sha, plan, budget) -> str | None`. Entries are the summary-only
        findings whose `level` is CONCERN or FAIL and whose reason is `no-location`, `no-line`
        or `outside-diff`. `None` when there are none
  - [ ] Layout per D15: first line `<!-- squadron-unthreaded: {key} sha={sha}`, then one JSON
        array on one line, then `-->`. Entry keys and order as D15's example. `location` is
        `null` when absent. The description is cut to the max, with `description_truncated`
  - [ ] Serialize with `json.dumps`, then replace every `<` with `\u003c` and `>` with `\u003e`
  - [ ] Budget: fails first, then concerns, in plan order within each. Add entries until the next
        one would not fit. When any are left out, the first line ends ` omitted={count}`. The
        block (with that suffix) never exceeds `budget`
  - [ ] When even the block with no entries (`[]` and ` omitted={count}`) exceeds `budget`, raise
        `UnthreadedBudgetError(ValueError)` naming the budget. No silent drop. Task 13 refuses
        the post on it
  - [ ] Effort: 3
- [ ] **6.2 Tests** (new `tests/review/test_pr_unthreaded.py`)
  - [ ] A concern outside the diff is listed with id, location and reason. A note outside the
        diff is not. No such finding → `None`
  - [ ] A summary containing `-->` and `<!-- squadron-finding:`: the block parses back with
        `json.loads` and holds one `squadron-unthreaded` opener and one `-->`
  - [ ] A 2,000-character description → 600 characters, `description_truncated: true`
  - [ ] A budget that fits every fail but not the concerns → all fails listed, no concern,
        `omitted=` equals the concern count, length ≤ budget
  - [ ] A budget too small for the empty block → `UnthreadedBudgetError`

**Commit**: `feat: plan PR review threads and list unthreaded concerns`

## Task 7 — One shape for the post step (D14)

- [ ] **7.1 Shared verdict rule**
  - [ ] Extract `verdict_from_severities(severities)` in `review/parsers.py`, taking `Severity`
        values. `verdict_from_findings` delegates to it. Its docstring and behavior stay
  - [ ] Effort: 1
- [ ] **7.2 `PostableReview`** in `review/postable_review.py` (no `codehost` import) **and
      `compose_summary`** in `review/pr_comment.py`, which imports the shape from there
  - [ ] `PostableReview` (frozen dataclass): `reviewed_sha`, `model`, `verdict: Verdict`,
        `findings: list[StructuredFinding]`, `total_findings: int`. A constructor from a
        `ReviewResult` and a reviewed sha
  - [ ] `compose_summary(review, record, *, live_head_sha)` renders today's body from the shape.
        The model and staleness lines use `review.reviewed_sha`. When `len(findings) <
        total_findings` it adds one line, `_Posted {kept} of {total} findings._`, after the
        model/staleness lines
  - [ ] `compose_comment(result, record, *, live_head_sha)` stays, as a wrapper with
        `reviewed_sha = record.head_sha`. Its output is unchanged
  - [ ] `post_review` takes a `PostableReview`. `review_pr` builds it from the `ReviewResult`
        with `fetched.head_sha` (equal to the record's; see Facts)
  - [ ] Effort: 2
- [ ] **7.3 Tests**
  - [ ] `verdict_from_severities`: FAIL beats CONCERN beats PASS; notes and passes alone → PASS
  - [ ] `compose_summary` over `PostableReview.from_result(...)` equals `compose_comment(...)`
        for a result with findings and one with none. The count line appears only when findings
        were left out
  - [ ] 384's post tests and `pr_comment` tests pass unchanged

**Commit**: `refactor: compose the PR summary from one postable shape`

## Task 8 — Adapter models, errors and the shared thread query (D7)

- [ ] **8.1 Implement**
  - [ ] `codehost/models.py`: frozen `ThreadDraft(path, line, body)`, `ReviewThread(id, path,
        line: int | None, resolved, outdated, author_login, body, url)`, `PostedReview(id, url)`
  - [ ] `codehost/errors.py`: `ReviewPostRejectedError(CodeHostError)` carrying `errors:
        tuple[str, ...]`, with each entry in its message after the host's `message`.
        `ReviewThreadsTruncatedError(CodeHostError)`
  - [ ] The string form of one `errors[]` entry, defined in one helper: a string as it is; an
        object with a string `message`, that message; any other object,
        `json.dumps(entry, sort_keys=True)`. (`rest-422.json` has objects with no `message`)
  - [ ] `REVIEW_THREADS_QUERY` gains the thread's `id` and `isOutdated`. `to_discussions`
        ignores them
  - [ ] Extract the paging loop of `list_unresolved_discussions` into one private pager shared
        by both listings. It reports whether pages remained at `MAX_DISCUSSION_PAGES`.
        `list_unresolved_discussions` keeps its WARNING and short list
  - [ ] Effort: 2
- [ ] **8.2 Tests**
  - [ ] Existing `test_github_cli.py` discussion tests pass unchanged, the
        `MAX_DISCUSSION_PAGES` warning test included
  - [ ] `ReviewPostRejectedError`'s message holds the host's message and every `errors[]` entry
  - [ ] The entry helper over `rest-422.json`'s entries gives their sorted JSON; over a string
        and over an object with `message`, those

**Commit**: `refactor: share the review-thread pager and add thread models`

## Task 9 — Thread-listing fixture (D7)

A read-only capture. Follow `tests/codehost/fixtures/gh/README.md`: real responses only.

- [ ] **9.1 Capture**
  - [ ] Find a public PR with at least one resolved and one outdated thread: list recently merged
        PRs of a busy public repository (`gh pr list --repo cli/cli --state merged --limit 30`),
        run the new `REVIEW_THREADS_QUERY` on each with `gh api graphql`, and keep the first
        answer that has both `isResolved: true` and `isOutdated: true`. Save it as
        `reviewthreads-with-state.json`
  - [ ] Add a README table row: the file, the command, and the source repository and PR in
        Notes. If `gh --version` differs from the README's, add the version to that row's Notes
  - [ ] Effort: 1
- [ ] **9.2 Check**
  - [ ] The fixture has thread-level `id`, `isResolved`, `isOutdated`, and a first comment with
        `line: null` on the outdated thread. If a field name differs from the query, fix the
        query (D7: shapes are confirmed against fixtures)

If no such PR turns up in that repository, try one more busy public repository. If none has
both, write a `BLOCKED:` line here and stop Tasks 9 and 10. Never write the fixture by hand.

Commits with Task 10, whose tests read the fixture.

## Task 10 — `list_marked_threads` (D4, D7)

- [ ] **10.1 Implement**
  - [ ] Parsing in new `codehost/github_reviews.py`: raw page nodes → `ReviewThread`. The first
        comment's `body`, author and `url`. `line` is `None` when the thread is outdated or the
        host sends `null`
  - [ ] `CodeHost.list_marked_threads(record, *, marker)` on the protocol. `GitHubCli` delegates
        to `github_reviews` and the shared pager. It returns the threads whose first comment's
        `body` **starts with** `marker`, any author, resolved or not
  - [ ] Truncation at `MAX_DISCUSSION_PAGES` logs one WARNING and raises
        `ReviewThreadsTruncatedError`
  - [ ] Effort: 2
- [ ] **10.2 Tests** (`tests/codehost/test_github_reviews.py`, new)
  - [ ] The captured fixture parses: resolved, outdated, `line None`, author, body, url
  - [ ] A thread whose first comment quotes the marker after line one is not returned. A
        `…#42` marker is not returned for PR #4 (design test cases)
  - [ ] A thread by another login with the marker is returned
  - [ ] A full last page → `ReviewThreadsTruncatedError` and one WARNING

**Commit**: `feat: list squadron-marked review threads over gh`

## Task 11 — `post_review_threads`, request side (D7, D8, D9)

- [ ] **11.1 Implement**
  - [ ] `github_reviews.py` builds the payload: `commit_id`, `event: "COMMENT"`, `body`,
        `comments[]` of `path`, `line`, `side: "RIGHT"`, `body`
  - [ ] `CodeHost.post_review_threads(record, *, commit_sha, body, threads) -> PostedReview`.
        `GitHubCli` posts `gh api -X POST repos/{o}/{r}/pulls/{n}/reviews --input -` through
        `_run_gh`, the JSON on stdin. Update the protocol docstring's operation count to the
        number of operations it now declares
  - [ ] The success response parses to `PostedReview` the way `open_pull_request` reads its
        answer: `_require_object`, then `require_int(payload, "id", …)` and
        `require_str(payload, "html_url", …)`. Its test is in 12.2, against the captured
        response
  - [ ] A failed call: classify it as other writes do. A 422 becomes `ReviewPostRejectedError`
        with the host's `message` and each `errors[]` entry read from stdout, and D9's fix hint:
        a pending review of yours must be submitted or discarded on the host first; a refused
        line is not fixed by running again, so post without `--inline`. Logged once at WARNING
        via `_log_and_raise`. No retry
  - [ ] Effort: 2
- [ ] **11.2 Tests** (`test_github_reviews.py`)
  - [ ] The stdin payload, parsed, has `event: COMMENT`, the given `commit_id`, and one comment
        per draft with `side: RIGHT`
  - [ ] No body travels in argv
  - [ ] Timeout → `HostCommandTimeoutError`. Non-422 failure → the classified error

**Commit**: `feat: post review threads over gh`

## Task 12 — Review-post response fixtures, live (D7, D9)

Needs the Precondition PR. Writes to it only.

- [ ] **12.1 Capture**
  - [ ] Post a comment-type review with one line comment on an added line of the scratch PR, using
        the Task 11 payload shape through `gh api ... --input -`. Save the response as
        `review-post.json`
  - [ ] Create a pending review (a review post with no `event`) and keep the `id` from its
        response. Then post a comment-type review. Save the 422 as `review-post-422-pending.json`
  - [ ] Delete that pending review by the kept id:
        `gh api -X DELETE repos/{o}/{r}/pulls/{n}/reviews/{id}`. If this step was cut short and
        the id is lost, list pending reviews with `gh api repos/{o}/{r}/pulls/{n}/reviews
        --jq '.[] | select(.state=="PENDING") | .id'` and delete the one this task created
  - [ ] Post a review with a comment on an unchanged line far from any hunk. Save the 422 as
        `review-post-422-line.json`
  - [ ] Add the three files to the README table
  - [ ] Effort: 2

If the pending-review listing shows any pending review this task did not create, delete none of
them: write a `BLOCKED:` line naming it and stop.

The review posted for `review-post.json` stays on the scratch PR. Its comment carries no squadron
marker, so later runs treat it as a person's thread.

- [ ] **12.2 Tests**
  - [ ] `review-post.json` parses to `PostedReview` (`id`, `html_url`). If the shape differs,
        fix the parser
  - [ ] Each 422 fixture gives `ReviewPostRejectedError` with its `message`, every `errors[]`
        entry in the string form Task 8 defines, and the fix hint (design test case: pending
        review). If an entry's shape is one the helper does not cover, fix the helper

**Commit**: `test: capture review-post responses and pin their parsing`
