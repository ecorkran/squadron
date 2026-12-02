---
docType: tasks
slice: defect-attribution-from-git-history
project: squadron
lld: user/slices/427-slice.defect-attribution-from-git-history.md
dependencies: []
projectState: Slice 427 design shrunk 20261202 (PM). squadron 0.24.49 released;
  pipeline commits stamp Co-Authored-By trailers. main is the target.
dateCreated: 20261201
dateUpdated: 20261202
status: complete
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

- Slice 427, shrunk 20261202: a read-only command `sq stats defects [PATHS]... [--window-days N] [--json]` that charges lines changed by fix commits to the writer named in the blamed commit's `Co-Authored-By` trailer. The design (D1–D6, API contract, walkthrough) is the spec.
- New modules under `src/squadron/`: `stats/defect_rules.py`, `stats/defect_git.py`, `stats/defect_attribution.py`, `cli/stats_defect_views.py`. Changed: `stats/git_history.py` (no behavior change), `cli/commands/stats.py`, README, CHANGELOG, `commands/sq/stats.md`, `commands/agents/sq-stats/SKILL.md`.
- Reused: `review/git_utils.run_git` and `find_git_root`; `GitRunner`, `GitHistoryError` from `stats/git_history.py`; `stats/json_support.to_json_dict`; `_fail` in `cli/commands/stats.py`; `StatsRepo` from `tests/stats/repo_support.py`.
- Branch `427-slice.defect-attribution-from-git-history` from `main`. Before every commit: `ruff format`, `ruff check`, `pyright`, and the touched tests.

## Tasks

### Task 1: Rules and the git reader

- [x] **`stats/git_history.py`: move the body of `GitHistory._git` into a module function `checked_git(run, root, args)`; update the docstring (no behavior change)**
  - [x] `tests/stats/test_git_history.py` passes unchanged.
- [x] **`stats/defect_rules.py`: fix rule (D2), counted-path rule (D3), writer label (D1), default window**
  - [x] Parametrized tests: `Fix crash`, `fix(cli): x`, `fix!: x`, `Hotfix: y` are fixes; `fixture: x`, `prefix: x`, `fixup! feat: y` are not. Test paths and non-code paths do not count. `Claude Opus 4.6 (1M context) <noreply@anthropic.com>` and `claude-opus-4-6 (high)` give one label; two trailers join with ` + `; no trailer gives `(no trailer)`.
- [x] **`stats/defect_git.py`: `DefectGit` with `check()`, `commits()`, `fixed_lines(fix)` per the design's Data Flow and D6**
  - [x] Tests against repositories built in `tmp_path`: trailer and added-line counts; a fix's changed lines blamed to their writers; a deleted file charged whole; a renamed-then-fixed file charged to the original writer; a root fix with nothing to blame; a path with a space; a shallow clone and an empty repository raise `GitHistoryError`.

**Commit**: `feat: add defect rules and the DefectGit reader`

### Task 2: Attribution, view and command

- [x] **`stats/defect_attribution.py`: `attribute(source, head_date, window_days)`, `pool(projects)`, report dataclasses and the D5 rate**
  - [x] Tests on a fake source: window boundary (a fix exactly H days after is inside), too-recent lines out of the rate, a project with no fix commit has `None` rates and adds nothing to the pooled rate, pooling sums counts.
- [x] **`cli/stats_defect_views.py` and the `defects` command in `cli/commands/stats.py`**
  - [x] Paths resolved and guarded before any is read; one stderr progress line per repository; table or `--json`; `GitHistoryError` and a non-repository path exit 1 with nothing on stdout.
  - [x] CLI test on the walkthrough repository: the hand-computed figures in table and JSON.

**Commit**: `feat: add sq stats defects command`

### Task 3: Docs and walkthrough

- [x] **README entry, CHANGELOG bullet under `### Added`, `defects` in `commands/sq/stats.md` and the `sq-stats` skill**
- [x] **Run the design's walkthrough steps 1–5; fix the design if a figure differs**
  Walkthrough step 2 used a 90-day window, which matures nothing; changed to 59 days (rate 200.0 for claude-sonnet-5-5, n/a for claude-opus-5-5).

**Commit**: `docs: document sq stats defects`
