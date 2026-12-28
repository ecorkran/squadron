---
docType: tasks
slice: watch-and-review-open-prs
project: squadron
lld: user/slices/388-slice.watch-and-review-open-prs.md
dependencies:
- 381
- 382
- 383
- 384
- 387
- 389
- 390
- 482
- 484
projectState: 0.26.9 released on main; it limits every reviewer to the checkout. 384,
  387 and 390 shipped `sq review pr --post --inline --judge`, 484 background reviews.
  Design 388 is committed, all decisions decided.
dateCreated: 20261227
dateUpdated: 20261228
status: not_started
turns: 53
promptTokens: 2868310
cachedTokens: 2530717
cacheWriteTokens: 337563
completionTokens: 44995
durationSeconds: 363.1
costUsd: 4.107049
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.1070491
    completionTokens: 44995
---

## Context Summary

- Working on slice **388, watch and review open PRs**, in initiative 380 (pull-request workflow).
- Delivers `sq pr watch`: it lists the open pull requests of the repository, reviews each head the operator
  has not reviewed yet, one at a time, and posts the sorted review. Each review is a background review (484)
  of `sq review pr --post --inline --judge`. Also: new wording for a posted review of someone else's pull
  request (D6), no submodules for a fork's (D7), and an example GitHub Actions workflow (D8).
- The watcher's only effect is a posted review. It never merges, approves, pushes, commits or starts 391.
- Next planned slice: **391**, in the slice plan. Nothing here starts it.
- Decisions are cited as **D1**-**D10**. The LLD is the specification; tasks refer to it rather than
  repeating it. "Test Cases" is the LLD's section of that name.

### Decided in this breakdown (the LLD is updated to match)

- **State file path in lower case.** Two clones that spell the owner differently share one lock and count.
- **`--once` exits 1** also when a due pull request was left for the next pass (`review_running`,
  `target_not_found`), because it was due and not reviewed.
- **"In a row"** for `provider_error` is within one process, over its passes. Any other end resets it.
- **An outside limit of 0** makes outside pull requests not due, so there is no `held` line for them.
- **Held pull requests** are read for a marker once in each pass, so the number held is right.
- **The submodule line (D7)** is a WARNING of `ScratchWorktree`, only when the checkout has `.gitmodules`.
- **D6's line and the staleness line** get a `>` line between them, else Markdown joins them.
- **`--retry-failed`** runs after the attempt of an earlier watcher is settled.
- **A wait that ends in `paused`** is `failed` with that word. A review cannot pause; the table must be total.
- **More modules, so that each has one job:** `pr/watch_lines.py` for the text, `pr/watch_summary.py` for the
  marker, `pr/watch_outcome.py` for D4's two tables, `pr/watch_pass.py` for one pass. `pr/watch_loop.py` keeps
  settling and the loop.
- **Kinds for the state file's failures:** `watcher_running`, `state_unreadable`, `state_not_written`.
- **`--dry-run`** prints no time in front of its lines.

### Facts checked against the code (20261227)

- `BackgroundStart._attempt` passes `sys.argv[1:]` to `start_worker`. `BackgroundStart(` is built in
  `run_background.py`, `review_background.py` and `tests/cli/background/test_start.py` only.
- `start_worker` stops the worker on any `BaseException` and raises it again. `_attempt` turns only
  `StartInterruptedError` and `OSError` into an answer, so a `SystemExit` from a signal handler leaves it (D9).
- `background_review` runs a command as a worker when there is a start hook, without looking at
  `--background`. So the watcher's command line does not need that option.
- `resolve_head` returns the head the host reported or raises. So `resolved.record.head_sha`, known at the
  start, is the sha in the reviewed marker.
- `record.failure.kind` is `nothing_to_review` when a pull request has no reviewable change: `review_pr`
  raises it as a `StartFailure` after the start.
- `resolve_locator(None, cwd)` in `cli/commands/pr.py` refuses several host remotes with their names.
- `code_host_kind` is in `cli/commands/review_start_checks.py`. `pr/` must not import `cli`, so it is
  passed in.
- `wait_for_run` logs a WARNING of its own for every end but `completed`. Tests that count one WARNING
  count those of the watcher's own loggers.
- `ResolvedReviewer.profiles` has every alias of a recipe with the name of its profile; `Recipe.has_command` says
  whether a reviewer runs a Claude Code command; `ProviderProfile.sandbox` is `None` when unset.
- `tests/cli/pr_post_support.py` has the author `mikemikimike`, a fork, and the operator `ecorkran`.
- `docs/AGENT-OVERVIEW.md` has 1,259 words and `test_agent_overview_page.py` allows 1,260.
- `ecorkran/review-agent-scratch` is private and has no Actions secret (`gh secret list` is empty).

### Rules for every task

- **Existing tests.** Mechanical updates (a changed signature, a moved name, a pinned set, a count or text)
  are made in the task that makes the change. A test may change what it asserts only where a named decision
  of the LLD reverses the behavior it pins; note each such test under the task. The LLD's table under
  Development Approach names the known ones, as examples.
- No test calls a model, `gh` or the network. New required arguments have no default.
- **At each commit marker:** `ruff format --check`, `ruff check` and `pyright` are clean, and the tests of the
  touched areas pass.
- No new source file is much over 300 lines and no function much over 50.
- Print with `typer.echo`, which flushes, so that a log or a pipe shows each line at once.

## Task 1 — The adapter lists open pull requests (D3)

- [ ] **1.1 Capture a fixture**
  - [ ] Write `OPEN_PULL_REQUESTS_QUERY` in `codehost/github_queries.py`: `pullRequests(states:OPEN,
        first:100, after:$cursor, orderBy:{field:UPDATED_AT, direction:DESC})` with `pageInfo`, and per node
        `number url isDraft baseRefName headRefName headRefOid authorAssociation author{login}
        labels(first:100){nodes{name}}`
  - [ ] Run it with `gh api graphql` against a public repository that has open pull requests, among them a
        draft, one with a label and one by an outside author. Save a cut of the answer as
        `tests/codehost/fixtures/gh/open-pull-requests.json`, and describe it in that folder's `README.md`
- [ ] **1.2 The operation**
  - [ ] `codehost/models.py`: frozen `OpenPullRequest` with `record: PullRequestRecord`, `author_login`,
        `author_is_member`, `is_draft` and `labels: tuple[str, ...]`
  - [ ] `codehost/github_parse.py`: `to_open_pull_request(node, locator)`. `author_is_member` is true for
        `OWNER`, `MEMBER` and `COLLABORATOR`, held in one named set. A null author gives an empty login
  - [ ] `list_open_pull_requests(locator)` in `codehost/protocol.py` and `codehost/github_cli.py`. It pages with
        `_next_page` up to `MAX_DISCUSSION_PAGES` and logs a WARNING with the count when more remain
  - [ ] The protocol's docstring no longer counts its operations
  - [ ] Effort: 2
- [ ] **1.3 Tests** (new `tests/codehost/test_open_pull_requests.py`)
  - [ ] The fixture parses to the expected records; the call has `--hostname` and is no write
  - [ ] Each `authorAssociation` value; a null author; a draft; two labels
  - [ ] Two pages give one list; the page limit gives one WARNING with the count
  - [ ] `NOT_FOUND`, exit 4 and a node without `headRefOid` raise the adapter's typed errors
  - [ ] `tests/codehost/test_import_boundaries.py` passes unchanged

**Commit**: `feat: list the open pull requests of a repository`

## Task 2 — No submodules for a fork's pull request (D7)

- [ ] **2.1 Implementation**
  - [ ] `ScratchWorktree` takes a required keyword `fetch_submodules: bool`. When false, `__enter__` makes no
        `git submodule` call; if the worktree has a `.gitmodules`, it logs one WARNING that a
        fork's submodules are not fetched
  - [ ] `run_judge` takes the same required keyword and passes it on
  - [ ] `review_pr.py`, at both places, and `review_pr_from.py` pass
        `not resolved.is_cross_repository`
  - [ ] The docstrings of the class and the module say what a fork gets
  - [ ] Effort: 1
- [ ] **2.2 Tests**
  - [ ] Mechanical: `tests/codehost/test_worktree.py`, `tests/load/test_worktree_concurrency.py`,
        `tests/cli/test_review_pr_judge_run.py` and `JudgeHarness.worktree` in `tests/cli/pr_judge_support.py`
  - [ ] `test_worktree.py`: false → no `git submodule` call, with one WARNING when there is a `.gitmodules` and
        none without it
  - [ ] Through the command, with `isCrossRepository` true in a repository that has a submodule the pull request
        does not touch: no `git submodule` call for a new review, for `--no-tools --judge` and for
        `--from FILE --judge`. With false: the call is made

**Commit**: `feat: fetch no submodules to review a fork's pull request`

## Task 3 — A review of someone else's pull request is no approval (D6)

- [ ] **3.1 Implementation**
  - [ ] `compose_summary` and `compose_comment` in `review/pr_comment.py` take a required keyword
        `own_pull_request: bool`. When false: the heading of a PASS is `## Squadron review — no blocking findings`,
        and every verdict has D6's line under the model line, with a `>` line before a staleness line. Both texts are
        named constants
  - [ ] `_resolve_live_head` returns the `ResolvedPullRequest` and is renamed to say so. `post_review` compares
        `author_login` with the operator's login; an empty author is someone else
  - [ ] `post_review` works the answer out once, for both paths: its own call of `compose_summary` without
        `--inline`, and `_post_inline`, `build_inline_plan` and `_summary_body` with it
  - [ ] The reviewed marker is unchanged: it keeps `verdict=PASS`
  - [ ] Effort: 2
- [ ] **3.2 Tests**
  - [ ] Mechanical: `tests/review/test_pr_comment.py` and `tests/review/test_pr_sorted_summary.py` pass true, and
        their bodies stay as they are. `tests/cli/test_review_pr_inline.py` passes false where it composes the body it
        expects: the author there is not the operator
  - [ ] Reversed by D6: the asserted PASS heading in `test_review_pr_judge_new.py`, `test_review_pr_from.py`,
        `test_review_pr_judge_from.py` and `test_review_pr_sorted_post.py`, whose author is not the operator
  - [ ] `test_pr_comment.py`: each verdict for someone else's pull request, sorted and unsorted; a PASS has no
        `PASS` in the heading; stale and not stale
  - [ ] Through the command: someone else's PASS with `--inline` has D6's heading and line and `verdict=PASS` in
        the marker; without `--inline` too; an author whose account is deleted is someone else; the operator's own
        pull request gets today's body
  - [ ] `test_import_boundaries.py` passes unchanged: the composer still imports only `PullRequestRecord`
- [ ] **3.3** `docs/PR-MARKERS.md`, section 4: a tool must not merge or approve on `verdict=PASS`; prose only,
      since a test allows one example of each marker

**Commit**: `feat: never let a posted review of someone else's PR read as approval`

## Task 4 — Start a background review from plain values (D1, D4)

- [ ] **4.1 The worker's arguments**
  - [ ] `BackgroundStart` gets a required field `arguments: Sequence[str]`, before `continue_command`, which has a
        default, and passes it to `start_worker`. `run_background.py` and `review_background.py` pass `sys.argv[1:]`;
        `run_background.py` now passes `continue_command` by keyword
  - [ ] `check_platform` takes what its message names, in place of the fixed `--background`; both callers pass
        `--background`
- [ ] **4.2 The function**
  - [ ] In `review_background.py`: `unused_review_id(review_type) -> str`, and
        `start_background_review(review_type, review_id, arguments) -> Attempt`, which makes the records directory
        and calls `BackgroundStart.new`. It prints nothing and does not exit; it can raise `StartFailure`
  - [ ] `start_review` keeps its checks and its printing and calls both
  - [ ] Effort: 2
- [ ] **4.3 Tests**
  - [ ] Mechanical: `tests/cli/background/test_start.py`. The other tests of `--background` pass unchanged
  - [ ] `test_start.py`: the worker gets the given arguments, not those of the process; a `SystemExit` while
        the worker starts leaves `new()` as it is
  - [ ] `tests/cli/test_review_background.py`: the function alone returns an `Attempt` and prints nothing

**Commit**: `refactor: start a background review from plain values`

- [ ] **4.4 The reviewed commit in the record**
  - [ ] `BackgroundReview.reviewed_sha: str | None = None`; the schema version stays, since an older record
        reads as before
  - [ ] `ReviewStart` and `review_start` take it as an optional keyword, `None` for the other review types.
        `review_pr` passes `resolved.record.head_sha`; `mark_started` writes it
- [ ] **4.5 Tests**
  - [ ] `tests/cli/test_review_background_pr.py`: the record has the head of the pull request while the review
        runs. A slice review has `None`. A record file without the key loads
  - [ ] `tests/docs/test_background_doc.py` passes unchanged

**Commit**: `feat: record the reviewed commit of a background PR review`

## Task 5 — The reviews directory and the two limits (D2, D5)

- [ ] **5.1** `review/reviews_dir.py`: the last two rules of `resolve_reviews_dir` become
      `external_reviews_dir(*, cwd, host, owner, repository) -> tuple[Path, ReviewsDirRule]`, and
      `resolve_reviews_dir` calls it
  - [ ] `tests/review/test_reviews_dir.py`: the existing tests pass unchanged; the function skips a project
        directory that exists, with and without the config key
- [ ] **5.2** `config/keys.py`: named constants and entries for `pr_watch.max_reviews_per_day` (int, 20) and
      `pr_watch.max_outside_reviews_per_day` (int, 5). `config/manager.py`: `check_non_negative_int(key, value)`,
      beside `check_positive_int`, which refuses 0
  - [ ] `tests/config/test_keys.py`: both are registered with their defaults and can be set and read back. The new
        check takes 0 and refuses -1 and `true`, naming the key
  - [ ] Effort: 1

**Commit**: `feat: add the settings of sq pr watch`

## Task 6 — The state file (D4, State Management)

- [ ] **6.1 `pr/watch_state.py`**
  - [ ] `AttemptOutcome(StrEnum)` with the seven outcomes. Two named sets say which outcomes hold a head and
        which count for the limits, as in D4's table
  - [ ] Pydantic `WatchAttempt` (`number`, `head_sha`, `started_at`, `review_id` or `None`, `outside`, `outcome`)
        and the file model with `schema_version` 1
  - [ ] `watch_state_path(host, owner, repository)`: lower case, with the suffix appended and not put in place of
        the part after a dot in the repository's name
  - [ ] `read_watch_state(path)` for `--dry-run`: no lock, writes nothing, an absent file is an empty state
  - [ ] `open_watch_state(path)`, a context manager: makes the directory, takes `lock_exclusive_nowait` on the
        `.flock` file beside it, then reads. The lock is dropped on every way out
  - [ ] Changes on the open state: add an attempt, change one, remove one, turn every `failed` into `released`,
        drop what D4 drops. Each writes a temporary file and replaces the old one; none writes when nothing changed
  - [ ] Typed errors, each with its kind (see Decided above): the lock is held; the file is unreadable, or has another
        schema version (the message has the path, the `mv` command with the path quoted, and what D4 says it does);
        the file cannot be written (the path)
  - [ ] Effort: 3
- [ ] **6.2 Tests** (new `tests/pr/test_watch_state.py`)
  - [ ] No file → empty, and the first attempt makes it. Every outcome survives a round trip
  - [ ] A write that dies before the replace leaves the earlier file, and the next open and write work
  - [ ] A second open is refused while the first holds the lock, and works after the holder's process is killed
        (a real subprocess)
  - [ ] Two spellings of one repository give one path; `my.repo` and `my.other` give two
  - [ ] Not JSON, a wrong shape and another schema version → the error with the path and `mv`; file unchanged
  - [ ] A read-only directory → the write error with the path
  - [ ] An old attempt not at an open head is dropped; an old one at an open head and a young one stay

**Commit**: `feat: keep what sq pr watch has tried`

## Task 7 — Which pull request is next (D3, D5)

- [ ] **7.1 `pr/watch_plan.py`**, pure: no host, no file, no clock of its own
  - [ ] `WatchFilters` (authors, labels, drafts) and `DailyLimits` (reviews, outside reviews)
  - [ ] `is_outside(pull_request, operator_login)` as D3 defines it
  - [ ] The state of each open pull request, as a typed value: due, draft, filtered by author, filtered by label,
        outside reviews are off, being reviewed (any `starting` or `running` attempt of that number), and held by an
        attempt at this head with its outcome
  - [ ] The due ones in D3's order: not from outside first, then the lowest number
  - [ ] The limits at a given time: whether a pull request may start, and else which limit holds it and when it is
        free. The total limit is named when it is reached, else the outside one. The time is when enough counted
        attempts are older than 24 hours for every limit that applies
  - [ ] Logins compare without letter case; labels too, as GitHub does
  - [ ] Effort: 3
- [ ] **7.2 Tests** (new `tests/pr/test_watch_plan.py`)
  - [ ] Each filter alone, both together (both must hold), and repeated values (any)
  - [ ] Each outcome of D4's table at the current head and at an older head: due or not
  - [ ] Outside: the operator, a member, a stranger, a deleted account. A member's comes before an outside one
        with a lower number
  - [ ] Counting: each outcome; an attempt 23 and 25 hours old; five outside used and a member's due → it starts
  - [ ] The time of the next start with the total limit, with the outside limit, and with both reached
  - [ ] An outside limit of 0; a released attempt at the head with 20 of 20 used is held

**Commit**: `feat: choose the next pull request to review`

## Task 8 — The marker, the lines and the loop

- [ ] **8.1 `pr/watch_summary.py`**
  - [ ] `read_own_summary(host, record, operator_login)`: the operator's comments from `find_marked_comments` with
        `marker_for(record)`, and in each the reviewed markers whose key is this pull request, without letter case.
        It answers whether a given head was reviewed, and gives the URL and the marker's verdict for a head
  - [ ] Tests (new `tests/pr/test_watch_summary.py`): the operator's marker; one from another login; one at
        another head; one from 0.26.0 without a verdict counts as reviewed; a summary without a marker does not;
        a key in other letter case does
- [ ] **8.2 `pr/watch_lines.py`**, pure: the text of every line under UI Specifications, the `--dry-run` lines and
      the held line of the outside limit
  - [ ] Tests (new `tests/pr/test_watch_lines.py`): one per line; the command to run by hand is quoted and repeats
        `--model` and `--judge-model` when given
- [ ] **8.3 One pass**
  - [ ] `pr/watch_outcome.py`, pure: a `Protocol` for the reviews (a new id, whether a record exists, start, wait).
        Starting raises a typed error with the `StartFailureKind` and message; it returns the log and the head, or no
        head when the record cannot be read. Waiting returns the word the wait ended with, the kind and message of the
        failure, the head, the log and the saved files
  - [ ] In the same module the two tables of D4, for the end of a wait and for a failed start
  - [ ] `pr/watch_pass.py` has the rest of 8.3
  - [ ] The clock, the sleep, the printing and the function that gives a `CodeHostError` its kind are passed in
  - [ ] A pass as under Data Flow: list, drop old attempts, take the next due pull request that no limit holds and
        whose comments have no marker, write `starting`, start, write `running` with the head from the record, wait,
        write the end, print, list again. Each number once per pass. Without a head from the record the attempt keeps
        its own, and the wait that follows ends as `unreadable` or `not_found`, which is `failed`
  - [ ] A marker that is found becomes an `already_reviewed` attempt. At the end of the pass the held ones are looked
        up and counted, and their line is printed only when it changed
  - [ ] A failed start takes its attempt out
  - [ ] After a review that is `posted`, one `read_own_summary`; when that fails, a WARNING and `posted` alone
  - [ ] Every failure logs one WARNING with the number, when there is one, and the kind
  - [ ] Effort: 4
- [ ] **8.4 Tests of a pass** (new `tests/pr/test_watch_pass.py`, with fakes in `tests/pr/watch_support.py`)
  - [ ] Three open, one reviewed at its head → exactly the other two; a push to one → one new review on the next pass
  - [ ] Every row of both tables → its outcome, one WARNING with the kind, and what comes next
  - [ ] These Test Cases: the head moves before the review; a review that is gone or pruned; a pull request merged
        meanwhile; documentation only; a review by hand read once over two passes; the judge fails for the first of two;
        a Block is posted; the summary cannot be read; `review_running`; the host does not answer; five outside used
  - [ ] An idle pass over 250 known pull requests lists once and reads no comments
  - [ ] The attempt is in the file before the start is called; a failed write starts no review

**Commit**: `feat: review the open pull requests in one pass`

- [ ] **8.5 `pr/watch_loop.py`: settling and the loop**
  - [ ] Settling: an attempt left `starting` without a record is taken out; any other left one is waited for and
        recorded as in 8.3, before the first pass. Then `--retry-failed`
  - [ ] Passes until told to end, with the sleep between them. The outcome says why it ended and gives the exit code
        of the LLD, for `--once` and for the loop
  - [ ] Two `provider_error` ends in a row end it with 1, also when they are in two passes. Kinds that waiting does not
        fix end it with 1
  - [ ] The review that is running can be read from outside, for the last line of D9
  - [ ] Effort: 3
- [ ] **8.6 Tests of the loop** (new `tests/pr/test_watch_loop.py`)
  - [ ] Settling each way: no record, still running, ended, orphaned, pruned. No second review is started and the
        settled one counts for the limits
  - [ ] Two `provider_error` ends → 1 and the third is not started; a `posted` between them → it goes on; one in
        each of two passes; a settled one and the next
  - [ ] `gh` signed out between passes → 1; a host that does not answer → the next pass after the interval
  - [ ] A limit holds over a new loop on the same file and with `--once`; `--retry-failed` with 20 of 20 used
  - [ ] The held line is printed once over three passes, and again when it changes
  - [ ] The state cannot be written → the typed error of 6.1 leaves the loop, and no further review starts
- [ ] **8.7** `tests/codehost/test_import_boundaries.py`: no `pr/watch_*` module imports `squadron.cli` or `typer`

**Commit**: `feat: watch the open pull requests at an interval`

## Task 9 — Background reviews for the watcher, and refused reviewers (D1, D2, D10)

- [ ] **9.1 `cli/commands/pr_watch_review.py`**
  - [ ] The one function that builds the command line: `review pr --post --inline --judge`, then `--model=`,
        `--judge-model=`, `--reviews-dir=` and `--cwd=` with their values, the first two only when given, then `--` and
        the URL
  - [ ] The reviews of 8.3's protocol: `unused_review_id` and `start_background_review` of Task 4; the head from the
        record. An `Attempt` with a `run_id` is started, `start_unconfirmed` included. An `Attempt` without one is a
        failed start: the worker's refusals, `review_running` among them, come back in `failure`, whose `kind` and
        `message` go into the typed error of 8.3. So do those of a `StartFailure` that is raised. The wait is
        `wait_for_run` on `BackgroundReviewStore` with a named limit of three hours
  - [ ] `check_watch_reviewer`: works out the reviewer as `review_pr` does with no other options
        (`code_review_model`, `caller_gave_rules`, `resolve_reviewer`) and the judge with `check_judge_options`. It
        refuses a recipe with `has_command`, and a profile of any of them whose `sandbox` is neither unset nor
        `read-only`, naming the profile. The texts are those of the LLD's walkthrough and D10
  - [ ] Effort: 3
- [ ] **9.2 Tests** (new `tests/cli/test_pr_watch_review.py`)
  - [ ] With and without `--model` and `--judge-model`: the line starts with `review pr`, holds no option outside the seven
        above, ends with `--` and the URL, and parses with `parse_example` of `tests/docs/doc_examples.py`. A model
        named `--post` stays a value
  - [ ] Each word a wait can end with, and each way a start can end, with a scripted `start_worker` and records from
        `tests/pipeline/review_record_support.py`: a receipt, `start_unconfirmed`, `review_running` returned in
        `failure`, a raised `StartFailure`, and a receipt whose record cannot be read, which has no head and whose wait
        ends as `unreadable`
  - [ ] `claude-code-review`, a recipe of another name with a command reviewer, and a profile with
        `workspace-write` for a single model, a recipe member and the judge → refused. `read-only` and the default pass
- Nothing uses this module until Task 10.

**Commit**: `feat: start the watcher's reviews in the background`

## Task 10 — The command

- [ ] **10.1 `cli/commands/pr_watch.py`**, registered on `pr_app` and imported in `cli/app.py` like `review_pr`
  - [ ] The options of the LLD's API Contracts. `--interval` defaults to a named 300 and must be at least a named 60.
        The limits come from the option, else the config; the first must be at least 1 (`check_positive_int`), the second
        at least 0 (`check_non_negative_int`), and a message names the option or the key. `--retry-failed` with
        `--dry-run` is refused
  - [ ] Order: options, platform (not for `--dry-run`), reviewer (D10), `resolve_locator(None, cwd)`, operator, state
        file, settle, passes. Every refusal is exit 1 on stderr: of an option, the platform or the
        reviewer through `refuse()`; a code host error through `render_code_host_error`, inside `code_host_logging`
  - [ ] An error of the state file, at the start or later, and a code host error before the first pass also log one
        WARNING with their kind: the one of 6.1, or that of `code_host_kind`
  - [ ] The first two lines name the repository, the operator, the interval or that it is one pass, the limits, the
        reviews directory and its rule. `--reviews-dir` is made absolute
  - [ ] One handler for `SIGINT` and `SIGTERM` raises `SystemExit(0)`. It is set after the option checks and the former
        ones are put back at the end. The last line is D9's
  - [ ] `--dry-run`: one listing, `read_watch_state`, one line for each open pull request, no lock and no write. It
        reads the comments of a due one, so that it says `already reviewed at …`
  - [ ] Effort: 3
- [ ] **10.2 The slash command**, since `test_command_surface.py` compares it with the options
  - [ ] `commands/sq/pr.md` and `commands/agents/sq-pr/SKILL.md`: `watch` in the subcommands, the usage and a section
        `## Subcommand: watch` with every option. An agent uses it only with `--once` or `--dry-run`. Their first line
        and description keep the capability sentence, which a test holds
  - [ ] An entry for `pr watch` in both lists of `test_command_surface.py`
- [ ] **10.3 Tests** (new `tests/cli/test_pr_watch.py`, with a scripted host and fake reviews)
  - [ ] Each refusal: interval, both limits by option and by config, `--retry-failed --dry-run`, platform, several host
        remotes, `gh` signed out, a second watcher, a bad state file. The refusals of options and D10 make no host call
  - [ ] `gh` signed out, a second watcher, a bad state file and one that cannot be written → one WARNING each with the
        kind, and the state file's path on stderr for the last two
  - [ ] `--dry-run`: every reason under 7.1, `being reviewed` while an attempt runs, no lock, no file made or changed
  - [ ] `--once`: exit 0 for a FAIL that was posted, for nothing due, for held and for `nothing to review`; exit 1 for
        a failed review and for a start refused with `review_running`
  - [ ] A signal while it sleeps and while it waits for a review → 0 and the right last line; the former handlers
        are back
  - [ ] The default reviews directory is outside the checkout also when the project has one

**Commit**: `feat: add sq pr watch`

## Task 11 — Through the real worker

- [ ] **11.1 The stand-in host**
  - [ ] `stand_in_gh.py` answers the listing, told from the other queries by `pullRequests(states:OPEN`, and
        `Call.LIST` in `code_host.py`. The listed node comes from `pull_request.json` with the added fields
  - [ ] Its `comments` answer has the summary that was posted or updated last, by `me`
  - [ ] The existing tests that use it still pass; a changed write order in one is noted here
- [ ] **11.2 Tests** (new `tests/cli/test_pr_watch_processes.py`, real processes, stub model)
  - [ ] `--once` posts the review with D6's line, saves it outside the project (`git status --porcelain` is empty) and
        exits 0. A second run starts no review. With the state file deleted it finds the marker and starts none
  - [ ] `SIGTERM` and `SIGINT` while the model answers → 0 and the last line; the review then completes and leaves no
        scratch worktree; the next `--once` settles it as `posted` and starts none
  - [ ] A signal during a start (a stand-in worker that says nothing) → 0 and no worker is left; the next run takes the
        attempt out
  - [ ] The watcher killed with `SIGKILL` right after the receipt → the next one finds the review by its id
  - [ ] The provider fails → exit 1, and the line has `provider_error`, the log and the command to run by hand

**Commit**: `test: run sq pr watch through real processes`

## Task 12 — The example workflow (D8)

- [ ] **12.1** `docs/examples/review-pull-requests.yml` with every part of D8's table. `actions/checkout` and
      `astral-sh/setup-uv` at the versions CI uses; `fetch-depth: 0`, since the merge base needs the history. The header
      names the two secrets and how to make the token, and says what D8 wants said: green is no approval, who can reach
      the secret, and that forks need `sq pr watch`
- [ ] **12.2 Tests** (new `tests/docs/test_review_workflow_example.py`), reading the parsed YAML
  - [ ] The trigger is `pull_request` and nothing else; YAML reads the key `on` as a boolean
  - [ ] The three conditions of the `if`; the base sha as `ref`; `contents: read` and no other permission; both secrets
        on the review step and nowhere else; the concurrency group and that it cancels
  - [ ] The `sq` command parses with `parse_example`, and no other `run` step uses anything from the pull request
  - [ ] The version it installs is at least 0.26.9

**Commit**: `docs: add an example workflow that reviews pull requests`

## Task 13 — Documentation

- [ ] `docs/COMMANDS.md`: a section `### pr watch` (options, what is due, the order, the limits, failures and
      `--retry-failed`, stopping, the state file, where reviews are saved and how they are named, exit codes, one watcher
      for each repository, cron with `--once`, systemd with `KillMode=process`, the example workflow); the two config keys;
      under `review pr` the wording of D6 and the submodules of D7
- [ ] `README.md`: `sq pr watch` in the pull request examples, one sentence on it, and a link to the workflow
- [ ] `docs/AGENT-OVERVIEW.md`: `sq pr watch --once` where pull requests are described. The page stays within 1,260
      words, so shorten elsewhere on it; the limit in the test stays
- [ ] `CHANGELOG.md`, Unreleased: the command, the wording of D6, the submodules of D7, the example workflow
- [ ] `tests/docs`, `tests/review/test_pr_markers_doc.py`, `tests/cli/test_command_surface.py` and
      `tests/cli/test_install_commands.py` pass

**Commit**: `docs: describe sq pr watch`

## Task 14 — Live run

- [ ] **14.1 Three scratch pull requests** in `ecorkran/review-agent-scratch`
  - [ ] First look for leftovers of a stopped run: open pull requests from branches `watch-388-*`, and
        `~/.config/squadron/pr-watch/github.com/ecorkran/review-agent-scratch.json`. Continue with them if they are there
  - [ ] In a clone outside this checkout, branches `watch-388-a`, `-b` and `-c`, each with one small function that has a
        bug; push them and open the pull requests
- [ ] **14.2 Walk the LLD's steps 1 to 6** from the clone, with this build: `uv run --project <this checkout> sq …`
  - [ ] Each step comes out as the LLD says. The LLD's walkthrough gets the real commands and output
  - A step that fails because of this slice's code is a bug of this slice: fix it with a test and walk that step again.
    Verdicts, ids and counts vary and are no failure. The operator is the author here, so D6's line is not shown; Tasks 3
    and 11 test it
- [ ] **14.3 Clean up**: the pull requests closed, their branches deleted on the host, the clone, the state file and the
      saved reviews of the scratch repository removed, and `git worktree list` shows no scratch worktree
  - Task 15 opens a pull request of its own.

**Commit**: `docs: record the live run of sq pr watch`

## Task 15 — Live run of the example workflow

Needs the Actions secrets `SQUADRON_GH_TOKEN` and `ANTHROPIC_API_KEY` in `ecorkran/review-agent-scratch`. Neither was
there on 20261227. An agent cannot make either: a `BLOCKED:` reason, credentials it does not have. Check with
`gh secret list -R ecorkran/review-agent-scratch`. While one is missing, write `BLOCKED:` under this task with what is
missing, leave the boxes open and go on with Task 16.

- [ ] A branch `watch-388-workflow` in the scratch repository has the example, unchanged, as
      `.github/workflows/review-pull-requests.yml`, and a small function with a bug. Its `main` is not touched: a
      `pull_request` run takes the workflow from the pull request's own merge commit
- [ ] The LLD's step 7: the pull request from that branch gets one summary by the operator's login; a second
      push updates it and repeats no thread; the check is red when a finding blocks. The run's URL is noted here and in the
      LLD
- [ ] The LLD's step 8: the pull request closed and the branch deleted, and the workflow file with it

**Commit**: `docs: record the live run of the example workflow`

## Task 16 — Final check

- [ ] The full suite passes with `scripts/test-parallel`; `ruff format --check`, `ruff check` and `pyright` are clean
- [ ] Every line of the LLD's Test Cases has a test; a case without one gets it now
- [ ] The LLD's success criteria are checked off where a task above verified them. The one on the example workflow stays
      open while Task 15 is blocked
- [ ] `DEVLOG.md` has an entry with what was delivered and what the live run showed

**Commit**: `docs: close out slice 388 implementation`
