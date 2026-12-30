---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 466
  url: https://github.com/ecorkran/squadron/pull/466
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/466
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 29574ef77e2895dd415ff5f009adb2fffa5781d2
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/codehost/worktree.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/core/process_runner.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/core/process_lock.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/core/executables.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/cli/commands/review_pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/cli/commands/review_pr_judge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/tests/codehost/test_worktree.py"
searches:
  - "grep ProcessNotFoundError|ProcessCwdNotFoundError|ProcessTimedOutError|PROCESS_FAILURES|GIT_QUERY_TIMEOUT_SECONDS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7"
  - "grep PROCESS_FAILURES|GIT_QUERY_TIMEOUT_SECONDS\\b.*import|import.*GIT_QUERY_TIMEOUT_SECONDS|remotes\\.GIT|history_free_sandbox import|tree_reader import|remotes import in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7"
  - "grep ProcessNotFoundError, *ProcessCwdNotFoundError|\\(\\s*Process(NotFound|CwdNotFound|TimedOut)Error,\\s*Process[A-Za-z]+Error,\\s*Process[A-Za-z]+Error,?\\s*\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src"
  - "grep ScratchWorktree\\(|sweep_orphans\\(|current_process_lock\\(|is_orphan\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src"
  - "grep ProcessTimedOutError|ProcessNotFoundError|ProcessCwdNotFoundError|def test_exit|def test_.*remov|def test_.*submodule|PermissionError in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/tests/codehost/test_worktree.py"
  - "grep except .*(WorktreeError|CodeHostError|RENDERED_BY_CALLER|Process[A-Za-z]*Error)|ScratchWorktree|with scratch in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/cli/commands"
  - "grep GIT_QUERY_TIMEOUT_SECONDS\\s*(:\\s*\\w+\\s*)?=|GIT_TIMEOUT\\w*\\s*= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src"
  - "grep TEXT_DECODING\\s*[:=] in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-466-fe9961a7/src/squadron/core/subprocess_text.py"
turns: 16
promptTokens: 250261
cachedTokens: 186333
cacheWriteTokens: 63918
completionTokens: 10041
durationSeconds: 61.7
costUsd: 0.374735
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A git that cannot run during submodule init still gives a traceback and leaves the worktree behind"
    location: "src/squadron/codehost/worktree.py:343"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "`PROCESS_FAILURES` does not cover every way `run` can fail"
    location: "src/squadron/core/process_runner.py:74-75"
  - id: F003
    severity: note
    category: correctness
    summary: "Some `ps` answers that decide nothing still lead to deletion"
    location: "src/squadron/codehost/worktree.py:146-151"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "The consolidation is only partly applied"
    location: "src/squadron/core/process_runner.py:75"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "The judge's `ProcessTimedOutError` catch now looks unreachable"
    location: "src/squadron/cli/commands/review_pr_judge.py:164"
  - id: F006
    severity: pass
    category: error-handling-observability
    summary: "Creation and sweep handle the three typed failures correctly"
    location: "src/squadron/codehost/worktree.py:142-151"
---

# Review: code — PR #466

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 7 findings | $0.3747 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/squadron/codehost/worktree.py:415 | The widened handler in `_remove` has no test |

## Findings

### [CONCERN] A git that cannot run during submodule init still gives a traceback and leaves the worktree behind

The new handler covers `git worktree add`, but the next git call in `__enter__` was not updated. `_init_submodules` (`worktree.py:374-388`) catches only `ProcessTimedOutError`, so `ProcessNotFoundError` and `ProcessCwdNotFoundError` from `git submodule update` escape.

`__enter__` removes the worktree only on `except WorktreeError` (`worktree.py:367`). Because `__enter__` raised, `__exit__` never runs either. The user gets a traceback, and the worktree and its lock stay until a later sweep. Neither `review_pr.py:611` nor `review_pr_judge.py:164` catches these two types.

Convert all of `PROCESS_FAILURES` to a `WorktreeError` there, keeping the separate `SubmoduleTimeoutError` for timeouts. Add a test that asserts the worktree is removed.

Reviewer: sonnet-high

### [CONCERN] `PROCESS_FAILURES` does not cover every way `run` can fail

The new comment says this tuple is "every way `ProcessRunner.run` fails to return a result". `SubprocessRunner.run` translates only `FileNotFoundError` (`process_runner.py:149`). Other spawn errors pass through as raw `OSError`, for example:
- `PermissionError` for a `git` or `ps` that is not executable, or a working directory that cannot be entered
- `NotADirectoryError` when the working directory is a file
- resource errors such as too many open files

Only the preparation block (`worktree.py:312`) also catches `OSError`. Elsewhere:
- `worktree.py:343`: the error falls to `except BaseException` and reaches the user as a traceback.
- `worktree.py:148`, `:196` and `:221`: `sweep_orphans` raises, although it promises "Never raises".
- `worktree.py:415`: `_remove` raises from `__exit__` and can mask the original exception.

The cleanest fix is in the runner: translate these `OSError`s into a typed process failure that belongs to the tuple. Otherwise, catch `OSError` at these sites and correct the comment.

Reviewer: sonnet-high

### [NOTE] Some `ps` answers that decide nothing still lead to deletion

`_may_be_in_use` protects a worktree only when `run` raises. `process_start_time` (`core/process_lock.py:69-78`) returns `None` for any non-zero exit and for output it cannot parse. `is_orphan` then returns true, and the sweep deletes the worktree.

The comment on the parse branch says a live owner is never mistaken for an orphan this way, but the code does the opposite. This predates the PR. The PR description's "when `ps` cannot say … it does not delete it" holds only for the raised failures.

Reviewer: sonnet-high

### [NOTE] The consolidation is only partly applied

The same three-exception tuple is still defined or spelled out in:
- `benchmark/slice_git.py:24` (`_GIT_FAILURES`)
- `benchmark/replay_one.py:80`
- `config/manager.py:235`
- `replay/runner.py:235`

Several modules also still import `PROCESS_FAILURES` indirectly, through `history_free_sandbox` or `tree_reader` (for example `grade_run.py:15` and `replay/sandbox.py:27`). Two tests still import `GIT_QUERY_TIMEOUT_SECONDS` from `remotes`: `tests/cli/test_pr_create_failures.py:23` and `tests/pr/test_preconditions.py:12`.

Reviewer: sonnet-high

### [NOTE] The judge's `ProcessTimedOutError` catch now looks unreachable

With this change, every process call inside `ScratchWorktree.__enter__` either handles a timeout or converts it to a `WorktreeError`. The `ProcessTimedOutError` entry in that `except` can be removed.

Reviewer: sonnet-high

### [PASS] Creation and sweep handle the three typed failures correctly

- A failed `ps` or `git worktree add` removes the claim, logs at ERROR and chains the cause into `WorktreeCreationError`, which `review_pr.py:611` renders.
- When the owner cannot be checked, the sweep keeps the worktree and logs a warning.
- The parametrized tests assert these outcomes for all three failure types.
- `GIT_QUERY_TIMEOUT_SECONDS` now has one definition, in `git_refs.py`.

Reviewer: sonnet-high

### Run Digest

- Response length: 4488 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 16
- Tokens — prompt / cached / cache write / completion / reasoning: 250261 / 186333 / 63918 / 10041 / not computed
- Duration: 61.7 s
- Cost: $0.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
