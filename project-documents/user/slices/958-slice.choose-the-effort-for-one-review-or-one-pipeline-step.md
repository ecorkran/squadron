---
docType: slice-design
slice: choose-the-effort-for-one-review-or-one-pipeline-step
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies:
- 931-tool-heavy-reviews-on-openai-compatible-models-effort-batched-reads-and-per-turn-usage
- 434-recipe-reviews-in-pipelines
- 484-background-reviews-and-review-tools
- 941-review-and-revise-loop-from-sq-review-max
- 957-claude-code-s-built-in-review-as-a-code-reviewer
interfaces: []
dateCreated: 20261230
dateUpdated: 20261230
status: complete
turns: 54
promptTokens: 4572153
cachedTokens: 4233316
cacheWriteTokens: 338789
completionTokens: 54982
durationSeconds: 466.5
costUsd: 4.657203
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 4.6572029
    completionTokens: 54982
revision_number: 1
---

# Slice Design: choose-the-effort-for-one-review-or-one-pipeline-step

## Overview

`sq review slice|arch|tasks|code|pr` take `--effort LEVEL`, and a pipeline step that names a model takes an `effort:` key. Either one replaces the effort of the model's alias for that review or step. The levels are the ones an alias takes: `none`, `low`, `medium`, `high`, `xhigh`.

A level someone asked for is either sent or refused before the run starts. To refuse correctly, squadron has to know which levels each model takes, so `models.toml` gains that fact (D3).

This is slice plan entry 51 and [issue #357](https://github.com/ecorkran/squadron/issues/357). It reverses 931 D2, which left the choice to aliases.

## Value

User-facing. Today, trying one review at another level means defining another alias in `models.toml`, for each model and each level. With this slice it is one flag or one line in a pipeline, and the review file says which level ran.

Effort: 3/5.

## Technical Scope

Included:

- `--effort` on the five review commands, with `--max`, `--background` and recipes.
- `effort:` on `dispatch`, `design`, `tasks`, `implement`, `fix`, `review` and `summary` steps, and inside a step's `review:` block.
- The levels each model takes, as an `effort_levels` field on aliases in `models.toml`.
- One pre-run check of every asked level, used by `sq run`, `--dry-run`, `--explain`, `--prompt-only` and `sq review --max`.
- The rule for steps that share the Claude session.
- Documentation of all of it.

Excluded:

- What the plan entry excludes.
- An effort param in the shipped pipelines. It would add a param to every run's record, against baseline criterion (a). A user copies the pipeline and adds the key.
- An `effort` argument on the MCP server's `start_review`. `start_pipeline` already passes a pipeline's params.
- Splitting `sq stats` outcome reports by level. The recipe and usage records hold the level that was sent.

## Dependencies

### Prerequisites

- 931 (complete): `Effort`, `AgentConfig.effort`, `ProviderCapabilities.applies_effort`, `ReviewResult.effort`.
- 434 (complete): recipe reviews through `resolve_review_model_ref` and `run_recipe_review`.
- 941, 957 and 484 (complete): the composed revise pipeline (D7), the rule that a command reviewer needs a level (D5), and the background worker (D7).

## Architecture

### Component Structure

| Component | Change |
|---|---|
| `models/aliases.py`, `data/models.toml` | The `effort_levels` field and its lookup, next to `model_effort`. `_parse_effort` becomes public and parses every level a user writes: an alias's `effort`, `effort_levels`, and a step's key. The function of the same name in `usage_capture`, which reads levels squadron stored, stays as it is. `effort_refusal(name, effort)` returns why a model cannot run at a level, or `None` (D3). `EffortRefusedError`. |
| `pipeline/resolver.py` | `resolve_full(..., effort=None)`, also for a model a pool picks: an asked level replaces the alias's and is checked with `effort_refusal`. |
| `recipes/model_ref.py` | `resolve_review_model_ref(..., effort=None)` checks every reviewer and returns the level on `RecipeRef.reviewer_effort` (D5). |
| `recipes/recipe_review.py`, `recipe_runner.py`, `recipe_merge.py` | Carry the level to the review stages (D5). The review file shows it (D8). |
| `pipeline/steps/{dispatch,summary,review,phase,fix}.py` | Accept `effort` and forward it as `step_effort`. Three places build a review's config from named keys and need it added: `ReviewStepType.expand`, the phase step's `review:` block, and `_review_config` in `fix.py`. `fix` also needs it in `_ALLOWED_KEYS`. |
| `pipeline/step_effort.py` (new) | The two key names and the one function that reads an asked level from a config. It imports no other pipeline module, so steps, actions, classification and the check can all use it. |
| `pipeline/control_params.py` | `step_effort` is reserved. |
| `pipeline/loader.py` | Refuses an unknown level, and the key where nothing reads it (D2). |
| `pipeline/effort_check.py` (new) | Walks every step at every depth and collects every refusal (D4). |
| `pipeline/classification.py` | Rows record the asked level and whether the step runs one-shot. `session_effort` follows D6. |
| `pipeline/run_session.py` | `classify_for_run` runs the check after `classify_pipeline` (D4). |
| `pipeline/executor.py` | The hook that opens a session mid-run opens it at the step's asked level (D6). |
| `pipeline/actions/{dispatch,review,summary}.py`, `actions/review_recipe.py` | Read `step_effort`, pass it on and report a refusal (D1, D4). The recipe step's usage record holds the level (D8). |
| `pipeline/prompt_renderer.py` | The commands it prints carry the asked level. |
| `pipeline/review_revise.py` | `build_review_revise_definition` takes an optional reviewer's level (D7). |
| `cli/commands/review*.py`, `cli/commands/run.py` | The option and its `--max` and `--from` rules; the `-p effort` refusals (D2). |

## Technical Decisions

### D1 — An asked level replaces the alias's level in the resolver
Status: decided

An asked level is a separate argument until the model is resolved, and then takes the alias's place in `ResolvedModel.effort`. It has to be separate until then because an asked level that cannot be sent is refused, while an alias's own is dropped with today's warning.

`EffortRefusedError` is not a `ModelResolutionError`. The review action answers that error by trying the default reviewer, which would hide the refusal.

The resolve calls that take the level are the ones that lead to a model call: both `resolve_full` calls in the dispatch action, both in the review action (the step's model and the default reviewer it falls back to), the one in the summary action, and the renderer's for dispatch and summary. They pass `effort=` only when the step has the key, so calls without it, and the tests that pin them, stay as they are.

`EffortRefusedError` joins the expected errors that become a failed result, or a printed error, with the message and no traceback: the lists in `ReviewAction.execute`, `DispatchAction.execute` and `_render_prompt_only_step` (`run.py`). The summary action has no such list and catches it around its resolve call.

Rejected: a temporary alias for each review, because its invented name would appear in records.

### D2 — Which steps take the key, and how it reaches the action
Status: decided

| Step | `effort:` applies to |
|---|---|
| `dispatch`, `summary`, `review` | The step's model call |
| `design`, `tasks`, `implement`, `fix` | The dispatch. The step's review has its own: `review: { template: code, effort: low }` |

`compact` does not take it: a compact always runs in the shared session, so the key could only repeat the session's level or be refused. Container steps (`each`, `loop`, `fan_out`) do not take it either; the steps inside them do.

An `effort` key where nothing reads it is an error in every run, not only with `--strict`. Other unknown keys are reported only with `--strict`, but this one would be a quiet drop. `validate_pipeline` calls the loader's effort check outside its `if strict:` branch. One walk through `_body_steps` checks both the key's place and the level. `unknown_key_errors` stays strict-only.

**The action's key is `step_effort`, not `effort`.** The executor merges the pipeline's params under every action's config. With `effort: "{effort}"` on one step and a param named `effort`, every other step's action would see `params["effort"]` and take the level too. Step types write `step_effort` only when the step has the key, and the name is reserved so no param can set it.

**Params.** The loader fills a placeholder from the pipeline's own defaults, so `sq run --validate` checks a default. A `-p` value is checked before the run starts and is stored with the run, so a resume uses the same level. An empty string means "not set", so a pipeline can declare `effort: ""` and leave the choice to `-p`.

**`-p effort=...` is refused where it would be ignored:** on a pipeline that declares no `effort` param (the pre-run check of D4 finds this from the run's params), and on a plain `--resume` (with or without `--prompt-only --next`), which keeps the run's stored params and reads no `-p`. `--resume` with `--flagged` or `--item` applies `-p`, so there it is checked as in a new run.

### D3 — `models.toml` says which levels a model takes, and an unknown model is refused
Status: decided

All three providers send an effort. What differs is the model, and a level it does not take is changed quietly on the way:

- OpenRouter maps an unsupported level to the nearest one. Its public model list (read 20261230) gives `glm-flash` only `low`, `high` and `max`, so `medium` would run as something else.
- Claude Code reports the levels of each model when it starts. Opus 4.6 has no `xhigh`, Haiku 4.5 takes no level, and the 5.5 and 5.6 models cannot turn thinking off, which is what `none` does on the SDK.

An alias gets an optional `effort_levels` list. The list that counts for a model is the alias's own, else that of the first alias with the same model id that sets one, the user's before the shipped. So a user's own alias of a shipped model needs no change. An empty list means the model takes no level. A list that is not a list of levels is skipped with a warning that names the alias and the file, as a bad `effort` is today.

`effort_refusal` refuses:

1. a level that is not in the model's list, naming the levels that are;
2. a model with no list, saying to add one.

Case 2 is strict on purpose. Sending an unverified level is the quiet drop that criterion (d) forbids, and the fix is one line in the user's file. An alias's own `effort` is not checked against the list.

Values for the shipped aliases, limited to squadron's five levels and read 20261230:

| Levels | Aliases |
|---|---|
| none, low, medium, high, xhigh | `luna-r`, `gpt54`, `gpt54-mini` |
| low, medium, high, xhigh | every Claude alias on a 5.x model, `astra`, `sol`, `luna`, `terra`, `codex`, `sol-r`, `minimax31-flash`, `minimax4`, `grok47`, `muse`, `muse-ember`, `gemini4-hydrogen`, `neon`, `neon-medium` |
| none, low, medium, high | `opus4` |
| low, medium, high | `sonnet4`, `gemini`, `gemini-flash` |
| none, low, high | `kimi3`, `deepseek4-flash`, `hy4` |
| low, high | `glm53`, `glm-flash`, `glm54` |
| none, high, xhigh | `deepseek4` |
| low, medium, xhigh | `qwen38` |
| none, low, medium, xhigh | `qwen38-27b` |
| Unset, because OpenRouter lists none | `gemma4`, `kimi27`, `ling-flash`, `mimo`, `mimo-flash`, `hy4-flash`, `qwen38-flash` |

Sources: Claude Code 2.1.357's `get_server_info()["models"]` (Anthropic's effort page for `sonnet4`, which it does not list), OpenRouter's `/api/v1/models`, the Codex SDK's `models()`, OpenAI's model pages, and Google's Gemini thinking page. That page lists `gemini-3.1-pro-preview`, of which `gemini` is the custom-tools variant.

Rejected: asking Claude Code and OpenRouter at the start of each run, which adds a process start and a network call and does not cover every shipped model.

### D4 — One check, before the run, over every step
Status: decided

`effort_check` takes the definition, the resolved params, the resolver and the classification, and returns every refusal: an unresolved or unknown level, a level the model does not take, and a conflict with the session (D6). For a pool it checks every member; for a recipe, every reviewer.

It walks the steps itself instead of reading the classification rows. Classification looks one level into a container, so it has no row for a dispatch inside a `loop` inside an `each`, which is how the plan batch pipelines are built. Making classification go deeper would change which runs open a session.

So a Claude dispatch that deep gets a session only when another step opens one. When none does and the deep step asks for a level, the check refuses it: at run time it would fail for want of a session, or run in one that opened at another level.

A `summary` reads its model only from its own `model` or the run's `model` param. Without one the session writes it, so the check does not take the pipeline's `model:` for it when that is another provider's.

`classify_for_run`, which every classified run path uses, calls it after `classify_pipeline` and raises its refusals together as one `ClassificationError`. So `effort_check` imports the session rules from `classification.py`, and nothing there imports it back. `--prompt-only` does not classify: it calls the check directly, without a classification, before it creates the run, and there any asked level on a Claude session step is refused (D7).

One path does not pass the check: `sq run --resume` of a run that `--prompt-only` started does not classify, and `--model` may name another model there. For that path the resolver refuses a level the resolved model does not take, and dispatch and summary compare `step_effort` with the session's level before the call and fail the step if they differ. Only a step with the key has `step_effort`, so an alias's own mismatch still gets today's warning from `usage_capture`, which does not change.

### D5 — On a recipe the level goes to its reviewers, by role
Status: decided

`RecipeRef` carries `reviewer_effort`, so both entry points (CLI and pipeline) get it from the function that already decides whether the recipe can run. Both entry points hold the ref and pass its level to `recipe_review_request`, which puts it on a new field, `RecipeReviewCall.reviewer_effort`. `_run_reviewer` sends that in place of the reviewer's own level. Nothing else reads the field, so combs, verifiers and dedupe keep their aliases' levels, and the recipe's plan and `stage_model` do not change.

The level cannot go into the plan's table of models, which is keyed by alias. In `haiku-line-pass`, `haiku` is both a reviewer and the dedupe model, and a change to the table would change both.

Every reviewer must take the level, or the review is refused and names the one that does not. For example, `ember-deepseek` at `medium` is refused because of `deepseek4-flash`.

A reviewer that runs Claude Code's `/code-review` needs a level other than `none` (957 D2). That rule reads the alias's level today. `_command_alias_reason` and the two functions above it now take the asked level and check it instead when there is one, so an alias without a level can run with `--effort low`, and `--effort none` is refused before the run. The loader passes the step's level the same way. The rule's text in `docs/PIPELINES.md` changes with it.

The recipe's hash does not change: the recipe is the same. Each stage's record already has the level it was sent.

### D6 — One run's Claude session has one level, and a key never changes another step
Status: decided

The level of the shared session is fixed when it opens, and a rotation keeps it. Today that is the level of the first session step's alias (#216). Now it is that step's asked level if it has one, whether the session opens at the start or, on the resume path in D4, through the executor's lazy hook. Before the run starts, the check refuses:

- a session step that asks for a level other than the session's;
- when the first step's key changes the session's level, any later dispatch or summary in the session that has no key and whose alias does not set that level. Without this, `effort: low` on one step would also lower the others, and the plan says the key is for that step only.

The step that opens the session is the row `session_effort` picks, and the check reads the session's level from there, so the two cannot disagree. A dispatch two containers deep has no row and never opens the session. If it has the key, its level is compared with the session's like any other step's.

So a pipeline with several Claude steps puts the same level on each of them, which one `{effort}` param does. `compact` has no level of its own and runs at the session's. Where no step has the key, the first alias decides and today's warning stays.

Not session steps, so free to use any level: reviews, steps on other providers, `allowed_tools: []` dispatches and `fan_out` branches, which both run one-shot. Classification counts the last two as Claude session steps today. When a session step has the key, `session_effort` skips them; without one, `session_effort` picks as it does now, for criterion (a). The lazy hook follows the same rule. It reads a step's `"{model}"` filled when it asks whose level counts, so a step on another provider never sets the session's level.

Rejected: a new session for a step at another level, because later steps rely on the conversation it would lose.

### D7 — `--max`, `--from`, and `--prompt-only`
Status: decided

- **`--max`**: `--effort` sets the reviewer's level in every round, as `--model` sets the reviewer. `build_review_revise_definition` gets an optional `review_effort`, `None` by default so its existing callers do not change, and puts the key on the leading review and on the loop's review. `effort` joins `MAX_SUPPORTED_OPTIONS`, which refuses every option it does not list. The reviser is unchanged.
- **`sq review pr --from`** refuses `--effort`, as it does `--model`: no review runs. `--judge` keeps its own level.
- **`--background`** needs nothing: the worker runs the same command line.
- **`--prompt-only`**: `sq review`, `sq _dispatch-run` and `sq _summary-run` commands carry the asked level. The two hidden commands send whatever level they are given, the alias's or the asked one, and check nothing: the check ran before the command was printed. A dispatch or summary on a Claude model, or one that names no model, runs in the user's own Claude Code session, whose level squadron cannot set, so an asked level there is refused before the run is created.

### D8 — What review files and records show
Status: decided

A single-model review, a dispatch and a commit trailer already show the level that was sent.

A recipe's review file shows its aliases but no level, so with `--effort low` it would say `sonnet-high` and nothing else. When a level was asked for, `merge_recipe` sets it as the merged `ReviewResult.effort`, which puts it in the file's `effort` key and the JSON output. The step's usage record holds it too, and the Recipe section gets one line under the stage table: `Reviewer effort for this review: low.` Without the flag or key, the file and the records are as they are now.

## Implementation Details

### API Contracts

```bash
sq review code 958 --effort medium
sq review slice 958 --model opus --effort low --max 2
```

```yaml
params:
  slice: required
  effort: ""            # not set unless -p effort=LEVEL is given
steps:
  - implement:
      phase: 6
      model: opus
      effort: "{effort}"
      review: { template: code, effort: medium }
```

```toml
[aliases.my-glm]
profile = "openrouter"
model = "z-ai/glm-5.3"
effort_levels = ["low", "high"]   # optional; what --effort and effort: may ask for
```

Messages, with the parts in braces filled in:

| Case | Message |
|---|---|
| Unknown level in a pipeline | `unknown effort '{value}'; valid: none, low, medium, high, xhigh` |
| Level the model does not take | `{alias} ({model}) does not take effort '{level}'; it takes {levels}` |
| Model with an empty list | `{alias} ({model}) takes no effort level` |
| Model with no list | `squadron does not know which effort levels {name} ({model}) takes; set effort_levels on an alias of that model in {path}` |
| Session conflict | `step '{step}' asks for effort {level}, but it shares the Claude session that step '{first}' opens at {session level}; one run's session has one level` |
| Step without the key in a session a key changed | `step '{first}' opens the Claude session at effort {session level}, which would change step '{step}'; give it the same effort` |
| Claude step too deep to open the session, and no other step opens one | `step '{step}' asks for effort {level}, but it is nested too deep to open the Claude session it runs in; a Claude step before it must open one at that effort` |
| Level or model without a value before the run | `step '{step}': effort '{value}' has no value before the run starts`, `step '{step}' asks for effort {level}, but its model '{model}' is not known before the run starts` |
| `effort` param nothing declares | `pipeline '{name}' has no 'effort' param, so 'effort' would do nothing; add effort: to a step of a copy` |
| `--effort` with no model to be found | `--effort needs a model; pass --model` |
| Key nothing reads | `'effort' has no effect on a {type} step`, and for a `summary` with `restore: true` the same with that addition |

An unknown `--effort` is Typer's own usage error, which lists the choices.

## Integration Points

### Consumes from Other Slices

- Only what Prerequisites lists. D5 extends 957's rule and D7 extends 941's options; neither changes what they do without a level.

## Success Criteria

### Functional Requirements

1. `--effort` on each of the five review commands sends that level instead of the alias's, and the review file shows it.
2. With the default code reviewer, or any recipe, the level reaches every reviewer and no other stage.
3. `effort:` works on the steps in D2, as a literal and as a param set with `-p`.
4. An unknown level is refused by the CLI, by `sq run --validate` and before a run starts, and the message lists the levels.
5. A level the model does not take, or whose support is unknown, is refused before any model call, with the reason.
6. A session step that asks for a level other than the session's is refused before the run starts. If the first session step asks, the session opens at that level, and no step without the key runs at another level because of it.
7. `--max`, `--background`, `--prompt-only` and `sq _dispatch-run` carry the level.
8. Without the flag or the key, the effort sent, the records, the review files and the rendered commands are the same as before.

### Technical Requirements

- `ruff format`, `ruff check` and `pyright` pass with zero errors.
- Tests cover each row of the D2 table, each refusal in D3, D4 and D6, and each entry point in D7. They assert on the `AgentConfig.effort` or session options that would be sent.
- A test checks that every `effort_levels` entry in the shipped `models.toml` is a valid level, and that every shipped alias with its own `effort` has it in its list.
- Existing tests that pin `expand()` and `resolve_full` calls pass unchanged. Two that pin a set this slice extends are updated: the `--from` option table in `tests/cli/test_review_pr_from.py` and the known keys in `tests/pipeline/steps/test_fix_step.py`.
- Updated: `docs/COMMANDS.md`, `docs/PIPELINES.md`, `commands/sq/review.md` and its Codex twin `commands/agents/sq-review/SKILL.md`, the header of `models.toml`, and `CHANGELOG.md`.

### Integration Requirements

- One live single-model review, one live default code review and one live pipeline run show the asked level in what they save.

### Verification Walkthrough

Run on 20261230 from the branch's checkout with `uv run sq` in place of `sq`; the output below is what each step printed. Messages wrap at the terminal's width. Steps 1, 2, 6 and 7 make model calls, so their verdicts, costs and token counts vary. Files go in a scratch directory outside the repository, `{scratch}` below.

1. **A document review at another level.** `haiku-xhigh` sets `xhigh`; the flag replaces it.

   ```bash
   sq review slice 958 --model haiku-xhigh --effort low --output json --no-save | jq '{model, effort}'
   ```

   ```json
   { "model": "claude-haiku-5-5", "effort": "low" }
   ```

2. **The default code reviewer, a recipe.**

   ```bash
   sq review code --diff HEAD~3 --effort medium --output-path {scratch}/958-code.json --output file -v
   jq '{model, effort}' {scratch}/958-code.json
   ```

   ```json
   { "model": "sonnet-high-behavior", "effort": "medium" }
   ```

   The Recipe section that `-v` prints ends its stage table with `Reviewer effort for this review: medium.` A `--diff` review has no slice number, so the command also says that no review file was saved.

   This run reviewed the slice's own code and found two bugs in it, which were then fixed; see D4 and D6.

3. **Refusals on the command line.** None makes a model call.

   ```text
   $ sq review slice 958 --effort hgh                                     (exit 2)
   Invalid value for '--effort': Value error, 'hgh' is not one of 'none', 'low', 'medium', 'high', 'xhigh'.
   $ sq review slice 958 --model glm-flash --effort medium                (exit 1)
   Error: glm-flash (z-ai/glm-5.3-flash) does not take effort 'medium'; it takes low, high
   $ sq review slice 958 --model gemma4 --effort low                      (exit 1)
   Error: squadron does not know which effort levels gemma4 (google/gemma-4-31b-it) takes; set effort_levels on an alias of that model in {home}/.config/squadron/models.toml
   $ sq review slice 958 --model sonnet --effort none                     (exit 1)
   Error: sonnet (claude-sonnet-5-6) does not take effort 'none'; it takes low, medium, high, xhigh
   $ sq review pr 1 --from /tmp/none.json --post --effort low             (exit 1)
   --effort cannot be used with --from: no review runs, so it would do nothing
   ```

   The last message is printed twice, as it is for every option `--from` refuses.

4. **Refusals in a pipeline.** `bad.yaml`:

   ```yaml
   description: a bad level and a misplaced key
   params:
     effort: hgh
   steps:
     - dispatch: { name: ask, model: sonnet, prompt: "Say hello.", effort: "{effort}" }
     - compact: { name: shrink, effort: low }
   ```

   `session.yaml`:

   ```yaml
   description: two levels in one Claude session
   steps:
     - dispatch: { name: first, model: sonnet, prompt: "Say one.", effort: low }
     - dispatch: { name: second, model: sonnet, prompt: "Say two.", effort: high }
   ```

   ```text
   $ sq run {scratch}/bad.yaml --validate                                 (exit 1)
   Validation errors for 'bad':
     steps[ask].effort: unknown effort 'hgh'; valid: none, low, medium, high, xhigh
     steps[shrink].effort: 'effort' has no effect on a compact step
   $ sq run {scratch}/session.yaml --dry-run                              (exit 1)
   Error: Pipeline classification failed — step 'second' asks for effort high, but it shares the Claude session that step 'first' opens at low; one run's session has one level
   ```

5. **Prompt-only commands.** `prompt.yaml`:

   ```yaml
   description: a level on a non-Claude dispatch
   steps:
     - dispatch: { name: ask, model: glm-flash, prompt: "Say hello.", effort: low }
   ```

   ```text
   $ sq run {scratch}/prompt.yaml --prompt-only | jq -r '.actions[].command'
   sq _dispatch-run --prompt-file {tmp_path} --model z-ai/glm-5.3-flash --profile openrouter --effort low --param run_id={run-id}
   ```

   With the model changed to `sonnet` it creates no run and exits 1:

   ```text
   Error: step 'ask': effort low cannot be set: in prompt-only mode 'sonnet' runs in your own Claude Code session, whose effort squadron cannot change; run the pipeline with `sq run`
   ```

   The first command leaves a run record; `sq runs prune {run-id} --yes` removes it.

6. **A live run with a param.** In a scratch git repository with one commit, `live.yaml`:

   ```yaml
   description: one step takes the param, the other does not
   params:
     effort: ""
   steps:
     - dispatch:
         name: write
         model: sonnet
         effort: "{effort}"
         prompt: "Create calc.py with one function add(a, b) that returns their sum, with type hints. Then commit it with git: git add calc.py && git commit -m 'feat: add calc'. Do nothing else."
     - review: { name: check, template: code, model: haiku-xhigh }
   ```

   The review names no slice, so it reads the commits the run made.

   ```bash
   sq run {scratch}/live.yaml -p effort=low
   sq stats run {run-id}
   ```

   ```text
     Step   Action    Model / effort       Turns  …
     write  dispatch  sonnet / low         2      …
     check  review    haiku-xhigh / xhigh  7      …
   ```

   The param did not reach the step without the key. The review file has `effort: xhigh`. The run also prints that review outcomes were not recorded, because a scratch repository has no remote to identify it by.

7. **A review through OpenRouter.** Needs `OPENROUTER_API_KEY`. It took more than five minutes.

   ```bash
   sq review slice 958 --model glm-flash --effort low --output json --no-save | jq '{model, effort}'
   ```

   ```json
   { "model": "z-ai/glm-5.3-flash", "effort": "low" }
   ```

### Test Cases

- `haiku-line-pass` at `low`: both reviewers get `low`; the dedupe call on `haiku` gets no level.
- `claude-code-review` at `none`: refused. At `low`: the command line starts `/code-review low`.
- A pipeline param named `effort` and one step with the key: the other steps' actions get no `step_effort`.
- `effort: ""` and `effort:` with no value: the same as no key.
- `effort: 3`: the unknown-level error.
- A pool whose members do not all take the level: refused, naming the member.
- A dispatch inside a `loop` inside an `each` with a level that conflicts with the session: refused before the run.
- An `allowed_tools: []` dispatch with a level other than the session's: runs at its own level.
- An `allowed_tools: []` dispatch or a `fan_out` comes first and a later session step asks for `low`: the session opens at `low`.
- First session step asks for `low`, a later one on `opus-high` has no key: refused before the run, naming both steps.
- A session opened by the lazy hook for a step that asks for `low`: opens at `low`.
- `sq run --resume <id> -p effort=high`: refused. The same resume without `-p` uses the stored level.
- `sq run P6 958 -p effort=low`: refused, because P6 declares no `effort` param.
- `-p effort=hgh` on a pipeline that declares `effort: ""`: `--dry-run` and a real run exit 1, list the levels and create no run.
- `effort: "{item.effort}"` inside an `each`: refused before the run, because it has no value yet. The same for a literal level on `model: "{item.model}"`.
- `effort:` on a `summary` with `restore: true`: refused by the loader.
- A review step with `effort: low` and no model: the default reviewer runs at `low`.
- A `--prompt-only` run at `low`, resumed with `sq run --resume` and `--model gemma4`: the dispatch, summary or review step fails with the message and no traceback.
- `EffortRefusedError` while `--prompt-only` renders a step: exit 1 with the message and no traceback.
- `--prompt-only` with `effort: low` on a dispatch that names no model: refused, and no run is created.
- `--prompt-only` for a step on `neon-medium` without the key: the command has `--effort medium`, as now.
- A first dispatch on `"{model}"` = `minimax4` asks for `low`, and a dispatch on `sonnet` inside a `loop` inside an `each` asks for `high`: refused before the run. The lazy hook does not open a session at the first step's `low`.
- A `summary` with `effort: low` and no model in a pipeline with `model: minimax4`: refused before the run.
- `effort_levels = "low"` or `["hgh"]`: a warning naming the alias and the file, and the list is skipped.
- `effort_levels = []`: any asked level is refused, saying the model takes none.
- A user alias that replaces a shipped one and has no `effort_levels`: the shipped list for that model id is used.

## Risk Assessment

### Technical Risks

- The lists in `models.toml` go out of date when a provider changes a model. A missing level is refused with a message that shows the list, and a user can correct it in their own file. A level that a provider removed would be sent and changed quietly, which is the remaining gap.

### Mitigation Strategies

- The header of `models.toml` states the source and the date of the lists, as it does for the output limits.

## Implementation Notes

### Development Approach

1. `effort_levels`, its values and `effort_refusal`, then the resolver argument.
2. The review commands with one model, then recipes, then `--max` and `--from`.
3. Step types, the reserved key and the loader's checks.
4. `effort_check`, the session's level and the guards in the actions.
5. `--prompt-only`, then the documentation and the walkthrough.

Each part leaves squadron working, since nothing changes until someone asks for a level.

### Special Considerations

- `Effort.none` is a real level and `None` means not set. Compare with `is None`, never by truth.
- A `fan_out` branch passes its model on as an id, not an alias, so the lookup by model id is what makes the key work there.
