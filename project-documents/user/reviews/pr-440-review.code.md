---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 440
  url: https://github.com/ecorkran/squadron/pull/440
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/440
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: a07551604e6fb750b93443f60f38d004525605c9
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/review/saved_pr_review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/review/parsers.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/cli/commands/review_pr_judge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/tests/cli/test_review_pr_judge_apply.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/cli/commands/review_pr_from.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/review/coverage.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/review/section_coverage.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/CHANGELOG.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/docs/COMMANDS.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/cli/commands/review.py"
searches:
  - "grep drop_findings|merged_verdict|verdict_from_severities|verdict_from_findings|\\.complete\\b|complete= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src"
  - "grep \\.verdict = |verdict=Verdict\\.|replace\\([^)]*verdict in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron"
  - "grep --drop|#424|incomplete in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912"
  - "grep apply_coverage|apply_section_coverage|apply_\\w*coverage\\w*\\(|merged_verdict|finish_round\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron"
  - "grep def postable in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/tests/cli/pr_judge_support.py"
  - "grep def _loaded|def _payload|def _finding|\"complete\"|complete=|def test_drop|def test_.*drop|Verdict\\. in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/tests/review/test_saved_pr_review.py"
  - "grep recipe_complete|\"complete\"|review_complete in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron/review"
  - "grep \"complete\"|\"verdict\"|def to_dict|review_complete in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-440-49045912/src/squadron"
turns: 19
promptTokens: 330159
cachedTokens: 273577
cacheWriteTokens: 56568
completionTokens: 7556
durationSeconds: 53.3
costUsd: 0.32971
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "`--drop` and `--judge` now share the incomplete-review rule"
    location: "src/squadron/review/saved_pr_review.py:160-163"
  - id: F002
    severity: note
    category: correctness
    summary: "With nothing dropped, the judge path now trusts the incoming verdict"
    location: "src/squadron/cli/commands/review_pr_judge.py:148"
  - id: F003
    severity: note
    category: test-debt
    summary: "The \"nothing judged\" test no longer exercises `apply_judgement`'s verdict logic"
    location: "tests/cli/test_review_pr_judge_apply.py:135-142"
---

# Review: code — PR #440

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.3297 |

## Findings

### [PASS] `--drop` and `--judge` now share the incomplete-review rule

- **One rule:** `merged_verdict` now delegates to `merged_verdict_from_severities` (`src/squadron/review/parsers.py:175-185`). `drop_findings` uses the same function, which removes the duplicate copy that was in `apply_judgement`.
- **Older files:** `complete=None` maps to `True`, so files saved before slice 389 behave as before. `--judge` still refuses them (`src/squadron/cli/commands/review_pr_from.py:91-92`).
- **Tests and docs:** The new tests cover both the UNKNOWN and FAIL outcomes. The CHANGELOG entry and `docs/COMMANDS.md:207` match the behaviour.

Reviewer: sonnet-high

### [NOTE] With nothing dropped, the judge path now trusts the incoming verdict

The removed code recomputed the verdict of every incomplete review, even when the judge dropped nothing. `drop_findings` now returns early when there are no ids (`src/squadron/review/saved_pr_review.py:156-157`), so the incoming verdict stands.

I found no way for squadron itself to produce an incomplete review marked PASS or CONCERNS:
- Recipe results get their verdict from `merged_verdict`.
- The coverage caps only change a PASS.

Only a hand-edited or inconsistent `--from` file would reach this, with or without `--judge`. The docstring at `src/squadron/review/postable_review.py:27-28` says a post never shows an incomplete review as PASS. To enforce that for any input, take the early return only when `not wanted and review.complete is not False`.

Reviewer: sonnet-high

### [NOTE] The "nothing judged" test no longer exercises `apply_judgement`'s verdict logic

`drop_findings` now returns UNKNOWN before `_apply` runs, and `_apply(dropped, {})` passes that object straight through. The final assertion would hold even if the judge path had no incomplete-review rule. The first half also repeats the new test in `tests/review/test_saved_pr_review.py`.

If you make the change in the note above, give this test an input with `complete=False, verdict=Verdict.PASS` so it checks the guarantee. Otherwise it can be removed.

Reviewer: sonnet-high

### Run Digest

- Response length: 2379 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 19
- Tokens — prompt / cached / cache write / completion / reasoning: 330159 / 273577 / 56568 / 7556 / not computed
- Duration: 53.3 s
- Cost: $0.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
