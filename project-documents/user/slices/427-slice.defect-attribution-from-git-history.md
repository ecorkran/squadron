---
docType: slice-design
slice: defect-attribution-from-git-history
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies: []
interfaces: []
dateCreated: 20261201
dateUpdated: 20261201
status: not_started
turns: 30
promptTokens: 1879291
cachedTokens: 1761714
cacheWriteTokens: 117535
completionTokens: 29068
durationSeconds: 320.6
costUsd: 3.39631
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 3.3963099999999997
    completionTokens: 29068
---

# Slice Design: defect-attribution-from-git-history

## Overview

`sq stats defects <repo>...` answers "whose code needed fixing" from git alone. For every fix commit in a repository it finds the lines the fix changed, asks `git blame` which commit wrote each one, and reads that commit's `Co-Authored-By` trailer to name the writer. It prints, per writer, the commits, the lines written, the lines a later fix changed, and a rate that compares writers over the same age of code.

It makes no model call, no network call, runs in no sandbox and writes nothing to the repositories it reads.

## Value

User-facing. The Project Manager gets a ranking lead for writer models from the recorded work in every project, at no model cost. The replay stack gave five usable cases; the plan's survey of 20261129 counted about 14,850 commits in 14 projects for this to read.

The result is observational, as `sq stats producers` (176) is: each model got different work at different times. A difference in rate is a lead to test with 428, not a controlled result, and the report says so on every run, in the table and in `--json`.

## Technical Scope

Included:

- The `sq stats defects` command: one or more repository paths, a table per project and a pooled table, `--json`, `--window-days`.
- Reading a repository's commits reachable from `HEAD`: trailer, author date, subject and lines added per file.
- The rule that says which commits are fix commits (D2) and which files count (D3).
- Blame of each fix commit's changed lines at the fix's parent.
- The windowed rate (D5).
- A README entry under "Usage and cost (`sq stats`)" and a CHANGELOG bullet; `defects` added to the subcommand list in `commands/sq/stats.md` and the `sq-stats` skill, which list every `sq stats` subcommand.
- In `stats/git_history.py`, three edits and no behavior change: the module docstring no longer says it is the only `stats/` module that runs git; the two separator constants become public; the body of `GitHistory._git` becomes a module function both readers call (D7).
- In `tests/stats/repo_support.py`: `StatsRepo.commit` accepts bytes as file content, for the binary-file case. (A trailer already fits in its `subject` argument as a multi-line message.)

Excluded:

- **Writers whose commits carry no trailer.** They are reported as the `(no trailer)` group and not attributed further. The group is large in squadron (D1). Recovering the model from run state is not in this slice.
- Reverts and rewrites that no fix commit names.
- A controlled comparison (428).
- Storing results. Nothing consumes them, and a rerun is cheap.
- Any change to the existing `sq stats` commands.

## Dependencies

### Prerequisites

None in the 420 plan. `git` on `PATH` (already required by squadron).

### Interfaces Required

- `squadron.review.git_utils.run_git`: the bounded git runner every `stats/` git call already uses (30-second limit per call, UTF-8 decoding). It returns `None` when git timed out (logged at WARNING) or could not run at all (not logged), so the caller builds the error message (D7).
- `squadron.review.git_utils.find_git_root`: resolves each path to its repository's top level.
- From `stats/git_history.py`: the `GitRunner` type, `GitHistoryError`, the separator constants and the checked git call.
- `stats/json_support.to_json_dict`: serializes the report, as every stats report does.
- `metrology.min_evidence_n`, read as `sq stats producers` reads it.
- The `stats_app` Typer group in `cli/commands/stats.py` and the Rich view pattern in `cli/stats_*_views.py`.

## Architecture

### Component Structure

| Module | Responsibility |
|---|---|
| `stats/defect_rules.py` | Pure rules, each defined once: is this subject a fix (D2), does this path count (D3), the writer label for a set of trailer values (D1). No git, no I/O. |
| `stats/defect_git.py` | `DefectGit(repo_root, run: GitRunner = run_git)`, the same constructor injection as `GitHistory`. Four methods, the only new code that runs git: `check()` (the guard, returning `HEAD`'s author date), `commits()` (the commit pass), `fix_changes(fix)` (a fix's changed files and old-side line ranges) and `blame(parent, changed)` (one changed file's old-side ranges). Parses git's output into small frozen dataclasses. |
| `stats/defect_attribution.py` | The core. `attribute(source, head_date, window_days, report_fix_count)` takes a `DefectSource`, a Protocol with `DefectGit`'s three reading methods (`commits`, `fix_changes`, `blame`), and the `HEAD` date the command's guard returned, so each repository is guarded once; applies `defect_rules` and returns one `ProjectAttribution`: a tally per writer plus the project's counts. Its tests pass a fake source built from parsed data. |
| `stats/defect_report.py` | The report dataclasses: per-project tallies, the pooled tally (sums of counts, never a mean of rates), the rate and floor arithmetic, and the caveat strings. Serialized by `json_support.to_json_dict`. |
| `cli/stats_defect_views.py` | Renders the report as Rich tables with the caveat lines. |
| `cli/commands/stats.py` | The `defects` command: resolves and checks paths, builds a `DefectGit` per repository, calls the core, picks table or JSON, maps `GitHistoryError` to exit 1 through `_fail`. |

The commit pass does not share `git_history._parse_log`: that reader takes `--all --raw` for every branch, and this one takes `HEAD` only with `--numstat -z` and trailers. It shares the runner type, the error type, the separators and the checked call. `defect_report.py` stays its own module so that neither it nor the core outgrows the file-size guidance.

`defect_git` has its own tests against real repositories built in `tmp_path` with `tests/stats/repo_support.py`.

### Data Flow

The command resolves every path with `find_git_root` first. Then, per repository:

1. **Guard** (`check()`). `git rev-parse --is-shallow-repository` and `git rev-parse --verify HEAD`. A shallow clone, or a repository with no commit, is an error naming the path (D7). Then `git log -1 --format=%aI HEAD` reads `HEAD`'s author date, which `check()` returns: the commit pass skips merges, and `HEAD` is often a merge, so its first record is not always `HEAD` (D5's T).
2. **Commit pass** (`commits()`). One `git log HEAD --no-merges --root --numstat -M -z` with a format that carries sha, parents, author date, subject and the `Co-Authored-By` trailer values as git itself parses them (`%(trailers:key=Co-Authored-By,valueonly,...)`). `-z` gives every path unquoted and a rename as separate old and new paths. A rename's added lines are counted under its new path. Result: every commit with its writer label, its date, whether it is a fix, and the lines it added in counted files.
3. **Fix changes** (`fix_changes(fix)`). A fix with no parent is skipped: nothing existed for it to change. Otherwise `git diff --raw -z --no-abbrev -M <parent> <fix>` lists each changed file with its status, old path and both blob ids. Files whose old path does not count (D3) and added files are dropped. For a modified or renamed file, `git diff -U0 <old blob> <new blob>` gives the old-side line ranges from its `@@` lines; no path is parsed from patch text. A deleted file's range is the whole file. A fix with no ranges left is counted as "nothing to blame".
4. **Blame** (`blame(...)`). For each (fix, old path), one `git blame --line-porcelain -L <range>... <parent> -- <old path>`. Each blamed line yields the sha that wrote it.
5. **Tally.** Each blamed line is charged to the writer of that sha, with its lag (fix date minus written date). A sha the commit pass did not return adds to the project's "unattributed lines". The tally keeps, per writer: commits, lines written, lines fixed, lines fixed within the window, lines too recent, and the number of matured commits (D5).

Every repository is read before anything is written to stdout. Then the report pools the per-project tallies and computes rates.

### State Management

None. The command holds one repository's parsed commits in memory at a time and keeps only the tallies. Nothing is cached or stored.

## Technical Decisions

### D1 — The writer is the commit's trailer; no trailer is its own group
Status: decided

This settles the plan's open question, "whether the trailer names the writer in a pipeline run or only the session that committed."

- Until 1fd354c2 (20261201) squadron wrote no `Co-Authored-By` trailer. Every trailer before it was written by the agent session that ran `git commit`, and it names that session's model. In a pipeline run the dispatched agent commits its own work at the task file's commit markers, so those commits name the model the step was dispatched to: the writer. Slice 438's branch shows this: 13 agent commits tagged `Claude Sonnet 5.5`.
- Only Claude sessions are known to write one. In the 36 repositories surveyed on 20261201, every model trailer names a Claude model. A session whose harness writes no trailer (an OpenAI-compatible or Codex dispatch) puts its commits in `(no trailer)`.
- From 1fd354c2 the pipeline's commit action (`pipeline/actions/commit.py`) ends its message with `Co-Authored-By: <model id>` for each model dispatched since the run's previous commit, and a loop collapse keeps the trailers of the commits it replaces. The value is the dispatch's model id with no address, followed by the effort it sent in parentheses when it sent one (`claude-sonnet-5-5 (high)`). Prompt-only runs are not stamped. Before that commit the action wrote no trailer, for its `feat: implement slice N (review: ...)` commits and for the fix pipeline's `fix:` commits. An implement-slice commit holds whatever the dispatch left uncommitted: review-fix edits, or a whole slice when the agent made no commits of its own. Of 13 such commits in squadron, 12 are untagged, and they hold 58,228 of the 97,757 untagged Python lines in its history (source and tests, counted 20261201). The report cannot say who wrote them, and it does not guess.
- The writer label is the trailer's name with the e-mail address and any trailing parenthetical removed, then lower-cased with every run of characters other than letters and digits turned into one hyphen. So `Claude Opus 4.6 (1M context) <noreply@anthropic.com>` and `Claude Opus 4.6 <...>` are one writer, and so are a session's `Claude Sonnet 5.5` and squadron's `claude-sonnet-5-5`: both read `claude-sonnet-5-5`. A model id that carries more than the name (a date suffix) stays its own row. Matching the trailer key is git's own (case-insensitive).
- A session's trailer is a harness setting, not a fact of the session. Claude Code writes none when `attribution.commit` is empty in its settings. The PM's user settings had it empty from about 20261130 until the PM turned it back on 20261201, so session commits from that stretch are in `(no trailer)` for good. Each project's header gives the date of its newest commit with a trailer, so a source that has stopped is visible.
- The label carries no effort level, so a writer's row pools every effort that model ran at. Squadron's trailers record the effort, in the trailing parenthetical the label drops; a session's trailers do not. Splitting rows by effort is not in this slice.
- There is no list of known model names. A person or a bot named in a trailer gets a row like any other; a list would go stale with every model release.

Rejected: reading squadron's run state to attribute commit-action commits. It is on one machine, is pruned, and is not git; the plan excludes untagged writers.

### D2 — A fix commit is one whose subject starts with a fix word
Status: decided

This settles "how a fix commit is identified in a project that does not use the `fix:` type."

- A non-merge commit is a fix when its subject begins with `fix`, `fixes`, `fixed`, `bugfix` or `hotfix` (any case) as a whole word, followed by either the conventional-commit tail (an optional `(scope)`, an optional `!`, then `:`), or whitespace, or the end of the subject.
- Survey, 20261201, 36 repositories under the PM's source directory: every project with a model trailer and fix history uses either conventional `fix:` (squadron 502, context-forge 265, trading-data 158, amoeba 97) or plain subjects starting with a fix word (manta-templates 49, manta-templates-pro 51, beside 32 and 47 conventional ones).
- Closing keywords in the body (`Fixes #12`, `Closes #12`) are not used. Slice merge commits and feature commits close issues too (#411), so the keyword does not say the commit repaired anything.
- This set is not 422's. `benchmark/fix_discovery.py` finds fix-case candidates: commits that close an issue, because a replay case needs the issue text as its task. This slice needs every repair commit, with or without an issue. The two sets overlap and neither contains the other, so a count here is not comparable with a fix-case count.
- A project where the rule finds no fix commit says so in its header. Its writer rows show their counts with the rate as `n/a` (`null` in JSON), never as zero. In the pooled table such a project adds to the count columns but not to the rate or the floor's matured commits: its lines would otherwise read as code no fix ever touched.

### D3 — Only source files outside tests count, on both sides
Status: decided

- A path counts when its extension is in one constant set and it is not a test path. The same rule filters lines written and lines fixed, so the rate's two sides describe the same files.
- The set: `.py .pyi .js .jsx .mjs .cjs .ts .tsx .vue .svelte .go .rs .java .kt .swift .c .h .cc .cpp .hpp .cs .rb .php .sh .sql`.
- Everything else does not count: documents, markup and styles (`.md`, `.html`, `.css`, `.scss`), notebooks, JSON, YAML, TOML, lockfiles and generated data. Squadron tracks 6,879 JSON and 1,350 Markdown files against 1,698 Python files; counting them would swamp the code.
- Test paths are left out because a fix usually changes a test's expectation to follow the code. That is not a defect in the test's writer. A test path is one with a directory segment `test`, `tests`, `__tests__`, `spec` or `e2e`, or a file named `test_*`, `*_test.*`, `*.test.*`, `*.spec.*` or `conftest.py`.
- Both lists are constants in `defect_rules.py`. They are not configurable in this slice.

### D4 — Blame is plain, and lines written come from numstat
Status: decided

- Blame runs at the fix's first parent with no `-M`, `-C` or `-w`. It follows whole-file renames (git's default), and the commit pass uses `-M`, so a pure rename adds no lines and takes no blame.
- A commit that moves code inside or between files is credited with those lines as written and is blamed for later fixes to them. Asking blame to look through moves would charge the original writer while the mover kept the written-lines credit, and the two sides of the rate would disagree. The report's notes state this.

### D5 — The age correction is a fixed window
Status: decided

This settles "the age correction."

- For a window of H days and a repository whose `HEAD` commit is dated T: a commit is **matured** when it is dated at or before T − H. The windowed rate for a writer is the lines of its matured commits that a fix changed within H days of being written, per 1,000 lines written by its matured commits.
- Every counted line has had the same H days in which to be fixed, so a model used last spring and one used last month are compared over the same age of code. Lines from commits newer than the cutoff are shown in their own column and take no part in the rate.
- Why a window and not a per-line-day rate: the chance of a fix is not constant over a line's life. In a sample of 101 squadron fix commits (1,305 changed lines), half the lines were fixed within 7.4 days of being written, 64% within 30 days, and a quarter only after 112 days. A per-day rate would charge a new model for being measured only in the early period, when fixes are most frequent.
- T is the `HEAD` commit's date, not the clock, so a rerun on an unchanged repository prints the same numbers.
- Dates are author dates, as in `stats/git_history.py`.
- The window is the `--window-days` option. Its default, 30, is one named constant in `defect_rules.py`; there is no config key. Typer checks it with `min=1`. The report prints the window it used.
- A fix dated before the commit that wrote the line (author dates out of order) has no usable lag. The line counts as fixed, stays out of the windowed count, and adds to the project's "lines with dates out of order" figure, which is printed.
- **Evidence floor.** A writer with fewer matured commits than `metrology.min_evidence_n` shows `below floor` in place of its rate, as `sq stats producers` does for a row with small n. JSON keeps the rate and marks the row `below_floor`. A writer's commits and matured commits count only commits that add at least one counted line (D3), so commits of documents, tests or data alone cannot lift a writer over the floor; the project header's commit count includes every commit. The key is read once, from the directory the command runs in, and that one value applies to every project and to the pooled table.
- The table shows all lines written and all lines fixed beside the windowed figures. It shows no rate between those two: that rate would not be age-corrected.
- Known limit, stated in the report's notes: a line deleted by a non-fix commit inside the window stays in the denominator. Tracking every line's death would need a blame for every commit in history.

Rejected: survival curves per writer. More than a first lead needs, and hard to read in a table.

### D6 — The command is `sq stats defects`
Status: decided

- It joins `sq stats`: read-only, observational, and beside `sq stats producers`, whose confound it shares. `sq benchmark` commands run cases under a cap; this has no cases and no spend.
- Paths are positional, one or more. With none, the current directory is used.
- The project name is the directory name of the repository's top level. Two paths in one repository are read once.

### D7 — A repository that cannot give a true answer is an error
Status: decided

- All paths are resolved and guarded before any is read. A path that is not in a git repository, a shallow clone (blame would charge the boundary commit for everything older), or a repository with no commit stops the command with exit 1 and names the path.
- Every git failure raises `GitHistoryError`, from one place: the checked git call taken out of `GitHistory._git`, which builds the message with the command and directory when `run_git` returns `None` or git exits non-zero. A numstat entry, raw entry, `@@` line or blame record the parser cannot read raises the same error. Nothing is skipped.
- The command catches `GitHistoryError` and exits 1 with its message. Because every repository is read before any output, a failure in any of them prints no table.
- Results must not depend on the user's git configuration. One constant list of options goes on every call: the diff algorithm (`-c diff.algorithm=myers`), the hunk and rename settings that change which lines a hunk names or which renames `-M` finds (`diff.indentHeuristic=true`, `diff.interHunkContext=0`, a fixed `diff.renameLimit`), no external diff or textconv, no blame ignore file (`--ignore-revs-file=` with an empty value on `blame`; an empty `-c blame.ignoreRevsFile=` does not clear a repository's setting), no color (`color.ui=never`, plus `--no-color` on `log` and `diff`, because a repository's `color.diff` outranks `color.ui`) and no signature lines in log output (`log.showSignature=false`); the last two would put text the parsers cannot read into the output. `--root`, `-M` and `-z` are passed explicitly where the Data Flow names them.

### Patterns and Conventions

- Two `@@` forms are valid, with and without a count (`@@ -12 +12,2 @@`, `@@ -12,3 +12,0 @@`).
- Parser tests use output captured from real git runs, not hand-written strings.
- A progress line per repository goes to stderr (`reading <name>: <n> fix commits`), so `--json` on stdout stays clean. The core reports the count through a callback it is given, after the commit pass and before any blame; it does not print.

## Implementation Details

### API Contracts

```
sq stats defects [PATHS]... [--window-days N] [--json]
```

Table output, one table per project and then `All projects` (omitted when there is one project):

```
<project> — <n> commits, <n> fix commits (<n> with nothing to blame), window <H> days to <HEAD date>
Newest commit with a trailer: <date, or "none">

Writer          Commits  Written  Fixed  Fixed ≤<H>d  Per 1k ≤<H>d  Too recent
<writer label>  <n>      <n>      <n>    <n>          <rate>        <n>
(no trailer)    <n>      <n>      <n>    <n>          <rate>        <n>

Unattributed lines: <n>   Lines with dates out of order: <n>
Observational: each writer had different work at different times, and a row pools every effort
level its model ran at. Moved code counts as written by the commit that moved it. Test files,
documents and data files are not counted. (no trailer) holds every commit with no trailer:
pipeline commit-action commits, and commits made by a session that writes none. A line deleted
by a non-fix commit inside the window stays in the written count.
```

Rows are ordered by lines written, largest first. The table is not sorted by rate: it is a breakdown, and a sort by rate would read as a ranking of rows with very different n. The rate cell is `n/a` when its denominator is zero or the project has no fix commit, and otherwise `below floor` when the floor applies.

`--json` is the report through `json_support.to_json_dict`, so its keys are the dataclass field names:

- Report: `window_days`, `min_evidence_n`, `caveats` (the note lines above, the same strings the table prints), `projects`, `pooled`.
- Project: `name`, `path`, `head_date`, `newest_trailer_date` (date or `null`), `commits`, `fix_commits`, `fixes_nothing_to_blame`, `unattributed_lines`, `date_disordered_lines`, `writers`. `pooled` has `writers` only.
- Writer: `writer`, `commits`, `lines_written`, `lines_fixed`, `lines_fixed_in_window`, `lines_too_recent`, `matured_commits`, `windowed_rate_per_1k` (number or `null`), `below_floor`.

## Integration Points

### Provides to Other Slices

Nothing another slice reads. 428's controlled comparison is where a lead from this report gets tested; it does not consume the output.

### Consumes from Other Slices

Nothing from the 420 stack: no sandbox, case record, store or cap. It uses the shared git runner, the stats JSON helper and the existing evidence-floor key.

## Success Criteria

### Functional Requirements

- `sq stats defects A B` prints, for each repository and pooled, one row per writer with commits, lines written, lines a later fix changed, lines fixed within the window, the windowed rate and lines too recent.
- Commits with no trailer appear as the `(no trailer)` row in every table, with all the same columns.
- `--window-days` sets the window, and the output names the window used.
- A project with no fix commit says so and shows no rate.
- A writer below the evidence floor shows `below floor` in place of its rate.
- `--json` carries the same figures as the tables.
- The caveats appear on every run: printed under the tables, and in the JSON's `caveats`.
- A path that is not a repository, a shallow clone, or a repository with no commit gives exit 1 before any repository is read.

### Technical Requirements

- The code runs no command but `git`, and no git subcommand but `rev-parse`, `log`, `diff` and `blame`. A test asserts this on the injected runner's recorded calls.
- A test runs the command on a fixture repository and asserts that every file under it, `.git` included, is byte-identical afterwards.
- The fix rule, the counted-path rule and the writer label each have one definition, with parametrized tests that use real subjects, paths and trailer values from the surveyed repositories where those repositories have them, and the forms listed in Test Cases otherwise (no surveyed repository has a `fixture:`, `fixup!`, `Hotfix:` or `fix!:` subject).
- `ruff format`, `ruff check` and `pyright` are clean. New modules stay within the project's file and function size guidance.

### Integration Requirements

- The existing `sq stats` commands behave as before and their tests pass, including `stats/git_history.py`'s after the three edits named in Technical Scope.

### Verification Walkthrough

Draft; refined after implementation. The command does not exist yet.

1. Build a three-commit repository whose answer is known by hand:

   ```bash
   rm -rf /tmp/defects-demo && mkdir /tmp/defects-demo && cd /tmp/defects-demo && git init -q
   git config user.name demo && git config user.email demo@example.com
   printf 'a1\na2\na3\na4\na5\na6\na7\na8\na9\na10\n' > app.py
   git add app.py
   GIT_AUTHOR_DATE=2026-01-01T12:00:00 git commit -qm "feat: add app

   Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
   printf 'b1\nb2\nb3\nb4\nb5\n' >> app.py
   GIT_AUTHOR_DATE=2026-01-05T12:00:00 git commit -qam "feat: extend app

   Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
   printf 'a1\na2 fixed\na3 fixed\na4\na5\na6\na7\na8\na9\na10\nb1 fixed\nb2\nb3\nb4\nb5\n' > app.py
   GIT_AUTHOR_DATE=2026-03-01T12:00:00 git commit -qam "fix: correct three lines"
   ```

2. `sq stats defects /tmp/defects-demo --window-days 30` shows three rows:
   - `claude-sonnet-5-5`: 1 commit, 10 written, 2 fixed, 0 fixed within 30 days, 0 too recent.
   - `claude-opus-5-5`: 1 commit, 5 written, 1 fixed, 0 fixed within 30 days, 0 too recent. The label has no `(1M context)`.
   - `(no trailer)`: 1 commit, 3 written, 0 fixed, 3 too recent.

   The fixes came 59 and 55 days after the lines were written, so none falls inside the 30-day window. Each writer has one matured commit or none, so the rate cells read `below floor` for the two models and `n/a` for `(no trailer)`.

3. `sq stats defects /tmp/defects-demo --window-days 60` cannot mature anything (`HEAD` is the fix itself, and the cutoff is 60 days before it, 2025-12-31): every rate is `n/a` and every written line is in "too recent". Written and fixed are unchanged.

4. `sq stats defects /tmp/defects-demo --json | python3 -m json.tool` shows the same figures, `windowed_rate_per_1k` of 0.0 with `below_floor` true for the two models, and the `caveats` list.

5. The PM runs `sq stats defects . ../context-forge` from the squadron checkout; no task does. It prints a table for each and `All projects`, and squadron's table has a `(no trailer)` row among its largest. Squadron's part takes about a minute (measured in design: 0.05 s a blame, about 800 blames, 3 s for the commit pass).

6. `git -C /tmp/defects-demo status --porcelain` is empty, and `sq stats defects /tmp` exits 1 naming the path.

### Test Cases

- A fix commit that only adds lines: no line is charged; "fixes with nothing to blame" rises by one.
- A fix commit that deletes a counted file: every line of the file is charged to its writers.
- A fix that changes a line written by an earlier fix: charged to the earlier fix's writer.
- A fix commit with no parent (root commit): no diff is run for it; nothing to blame, no error; its added lines count as written.
- A fix that touches only tests, documents or JSON: nothing to blame.
- A file renamed with no content change, then fixed: lines are charged to the original writer, and the rename commit has 0 lines written.
- A file renamed and edited in one commit (`src/{a.py => b.py}` in plain numstat): the added lines count under the new path.
- A fix dated before the commit that wrote the line: the line is in Fixed, not in the windowed count, and "lines with dates out of order" rises by one.
- A blamed sha that is a merge commit: the lines are counted as unattributed.
- A commit with two different co-author trailers: one row labelled with both names, sorted and joined by ` + `; its lines are not split.
- A trailer written `Co-authored-by:` in lower case: read the same as `Co-Authored-By:`.
- Trailers `Claude Sonnet 5.5 <noreply@anthropic.com>` on one commit and `claude-sonnet-5-5` on another: one row, `claude-sonnet-5-5`.
- Subjects `fixture: add data`, `prefix: x`, `fixup! feat: y`: not fix commits. `Fix crash`, `fix(cli): x`, `fix!: x`, `fix(cli)!: x`, `Hotfix: y`: fix commits.
- A writer with no matured commits: rate `n/a`, lines shown as too recent.
- A writer with matured lines and fewer matured commits than the floor: `below floor` in the table; rate present and `below_floor` true in JSON.
- A project with no fix commit: the header says so, every rate is `n/a`, and JSON rates are `null`.
- A repository whose newest commits carry no trailer: the header gives the date of the last one that does. A repository with no trailer at all: `none` in the header, `null` in JSON.
- A fix exactly H days after the line was written: inside the window.
- The same repository given twice, or by two paths inside it: read and reported once.
- `--window-days 0` or a negative value: Typer usage error, exit 2.
- A path with spaces, a tab or non-ASCII characters in a file name: parsed and blamed correctly.
- Binary files in a commit's numstat (`-` counts): add 0 lines.
- A numstat entry, raw entry, `@@` line or blame record that is truncated or of unknown form: `GitHistoryError`, exit 1.
- Two repositories, the second fails in blame: nothing on stdout, exit 1 with the failed command.
- A repository with `diff.noprefix`, `diff.algorithm=histogram` and `blame.ignoreRevsFile` set in its config: the same figures as without them.

## Risk Assessment

### Technical Risks

- **The untagged group dominates in squadron** (D1), so squadron's own table says less about the models that ran through pipelines than about interactive sessions.
- **Different work, different times.** The plan's risk for this slice.
- **The source can stop without notice.** With `attribution.commit` empty (D1), no session commit names its writer, in any project on the machine. The header's newest-trailer date is the only sign.

### Mitigation Strategies

- The report names both limits on every run, applies the evidence floor, and is not sorted by rate.
- Pipeline work is attributed from 1fd354c2 on (D1). A commit that holds the work of more than one model carries one trailer each and gets the combined row.

## Implementation Notes

### Development Approach

Relative effort 2/5. Suggested order:

1. `defect_rules.py` with its parametrized tests (fix subjects, counted paths, writer labels).
2. The three `git_history.py` edits, then `defect_git.py`: the guard, the commit pass, fix changes and blame, tested against repositories built in `tmp_path`.
3. `defect_attribution.py`: the tally and the window, tested on a fake source and on the walkthrough repository with its hand-computed answer.
4. `defect_report.py`: pooling, rates, the floor and the caveats.
5. The view, the command, and the no-write and git-only tests.
6. README and CHANGELOG.

### Special Considerations

- Blame calls run one after another. At the measured cost that is under a minute for squadron; nothing here needs concurrency.
- `run_git`'s 30-second limit applies per call. The whole-history commit pass took 3 seconds on squadron's 3,823 commits. A repository large enough to exceed the limit fails with the command named (D7).
- No task runs the command on squadron's history as a test.
