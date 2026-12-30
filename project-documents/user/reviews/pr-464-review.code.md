---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 464
  url: https://github.com/ecorkran/squadron/pull/464
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/464
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 1948ca376f33bb470c05ab2db6e2fa5e5d3cb144
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/codehost/github_cli.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/codehost/github_parse.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/codehost/github_config.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/cli/commands/review_pr_post.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/cli/commands/pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/codehost/issue_text.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/pipeline/fix_issue.py"
searches:
  - "grep _nested_str|author\\{|author \\{|\"author\"|author_login|viewerDidAuthor|identify_operator|\\.login\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src"
  - "grep \"user\"\\]|user\\.json|\"api\", \"user\"|api user|GH_TOKEN|GITHUB_TOKEN|ghe\\.com in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c"
  - "grep read_gh_hosts|serves_host|DEFAULT_GITHUB_HOST|build_github_host|gh auth status|\"auth\", \"status\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src"
  - "list_files tests/**/{viewer,user}.json in ."
  - "grep line-length|line_length in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c"
  - "grep \"author\": *\\{|\\[bot\\]|__typename in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/tests"
  - "grep lower\\(\\)|casefold|hostname|host= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/codehost"
  - "grep viewer|user\\.json in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/tests/codehost/fixtures/gh/README.md"
  - "grep env=|os\\.environ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/core/process_runner.py"
  - "grep author_login|left_out_commenters|left_out|other_login|report_other_logins|\\.login\\b|operator_login in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron"
  - "list_files **/site-packages/rich/markup.py in ."
  - "list_files **/site-packages/rich/markup.py in /Users/manta/.local"
  - "grep (print|add_row)\\(.*(\\.error\\b|\\{error|state_error|result\\.error) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/cli"
  - "grep _render_terminal|\"show\"|pr\\b.*show|\"author\"|dependabot in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/tests/cli"
  - "grep \\.error\\b.*(rprint|print)|(rprint|console\\.print|_console\\.print)\\(.*(error|message) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-464-786e479c/src/squadron/cli/commands/run.py"
turns: 24
promptTokens: 485520
cachedTokens: 404874
cacheWriteTokens: 80632
completionTokens: 8950
durationSeconds: 58.8
costUsd: 0.454018
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`sq pr show` will likely strip the new `[bot]` suffix as Rich markup"
    location: "src/squadron/codehost/github_parse.py:75"
  - id: F002
    severity: pass
    category: correctness
    summary: "Login comparison is consistent for app and person sign-ins"
    location: "src/squadron/codehost/github_parse.py:66-75"
---

# Review: code — PR #464

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.4540 |

## Findings

### [CONCERN] `sq pr show` will likely strip the new `[bot]` suffix as Rich markup

`author_login` now returns logins such as `dependabot[bot]`. `_render_terminal` passes that string unescaped to a Rich table cell at `src/squadron/cli/commands/pr.py:450` (`header.add_row("author", resolved.author_login)`).

Rich reads string cells as console markup, and `[bot]` has the form of a style tag. It should be consumed, leaving the author shown as `dependabot`. That contradicts the PR description, which says `sq pr show` now displays `dependabot[bot]`. I'm relying on how Rich parses markup here; I didn't run it, and its source was outside the directory I can read.

The JSON output (`pr.py:419`) is not affected. The left-untouched comment report (`review_pr_post.py:98`) already escapes the author.

**Fix:** use `header.add_row("author", escape(resolved.author_login))`; `escape` is already used further down in the same function. Add a `pr show` test with a `Bot` author that asserts `[bot]` appears in the terminal output. The current tests check the parser's return value and thread matching, not what gets displayed.

Reviewer: sonnet-high

### [PASS] Login comparison is consistent for app and person sign-ins

The operator login is compared against authors in three places: summaries (`review_pr_post.py:88`, REST authors), threads (`review_pr_inline.py:109`, GraphQL authors) and the own-pull-request check (`review_pr_post.py:204`, GraphQL author). The GraphQL authors now get the `[bot]` suffix, so all three use the same form. `test_a_second_run_as_an_app_updates_its_summary_and_repeats_no_thread` covers the summary and thread cases.

Reviewer: sonnet-high

### Run Digest

- Response length: 1959 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 24
- Tokens — prompt / cached / cache write / completion / reasoning: 485520 / 404874 / 80632 / 8950 / not computed
- Duration: 58.8 s
- Cost: $0.45
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
