---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 462
  url: https://github.com/ecorkran/squadron/pull/462
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/462
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 59960e753c9fdbe18c70e765a3d8f281b2a7a185
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/pipeline/loop_collapse.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/pipeline/commit_plan.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/pipeline/loop_ledger.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/tests/pipeline/test_loop_collapse.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/pipeline/actions/commit.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/CHANGELOG.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/project-documents/ai-project-guide/project-guides/guide.ai-project.process.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/docs/PIPELINES.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/data/pipelines/P5.yaml"
searches:
  - "grep collapse_message|collapse_completed_loop|collapse_loop_commits|round_commit_params|foreign_commit|commit_each_iteration in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f"
  - "grep def artifact_paths in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/events/builtin/artifact_paths.py"
  - "grep [Cc]ommit|DEVLOG|slice plan in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/pipeline/steps/phase.py"
  - "grep collapse|pre-collapse in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f"
  - "grep collapse|replaced by one|one commit in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/docs/PIPELINES.md"
  - "grep collapse|#375|#462 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/CHANGELOG.md"
  - "grep [Cc]ommit in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/data"
  - "grep DEVLOG|slice plan|check.?off|[Cc]ommit in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/project-documents/ai-project-guide/project-guides"
  - "grep _commit_params|def round_commit_params|SUBJECT_PARAM in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/pipeline/loop_commit.py"
  - "grep def review_artifact_stems in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/review/template_inputs.py"
  - "grep task_files in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/src/squadron/review/persistence.py"
  - "grep uncollapsed|own commits|pre-collapse in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/docs"
  - "grep update its entry|nnn index|DEVLOG|slice plan in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-462-fd7c615f/project-documents/ai-project-guide/project-guides/prompt.ai-project.system.md"
turns: 23
promptTokens: 513765
cachedTokens: 439141
cacheWriteTokens: 74610
completionTokens: 9060
durationSeconds: 58.8
costUsd: 0.433633
squadronVersion: 0.26.13
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The loop's own commits can be treated as foreign, so the loop does not collapse"
    location: "src/squadron/pipeline/loop_collapse.py:183"
  - id: F002
    severity: note
    category: test-debt
    summary: "The new tests cover only the design subject"
    location: "tests/pipeline/test_loop_collapse.py:425"
  - id: F003
    severity: pass
    category: error-handling-observability
    summary: "The refusal and git failure handling fit the existing contract"
    location: "src/squadron/pipeline/loop_collapse.py:293-309"
---

# Review: code — PR #462

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.4336 |

## Findings

### [CONCERN] The loop's own commits can be treated as foreign, so the loop does not collapse

`foreign_commit` refuses the whole collapse if any claimed commit touches neither the artifact nor a review. The docstring at `loop_collapse.py:173-174` says every commit of a loop writes one of them. These paths break that:

- **The pipeline's own commit.** `build_commit_plan` stages every dirty candidate, including the slice plan, `DEVLOG.md` and, for tasks, the slice design (`commit_plan.py:247`, `commit_plan.py:361-367`). `CommitAction` commits whenever that list is non-empty (`commit.py:136`). If the dispatch agent commits the document itself and leaves the DEVLOG or plan entry dirty, the phase step's commit holds only those files. The ledger claims it, and the new check refuses.
- **An agent's separate commit.** The ledger also claims the dispatch agent's commits. The design prompt tells the agent to update the slice plan entry (`prompt.ai-project.system.md:268`), and DEVLOG entries are standing practice. A separate commit for either one blocks the collapse.
- **A tasks loop editing the design.** The code already notes that resolving a tasks review "routinely edits the design" (`commit_plan.py:352`). A commit of only the design is now refused.
- **A split or renamed task file (narrower).** Artifact candidates come from the current `task_files`. If a later round splits or renames the file, an earlier commit of only the old name no longer matches.

No work is lost in any of these cases. The loop leaves one commit per round and logs a warning that reads as if someone else had committed, which undoes what the collapse is for.

Keeping the plan and `DEVLOG.md` out of the path rule is reasonable for commits of unknown origin. The pipeline's own commits don't need that rule, because the commit action already reports their `sha` in its outputs. The ledger could record those shas, and `foreign_commit` could skip them. That fixes the first case, and the third and fourth when the pipeline made the commit. Agent-made commits would still be refused. If that is intended, correct the docstring to say so.

Reviewer: sonnet-high

### [NOTE] The new tests cover only the design subject

`_loop_params()` is fixed to `CommitSubject.DESIGN`, so `foreign_commit` is never run for a tasks or architecture loop. Nothing tests a commit holding only an archived review, which is the `is_archived_review` branch of `is_artifact_or_review`. No test covers a commit that the pipeline itself made with only context files.

Reviewer: sonnet-high

### [PASS] The refusal and git failure handling fit the existing contract

`foreign_commit` runs inside the existing `try`, so a failed `rev-list` or `diff-tree` becomes `GIT_FAILED`. A foreign commit becomes `REFUSED`, with its sha in the one warning that gets logged. Splitting out `collapse_scope` means the subject paths are built once and used by both the check and the message.

Reviewer: sonnet-high

### Run Digest

- Response length: 3249 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 23
- Tokens — prompt / cached / cache write / completion / reasoning: 513765 / 439141 / 74610 / 9060 / not computed
- Duration: 58.8 s
- Cost: $0.43
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
