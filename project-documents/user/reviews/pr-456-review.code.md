---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 456
  url: https://github.com/ecorkran/squadron/pull/456
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/456
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 70ab9b75c17a6e1e0f407d382cc4aa26235aee96
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron/pipeline/merge_gate.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron/pipeline/git_ops.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/tests/pipeline/test_gated_merge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron/pipeline/branch_ops.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron/pipeline/branch_update.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron/pipeline/checks.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron/review/code_content.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/tests/pipeline/merge_support.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/tests/pipeline/test_branch_merge.py"
searches:
  - "grep merged_branch_problems|merge_problems|evidence_lines|merge_commit_of|_CHECKS_PREFIX|Checks:  in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681"
  - "grep Checks: |merged_branch|merged without proof|without proof in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681"
  - "grep def _merge_message in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron/pipeline/branch_ops.py"
  - "grep git merge|--no-ff|Checks: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/src/squadron"
  - "grep merged without proof|already merged|check record|merge commit|_CHECKS|Checks: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681/project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
  - "grep Checks:|merge commit|merged without in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-456-1c9ae681"
turns: 17
promptTokens: 244062
cachedTokens: 190951
cacheWriteTokens: 53101
completionTokens: 6679
durationSeconds: 45.5
costUsd: 0.298693
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Any line starting with `Checks: ` counts as proof that the checks passed"
    location: "src/squadron/pipeline/merge_gate.py:117"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "The slice design does not mention the new rule"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:265"
  - id: F003
    severity: pass
    category: correctness
    summary: "A gated merge stays proven after later check runs"
    location: "src/squadron/pipeline/merge_gate.py:116-119"
---

# Review: code — PR #456

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.2987 |

## Findings

### [CONCERN] Any line starting with `Checks: ` counts as proof that the checks passed

`merged_branch_problems` drops every `CHECKS` problem if any line of the merge message starts with `Checks: `. It does not look at what follows or which code the line refers to. A hand-made merge whose message says `Checks: failed`, `Checks: skipped` or `Checks: not run` is therefore accepted as checked.

This contradicts the docstring at `merge_gate.py:103-105` ("only a merge this gate let through does") and the PR's statement that a hand merge still needs a check record. The case matters because `docs/PIPELINES.md:652` names an agent merging the branch itself as the typical already-merged case. Such an agent can easily add a `Checks:` line, for example by copying earlier merge messages from `git log`. The review and verdict checks still apply, so only the checks requirement is bypassed. Both callers are affected: `branch_ops.py:373` and `branch_update.py:71`.

**Suggested fix:**
- Match the whole line in the two forms `evidence_lines` writes: `Checks: <n> passed, tree <7 hex>` or `Checks: none configured`. Define the writer and the matcher next to each other so they cannot drift apart.
- Optionally, also check that the named tree holds the same code as `{merge}^2`. The record's tree can be an unreferenced snapshot that git later prunes, so decide how an unresolvable tree should count.
- A deliberately forged line in the exact format would still pass the format match. If the docstring is meant to cover that, a text match is not enough, and the wording should say what is actually guaranteed.

`test_a_hand_made_merge_needs_a_check_record_of_its_code` (`tests/pipeline/test_gated_merge.py:160`) only uses the message `merge by hand`. Add a case with a `Checks: failed` line that must be refused.

Reviewer: sonnet-high

### [NOTE] The slice design does not mention the new rule

D5 still says an already-merged branch asks the gate in the same way, and the gate lists a problem when there is no passing check record for the code (line 262). The exception for the merge commit's `Checks:` line is described in `docs/PIPELINES.md:652` but not here. One sentence in D5 would keep the two consistent.

Reviewer: sonnet-high

### [PASS] A gated merge stays proven after later check runs

`evidence_lines` is called only from `merge_slice_branch`, after `_ask_gate` has passed, so a squadron-made merge carries the line only when the gate allowed it. Only `CHECKS` problems are filtered, so review, unreviewed-code, verdict and behind-target problems are still reported. `commit_message` uses the strict `_checked_git` helper, consistent with the other git reads in `git_ops.py`. The new test at `tests/pipeline/test_gated_merge.py:150` reproduces the reported failure by recording checks on later code.

Reviewer: sonnet-high

### Run Digest

- Response length: 3121 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 17
- Tokens — prompt / cached / cache write / completion / reasoning: 244062 / 190951 / 53101 / 6679 / not computed
- Duration: 45.5 s
- Cost: $0.30
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
