---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 455
  url: https://github.com/ecorkran/squadron/pull/455
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/455
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: aa12a1e65cb8033b7400502a8f74fa951b67e087
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/pipeline/fix_issue.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/pipeline/actions/fix_context.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/pipeline/fix_prompt_args.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/pipeline/actions/commit.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/codehost/issue_text.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/cli/commands/fix_prompt_run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/data/prompts/fix.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/data/pipelines/fix-reviewed.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/cli/commands/commit_run_fix.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/tests/pipeline/actions/test_fix_context.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/cli/commands/run.py"
searches:
  - "grep outside.text|OUTSIDE_TEXT|OutsideText|left_out_commenters|LEFT_OUT|committed_paths|COMMITTED_PATHS|by_insider in ."
  - "grep IssueSnapshot\\(|IssueComment\\(|render_issue|get_issue\\b|\\.load\\(|IssueLoader|_fix-prompt|fix_context_args in ."
  - "grep IssueSnapshot\\(|IssueComment\\(|render_issue|get_issue\\b|\\.load\\(issue|IssueLoader|_fix-prompt|fix_context_args|to_issue_comment|to_issue_snapshot|FIX_CONTEXT|IssueTextLoader in ."
  - "list_files src/squadron/data/{prompts,pipelines}/*fix* in ."
  - "grep step_type: fix|- fix:|fix:$|outside in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/data"
  - "grep _fix-prompt|left_out|outside|refus in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/commands/sq/run.md"
  - "grep line-length|line_length in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117"
  - "grep paths|def fix_plan_from_context|def fix_revision_commit_plan in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/pipeline/fix_commit.py"
  - "grep def changed_paths in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/pipeline"
  - "grep outside.text|LEFT_OUT|left_out_commenters|by_insider=False in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/tests"
  - "grep authorAssociation in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/tests"
  - "grep step.done|outputs= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/src/squadron/cli/commands/run.py"
  - "grep authorAssociation|viewerDidAuthor in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-455-01c16117/tests/codehost/fixtures/gh"
turns: 25
promptTokens: 450493
cachedTokens: 386756
cacheWriteTokens: 63723
completionTokens: 11163
durationSeconds: 76.9
costUsd: 0.407024
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: note
    category: documentation-drift
    summary: "\"Insider\" is broader than \"can push\""
    location: "src/squadron/codehost/models.py:234-235"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "The fix prompt still says it holds the issue's full text"
    location: "src/squadron/data/prompts/fix.md:21"
  - id: F003
    severity: note
    category: other
    summary: "Prompt-only runs do not record the new outputs in run state"
    location: "src/squadron/pipeline/actions/fix_context.py:126"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "`literal_paths` now also means \"this is a fix\""
    location: "src/squadron/pipeline/actions/commit.py:238-241"
  - id: F005
    severity: pass
    category: security-hygiene
    summary: "Outsider text is filtered before rendering, and unknown authorship fails closed"
    location: "src/squadron/pipeline/fix_issue.py:83-109"
---

# Review: code — PR #455

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 6 findings | $0.4070 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/squadron/pipeline/actions/fix_context.py:90-95 | The new safety default and its wiring are untested at the action and CLI level |

## Findings

### [NOTE] "Insider" is broader than "can push"

The docstring says an insider can write to the repository, belongs to its organization, or is the signed-in user. The code at `github_parse.py:189` accepts any `COLLABORATOR`, which can include someone with only read or triage access. `MEMBER` likewise does not imply push access.

The behaviour matches `docs/PIPELINES.md` ("owner, member or collaborator"). However, the PR's reason for not guarding sensitive paths is that the text comes from "people who can already push", and that does not hold for these accounts.

Reviewer: sonnet-high

### [NOTE] The fix prompt still says it holds the issue's full text

The prompt says "Its full text is given below", which is no longer true when comments are left out. The agent is not told anything was omitted, so an insider comment referring to a removed one has no explanation. Rewording to "the text to work from is given below" would keep the no-fetch rule accurate.

Reviewer: sonnet-high

### [NOTE] Prompt-only runs do not record the new outputs in run state

The PR body says run state names the left-out commenters. In prompt-only mode, `sq _fix-prompt` prints only the prompt (`fix_prompt_run.py:83`), and `--step-done` records just the step and verdict (`run.py:1251`). Neither `left_out_commenters` nor `committed_paths` (`commit.py:240`) is saved there. The warnings are still logged.

Reviewer: sonnet-high

### [NOTE] `literal_paths` now also means "this is a fix"

A flag documented as controlling how git reads pathspecs now also decides whether `committed_paths` is recorded and logged. Both current callers are fix commits, so the behaviour is correct today. A later non-fix caller that wants literal pathspecs would pick up the fix reporting too.

Reviewer: sonnet-high

### [PASS] Outsider text is filtered before rendering, and unknown authorship fails closed

- **Order:** filtering happens before `render_issue`, so the prompt and `sha256` both reflect only the kept text.
- **Unknown authorship:** `_by_insider` treats a missing association as an outsider's.
- **Query and fixtures:** the query asks for `authorAssociation` and `viewerDidAuthor` on both the issue and its comments, and the recorded fixtures include both fields.
- **Failure visibility:** a refusal and a dropped comment are both logged at WARNING, and tests cover the refusal message and the left-out log.
- **Modes:** the SDK and prompt-only paths both default to `refuse`, as do `fix-reviewed.yaml` and the `_fix-prompt` option.

Reviewer: sonnet-high

### Run Digest

- Response length: 3089 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 25
- Tokens — prompt / cached / cache write / completion / reasoning: 450493 / 386756 / 63723 / 11163 / not computed
- Duration: 76.9 s
- Cost: $0.41
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
