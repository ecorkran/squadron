---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 472
  url: https://github.com/ecorkran/squadron/pull/472
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/472
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 7617824f4a42f3894b05817008df495089964d8e
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/metrology/review_outcome_edit.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/cli/commands/review_outcome.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/review/saved_review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/mcp_server/review_tools.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/pipeline/actions/review_outcomes.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/metrology/review_outcome_store.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/tests/metrology/test_review_outcome_edit.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/pipeline/actions/review_fold.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/tests/metrology/review_outcome_builders.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/docs/COMMANDS.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/docs/MCP.md"
searches:
  - "grep read_saved_review|class SavedReviewError|set_finding_outcome|OutcomeRefusedError|records_for|review_files in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src"
  - "grep summary|def _findings|findings in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron/review/persistence.py"
  - "grep def project_repo|def save_review_file|REVIEW_FILE = in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/tests"
  - "grep outcome set|record_finding_outcome|sq review outcome in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0"
  - "grep def yaml_escape|def frontmatter_text in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-472-252486a0/src/squadron"
turns: 17
promptTokens: 251112
cachedTokens: 198738
cacheWriteTokens: 52364
completionTokens: 7367
durationSeconds: 49.4
costUsd: 0.303702
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Split reviews are checked against every part, not the finding's own part"
    location: "src/squadron/metrology/review_outcome_edit.py:116-123"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "MCP descriptions do not mention the new refusal"
    location: "src/squadron/metrology/review_outcome_edit.py:87-88"
  - id: F003
    severity: pass
    category: correctness
    summary: "Single-file replaced-review check"
    location: "src/squadron/metrology/review_outcome_edit.py:85-90"
---

# Review: code — PR #472

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.3037 |

## Findings

### [CONCERN] Split reviews are checked against every part, not the finding's own part

`_is_on_disk` pools the findings of every existing file in `record.review_files` and accepts a match from any of them. A split review shares one record, and each part numbers its ids from `F001` (see the docstring of `_entry_for`, and `_entries_of`, which scopes by `input_file` and `sourceDocument` for this reason). This has two effects:

1. **The #417 bug can still happen.** Suppose part 1 is replaced by a passing review, and part 2 holds a finding with the same id and title as one from part 1, such as a generic "Missing tests". `set` then accepts the part 1 finding and writes an outcome for a review that is gone, and `show` does not warn.
2. **A deleted part is reported as replaced.** If part 1's file is deleted and part 2's remains, `paths` is not empty, so part 1's findings are searched for only in part 2. `set` refuses them with "a later review replaced the file", and `show` prints the same warning. This contradicts the docstring ("A file that is gone was not replaced") and the PR description.

The same pooling also means that one part that is not a saved review blocks `set` for findings from every other part. The refusal message names the file the caller passed, even when the finding came from another part.

**Suggested fix:** for records with more than one file, compare each held review only with the entries that `_entries_of(record, saved["source_document"], directory)` returns. If no existing part matches the finding's `input_file` and some part is missing, treat the finding as not replaced.

`test_a_finding_of_another_part_can_be_set` (`tests/metrology/test_review_outcome_edit.py:127`) uses distinct titles, sets no `input_file` and keeps both parts, so it covers neither case. Add one test for a title collision with a replaced part, and one for a deleted part.

Reviewer: sonnet-high

### [NOTE] MCP descriptions do not mention the new refusal

`record_finding_outcome` can now refuse because the file no longer has the finding. The tool description (`src/squadron/mcp_server/review_tools.py:119-123`) still lists only two refusals: an answered finding and a review without a record. `docs/MCP.md:108` lists only the first. `docs/COMMANDS.md` and the CHANGELOG were updated.

Reviewer: sonnet-high

### [PASS] Single-file replaced-review check

- **Where the check runs:** it is inside the `store.update` change callback, so a refusal raises before the record is written.
- **Error handling:** the CLI `set` command and the MCP tool both already handle `OutcomeRefusedError`.
- **Matching:** `with_outcomes` and the new check now share `_is_entry_of`, so they apply the same id and title rule.
- **Tests:** they cover a replaced file, text appended after the review and a file that is not a review.

Reviewer: sonnet-high

### Run Digest

- Response length: 3137 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 251112 / 198738 / 52364 / 7367 / not computed
- Duration: 49.4 s
- Cost: $0.30
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
