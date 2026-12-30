---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 467
  url: https://github.com/ecorkran/squadron/pull/467
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/467
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 6280bf78e3878f0462250f8df7c79c279aab4ae0
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/replay/outcome.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/replay/report.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/cli/replay_report_views.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/replay/runner.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/replay/judging.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/cli/replay_views.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/project-documents/user/slices/177-slice.producer-replay-and-pairwise-judging.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/tests/replay/test_report.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/tests/replay/test_judging.py"
searches:
  - "grep parent_conflict|ParentConflict|PARENT_CONFLICT|paused_on_parent_conflict|ReplayOutcome in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776"
  - "grep paused_on_parent_conflict|paused_not_converging|def _paused|def paused_step|def paused_loop in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/pipeline/state.py"
  - "grep \\.outcome\\b|ReplayOutcome|accepted_of|\\.failed\\b|ConfigRow\\(|parent_conflicts|\"failed\"|\"exhausted\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron"
  - "grep exhausted|parent_conflict|accepted_of|outcome.*failed|failed.*accepted in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776"
  - "grep ReplayOutcome\\.|replay\\.outcome|r\\.outcome|accepted_of|record\\.outcome|\\.outcome (is|==|!=|in)|reading\\.outcome|outcome\\.value in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron"
  - "grep parent_conflict|parent conflict in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/pipeline/executor.py"
  - "grep parent_conflict|exhausted|FAILED|outcome in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/tests/replay/test_outcome.py"
  - "grep def _paused_before_round_two in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/tests/replay/test_outcome.py"
  - "grep parent_conflict|class CheckpointState|compared_reviews|def not_converging|question:  in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/pipeline/state.py"
  - "grep ## D4|### D4|\\*\\*D4|D4\\b|exhausted|not `failed`|`accepted`.*`failed`|accepted_of|replay report in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/project-documents/user/slices/177-slice.producer-replay-and-pairwise-judging.md"
  - "grep replay report|replay run|replay judge in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/docs"
  - "grep def write_replay|def list_replays|ProducerReplay\\.model_validate|schema_version|CHECK ?\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/metrology"
  - "grep parent_conflicts|\"rows\"|asdict|def _as_json|--json in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/cli/commands"
  - "grep on_parent_conflict in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/data/pipelines"
  - "grep ReplayOutcome|parent_conflicts|outcome= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/tests"
  - "grep json|asdict in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-467-c3b88776/src/squadron/cli/commands/replay_report.py"
turns: 27
promptTokens: 510884
cachedTokens: 450762
cacheWriteTokens: 60104
completionTokens: 9726
durationSeconds: 62.3
costUsd: 0.383338
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: note
    category: correctness
    summary: "Paused runs still count toward `n`, median cost and median time"
    location: "src/squadron/replay/report.py:194-200"
  - id: F002
    severity: pass
    category: correctness
    summary: "Outcome classification and report counts"
    location: "src/squadron/replay/outcome.py:116-137"
---

# Review: code — PR #467

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3833 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | src/squadron/replay/outcome.py:134 | Slice 177 design tables do not include the new outcome |
| sonnet-high | test-debt | CONCERN | tests/replay/test_report.py:127-133 | Two behaviors of the new outcome are not pinned by tests |

## Findings

### [NOTE] Paused runs still count toward `n`, median cost and median time

- **Failed column:** it renders as `failed/n` (`replay_report_views.py:79`), and `n` includes paused runs. One failure and one pause shows as `1/2`, although only one run gave a result for the config.
- **Medians:** `median_cost_usd` and `median_wall_seconds` include paused runs. A run paused before a later round stopped early, so it can make a config look cheaper and faster than the others.

The PR only promises to leave these runs out of the failed and accepted counts, so this may be intended.

Reviewer: sonnet-high

### [PASS] Outcome classification and report counts

- **Detection:** `paused_on_parent_conflict` (`pipeline/state.py:319-342`) is true only when the checkpoint recorded a question, belongs to this loop, and the loop's latest record is still paused.
- **Precedence:** checking it before exhaustion handles a conflict found at the last round (`executor.py:2417-2430`). A failed or paused phase step is still classed as `FAILED` first.
- **Report:** `accepted_of` subtracts the paused runs, `_original_row` sets the new field, and the line under the table appears only when the count is above zero.
- **Tests:** they cover a pause before a round, a pause at the last round, the counts and the rendered line.

Reviewer: sonnet-high

### Run Digest

- Response length: 1984 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 27
- Tokens — prompt / cached / cache write / completion / reasoning: 510884 / 450762 / 60104 / 9726 / not computed
- Duration: 62.3 s
- Cost: $0.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
