---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 460
  url: https://github.com/ecorkran/squadron/pull/460
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/460
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 33048817fc4ae150de256c3c776f3c05120cb81b
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/review/config_only.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/cli/commands/review_pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/review/command_review/request.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/review/git_utils.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/data/templates/code.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/review/command_review/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/cli/commands/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/review/review_client.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/review/builders/code.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/benchmark/grade_review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/review/rounds/gating_scope.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/cli/commands/review_recipe.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/tests/cli/conftest.py"
searches:
  - "grep def command_exclusions|def changed_paths|def assert_reviewable_scope|diff_exclude_patterns|exclude_docs|DOC_EXCLU|CONFIG_ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron"
  - "grep def _run_review_command|def resolve_reviewer|template: ReviewTemplate \\| None|template=template|template = template|get_template\\(|def _execute_review|def review_with_recipe in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron"
  - "grep diff_exclude_patterns|get_template|assert_reviewable_scope|extract_diff|changed_paths|paths: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/recipes"
  - "grep diff_exclude_patterns|get_template|assert_reviewable_scope|extract_diff|changed_paths|changed_files|def check_judge|def run_judge in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/cli/commands"
  - "grep def apply_code_diff_scope|apply_code_diff_scope\\(|_run_git_diff_filenames|_extract_diff|def extract_diff_paths|get_template\\(.code|CODE\\.value|BuiltinReviewTemplate\\.CODE|def _inject|_run_git_diff\\b|def _git_diff in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron"
  - "grep package-lock|pnpm-lock|lockfile|lock file in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038"
  - "grep template_for_config_only|config.only|config-only in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038"
  - "grep \\.yaml|\\.json|\\.lock|\\.yml|\\.toml|docs.only|no code|config in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/tests/cli/test_review_pr.py"
  - "grep sq review pr|#62|config files|docs-only|nothing to review in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038"
  - "grep template in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/recipes/recipe_review.py"
  - "grep #62|docs\\.only|no source|config files|\\.json|\\.yaml in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/docs/COMMANDS.md"
  - "list_files tests/review/*config* in ."
  - "grep diff_exclude_patterns|commit_files\\(|def pr_review_repo|def worktree_is_the_checkout in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/tests"
  - "grep def template_behavior_hash in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/src/squadron/metrology/identity.py"
  - "grep parity|captured_review|def test_.*(scope|exclu|source|mixed|same) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-460-d722d038/tests/cli/test_review_pr.py"
turns: 30
promptTokens: 627567
cachedTokens: 536213
cacheWriteTokens: 91336
completionTokens: 10031
durationSeconds: 65.0
costUsd: 0.519795
squadronVersion: 0.26.12
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "JSON and YAML lockfiles and data files are now reviewed"
    location: "src/squadron/review/config_only.py:29"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "Shared narrowing is borrowed from the command-recipe module"
    location: "src/squadron/review/config_only.py:13"
  - id: F003
    severity: pass
    category: correctness
    summary: "The narrowed template is applied consistently"
    location: "src/squadron/cli/commands/review_pr.py:435-437"
---

# Review: code — PR #460

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.5198 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/squadron/review/config_only.py:27 | No test that a pull request with source files still hides its config |

## Findings

### [CONCERN] JSON and YAML lockfiles and data files are now reviewed

`command_exclusions(patterns, exclude_docs=False)` removes every `*.yaml`, `*.yml`, `*.toml` and `*.json` exclusion, so classification is by extension only. In `src/squadron/data/templates/code.yaml:110-123`, `*.lock` still hides `uv.lock`, but nothing else hides `package-lock.json`, `npm-shrinkwrap.json`, `pnpm-lock.yaml` or JSON data such as test fixtures.

- **Refusals that should stay:** a pull request changing only `package-lock.json` or only `data.json` is now reviewed instead of refused.
- **Large lockfiles:** a common `package.json` plus `package-lock.json` bump sends the lockfile to the reviewer. It is likely large enough to be cut by the per-file size limit.
- **Contradicted statements:** `config_only.py:4-5`, `CHANGELOG.md:19` and the PR body all say lockfiles and data stay hidden.

`src/squadron/benchmark/grade_review.py:59-62` already keeps `*.json` hidden when narrowing this template, because lockfiles are huge and a cut diff fails that review.

To fix it, keep the known lockfiles excluded in the narrowed list, defined once (for example `*package-lock.json`, `*npm-shrinkwrap.json`, `*pnpm-lock.yaml`). Then either exclude JSON data too or correct the three statements. The new tests use only `uv.lock`, so add a `package-lock.json` case.

The reverse case also follows from the extension rule: a pull request that only changes a pin in `requirements.txt` is still refused, because `*.txt` stays hidden.

Reviewer: sonnet-high

### [NOTE] Shared narrowing is borrowed from the command-recipe module

`command_exclusions` and `REVIEWED_CONFIG_PATTERNS` are documented as what Claude Code's `/code-review` command is given (`command_review/request.py:34-41`). They now also decide what every `sq review pr` reviewer sees on a config-only change. A change made for the command would silently change this behavior too.

`grade_review.py:62` holds a second, different set of visible patterns. Consider moving the config-format set next to the template logic, with a neutral name.

Reviewer: sonnet-high

### [PASS] The narrowed template is applied consistently

The copy is made before `assert_reviewable_scope`, and the same patterns go into `inputs["diff_exclude_patterns"]`. It is also passed to `_run_review_command(template=...)`, which hands it to both the single-model path and `CliRecipeReview`. The command recipe's `_exclusions` then works from the same narrowed list.

The template hash used in records does not include exclusion patterns, so narrowing does not change it.

Reviewer: sonnet-high

### Run Digest

- Response length: 3133 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 30
- Tokens — prompt / cached / cache write / completion / reasoning: 627567 / 536213 / 91336 / 10031 / not computed
- Duration: 65.0 s
- Cost: $0.52
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
