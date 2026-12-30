---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 458
  url: https://github.com/ecorkran/squadron/pull/458
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/458
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 0184d35e98e0255ffd5ee2924e1db0e1691536d9
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/implement_progress.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/branch_ops.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/git_ops.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/actions/dispatch.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/steps/phase.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/loop_resolve.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/actions/branch.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/item_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/tests/pipeline/test_branch_preflight.py"
searches:
  - "grep def dirty_paths|class GitEnvironmentError|def implement_slice_index|def _apply_implement_rules|_resolve_prompt\\b|ResolvedPrompt|_apply_blocked_rules in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415"
  - "grep RULES_STEP_PARAM|FEEDBACK_KEY in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron"
  - "grep implement_slice_index|_apply_implement_rules|BLOCKED_RULES in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron"
  - "grep implement in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/data/pipelines"
  - "grep require_clean_tree|restore_target|dirty_paths|preserve uncommitted in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron"
  - "grep def _kept_outputs in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/actions/dispatch.py"
  - "grep def _kept_branch_work in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/actions/dispatch.py"
  - "grep \\.preflight\\(|def _preflight|run_preflight|preflight_actions in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron"
  - "grep \"set_phase\"|def _set_phase|_SET_PHASE|SET_PHASE|SET_SLICE|BUILD_CONTEXT: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/actions/cf_op.py"
  - "grep _apply_implement_rules|dirty tree|uncommitted in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/tests/pipeline"
  - "grep _preflight\\(|resume in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/executor.py"
  - "grep dirty|uncommitted|rerun|--resume in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/cli/commands/run.py"
  - "grep #399\\b|issues/399 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415"
  - "grep def _git_stdout in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/pipeline/branch_ops.py"
  - "grep def run_git\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/src/squadron/review/git_utils.py"
  - "grep implement_prompts|_project|cwd= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-458-60b9a415/tests/pipeline/test_producer_only_executor.py"
turns: 28
promptTokens: 590917
cachedTokens: 508977
cacheWriteTokens: 81920
completionTokens: 12248
durationSeconds: 85.0
costUsd: 0.501636
squadronVersion: 0.26.11
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Notice is limited to implement dispatches and handles an unreadable tree"
    location: "src/squadron/pipeline/actions/dispatch.py:1051-1067"
  - id: F002
    severity: note
    category: correctness
    summary: "Batch reruns don't get the notice because the partial work is committed first"
    location: "src/squadron/pipeline/actions/dispatch.py:1065"
---

# Review: code — PR #458

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.5016 |

## Findings

### [PASS] Notice is limited to implement dispatches and handles an unreadable tree

- **Scope:** `implement_slice_index` gates both the notice and the `BLOCKED:` rules. Only the phase-step expansion tags a dispatch as `implement` (`steps/phase.py:263`). Fix steps are tagged `FIX`, and resolve and close-out dispatches carry no implement tag, so a revise round's own changes don't trigger the notice.
- **Event loop:** both dispatch paths call `_resolve_prompt` through `asyncio.to_thread`, so the added `git status` doesn't block the loop.
- **Git failure:** `dirty_paths` raises `GitEnvironmentError` on a timeout or non-zero exit. `uncommitted_work_notice` (`implement_progress.py:117-131`) catches only that, logs a WARNING, and explains why it carries on.
- **Tests:** they cover a failed attempt followed by a rerun, a non-implement dispatch and an unreadable tree, including the warning.

Reviewer: sonnet-high

### [NOTE] Batch reruns don't get the notice because the partial work is committed first

The notice depends on the tree still being dirty. In batch runs, leftovers on a slice branch are committed before the rerun reaches dispatch:

- **Item resume:** `item_resume.py:260` calls `restore_target`, which commits them as `chore: preserve uncommitted work on flagged slice N`.
- **Moving to the next item:** `enter_slice_branch` does the same at `branch_ops.py:131`.

A later rerun of that item then starts on a clean tree and gets the plain step prompt, although the branch holds an unfinished attempt's commit.

For the single-slice built-in pipelines, a fresh rerun on a dirty tree is refused by the `branch enter` preflight (`actions/branch.py:63-75`). Those pipelines therefore get the notice through `--resume`, which skips the preflight.

This doesn't make the change wrong, since its text and the CHANGELOG both speak of uncommitted changes. If batch reruns should be covered too, that would need a separate signal, such as detecting the preserve commit on the branch.

Reviewer: sonnet-high

### Run Digest

- Response length: 2301 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 28
- Tokens — prompt / cached / cache write / completion / reasoning: 590917 / 508977 / 81920 / 12248 / not computed
- Duration: 85.0 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
