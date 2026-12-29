---
docType: review
layer: project
reviewType: code
slice: merge-only-code-that-was-reviewed-and-checked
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
reviewedSha: 3977b2971d2bcb022ec8c2d580553534a6aac0c8
reviewedBlob: 5afc4505af1bbadd46ebe503af86e9f7d8f4fb91
reviewedBlobCurrent: true
parentBlob: 7e29832e264483ec7ff3714bae45c370542a9433
parentBlobCurrent: true
revision_number: 2
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Proof for an already-merged branch is lost when any later check run overwrites the record"
    location: "src/squadron/pipeline/merge_gate.py:95-112"
---

# Review: code — slice 204

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 0, closed 0

No reviewer was called: the round changed no reviewable file.



## Earlier findings

Round diff: 3b04efd0dce006921960187f6bf865597f1f8e6d..3977b2971d2bcb022ec8c2d580553534a6aac0c8.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/pipeline/merge_gate.py:95-112 | Proof for an already-merged branch is lost when any later check run overwrites the record | open | byte_identical | the round changed no reviewable file |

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

### Run Digest

- Response length: 61 chars
- Response is newline-free: yes
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: not computed
- Tokens — prompt / cached / cache write / completion / reasoning: not computed / not computed / not computed / not computed / not computed
- Duration: not computed
- Cost: not reported
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
