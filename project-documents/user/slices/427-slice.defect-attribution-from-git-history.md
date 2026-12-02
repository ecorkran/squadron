---
docType: slice-design
slice: defect-attribution-from-git-history
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies: []
interfaces: []
dateCreated: 20261201
dateUpdated: 20261202
status: complete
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
review: none
---

# Slice Design: defect-attribution-from-git-history

## Overview

`sq stats defects <repo>...` answers "whose code needed fixing" from git alone. For every fix commit in a repository it finds the lines the fix changed, asks `git blame` which commit wrote each one, and reads that commit's `Co-Authored-By` trailer to name the writer. It prints, per writer, the commits, the lines written, the lines a later fix changed, and a rate that compares writers over the same age of code.

It makes no model call and no network call, and writes nothing to the repositories it reads.

**Shrunk 20261202 (PM).** The first design ran through two review rounds and no code. A throwaway script (about 150 lines) then produced the per-model table for 16 repositories in a few minutes, and showed the result is limited by how the work was assigned, not by precision. This version keeps what that script showed is needed and drops the rest: the evidence floor, the dates-out-of-order and unattributed-line counters, the configuration-independence and no-write tests, and the separate report module.

## Value

User-facing. A ranking lead for writer models from the recorded work in every project, at no model cost.

The result is observational: each model got different work at different times, and in the PM's projects interactive sessions and pipeline steps tend to use different models. A difference in rate is a lead, not a controlled result, and the output says so on every run.

## Technical Scope

Included:

- The `sq stats defects` command: one or more repository paths (default: the current directory), a table per project and a pooled table, `--window-days`, `--json`.
- Reading a repository's non-merge commits reachable from `HEAD`: trailer, author date, subject and lines added per counted file.
- The fix rule (D2) and the counted-path rule (D3).
- Blame of each fix commit's changed lines at the fix's first parent.
- The windowed rate (D5).
- README entry under "Usage and cost (`sq stats`)", a CHANGELOG bullet, and `defects` in the subcommand lists of `commands/sq/stats.md` and the `sq-stats` skill.
- In `stats/git_history.py`, with no behavior change: the body of `GitHistory._git` becomes a module function `checked_git` that both readers call, and the docstring no longer says it is the only `stats/` module that runs git.

Excluded:

- Attributing commits with no trailer. They are the `(no trailer)` row.
- Reverts and rewrites that no fix commit names.
- Splitting rows by effort, by commit kind, or by pipeline vs interactive session.
- A controlled comparison (428, 429).
- Storing results.
- Any change to the existing `sq stats` commands.

## Dependencies

None in the 420 plan. Uses `review.git_utils.run_git` and `find_git_root`, `GitRunner` and `GitHistoryError` from `stats/git_history.py`, `stats/json_support.to_json_dict`, and the `stats_app` Typer group.

## Architecture

| Module | Responsibility |
|---|---|
| `stats/defect_rules.py` | Pure rules, each defined once: is this subject a fix (D2), does this path count (D3), the writer label for a commit's trailer values (D1), the default window. |
| `stats/defect_git.py` | `DefectGit(repo_root, run: GitRunner = run_git)`: the only new code that runs git. `check()` guards the repository and returns `HEAD`'s author date; `commits()` is the commit pass; `fixed_lines(fix)` returns the shas that wrote the lines a fix changed, one entry per line. |
| `stats/defect_attribution.py` | `attribute(source, head_date, window_days)` takes a `DefectSource` Protocol (`commits`, `fixed_lines`) and returns a `ProjectAttribution`; `pool(projects)` sums them. The report dataclasses and the rate live here. |
| `cli/stats_defect_views.py` | Renders the report as Rich tables with the caveat lines. |
| `cli/commands/stats.py` | The `defects` command: resolves paths, guards every repository before reading any, prints a progress line per repository to stderr, picks table or JSON, maps `GitHistoryError` to exit 1. |

### Data Flow

Per repository, after every path is resolved with `find_git_root` and guarded:

1. **Guard** (`check()`): `git rev-parse --is-shallow-repository` and `git log -1 --format=%aI HEAD`. A shallow clone (blame would charge the boundary commit for everything older) or a repository with no commit is an error naming the path.
2. **Commit pass** (`commits()`): one `git log HEAD --no-merges --numstat -M -z` with a format carrying sha, author date, subject and `%(trailers:key=Co-Authored-By,valueonly,separator=...)`. Each commit gets its writer label, date, fix flag and the lines it added in counted files. A rename's added lines count under its new path.
3. **Fixed lines** (`fixed_lines(fix)`): a fix with no parent has nothing to blame. Otherwise `git diff --raw -z --no-abbrev -M <parent> <fix>` lists changed files with their old paths and blob ids. Added files and files whose old path does not count are dropped. For a modified or renamed file, `git diff -U0 <old blob> <new blob>` gives the old-side ranges from its `@@` lines, so no path is parsed from patch text. A deleted file's range is the whole file. Then one `git blame --porcelain -L <range>... <parent> -- <old path>` per file gives the sha of each changed line.
4. **Tally**: each line is charged to the writer of its sha, with its lag (fix date minus written date). A sha the commit pass did not return (a merge) is not charged.

Every repository is read before anything goes to stdout.

## Technical Decisions

### D1: The writer is the commit's trailer; no trailer is its own group

- A trailer names the model of the session that ran `git commit`. In a pipeline run the dispatched agent commits its own work at the task file's commit markers, so those commits name the writer. From 0.24.49 the pipeline's commit action also stamps the dispatched models; before that its commits carry none.
- The label is the trailer value with the e-mail address and any trailing parenthetical removed, lower-cased, with every run of non-alphanumeric characters turned into one hyphen. `Claude Opus 4.6 (1M context) <noreply@anthropic.com>` and squadron's `claude-opus-4-6 (high)` both read `claude-opus-4-6`.
- A commit with two different trailers gets one row labeled with both names, sorted and joined by ` + `.
- No list of known model names.

### D2: A fix commit is one whose subject starts with a fix word

A non-merge commit is a fix when its subject begins with `fix`, `fixes`, `fixed`, `bugfix` or `hotfix` (any case) as a whole word, followed by the conventional tail (optional `(scope)`, optional `!`, then `:`), whitespace, or the end of the subject. Closing keywords in the body are not used: feature commits close issues too.

### D3: Only source files outside tests count, on both sides

- A path counts when its extension is in `.py .pyi .js .jsx .mjs .cjs .ts .tsx .vue .svelte .go .rs .java .kt .swift .c .h .cc .cpp .hpp .cs .rb .php .sh .sql` and it is not a test path. The same rule filters lines written and lines fixed.
- A test path has a directory segment `test`, `tests`, `__tests__`, `spec` or `e2e`, or a file named `test_*`, `*_test.*`, `*.test.*`, `*.spec.*` or `conftest.py`. A fix usually changes a test to follow the code, which is not a defect in the test's writer.

### D4: Blame is plain

Blame runs at the fix's first parent with no `-M`, `-C` or `-w`. A commit that moves code is credited with those lines as written and is blamed for later fixes to them, so the two sides of the rate agree.

### D5: The rate uses a fixed window

- For a window of H days and a repository whose `HEAD` is dated T, a commit is **matured** when it is dated at or before T − H. A writer's rate is the lines of its matured commits that a fix changed within H days of being written, per 1,000 lines its matured commits wrote. Every counted line has had the same H days to be fixed, so models used at different times compare over the same age of code. A fix dated before the line it changed (author dates out of order) counts inside the window.
- Lines from commits newer than the cutoff are shown in a "Too recent" column and take no part in the rate.
- T is `HEAD`'s author date, so a rerun on an unchanged repository prints the same numbers.
- `--window-days` sets H, default 30 (one constant in `defect_rules.py`), `min=1`.
- The rate is `n/a` (`null` in JSON) when the writer has no matured lines, or the project has no fix commit. A project with no fix commit adds to the pooled counts but not to the pooled rate.
- Known limit, stated in the notes: a line deleted by a non-fix commit inside the window stays in the written count.

### D6: Errors

A path outside a git repository, a shallow clone or an empty repository stops the command with exit 1 before any repository is read. Every git failure raises `GitHistoryError` through `checked_git`, and so does output the parsers cannot read. Every git call carries `-c diff.algorithm=myers -c color.ui=never -c log.showSignature=false -c core.quotePath=false`, and `blame` carries `--ignore-revs-file=`, so a repository's own settings do not change what the parsers see.

## Implementation Details

```
sq stats defects [PATHS]... [--window-days N] [--json]
```

```
<project>: <n> commits, <n> fix commits, window <H> days to <HEAD date>

Writer             Commits  Written  Fixed  Fixed ≤<H>d  Per 1k ≤<H>d  Too recent
<writer label>     <n>      <n>      <n>    <n>          <rate>        <n>
(no trailer)       <n>      <n>      <n>    <n>          <rate>        <n>

Observational: writers had different work at different times. Moved code counts as written
by the commit that moved it. Tests, documents and data files are not counted. A line deleted
by a non-fix commit inside the window stays in the written count.
```

- One table per project, then `All projects` when there is more than one. Rows ordered by lines written, largest first. Writer counts include only commits that add a counted line. Commits, Written and Fixed cover all commits; the last three columns follow D5.
- `--json` is the report through `to_json_dict`: `window_days`, `caveats`, `projects` (each with `name`, `path`, `head_date`, `commits`, `fix_commits`, `writers`) and `pooled` (`writers`). A writer has `writer`, `commits`, `lines_written`, `lines_fixed`, `lines_fixed_in_window`, `matured_lines`, `lines_too_recent`, `rate_per_1k`.

## Success Criteria

- `sq stats defects A B` prints a table for each repository and a pooled one, with the columns above and a `(no trailer)` row where such commits exist.
- `--window-days` changes the window and the output names it.
- `--json` carries the same figures and the caveats.
- A path that is not a repository gives exit 1 with nothing on stdout.
- `ruff format`, `ruff check`, `pyright` clean; existing `sq stats` tests pass unchanged.

### Verification Walkthrough

1. Build a repository whose answer is known by hand:

   ```bash
   rm -rf /tmp/defects-demo && mkdir /tmp/defects-demo && cd /tmp/defects-demo && git init -q
   git config user.name demo && git config user.email demo@example.com
   printf 'a1\na2\na3\na4\na5\na6\na7\na8\na9\na10\n' > app.py && git add app.py
   GIT_AUTHOR_DATE=2026-01-01T12:00:00 git commit -qm "feat: add app

   Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
   printf 'b1\nb2\nb3\nb4\nb5\n' >> app.py
   GIT_AUTHOR_DATE=2026-01-05T12:00:00 git commit -qam "feat: extend app

   Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
   printf 'a1\na2 fixed\na3 fixed\na4\na5\na6\na7\na8\na9\na10\nb1 fixed\nb2\nb3\nb4\nb5\n' > app.py
   GIT_AUTHOR_DATE=2026-03-01T12:00:00 git commit -qam "fix: correct three lines"
   ```

2. `sq stats defects /tmp/defects-demo --window-days 59`: the cutoff is 2026-01-01 12:00, so only the Sonnet commit is matured. `claude-sonnet-5-5` 10 written, 2 fixed, 2 within the window, rate 200.0; `claude-opus-5-5` 5 written, 1 fixed, 5 too recent, rate `n/a`; `(no trailer)` 3 written, 0 fixed, rate `n/a`.
3. `--window-days 30`: both model commits are matured, but the fixes came 59 and 55 days after the lines, so both rates are 0.0.
4. `--json | python3 -m json.tool` shows the same figures and the caveats.
5. `sq stats defects /tmp` exits 1 naming the path.
6. The PM runs it across several projects from the repos directory.
