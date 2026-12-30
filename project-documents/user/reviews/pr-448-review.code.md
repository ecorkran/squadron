---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 448
  url: https://github.com/ecorkran/squadron/pull/448
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/448
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 33c04f7fc9e7d7f709c603218d367d269bdf5d64
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/cli/commands/review_pr_post.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/codehost/worktree.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/cli/commands/review_pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/cli/commands/review_pr_from.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/codehost/github_parse.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/review/pr_comment.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/docs/PR-MARKERS.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/codehost/refs.py"
searches:
  - "grep ScratchWorktree\\(|run_judge\\(|compose_summary\\(|compose_comment\\(|post_review\\(|is_cross_repository|author_login|submodule in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src"
  - "grep identify_operator|def _nested_login|DELETED_AUTHOR_LOGIN|login= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/codehost"
  - "grep PASS|[Ss]ubmodule|--post|approval|no blocking in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/docs"
  - "grep \"fetch\"|\"diff\"|recurse|isCrossRepository in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron"
  - "grep def judge_record|def apply_judgement|print|PASS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron/cli/commands/review_pr_inline.py"
  - "grep DIFF_FORMAT_FLAGS|--submodule|diff\\.submodule in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/src/squadron"
  - "grep def patch_host_with_hybrid_runner|class HybridRunner|def judge_harness|def real_checkout|def hosts_file in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-448-eb67fa32/tests"
turns: 16
promptTokens: 376067
cachedTokens: 277140
cacheWriteTokens: 98917
completionTokens: 8634
durationSeconds: 57.4
costUsd: 0.512065
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "Fork pull requests can still reach submodules through fetch and diff"
    location: "src/squadron/codehost/worktree.py:339-346"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "A missing `isCrossRepository` now allows the submodule fetch"
    location: "src/squadron/codehost/github_parse.py:123"
  - id: F003
    severity: note
    category: other
    summary: "Per-finding `[pass]` labels still appear on another author's pull request"
    location: "src/squadron/review/pr_comment.py:89-90"
  - id: F004
    severity: pass
    category: correctness
    summary: "Author detection and fork gating are consistent and tested"
    location: "src/squadron/cli/commands/review_pr_post.py:203-204"
---

# Review: code — PR #448

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.5121 |

## Findings

### [CONCERN] Fork pull requests can still reach submodules through fetch and diff

The new branch skips `git submodule update` for forks, but two other git calls can still touch submodules.

1. **Fetch.** The pull request fetch at `src/squadron/codehost/refs.py:125` is `git fetch --no-tags` without `--no-recurse-submodules`. Git's default `fetch.recurseSubmodules=on-demand` fetches in an already populated submodule when the fetched commits move its pointer. A fork can therefore still cause a submodule fetch with the operator's credentials. The other fetch, at `src/squadron/codehost/head_resolution.py:127`, has the same shape.
2. **Diff.** `DIFF_FORMAT_FLAGS` (`src/squadron/review/rounds/changed_lines.py:25`) does not pin `--submodule=short`. The judge's diff runs in the operator's own checkout (`src/squadron/cli/commands/review_pr_judge.py:172-174`). If the operator has `diff.submodule=diff` or `log` set, a fork that moves a submodule pointer can put private submodule content or commit subjects into the judge's prompt. From there it could be quoted in a public comment. An older pointer value is visible in the superproject's history, so the author does not need access to the private repository.

The second path depends on the operator's git configuration. It also contradicts the comment at `review_pr_judge.py:171`, which says those settings must not change what the judge is sent.

To fix it:
- Add `--no-recurse-submodules` to the pull request fetches.
- Add `--submodule=short` to `DIFF_FORMAT_FLAGS`, and check the other diffs that feed a reviewer prompt.
- Extend `tests/cli/test_review_pr_submodules.py` with a fork that moves the pointer. It currently leaves the submodule untouched.

Reviewer: sonnet-high

### [NOTE] A missing `isCrossRepository` now allows the submodule fetch

`bool(node.get("isCrossRepository"))` turns a missing or null field into `False`, which means "fetch submodules". The field used to be informational and now controls a security decision. The query requests it (`github_queries.py:21`), so the risk today is low. Reading it with `require`, as the neighbouring fields are read, would make drift fail loudly instead of failing open.

Reviewer: sonnet-high

### [NOTE] Per-finding `[pass]` labels still appear on another author's pull request

The heading hides `PASS`, but `_render_finding_line` still prints `**[pass]**` for findings with pass severity. Their summaries are model text that the author can influence. `test_another_authors_review_is_no_approval` asserts `"PASS" not in body`, but that check is case-sensitive. The "Not an approval" line limits the effect, so change this only if pass findings should be relabelled or left out for other authors.

Reviewer: sonnet-high

### [PASS] Author detection and fork gating are consistent and tested

`own_pull_request` compares the live author with the identified operator, and an empty author (deleted account) counts as someone else. It reaches both the plain and `--inline` summaries, including the size-budget calculation in `_summary_body`. The tests cover own, other and deleted authors with and without `--inline`. They also cover fork and same-repository submodule handling for a new review, `--no-tools --judge` and `--from`.

Reviewer: sonnet-high

### Run Digest

- Response length: 3557 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 16
- Tokens — prompt / cached / cache write / completion / reasoning: 376067 / 277140 / 98917 / 8634 / not computed
- Duration: 57.4 s
- Cost: $0.51
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
