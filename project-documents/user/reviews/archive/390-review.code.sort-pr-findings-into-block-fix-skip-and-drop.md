---
docType: review
layer: project
reviewType: code
slice: sort-pr-findings-into-block-fix-skip-and-drop
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: b9030632e8656ed4afd63706447d67e18aa4f0ee
reviewedBlob: a284d851a867a27e99071216f5c8e97adc69e163
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "tests/cli/test_review_pr_judge_run.py"
searches:
  - "grep _FORMAT_FLAGS|DIFF_FORMAT_FLAGS|\"diff\"|textconv|--no-ext-diff in /Users/manta/source/repos/manta/squadron"
  - "grep --drop|leave out in /Users/manta/source/repos/manta/squadron"
  - "grep line-length|extend-select|^select in /Users/manta/source/repos/manta/squadron"
  - "grep compute_changed_lines\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def run_git|def real_checkout in /Users/manta/source/repos/manta/squadron/tests"
turns: 9
promptTokens: 103706
cachedTokens: 77248
cacheWriteTokens: 26452
completionTokens: 5345
durationSeconds: 35.9
costUsd: 0.167371
runId: run-20261227-p6-1ead639e
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`--no-textconv` is missing from the shared diff flags, so changed-line numbers can still be wrong"
    location: "src/squadron/review/rounds/changed_lines.py:24"
  - id: F002
    severity: pass
    category: test-debt
    summary: "The new judge test checks real git behavior for each setting"
    location: "tests/cli/test_review_pr_judge_run.py:294"
---

# Review: code — slice 390

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.1674 |

## Earlier findings

Round diff: f833cd3ce962ed5ac7a4e311561f5e420538543f..becb15be2564ddc7eac29af9b3bd7c6a5179625d.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/cli/commands/review_pr_judge.py:160 | The judge's `git diff` depends on the operator's git configuration | closed | judge | — |

## Findings

### [CONCERN] `--no-textconv` is missing from the shared diff flags, so changed-line numbers can still be wrong

`DIFF_FORMAT_FLAGS` is documented as pinning the diff format "whatever the user's git configuration says". The revision adds `--no-textconv` only at the judge's call (`src/squadron/cli/commands/review_pr_judge.py:162`), not to the shared tuple.

`compute_changed_lines` (`src/squadron/review/rounds/changed_lines.py:113`) therefore still runs `git diff -U0` with textconv enabled. With a `diff.<driver>.textconv` setting and a matching attribute, the hunk headers count lines in the converted text rather than in the real file. A converter that adds or removes lines then gives wrong ranges to these callers:
- inline comment anchoring (`src/squadron/cli/commands/review_pr_inline.py:102`)
- gating scope (`src/squadron/review/rounds/gating_scope.py:166` and `:172`)

To fix it, move `"--no-textconv"` into `DIFF_FORMAT_FLAGS` and drop the separate argument in `_change`. Add a `compute_changed_lines` test with a textconv driver that changes the line count. The new judge test's `tr` driver keeps the line count, so copying it would not catch this.

Reviewer: sonnet-high

### [PASS] The new judge test checks real git behavior for each setting

The test uses a real checkout and real git, and asserts on the diff the review call receives. Its four cases cover an external diff, forced color, missing prefixes and textconv. Going by git's behavior, each would fail without the matching flag.

Reviewer: sonnet-high

### Run Digest

- Response length: 1817 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 103706 / 77248 / 26452 / 5345 / not computed
- Duration: 35.9 s
- Cost: $0.17
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
