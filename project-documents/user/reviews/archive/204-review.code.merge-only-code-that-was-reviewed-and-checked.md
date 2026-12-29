---
docType: review
layer: project
reviewType: code
slice: merge-only-code-that-was-reviewed-and-checked
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: c37f351c876c5f98881e7051f5b409b549a8b978
reviewedBlob: 5afc4505af1bbadd46ebe503af86e9f7d8f4fb91
reviewedBlobCurrent: true
parentBlob: 7e29832e264483ec7ff3714bae45c370542a9433
parentBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "tests/cli/test_run_md_actions.py"
  - "commands/sq/run.md"
  - "src/squadron/pipeline/merge_gate.py"
searches:
  - "grep is already merged|MERGED_OUTPUT|MergeOutcome\\.ALREADY|def _describe in /Users/manta/source/repos/manta/squadron/src"
  - "grep already_merged|def update_slice_branch in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep reportPrivateUsage|line-length in /Users/manta/source/repos/manta/squadron"
turns: 7
promptTokens: 95191
cachedTokens: 72791
cacheWriteTokens: 22394
completionTokens: 2335
durationSeconds: 20.9
costUsd: 0.120452
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Proof for an already-merged branch is lost when any later check run overwrites the record"
    location: "src/squadron/pipeline/merge_gate.py:95-112"
  - id: F002
    severity: pass
    category: other
    summary: "The new test ties the `run.md` skip rule to the text the command prints"
    location: "tests/cli/test_run_md_actions.py:96-106"
---

# Review: code — slice 204

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 1, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 1 findings | $0.1205 |

## Earlier findings

Round diff: 2d4f496df8c8a79010a2376fe898a59f26cfe3a0..3b04efd0dce006921960187f6bf865597f1f8e6d.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/pipeline/merge_gate.py:95-112 | Proof for an already-merged branch is lost when any later check run overwrites the record | open | judge | — |

## Findings

### [CONCERN] Proof for an already-merged branch is lost when any later check run overwrites the record
carried-from: 0

`merged_branch_problems` re-runs the whole gate for a branch that is already merged. That includes `_checks_problems` (`merge_gate.py:150-158`), which reads the worktree's only check record. `write_record` (`checks.py:159-166`) overwrites that file on every run.

So a slice that was reviewed, checked and merged correctly fails with "merged into main without proof" once checks have run on different code. Both `sq _branch update` (`branch_update.py:71`) and `sq _branch merge` (`branch_ops.py:373`) take this path. Two ways to get there:

- **Resume after a kill.** A run is killed just after its merge. Another slice's checks run in the same worktree before the run is resumed.
- **Prompt-only mode.** `update` reports "already merged" and leaves the checkout on the target. The harness still runs `sq _checks` (`commands/sq/run.md:125-127`), because `checks_run.py` has no already-merged skip. That records the target's tree. If the target has gained other code since the merge, `merge` then fails. The pipeline's `checks` action avoids this through `branch_already_merged`.

The error says to run `sq _checks`. Running it on the target, where the command leaves you, records the wrong tree again.

**Fix:** keep check records per tree, so a later run does not erase earlier proof. Also tell `run.md` to skip `sq _checks` when `update` says the branch is already merged.

**Test gap:** `test_with_proof_it_ends_on_the_target` moves the target on but never runs checks again. Add a case that does.

Reviewer: sonnet-high

### [PASS] The new test ties the `run.md` skip rule to the text the command prints

`test_run_md_skips_the_checks_of_a_merged_branch` builds the printed line with the real `_describe` function and checks that the `checks` section of `run.md` quotes the same phrase. I checked it against the source:

- **Output:** `_describe` returns `"{branch} is already merged into {target}"` when `MERGED_OUTPUT` is in the outputs of an `UPDATE` (`src/squadron/cli/commands/branch_run.py:77-79`).
- **Inputs:** the test's outputs have the same shape as those from `src/squadron/pipeline/actions/branch.py:145-147`.
- **Instruction:** `commands/sq/run.md:126` quotes `` `is already merged into` `` and says to skip the checks. The pipeline path does the same at `src/squadron/pipeline/actions/checks.py:61-67`.

A change to the printed wording would fail this test, so the two can't drift apart unnoticed. The private import uses the same `pyright: ignore` pattern as other tests under `tests/cli/`.

I did not run the test or the linters. This review was done by reading the code only.

Reviewer: sonnet-high

### Run Digest

- Response length: 1380 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 7
- Tokens — prompt / cached / cache write / completion / reasoning: 95191 / 72791 / 22394 / 2335 / not computed
- Duration: 20.9 s
- Cost: $0.12
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
