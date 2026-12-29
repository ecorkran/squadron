---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 463
  url: https://github.com/ecorkran/squadron/pull/463
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/463
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 4fbc973f29f8a47008e88dfe2d95797f9a8033d7
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/review/stale_parts.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/cli/commands/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/cli/commands/review_recipe.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/review/persistence.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pipeline/actions/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pipeline/actions/review_outputs.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pipeline/commit_plan.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pr/inputs.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pr/tasks.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pipeline/sources.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/cli/commands/review_revise.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pipeline/loop_collapse.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pipeline/branch_commits.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/metrology/capture.py"
searches:
  - "grep def archive_existing_review|def save_review_result|def review_file|class SliceInfo|def resolve_slice_info|ARCHIVE_SUBDIR in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron"
  - "grep \\.paths\\b|class _Persist|class ReviewPersist|def run\\(self, result|whole_breakdown|persist = |SaveOutcome\\. in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron"
  - "grep def _run_part|def _gated_parts|def _unreviewed_round|def _review_part|REVIEW_FILE\\b|save_review_result|save_provider_failure|def _save|def fold_review_parts in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron"
  - "grep def review_artifact_stems in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/review/template_inputs.py"
  - "grep review\\.tasks|reviews_dir.*glob|\\.part-|part-\\*|review_stems|review_artifact_stems in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron"
  - "grep archive_stale_parts|stale_parts|unsplit_stem in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab"
  - "grep \\.contains\\(|is_archived_review|is_replaced_part|subject_paths\\(|_archived_reviews in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron"
  - "grep def test_split_tasks_stage_every_part_review_and_report_the_worst in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/tests/pipeline/test_commit_plan_builder.py"
  - "grep def _resolve_slice_inputs in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/pipeline/actions/review.py"
  - "grep VERDICT_RANK: dict in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-463-d639b0ab/src/squadron/review/parts.py"
turns: 29
promptTokens: 487234
cachedTokens: 405272
cacheWriteTokens: 81948
completionTokens: 13145
durationSeconds: 83.7
costUsd: 0.501006
squadronVersion: 0.26.13
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Split review parts appear twice in the commit plan"
    location: "src/squadron/pipeline/commit_plan.py:162-168"
  - id: F002
    severity: note
    category: correctness
    summary: "`--json` runs and `.json` artifacts are only partly handled"
    location: "src/squadron/review/stale_parts.py:36-42"
  - id: F003
    severity: note
    category: correctness
    summary: "Parts stamped with different shas are not combined"
    location: "src/squadron/pr/inputs.py:174-182"
  - id: F004
    severity: pass
    category: correctness
    summary: "Archiving runs only after a complete whole-breakdown review"
    location: "src/squadron/cli/commands/review.py:1604-1608"
---

# Review: code — PR #463

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.5010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/squadron/review/stale_parts.py:43-49 | The clean-up's failure paths are untested |

## Findings

### [CONCERN] Split review parts appear twice in the commit plan

`is_replaced_part` excludes only the candidate being compared against (`c.repo_path != repo_path`), not every current candidate. With a split tasks review, `part-1` matches against the `part-2` candidate, and `part-2` matches against `part-1`.

Each dirty current part is therefore added by the `present` comprehension (line 244) and again by `_archived_reviews` (line 245 and line 308). `CommitPlan.paths` then holds every part twice.

The verdict is unaffected, because the second copy has `is_review=False`. The duplicates do reach the `git add` and `git commit` arguments and any output or count built from `plan.paths`.

The existing split test hides this by asserting `set(plan.paths) == {part_1, part_2}` (`tests/pipeline/test_commit_plan_builder.py:160`).

To fix it, return `False` when `repo_path` is already one of the candidates, and assert on the sorted list or on the length in the split test.

Reviewer: sonnet-high

### [NOTE] `--json` runs and `.json` artifacts are only partly handled

Staleness is judged by stem, ignoring the suffix:
- **Re-split with `--json`:** `sq review tasks <n> --json` writes only `.json` files. It can archive the old `.md` reviews whose stems are no longer written, although nothing the Context Forge gate reads replaces them. Old `.md` parts whose stems match stay, with their old verdicts.
- **Committing removals:** `is_replaced_part` (`src/squadron/pipeline/commit_plan.py:162`) accepts only `.md`. If a tracked `.json` review is archived during a pipeline run, its removal is left out of the commit.

Reviewer: sonnet-high

### [NOTE] Parts stamped with different shas are not combined

The worst-part rule applies only to parts with the same `reviewedSha`. Each part resolves its sha when it is saved. A commit made while a split review is running would give the parts different shas, and the newer part's verdict would then hide an older part's FAIL. The docstring says "of that sha", so this may be intended.

Reviewer: sonnet-high

### [PASS] Archiving runs only after a complete whole-breakdown review

- **CLI:** archiving requires a slice number and one saved path per part.
- **Pipeline:** `slice_info` is resolved only when there is no explicit `input` (`src/squadron/pipeline/actions/review.py:355`), so reviewing one file never archives the other parts.
- **Failures:** a provider failure raises before the archive step, and a failed save leaves the saved count short.
- **Preservation:** each old file is removed only after `archive_existing_review` has verified its copy.

Reviewer: sonnet-high

### Run Digest

- Response length: 3131 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 29
- Tokens — prompt / cached / cache write / completion / reasoning: 487234 / 405272 / 81948 / 13145 / not computed
- Duration: 83.7 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
