---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 470
  url: https://github.com/ecorkran/squadron/pull/470
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/470
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: dfa965635fafc60ef1a6310633621be695e61dcd
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-470-0f74d952/tests/docs/doc_examples.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-470-0f74d952/tests/docs/test_cheat_sheet.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-470-0f74d952/docs/CHEATSHEET.html"
searches:
  - "grep \\bsq\\b|\\bcf\\b|<br|<span|<code|<style|<script|&nbsp;|&# in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-470-0f74d952/docs/CHEATSHEET.html"
  - "grep extract_examples|parse_example|extract_html_examples|cheat.?sheet|CHEATSHEET in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-470-0f74d952"
  - "grep --version|@app\\.callback|invoke_without_command in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-470-0f74d952/src/squadron/cli"
turns: 7
promptTokens: 119382
cachedTokens: 86662
cacheWriteTokens: 32712
completionTokens: 4855
durationSeconds: 35.9
costUsd: 0.188434
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: note
    category: test-debt
    summary: "The completeness test compares counts from two different patterns"
    location: "tests/docs/test_cheat_sheet.py:18-20"
  - id: F002
    severity: note
    category: test-debt
    summary: "Options mentioned outside a full `sq` command are not checked"
    location: "docs/CHEATSHEET.html:283"
---

# Review: code — PR #470

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.1884 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/docs/doc_examples.py:69-79 | Inline markup silently truncates a command, and both tests still pass |

## Findings

### [NOTE] The completeness test compares counts from two different patterns

The raw-HTML count uses `\bsq\s+[a-z]`, while the extractor matches `^sq\s`.
- A command such as `sq --version` would be extracted but not counted, so the test would fail for the wrong reason.
- Because only totals are compared, one extra extraction of that kind could also hide one command the extractor missed.

Using `\bsq\s` for the raw count would bring the two patterns closer together.

Reviewer: sonnet-high

### [NOTE] Options mentioned outside a full `sq` command are not checked

The page says "add `--path` to locate its YAML" about `sq pipelines show example`. `--path` appears in no complete `sq` command on the page, so removing or renaming it would not fail the test. Writing it as `sq pipelines show example --path` would bring it under the check.

Reviewer: sonnet-high

### Run Digest

- Response length: 1388 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 7
- Tokens — prompt / cached / cache write / completion / reasoning: 119382 / 86662 / 32712 / 4855 / not computed
- Duration: 35.9 s
- Cost: $0.19
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
