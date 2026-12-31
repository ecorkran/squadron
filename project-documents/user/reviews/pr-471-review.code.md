---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 471
  url: https://github.com/ecorkran/squadron/pull/471
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/471
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: affa6c7016026eadaf18e7f49d2cf9f5f66c3e37
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-471-12275b3d/tests/cli/test_setup.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-471-12275b3d/src/squadron/cli/commands/setup.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-471-12275b3d/src/squadron/cli/commands/setup_install.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-471-12275b3d/src/squadron/cli/commands/setup_steps.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-471-12275b3d/tests/cli/test_setup_install.py"
searches:
  - "list_files src/squadron/cli/commands/setup*.py in ."
  - "grep run_install|npm|subprocess|InstallOutcome|shutil\\.which in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-471-12275b3d/src/squadron/cli/commands"
  - "grep \"setup\"|run_install|setup_install|input=\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-471-12275b3d/tests"
turns: 9
promptTokens: 162685
cachedTokens: 125571
cacheWriteTokens: 37106
completionTokens: 2799
durationSeconds: 20.5
costUsd: 0.189235
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: pass
    category: test-debt
    summary: "The recheck test no longer runs a real global npm install"
    location: "tests/cli/test_setup.py:342-353"
---

# Review: code — PR #471

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 1 findings | $0.1892 |

## Findings

### [PASS] The recheck test no longer runs a real global npm install

I checked this by reading the code. I did not run the tests, and I did not repeat the recording-`npm` check described in the PR.

- **Patch target:** `setup.py` imports `run_install` by name (`src/squadron/cli/commands/setup.py:17-22`), so patching `squadron.cli.commands.setup.run_install` intercepts the call at `setup.py:161`. That also prevents the follow-on `cf install-commands` run inside `run_install` (`src/squadron/cli/commands/setup_install.py:338-339`).
- **Call count:** the single `context-forge` step is classed as `INSTALL` and has an installer. The first Enter installs and rechecks as `MISSING`. The second installs again and rechecks as `OK`, which ends the loop. This matches `[call("context-forge")] * 2`.
- **Stronger assertion:** the test previously checked only the exit code. It now also checks which installer is requested and how many times.
- **Other tests:** I found no other path to a real npm install in the two setup test files. The other interactive tests in `test_setup.py` either quit before installing (line 265) or have no installable step (line 287). The `context-forge` tests in `test_setup_install.py` patch `subprocess.run` or make `shutil.which` return `None`.

Reviewer: sonnet-high

### Run Digest

- Response length: 1580 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 9
- Tokens — prompt / cached / cache write / completion / reasoning: 162685 / 125571 / 37106 / 2799 / not computed
- Duration: 20.5 s
- Cost: $0.19
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
