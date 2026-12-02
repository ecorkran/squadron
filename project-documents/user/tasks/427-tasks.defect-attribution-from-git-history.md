---
docType: tasks
slice: defect-attribution-from-git-history
project: squadron
lld: user/slices/427-slice.defect-attribution-from-git-history.md
dependencies: []
projectState: Slice 427 design complete (20261201). The pipeline commit action writes
  Co-Authored-By trailers from 1fd354c2; squadron 0.24.49 released. `sq stats` has
  run, reviews, runs, slice, slices and producers. stats/git_history.py is the only
  stats/ module that runs git. main is the target (no integration branch).
dateCreated: 20261201
dateUpdated: 20261202
status: not_started
turns: 41
promptTokens: 2388432
cachedTokens: 2286243
cacheWriteTokens: 102131
completionTokens: 40576
durationSeconds: 404.3
costUsd: 2.086395
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 2.0863946
    completionTokens: 40576
---

## Context Summary

- Working on slice 427, defect attribution from git history: a new read-only command `sq stats defects [PATHS]... [--window-days N] [--json]`.
- For every fix commit it finds the old-side lines the fix changed, blames them at the fix's first parent, and charges each line to the writer named by the blamed commit's `Co-Authored-By` trailer. Per writer it reports commits, lines written, lines fixed, lines fixed within a window, a windowed rate per 1,000 lines, and lines too recent. No model call, no network, no writes to the repositories read.
- The design's decisions D1–D7 are the spec; tasks cite them rather than repeat them. API contract, table layout and JSON keys: design "Implementation Details". Signatures in the design's component table match these tasks.
- Details settled during breakdown and review, now in the design: `check()` returns `HEAD`'s author date and the command passes it to `attribute`, so each repository is guarded once; the git options pin hunk and rename settings, no color, no signature lines, and clear the blame ignore file with `--ignore-revs-file=`; a writer's commits and matured commits count only commits with counted lines; a project with no fix commit adds nothing to the pooled rate or floor; the core reports the fix count through a callback for the stderr progress line.
- New modules (all under `src/squadron/`): `stats/defect_rules.py`, `stats/defect_git.py`, `stats/defect_attribution.py`, `stats/defect_report.py`, `cli/stats_defect_views.py`. Changed: `stats/git_history.py` (three edits, no behavior change), `cli/commands/stats.py`, `tests/stats/repo_support.py`, README, CHANGELOG, `commands/sq/stats.md`, `commands/agents/sq-stats/SKILL.md`.
- Existing pieces reused: `review/git_utils.run_git` and `find_git_root`; `GitRunner` and `GitHistoryError` from `stats/git_history.py`; `stats/json_support.to_json_dict` (serializes `datetime`, not `date`, so report dates are aware `datetime` values); `_fail` and `_min_evidence_n` in `cli/commands/stats.py`; `Column`, `render_rows`, `available_width` from `cli/columns.py`; `StatsRepo` and `CountingRunner` from `tests/stats/repo_support.py`. Tests run under the hermetic git config from `tests/conftest.py` (`GIT_CONFIG_GLOBAL`, pinned TZ `Asia/Kolkata`).
- Existing tests: mechanical updates (a moved or renamed name, a changed signature, a pinned set, count or text) are made in the task that makes the change. No design decision here reverses an existing behavior, so no existing test changes what it asserts; if one seems to need to, note it under the task with the reason. `tests/stats/test_git_history.py` (including `test_load_makes_exactly_two_git_calls`) and `tests/cli/test_stats*.py` are examples of tests that must pass unchanged.
- Branch: `427-slice.defect-attribution-from-git-history`, from `main`. Phase 6 ends at a local commit on that branch.
- Before every commit: `ruff format`, `ruff check`, `pyright` (zero errors), and the tests for the touched area. Keep files to ~300 lines and functions to ~50.
- Next: slice 428 (controlled comparison), which tests leads from this report.

## Tasks

### Task 1: Share git_history's checked call and separators (effort 1)

- [ ] **Make two of the three D7 edits to `stats/git_history.py`, with no behavior change** (the docstring edit is in Task 3, with the module it names)
  - [ ] Rename `_HEADER_START` and `_FIELD_SEP` to `HEADER_START` and `FIELD_SEP`, updating every use in the module (`_LOG_ARGS` and `_parse_log`). No other module or test uses the old names (checked when writing these tasks; re-check with a grep).
  - [ ] Move the body of `GitHistory._git` into a module function `checked_git(run: GitRunner, root: Path, args: list[str]) -> str` that raises `GitHistoryError` with the same messages as today (`could not run ... see the preceding warning` when `run` returns `None`; `failed in <root>: <stderr>` on a non-zero exit). `GitHistory._git` becomes a one-line call to it.
  - [ ] Success: `tests/stats/test_git_history.py` and `tests/cli/test_stats_effort.py` pass unchanged.

**Commit**: `refactor: share git_history's checked git call and separators`

### Task 2: Defect rules (effort 2)

- [ ] **Create `stats/defect_rules.py`: the pure rules D1, D2, D3 and the window default**
  - [ ] Module docstring: pure rules for slice 427, no git and no I/O.
  - [ ] Constants, each defined once and referenced everywhere else:
    - [ ] The fix words (`fix`, `fixes`, `fixed`, `bugfix`, `hotfix`) and one compiled, case-insensitive pattern for D2: a fix word as a whole word at the start of the subject, followed by the conventional tail (optional `(scope)`, optional `!`, then `:`), or whitespace, or the end of the subject.
    - [ ] `COUNTED_EXTENSIONS`: the D3 extension set, exactly as listed in D3.
    - [ ] The D3 test-directory segments (`test`, `tests`, `__tests__`, `spec`, `e2e`) and test-file name patterns (`test_*`, `*_test.*`, `*.test.*`, `*.spec.*`, `conftest.py`).
    - [ ] `NO_TRAILER = "(no trailer)"`, the writer label for a commit with no trailer value (D1).
    - [ ] `WRITER_JOINER = " + "` for a commit with several distinct labels (design Test Cases).
    - [ ] `DEFAULT_WINDOW_DAYS = 30` (D5).
  - [ ] `is_fix_subject(subject: str) -> bool` (D2).
  - [ ] `counts_path(path: str) -> bool` (D3): extension in the set (compare lower-cased) and not a test path. Paths are repository-relative with `/` separators, as git prints them.
  - [ ] `writer_label(values: Sequence[str]) -> str` (D1): for each trailer value, drop the `<e-mail>` part and then any trailing parenthetical, lower-case, turn every run of characters other than letters and digits into one `-`, and strip leading and trailing `-`. No values gives `NO_TRAILER`. Several values give their distinct labels, sorted, joined by `WRITER_JOINER`. There is no list of known model names.
  - [ ] Success: the module imports nothing from git, subprocess or the filesystem; pyright clean.

- [ ] **Test the rules: `tests/stats/test_defect_rules.py`**
  - [ ] Parametrized `is_fix_subject`. Real subjects from the surveyed repositories (captured with `git log` when writing these tasks), true: `fix: accept a PR base that advanced past the host-reported sha` (squadron), `Fix checkbox label click in Electron` (context-forge), `bugfix: rename art-of-programming.md -> sample-quote.md` (manta-templates), `fix(test): convert CommonJS require() to ES6 imports in test files` (manta-templates-pro); false: `Prefix CVA options to avoid complexities from name-conflicts and Omit<>` (manta-templates). Synthetic forms from the design's Test Cases, which no surveyed repository has: true for `fix!: x`, `fix(cli)!: x`, `Hotfix: y`, `Fixed`; false for `fixture: add data`, `fixup! feat: y`, `feat: fix later`, `Fixing`, an empty subject.
  - [ ] Parametrized `counts_path`: true for `src/squadron/cli/app.py`, `web/App.tsx`, `lib/x.SQL`; false for `tests/stats/test_a.py`, `src/app_test.go`, `ui/button.test.tsx`, `ui/button.spec.ts`, `pkg/__tests__/a.js`, `e2e/flow.ts`, `conftest.py`, `README.md`, `data/x.json`, `pyproject.toml`, `uv.lock`, `notebook.ipynb`, `site/style.css`.
  - [ ] Parametrized `writer_label`, with trailer values from squadron's history: `Claude Opus 4.6 (1M context) <noreply@anthropic.com>` and `Claude Opus 4.6 <noreply@anthropic.com>` both give `claude-opus-4-6`; `Claude Sonnet 5.5 <noreply@anthropic.com>` and `claude-sonnet-5-5 (high)` both give `claude-sonnet-5-5`; a dated model id keeps its suffix as its own label; no values gives `(no trailer)`; two different names give one label, sorted and joined by ` + `; the same writer twice gives one name, not a joined pair.
  - [ ] Success: tests pass; ruff and pyright clean.

### Task 3: DefectGit guard and commit pass (effort 3)

- [ ] **Create `stats/defect_git.py` with the data types, the git options, `check()` and `commits()`**
  - [ ] `DefectGit(repo_root: Path, run: GitRunner = run_git)`, the same constructor injection as `GitHistory`. Every call goes through `git_history.checked_git`, so every failure is a `GitHistoryError` naming the command and directory (D7). Calls pass only `cwd=` to the runner, so `CountingRunner` works as the runner.
  - [ ] D7 option constants, defined once: the `-c` pairs placed before every subcommand (`diff.algorithm=myers`, `diff.indentHeuristic=true`, `diff.interHunkContext=0`, `diff.renameLimit=` one named constant, `color.ui=never`, `log.showSignature=false`, `core.quotepath=off`), plus `--no-ext-diff --no-textconv --no-color` on every `log` and `diff` call and `--no-textconv --ignore-revs-file=` (empty value) on every `blame`. Checked with git 2.50 when writing these tasks: a repository's `color.diff=always` outranks `-c color.ui=never`, so `--no-color` is needed too; and `-c blame.ignoreRevsFile=` does not clear a repository's ignore file, while `--ignore-revs-file=` does.
  - [ ] Frozen dataclasses, parsed data only (no rules applied): `FileAdd(path, lines)`; `LoggedCommit(sha, parents, authored_at, subject, trailers: tuple[str, ...], adds: tuple[FileAdd, ...])`. Do not reuse the name `CommitRecord` (taken in `review/git_utils.py`).
  - [ ] `check() -> datetime` (design Data Flow step 1): `rev-parse --is-shallow-repository` (output `true` raises `GitHistoryError` saying the repository is a shallow clone and naming the path), `rev-parse --verify HEAD` (a repository with no commit raises), then `log -1 --format=%aI HEAD`, returning `HEAD`'s aware author datetime.
  - [ ] `commits() -> list[LoggedCommit]` (Data Flow step 2): one `log HEAD --no-merges --root --numstat -M -z` with a format of `HEADER_START`, then sha, parents, `%aI`, subject and `%(trailers:key=Co-Authored-By,valueonly,separator=...)`, fields split by `FIELD_SEP`. Trailer values use one more separator constant defined in this module. Newest first, as git prints.
  - [ ] Numstat parsing under `-z`: a plain entry is `added<TAB>deleted<TAB>path` then NUL; a rename is `added<TAB>deleted<TAB>` then NUL, old path, NUL, new path, NUL, and its added lines go under the new path. Binary (`-`) counts add 0 lines. With `-z` git ends the formatted header with NUL and a newline before the numstat entries; accept both. Split records on `HEADER_START`, not on line breaks.
  - [ ] A header with the wrong field count, a numstat entry that is truncated or whose counts are neither digits nor `-`, or an unparseable date raises `GitHistoryError`. Nothing is skipped (D7).
  - [ ] `stats/git_history.py` module docstring (the third D7 edit): drop "The only `stats/` module that runs git"; say that `stats/defect_git.py` also runs git, through the same checked call.
  - [ ] Success: pyright clean.

- [ ] **Let `StatsRepo.commit` take bytes (`tests/stats/repo_support.py`)**
  - [ ] `files: Mapping[str, str | bytes | None]`: bytes are written with `write_bytes`, strings as today. Docstring notes bytes are for binary files. The binary-file test below is its first use.
  - [ ] Success: existing stats tests pass unchanged; pyright clean.

- [ ] **Test the guard and the commit pass: `tests/stats/test_defect_git.py`**
  - [ ] Build real repositories in `tmp_path` with `StatsRepo`; a trailer goes into the `subject` argument as a multi-line message.
  - [ ] Guard: an ordinary repository returns `HEAD`'s author date; when `HEAD` is a merge (`StatsRepo.merge`), the date is the merge's, not its parents'. A shallow clone (`git clone --depth 1 file://<repo>`) raises naming the path. A repository with no commit raises.
  - [ ] Commit pass: sha, parents, author date, subject and per-file adds are read; a root commit is present (`--root`); merge commits are absent.
  - [ ] Trailers: one value; two different values on one commit; a trailer written `Co-authored-by:` in lower case read the same as `Co-Authored-By:`; a commit with no trailer has an empty tuple.
  - [ ] A pure rename has no adds. A file renamed and edited in one commit has its added lines under the new path.
  - [ ] A binary file (bytes content with NUL bytes) adds 0 lines.
  - [ ] File names with a space, a tab and non-ASCII characters are read exactly.
  - [ ] Parser errors: take the stdout of a real run captured inside the test, truncate it or corrupt one numstat entry, feed it to `DefectGit` through a fake runner returning that `CompletedProcess`, and assert `GitHistoryError`. A runner returning `None` raises with the command named.
  - [ ] Success: tests pass; ruff and pyright clean.

### Task 4: DefectGit fix changes and blame (effort 3)

- [ ] **Add `fix_changes(fix)` and `blame(...)` to `stats/defect_git.py`**
  - [ ] Frozen dataclasses: `LineRange(start, count)` (old-side lines); `ChangedFile(old_path, ranges: tuple[LineRange, ...], whole_file: bool)`. `whole_file` is true only for a deleted file (Data Flow step 3); its `ranges` is empty.
  - [ ] `fix_changes(fix: LoggedCommit) -> list[ChangedFile]`, for a fix with a parent (the caller skips a parentless fix). One `diff --raw -z --no-abbrev -M <first parent> <fix>`: each entry gives status, old and new blob ids, and the old path (a rename `R<score>` also gives the new path). Drop added files and files whose old path fails `defect_rules.counts_path` before any further git call. Status `M`, `T` and `R`: one `diff -U0 <old blob> <new blob>`, whose `@@` lines give the old-side ranges; a range with count 0 is a pure insertion and is dropped, and a file left with no range is dropped. Status `D`: `whole_file=True`. Any other status raises `GitHistoryError`.
  - [ ] `@@` parsing reads only the hunk headers, never a path from patch text, and accepts both forms (`@@ -12 +12,2 @@` means count 1; `@@ -12,3 +12,0 @@`). Text after the closing `@@` (git's function context, such as `@@ -2 +2 @@ def run`) is ignored.
  - [ ] `blame(parent: str, changed: ChangedFile) -> list[str]`: one `blame --line-porcelain` at `parent` with one `-L start,+count` per range (none when `whole_file`), then `-- <old path>`. No `-M`, `-C` or `-w` (D4). Returns one sha per blamed line, read from each record's header line (a 40- or 64-hex object id followed by line numbers). Each record must end with its tab-prefixed content line; a truncated record or a header line of unknown form raises `GitHistoryError`.
  - [ ] Success: `defect_git.py` within ~300 lines; if it would exceed that, move the pure parsers to `stats/defect_git_parse.py` and note the split under this task.

- [ ] **Test fix changes and blame (append to `tests/stats/test_defect_git.py`, or a second file if it passes ~300 lines)**
  - [ ] A modified file gives its old-side ranges; a fix that only adds lines gives no `ChangedFile`.
  - [ ] A deleted counted file gives `whole_file=True`, and its blame returns one sha per line of the file.
  - [ ] An added file, and changes to only test, Markdown or JSON files, give no `ChangedFile`.
  - [ ] A file renamed and edited by the fix is reported under its old path, with the old path's ranges.
  - [ ] Both `@@` forms, taken from real `git diff -U0` output captured in the test (a one-line change, and a pure deletion with `+n,0`).
  - [ ] Blame charges each line to the commit that wrote it, across a whole-file rename made before the fix.
  - [ ] A file name with a space, a tab and non-ASCII characters is diffed and blamed correctly.
  - [ ] Parser errors, using real captured output made truncated or of unknown form: a raw entry with an unknown status, a truncated raw entry, an unreadable `@@` line, a truncated blame record. Each raises `GitHistoryError`.
  - [ ] Config independence: a repository whose own config sets `diff.noprefix=true`, `diff.algorithm=histogram`, `diff.indentHeuristic=false`, `diff.interHunkContext=10`, `diff.renameLimit=1`, `color.ui=always`, `color.diff=always` and `blame.ignoreRevsFile` (pointing at a file listing the commit that wrote the fixed lines) gives the same ranges, renames and blamed shas as the same history without that config. Include two changed lines a few lines apart in one fix, so interhunk context would fuse their hunks.
  - [ ] Success: tests pass; ruff and pyright clean.

**Commit**: `feat: add defect rules and the DefectGit reader`

### Task 5: Attribution core (effort 3)

- [ ] **Create `stats/defect_attribution.py`**
  - [ ] `DefectSource` Protocol with `DefectGit`'s three reading methods and their signatures (`commits`, `fix_changes`, `blame`). The guard (`check`) is the command's, run once per repository (Task 8).
  - [ ] Frozen result types: `WriterTally(writer, commits, lines_written, lines_fixed, lines_fixed_in_window, lines_too_recent, matured_commits)`; `ProjectAttribution(head_date, newest_trailer_date, commits, fix_commits, fixes_nothing_to_blame, unattributed_lines, date_disordered_lines, writers: tuple[WriterTally, ...])`. Dates are aware `datetime` values; `newest_trailer_date` is `None` when no commit has a trailer.
  - [ ] `attribute(source: DefectSource, head_date: datetime, window_days: int, report_fix_count: Callable[[int], None]) -> ProjectAttribution`:
    - [ ] Cutoff = `head_date - window_days days`. A commit is matured when its author date is at or before the cutoff (D5).
    - [ ] `source.commits()`; project `commits` counts every commit. Per commit, writer = `writer_label(trailers)`, lines written = sum of adds whose path passes `counts_path`. Only a commit with at least one counted line adds to its writer's `commits` and, when matured, `matured_commits` (D5); a non-matured commit's lines add to `lines_too_recent`. A writer appears when it has such a commit or a fixed line.
    - [ ] Fix commits = `is_fix_subject(subject)`. Call `report_fix_count(len(fixes))` once, before any blame.
    - [ ] Per fix: no parent, or no `ChangedFile` left, adds 1 to `fixes_nothing_to_blame`. Otherwise blame each `ChangedFile` at the first parent.
    - [ ] Per blamed sha: a sha not in the commit pass (a merge, for example) adds 1 to `unattributed_lines`. Otherwise charge one line fixed to that commit's writer. Lag = fix author date minus the writing commit's author date. Negative lag: adds 1 to `date_disordered_lines` and stays out of the windowed count. Lag at most `window_days` days (inclusive) and the writing commit matured: adds 1 to `lines_fixed_in_window`.
    - [ ] `newest_trailer_date` = the latest author date among commits with at least one trailer value.
  - [ ] Writers are returned in a fixed order (by label); display order is the report's job.
  - [ ] Success: no git call outside `source`; within ~300 lines; pyright clean.

- [ ] **Test attribution: `tests/stats/test_defect_attribution.py`**
  - [ ] Fake-source tests (a small class implementing `DefectSource` over parsed data): a sha the pass did not return counts as unattributed; a fix dated before the line's commit counts in Fixed, not in the windowed count, and adds 1 to dates out of order; a fix exactly `window_days` days after the line was written is inside the window; a writer with no matured commits has all its lines in too recent; a writer with five matured documents-only commits and one matured code commit has `commits` 1 and `matured_commits` 1, while the project's `commits` counts all six; `report_fix_count` is called once with the fix count before the first `blame` call.
  - [ ] Real-repository tests (`StatsRepo` with `DefectGit`; take `head_date` from `DefectGit.check()`), one per design Test Case: a fix that only adds lines (nothing to blame +1, no line charged); a fix that deletes a counted file (every line charged to its writers); a fix changing a line an earlier fix wrote (charged to the earlier fix's writer); a root commit that is a fix (no diff runs for it, nothing to blame, its lines count as written); a fix touching only tests, documents or JSON (nothing to blame); a file renamed with no content change and then fixed (charged to the original writer; the rename commit has 0 lines written); a commit with two different co-author trailers, later fixed (its lines and the fixed lines count once, under the one ` + `-joined writer, not split); trailers `Claude Sonnet 5.5 <...>` and `claude-sonnet-5-5` on two commits (one writer); a repository whose newest commits have no trailer (`newest_trailer_date` is the last one that does) and one with no trailer at all (`None`).
  - [ ] A blamed line from a merge commit (unattributed). A clean merge owns no lines, so build a conflict: two branches change the same counted line; run `git merge` through `StatsRepo.git` inside `pytest.raises(subprocess.CalledProcessError)` (it uses `check=True`); write a resolution line that neither side had; `git add` the file and `git commit` it with a date through `StatsRepo.git`; then a fix changes that line.
  - [ ] The walkthrough repository from the design's Verification Walkthrough step 1, built with `StatsRepo` and those dates and messages: with `window_days=30`, `claude-sonnet-5-5` has 1 commit, 10 written, 2 fixed, 0 in window, 0 too recent, 1 matured; `claude-opus-5-5` has 1, 5, 1, 0, 0, 1; `(no trailer)` has 1, 3, 0, 0, 3, 0. With `window_days=60` nothing is matured and every written line is too recent; written and fixed are unchanged.
  - [ ] Git-only: with `CountingRunner` as the runner for `check()` and `attribute`, every recorded call, after skipping the `-c key=value` pairs, has a subcommand in {`rev-parse`, `log`, `diff`, `blame`}.
  - [ ] Success: tests pass; ruff and pyright clean.

### Task 6: Report, rates, floor and pooling (effort 2)

- [ ] **Create `stats/defect_report.py`**
  - [ ] Frozen dataclasses whose field names are the design's JSON keys: `WriterRow` (`writer`, `commits`, `lines_written`, `lines_fixed`, `lines_fixed_in_window`, `lines_too_recent`, `matured_commits`, `windowed_rate_per_1k: float | None`, `below_floor: bool`); `ProjectReport` (`name`, `path`, `head_date`, `newest_trailer_date`, `commits`, `fix_commits`, `fixes_nothing_to_blame`, `unattributed_lines`, `date_disordered_lines`, `writers`); `PooledReport` (`writers`); `DefectReport` (`window_days`, `min_evidence_n`, `caveats`, `projects`, `pooled`) with `to_json_dict()` through `json_support.to_json_dict`.
  - [ ] `CAVEATS`: a tuple of the note sentences in the design's table output, the same strings the view prints.
  - [ ] `NamedAttribution(name, path, attribution)` and `build_report(projects: Sequence[NamedAttribution], window_days: int, min_evidence_n: int) -> DefectReport`.
  - [ ] Rate (D5): matured lines written = `lines_written - lines_too_recent`. `windowed_rate_per_1k` = `lines_fixed_in_window / matured lines * 1000`, or `None` when matured lines is 0 or the project has no fix commit. `below_floor` = `matured_commits < min_evidence_n`; the rate is kept when below floor.
  - [ ] Pooled (D2, D5): per writer label, the count columns (`commits`, `lines_written`, `lines_fixed`, `lines_fixed_in_window`, `lines_too_recent`) sum over every project. The rate and floor are computed by `build_report` from the `ProjectAttribution` values of projects with at least one fix commit, not from the pooled row: numerator = sum of `lines_fixed_in_window`, denominator = sum of `lines_written - lines_too_recent`, and the row's `matured_commits` = sum of `matured_commits`, each over those projects only. When no project has a fix commit, every pooled rate is `None`.
  - [ ] Rows ordered by `lines_written`, largest first, then by label; never by rate.
  - [ ] Success: within ~300 lines; pyright clean.

- [ ] **Test the report: `tests/stats/test_defect_report.py`**
  - [ ] Rate arithmetic on hand-built `ProjectAttribution` values; a writer with no matured commits has rate `None`; a writer with matured lines and fewer matured commits than the floor has its rate present and `below_floor` true.
  - [ ] A project with no fix commit: every rate `None`, `null` in `to_json_dict()`.
  - [ ] Pooling: count columns are sums over all projects; with one fix project and one no-fix project, the pooled rate equals the fix project's numerator over its matured lines, and `matured_commits` is the fix project's alone.
  - [ ] Ordering by lines written; `caveats` equal `CAVEATS`; `to_json_dict()` has exactly the design's keys at report, project, pooled and writer level, with dates as ISO strings.
  - [ ] Success: tests pass; ruff and pyright clean.

**Commit**: `feat: add defect attribution core and report`

### Task 7: Table view (effort 2)

- [ ] **Create `cli/stats_defect_views.py`**
  - [ ] `render_defects_report(report: DefectReport, console: Console)`, built like `cli/stats_producer_views.py` (`Column`, `render_rows`, `available_width`).
  - [ ] Per project, the design's header lines: `<name> — <n> commits, <n> fix commits (<n> with nothing to blame), window <H> days to <HEAD date>`; when `fix_commits` is 0 the fix part reads `no fix commits`. Then `Newest commit with a trailer: <date>` or `none`. Dates print as `YYYY-MM-DD`.
  - [ ] Columns as in the design (`Writer`, `Commits`, `Written`, `Fixed`, `Fixed ≤<H>d`, `Per 1k ≤<H>d`, `Too recent`); only `Writer` shrinks. The rate cell is `n/a` when the rate is `None`, else `below floor` when `below_floor`, else the rate to one decimal. Each value (`n/a`, `below floor`) is a named constant; reuse `BELOW_FLOOR` from `stats_producer_views` rather than defining it again.
  - [ ] Under each project table: `Unattributed lines: <n>   Lines with dates out of order: <n>`. Then an `All projects` table from `pooled`, only when there are two or more projects. The caveat lines print once, after the last table.
  - [ ] Success: within ~300 lines; pyright clean.

- [ ] **Test the view: `tests/cli/test_stats_defect_views.py`, on hand-built `DefectReport` values (no repository)**
  - [ ] Header with the window and `HEAD` date; `no fix commits` when `fix_commits` is 0; `none` when `newest_trailer_date` is `None`.
  - [ ] Rate cells: `n/a`, `below floor`, and a one-decimal rate.
  - [ ] No `All projects` table for one project, one for two; the caveats printed once.
  - [ ] Success: tests pass; ruff and pyright clean.

### Task 8: `sq stats defects` command (effort 2)

- [ ] **Add the `defects` command to `cli/commands/stats.py`**
  - [ ] Signature: positional `paths` (zero or more `Path`; none means the current directory), `--window-days` (`int`, default `defect_rules.DEFAULT_WINDOW_DAYS`, Typer `min=1`), `--json`.
  - [ ] Resolve every path with `find_git_root`; a path with no root fails through `_fail`, naming the path. Drop duplicate roots, keeping first-seen order (D6). The project name is the root's directory name.
  - [ ] Build `DefectGit(root, run=run_git)` per root, passing `run_git` explicitly as `_loaded_history` does, so a test can patch `squadron.cli.commands.stats.run_git`. Call `check()` on every root before reading any (D7) and keep each returned `HEAD` date. Then per root, `attribute(git, head_date, window_days, ...)` with a callback that writes `reading <name>: <n> fix commits` to stderr. A `GitHistoryError` anywhere maps to exit 1 through `_fail`; nothing is written to stdout before every repository is read.
  - [ ] Floor: `_min_evidence_n(Path.cwd())`, read once. Then `build_report`, and JSON (`json.dumps(report.to_json_dict(), indent=2)`) or the table.
  - [ ] Keep the command function within ~50 lines; put path resolution and the guard loop in small helpers. Update the module docstring if it no longer describes the module.
  - [ ] Success: `cli/commands/stats.py` within ~300 lines; existing `tests/cli/test_stats*.py` pass unchanged.

- [ ] **Test the command: `tests/cli/test_stats_defects.py`**
  - [ ] Build the walkthrough repository with `StatsRepo`; set the floor to 5 by writing `.squadron.toml` in the working directory, as `tests/cli/test_stats_producers.py` does. Parse JSON from `result.stdout` (stderr carries the progress line).
  - [ ] Table: the three rows and figures of walkthrough step 2 with `--window-days 30`, `below floor` for the two models and `n/a` for `(no trailer)`.
  - [ ] JSON: the same figures; `windowed_rate_per_1k` 0.0 and `below_floor` true for the two models; `caveats` present; with `--window-days 60` every rate is `null`.
  - [ ] Two repositories: a table per project and `All projects`. The same repository given twice, or by two paths inside it: read and reported once.
  - [ ] `--window-days 0` and `--window-days -1`: exit 2.
  - [ ] Not a repository, a shallow clone, a repository with no commit: exit 1 naming the path, and no `reading` line for a valid repository listed before it (the guard runs before any read).
  - [ ] Two repositories where the second fails in blame (patch `squadron.cli.commands.stats.run_git` with a wrapper that returns `None` for `blame` calls whose `cwd` is the second root and calls the real `run_git` otherwise): empty stdout, exit 1, the failed command in the error.
  - [ ] No writes: hash every file under the fixture repository, `.git` included, before and after a run; all byte-identical.
  - [ ] Success: tests pass; ruff and pyright clean.

**Commit**: `feat: add sq stats defects command`

### Task 9: Documentation (effort 1)

- [ ] **Document the command**
  - [ ] README "Usage and cost (`sq stats`)": add `sq stats defects . ../other-repo` to the command block, and a paragraph: what it reports, the writer from the `Co-Authored-By` trailer and the `(no trailer)` group, the fix rule, counted files, the window and `below floor`, and that it is observational, a lead to test rather than a ranking.
  - [ ] CHANGELOG: add a `### Added` heading under `[Unreleased]` (it has none yet) with one user-facing bullet for `sq stats defects`.
  - [ ] `commands/sq/stats.md` and `commands/agents/sq-stats/SKILL.md` (design Technical Scope): add `defects [PATHS]... [--window-days N]` to the subcommand list in both, with the same wording. The skill's `description` adds "which writer model's code later needed fixing".
  - [ ] Success: `tests/cli/test_install_commands.py` passes.

### Task 10: Validation and walkthrough (effort 1)

- [ ] **Full validation**
  - [ ] `ruff format --check`, `ruff check`, `pyright` (zero errors) over the repository, and the full test suite, all pass.
  - [ ] New modules within ~300 lines and functions within ~50 (`wc -l`).
- [ ] **Run the design's Verification Walkthrough steps 1–4 and 6** (step 5 is the Project Manager's; no task runs the command on squadron's history)
  - [ ] Step 1 starts with `rm -rf /tmp/defects-demo`, so it can be rerun from the top at any point.
  - [ ] Each step's output matches the design; record any difference under this task with what was decided.
  - [ ] Update the design's Verification Walkthrough: drop "Draft; refined after implementation", and correct commands or expected output to what the implementation prints.

**Commit**: `docs: document sq stats defects and refine slice 427 walkthrough`
