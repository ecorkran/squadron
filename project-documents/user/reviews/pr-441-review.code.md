---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 441
  url: https://github.com/ecorkran/squadron/pull/441
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/441
aiModel: sonnet-ember
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: dba0bb1f35f50f952bff7d9d959d13c3a2eaa5b5
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-441-bab60daa/tests/benchmark/recall/test_recipe.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-441-bab60daa/src/squadron/data/recipes/sonnet-ember.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-441-bab60daa/src/squadron/data/recipes/sonnet-high-behavior.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-441-bab60daa/src/squadron/data/recipes/ember-deepseek.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-441-bab60daa/src/squadron/recipes/recipe.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-441-bab60daa/docs/PIPELINES.md"
  - "tests/benchmark/recall/test_recipe.py"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_search.py"
  - "src/squadron/data/__init__.py"
  - "src/squadron/data/recipes/sonnet-ember.yaml"
  - "src/squadron/data/recipes/sonnet-high-behavior.yaml"
  - "src/squadron/data/recipes/ember-deepseek.yaml"
  - "src/squadron/data/recipes/claude-code-review.yaml"
  - "src/squadron/data/models.toml"
  - "src/squadron/data/models.toml"
  - "src/squadron/data/recipes/haiku-xhigh-x2.yaml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "pyproject.toml"
  - "src/squadron/review/default_reviewer.py"
  - "tests/recipes/test_identity_pins.py"
  - "tests/pipeline/test_classification.py"
  - "tests/pipeline/test_classification.py"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "CHANGELOG.md"
  - "docs/PIPELINES.md"
  - "docs/COMMANDS.md"
  - "README.md"
searches:
  - "list_files **/*ember* in ."
  - "grep sonnet-ember|sonnet-high-behavior|muse-ember|ember-deepseek in ."
  - "list_files src/squadron/recipes/*.py in ."
  - "grep sonnet-ember in ."
  - "grep ember|^\\[sonnet-high\\]|aliases\\.sonnet-high|haiku in src/squadron/data/models.toml"
  - "grep sonnet-ember|## Recipe reviews|sonnet-high-behavior in docs/PIPELINES.md"
  - "grep ember-deepseek in ."
  - "grep dedupe in src/squadron/recipes/recipe_runner.py"
  - "list_files * in ."
  - "grep sonnet-ember|sonnet-high-behavior|muse-ember in ."
  - "grep def data_dir in src"
  - "list_files * in src/squadron/data"
  - "list_files * in src/squadron/data/recipes"
  - "grep muse-ember|sonnet-high in src/squadron/data/models.toml"
  - "grep sonnet-ember in ."
  - "grep ember-deepseek in src"
  - "grep haiku-xhigh-x2 in src"
  - "grep dedupe in src/squadron/review"
  - "grep StageKind\\.DEDUPE|dedupe.*stage|def.*dedupe in src/squadron"
  - "grep sonnet-high-behavior in src"
  - "grep CODE_REVIEW_RECIPE in src"
  - "grep ember-deepseek in tests"
  - "grep SHIPPED in tests"
  - "grep shipped_recipes_dir\\(\\)\\.glob|SHIPPED_DIR\\.glob in src"
  - "grep recipes/ in pyproject.toml"
  - "grep sonnet-high-behavior\\.yaml|haiku-line-pass\\.yaml in ."
  - "grep Known recipes|known_recipe_names|known: in tests"
  - "grep claude-code-review in tests"
  - "grep PIPELINES\\.md|recipe.*docs|docs.*recipe in tests"
  - "grep def load_benchmark_recipes in src"
turns: 35
promptTokens: 1191617
cachedTokens: 945059
cacheWriteTokens: 50995
completionTokens: 17947
reasoningTokens: 11059
durationSeconds: 97.1
costUsd: 0.278348
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Recipe is valid and matches its description"
    location: "src/squadron/data/recipes/sonnet-ember.yaml:4-12"
  - id: F002
    severity: pass
    category: test-debt
    summary: "Test pins the recipe against the default"
    location: "tests/benchmark/recall/test_recipe.py:228-237"
  - id: F003
    severity: note
    category: other
    summary: "A failure of either reviewer leaves the review incomplete"
    location: "src/squadron/data/recipes/sonnet-ember.yaml:5"
  - id: F004
    severity: pass
    category: test-debt
    summary: "Test pins sonnet-ember to the default recipe plus muse-ember and haiku dedupe"
    location: "tests/benchmark/recall/test_recipe.py:228-238"
  - id: F005
    severity: pass
    category: correctness
    summary: "Shipped recipe is a valid two-reviewer dedupe recipe with existing aliases"
    location: "src/squadron/data/recipes/sonnet-ember.yaml:4-12"
  - id: F006
    severity: pass
    category: correctness
    summary: "No default reviewer or pipeline was changed to the new recipe"
    location: "src/squadron/review/default_reviewer.py:14"
  - id: F007
    severity: pass
    category: documentation-drift
    summary: "Recipe documentation states both credentials, opt-in status, and unbenchmarked caveat"
    location: "docs/PIPELINES.md:323"
---

# Review: code — PR #441

**Verdict:** PASS
**Model:** sonnet-ember

## Recipe

Recipe `sonnet-ember`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.2581 |
| review muse-ember | review | muse-ember | meta/muse-ember-1.1 | ok | 4 findings | $0.0202 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

## Findings

### [PASS] Recipe is valid and matches its description

- **Loader rules:** `name` matches the file name, and the two reviewers are distinct. With `dedupe` set and no `combs` or `pool`, two single runs satisfy the checks in `src/squadron/recipes/recipe.py:227-241`.
- **Aliases:** `sonnet-high`, `muse-ember` and `haiku` are all defined in `src/squadron/data/models.toml`.
- **Parity with the default:** `keep_categories` is the same list as in `sonnet-high-behavior.yaml`.
- **Docs:** `docs/PIPELINES.md:323` and `CHANGELOG.md:19` describe the recipe as opt-in and state the Claude login and `OPENROUTER_API_KEY` requirements.

Reviewer: sonnet-high

### [PASS] Test pins the recipe against the default

The test compares the whole `Recipe` model with a copy of `sonnet-high-behavior` that changes only `name`, `reviewers` and `dedupe`. It will therefore catch drift in any other field, such as `keep_categories` or `reviewer_options`. This is stricter than the neighbouring `ember-deepseek` test, which checks selected fields.

The `SHIPPED` set at `tests/benchmark/recall/test_recipe.py:45` includes the new name, so the existing test that loads every shipped recipe covers it too.

Reviewer: sonnet-high

### [NOTE] A failure of either reviewer leaves the review incomplete

`docs/PIPELINES.md:348` says that with two reviewers, either one failing makes the review incomplete. An OpenRouter outage or a `muse-ember` error would therefore leave a `sonnet-ember` review incomplete even if `sonnet-high` succeeded. This is existing behaviour for two-reviewer recipes and needs no change here.

Reviewer: sonnet-high

### [PASS] Test pins sonnet-ember to the default recipe plus muse-ember and haiku dedupe

The new test asserts full `Recipe` equality against `sonnet-high-behavior` with only `name`, an appended `muse-ember` reviewer, and `dedupe: haiku` changed, so any drift in pool/combs/options/filter fails. Adding `"sonnet-ember"` to `SHIPPED` at tests/benchmark/recall/test_recipe.py:45 also enrolls the file in the generic shipped-set test at line 152, which loads every shipped YAML and checks names match file stems.

Reviewer: muse-ember

### [PASS] Shipped recipe is a valid two-reviewer dedupe recipe with existing aliases

The YAML declares `reviewers: [sonnet-high, muse-ember]`, `dedupe: haiku`, and the same five `keep_categories` as `sonnet-high-behavior.yaml`, satisfying the exactly-two-runs, no-combs/no-pool rule in `Recipe._check_repeat_and_dedupe` (src/squadron/recipes/recipe.py:227). Both reviewer aliases exist in src/squadron/data/models.toml (`sonnet-high` at line 114, `muse-ember` at line 574), as does the `haiku` dedupe alias used by the other shipped dedupe recipes.

Reviewer: muse-ember

### [PASS] No default reviewer or pipeline was changed to the new recipe

`CODE_REVIEW_RECIPE` remains `"sonnet-high-behavior"`, and the shipped pipelines still name it (e.g. src/squadron/data/pipelines/P6.yaml:15). `sonnet-ember` appears only in its recipe file, the test, and documentation, matching the opt-in claim in the PR body.

Reviewer: muse-ember

### [PASS] Recipe documentation states both credentials, opt-in status, and unbenchmarked caveat

The shipped-recipes list says `sonnet-ember` needs a Claude login and `OPENROUTER_API_KEY`, that no pipeline uses it by default, how to select it, and that the recipe itself has not been benchmarked with `muse-ember` less precise alone — consistent with the recipe file's own header comment at src/squadron/data/recipes/sonnet-ember.yaml:1-3.

Reviewer: muse-ember

### Run Digest

- Response length: 3973 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 35
- Tokens — prompt / cached / cache write / completion / reasoning: 1191617 / 945059 / 50995 / 17947 / 11059
- Duration: 97.1 s
- Cost: $0.28
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
