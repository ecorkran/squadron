---
docType: tasks
slice: choose-the-effort-for-one-review-or-one-pipeline-step
project: squadron
lld: user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md
dependencies:
- 931-tool-heavy-reviews-on-openai-compatible-models-effort-batched-reads-and-per-turn-usage
- 434-recipe-reviews-in-pipelines
- 484-background-reviews-and-review-tools
- 941-review-and-revise-loop-from-sq-review-max
- 957-claude-code-s-built-in-review-as-a-code-reviewer
projectState: 0.26.15 released; slice 958 implemented, not yet reviewed or merged
dateCreated: 20261230
dateUpdated: 20261230
status: complete
turns: 12
promptTokens: 2629413
cachedTokens: 2563784
cacheWriteTokens: 65615
completionTokens: 23961
durationSeconds: 349.2
costUsd: 1.516953
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 1.5169528000000003
    completionTokens: 23961
---

# Tasks: Choose the Effort for One Review or One Pipeline Step

## Context Summary

- `sq review slice|arch|tasks|code|pr` get `--effort LEVEL`, and pipeline steps that name a model get an `effort:` key. Either replaces the alias's effort for that review or step. A level someone asked for is sent, or refused before the run starts.
- The slice design (`lld` above) governs; a task cites the decision it implements (D1–D8). Read that part first. The message texts are in the design's API Contracts table.
- Order: what each model takes (1–2), the resolver (3), recipes (4), the review commands (5), the actions (6), prompt-only rendering (7), step types and loader (8), the session's level (9), the pre-run check (10) and its callers (11), `--max` (12), docs (13), live checks (14), validation (15).
- The step types start accepting the key in Task 8, after the actions and the renderer can honor it. Tasks 8 to 11 share one commit, so no commit accepts a key it does not check.
- **Decided here, with the design updated to match:**
  - A small leaf module, `pipeline/step_effort.py`, holds the key names and the one function that reads an asked level. Steps, actions, classification and the check all need it, and classification cannot import the check.
  - The refusal of `-p effort=...` on a pipeline without that param sits in the pre-run check, which sees the run's params on every path. The refusal on a plain `--resume` sits in `run.py`.
  - An asked level on a step whose model has no value before the run (`{item.model}`) is refused, like a level without a value.
  - In `--prompt-only`, a summary that names no model is refused like a dispatch that names none.
  - The live run in the walkthrough uses a scratch repository and a dispatch that commits, because a review without a slice reads the commits the run made.
- `Effort.none` is a real level and `None` means not set. Compare with `is None`, never by truth.
- **Existing tests:** mechanical updates (a changed signature, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- **Every task** ends with `ruff format`, `ruff check`, `pyright` (zero errors) and the touched area's tests passing.
- Next: slice plan entry 49 (slice 956) is still open; nothing depends on this slice.

## Task 1 — `effort_levels` on aliases (`models/aliases.py`)

- [x] **1.1 The field and its parser** (D3)
  - [x] `_parse_effort` becomes `parse_effort`; its body does not change. `_parse_effort` in `pipeline/usage_capture.py` reads stored values and stays as it is, under its name
  - [x] `ModelAlias` gets an optional `effort_levels`, a tuple of `Effort`. `_extract_metadata` reads it
  - [x] A value that is not a list, or a list with an entry that is not a level, is skipped as a whole with a WARNING that names the alias, the file and the valid levels, in the style of the one for `effort`
  - [x] The comment on `effort` that says there is no `--effort` flag is replaced by one that names slice 958
- [x] **1.2 The lookup and the refusal**
  - [x] `model_effort_levels(name)` takes an alias or a model id and returns the list that counts, or `None`: the alias's own, else that of the first alias with the same model id that sets one, the user's file before the shipped one. It reads the shipped file too when a user alias of the same name hides the shipped alias
  - [x] `effort_refusal(name, effort)` returns `None`, or one of the three texts in the design: level not in the list, empty list, no list (with the path from `models_toml_path()`)
  - [x] An unknown-level text, `unknown effort '{value}'; valid: ...`, is built by one function from `Effort`, for the loader and the check
  - [x] `EffortRefusedError(ValueError)`. It is not a `ModelResolutionError` (D1)
- [x] **1.3 Tests** in `tests/models/test_aliases.py`
  - [x] A valid list; `"low"`; `["hgh"]`; `[]`; absent. The two bad ones log the warning and leave the field unset
  - [x] Lookup: own list; by model id from another alias; a user alias that replaces a shipped one and sets no list gets the shipped list; a literal model id; an unknown id gives `None`
  - [x] `effort_refusal`: each text, and `None` for a listed level, including `Effort.none`
  - [x] Effort: 2

## Task 2 — The shipped levels (`data/models.toml`)

- [x] **2.1 Add the lists**
  - [x] Every alias in D3's table gets its `effort_levels`; the seven in the "Unset" row get none. Aliases that share a model id get the same list
  - [x] The header documents the field, its sources and the date 20261230. Its sentence that only the Claude variants set `effort` and that others should define a variant is rewritten: a level for one review or step is chosen with `--effort` or `effort:`
- [x] **2.2 Tests**
  - [x] In `tests/models/test_aliases.py`: loading the shipped file logs no warning; every shipped alias with its own `effort` has that level in its list; shipped aliases with one model id have one list
  - [x] Pins of the header text (for example in `tests/cli/test_models_init.py`) updated
  - [x] Effort: 1

## Task 3 — The resolver takes an asked level (`pipeline/resolver.py`)

- [x] **3.1 `resolve_full(..., effort: Effort | None = None)`** (D1)
  - [x] An asked level replaces the alias's in `ResolvedModel.effort`, after `effort_refusal` for the winning name; a refusal raises `EffortRefusedError` with its text
  - [x] `_resolve_pool` gets the level too, and the picked member is checked
  - [x] Without the argument nothing changes. `resolve()` does not get it
- [x] **3.2 Tests** in `tests/pipeline/test_resolver.py` and `test_resolver_pools.py`
  - [x] An alias with its own level and one without, each with an asked level; no asked level; a level the model does not take; a pool pick; a bare model id, as a `fan_out` branch passes it
  - [x] Effort: 1

**Commit**: `feat: record each model's effort levels and check an asked one`

## Task 4 — Recipes send the level to their reviewers

- [x] **4.1 The ref and its checks** (`recipes/model_ref.py`, D5)
  - [x] `RecipeRef.reviewer_effort: Effort | None = None`
  - [x] `resolve_review_model_ref`, `validate_recipe_review` and `check_recipe_members` take `effort=None`. With a level, every reviewer goes through `effort_refusal`, and a refusal is raised through `_refuse` as a `ReviewModelError` that names the recipe and the reviewer, like the other member checks. Every caller already handles that type; `EffortRefusedError` is not raised here. Combs, dedupe and verifiers are not checked
  - [x] `_command_alias_reason` checks the asked level when there is one, else the alias's, against "none or not set"
  - [x] The returned `RecipeRef` carries the level
- [x] **4.2 The review stages** (`recipes/recipe_runner.py`, `recipes/recipe_review.py`)
  - [x] `RecipeReviewCall.reviewer_effort: Effort | None = None`; `recipe_review_request` takes it and sets it
  - [x] `_run_reviewer` sends it in place of `model.effort` when it is not `None`. The plan and `stage_model` do not change
- [x] **4.3 What the review shows** (`recipes/recipe_merge.py`, D8)
  - [x] `merge_recipe` takes `reviewer_effort=None`, sets it as `ReviewResult.effort`, and `render_stage_section` adds `Reviewer effort for this review: {level}.` under the stage table. `run_recipe_review` passes the call's level
  - [x] Without a level the section and the result are as before
- [x] **4.4 Both entry points pass the ref's level**
  - [x] `_request` in `cli/commands/review_recipe.py` and `run_recipe_part` in `pipeline/actions/review_recipe.py`
  - [x] `recipe_usage_record` takes `effort=None` and stores the value; both of its calls in `run_recipe_part`, the aborted one included, pass the ref's level
- [x] **4.5 Tests**
  - [x] `test_model_ref.py`: `ember-deepseek` at `medium` is refused and names `deepseek4-flash`; at `low` the ref carries the level
  - [x] `test_command_reviewer.py`: `claude-code-review` at `none` is refused; at `low` the command line starts `/code-review low`; a command reviewer whose alias sets no level runs with an asked one and is refused without
  - [x] `test_recipe_runner.py`: `haiku-line-pass` at `low` gives both reviewers `low`, and the dedupe call on `haiku` gets no level. `haiku-sol-luna` and `haiku-line-pass-verified` at `low`: the comb and the verifiers keep their aliases' levels
  - [x] `test_recipe_merge.py`: the result's effort and the added line with a level, neither without
  - [x] `tests/pipeline/actions/test_review_recipe.py`: the usage record's effort with and without a level
  - [x] The recipe hash is the same with and without a level
  - [x] Effort: 3

**Commit**: `feat: send an asked effort to a recipe's reviewers`

## Task 5 — `--effort` on the review commands

- [x] **5.1 Resolution** (`cli/commands/review.py`)
  - [x] `resolve_reviewer` and `_classify_or_exit` take `effort_flag: Effort | None = None`. A recipe gets it through `resolve_review_model_ref`
  - [x] For one model: a refusal from `effort_refusal` is a `printed_failure` with `CLASSIFICATION_FAILED`; otherwise the level replaces `model_effort(name)` in `SingleModel.effort`
  - [x] When no name is found at all, a given level is refused the same way: `--effort needs a model; pass --model`
  - [x] `_run_review_command` takes the level and passes it on
- [x] **5.2 The option on each command.** One shared help text that names the levels and says it replaces the alias's effort for this review
  - [x] `review_slice`
  - [x] `review_arch`
  - [x] `review_tasks`
  - [x] `review_code`
  - [x] `review_pr`, in both places it resolves the reviewer: the background start and the review itself
  - [x] With `--max` the option is refused for now by `MAX_SUPPORTED_OPTIONS`; Task 12 changes that
- [x] **5.3 `--from` refuses it** (`cli/commands/review_pr_from.py`)
  - [x] `("effort", "--effort")` joins `REVIEW_RUN_OPTIONS`
- [x] **5.4 Tests**
  - [x] `tests/cli/test_review_resolve_reviewer.py`: level replaces the alias's; no level; unsupported; model without a list (`gemma4`); no name; a recipe
  - [x] Per command, one test that the level reaches the review call, the default code reviewer (a recipe) included
  - [x] `--effort hgh` is a usage error that lists the five levels
  - [x] `sq review pr --judge --effort low`: the judge is called with its alias's own level
  - [x] `tests/cli/test_review_pr_from.py`: the option table and its count
  - [x] A `--background` start with a level the model does not take returns a failure in the start document (`tests/cli/test_review_background*.py`)
  - [x] Effort: 3

**Commit**: `feat: add --effort to the review commands`

## Task 6 — The actions read an asked level

No step writes the key yet; the tests here put it in the action's params.

- [x] **6.1 `pipeline/step_effort.py`**
  - [x] Constants for the step's key, `effort`, and the action's key, `step_effort`
  - [x] `asked_effort(config, key)` returns `None` for an absent key, `None` and an empty string; a level for a valid one; otherwise raises `EffortRefusedError` with the unknown-level text. An integer is not a level
  - [x] It imports only `core` and `models`
  - [x] `step_effort` joins `RESERVED_PARAMS` in `control_params.py`; its text says to use an `effort:` key on the step
- [x] **6.2 Dispatch** (`actions/dispatch.py`, D1, D4)
  - [x] `_dispatch_via_agent` and `_dispatch_via_session` pass `effort=` to `resolve_full` only when a level was asked
  - [x] `_dispatch_via_session` fails the step before `set_model` when the asked level is not the session's, with a message that names both. An alias's own mismatch still only warns
  - [x] `EffortRefusedError` joins the expected errors in `execute`: failed result, message, no traceback
- [x] **6.3 Review** (`actions/review.py`)
  - [x] Both `resolve_full` calls in `_resolve_alias` and the `resolve_review_model_ref` call in `_classify_recipe` get the level under the same condition
  - [x] `EffortRefusedError` joins the expected errors in `execute`. The `except ModelResolutionError` in `_resolve_alias` stays as narrow as it is
- [x] **6.4 Summary** (`actions/summary.py`)
  - [x] The resolve call gets the level; `EffortRefusedError` is caught there and becomes a failed result
  - [x] On the session path the same comparison as in dispatch, before the capture
- [x] **6.5 Tests**
  - [x] `asked_effort`: absent, `None`, `""`, each level, `"hgh"`, `3`. `-p step_effort=low` is refused as reserved
  - [x] Per action: the level reaches the `AgentConfig` or the session call; without the key the resolver is called as before (`test_review_action.py`, `test_dispatch.py` and `test_summary.py` pin that call and stay unchanged)
  - [x] Dispatch and summary: a level other than the session's fails before any call; an equal one runs without the mismatch warning
  - [x] An `allowed_tools: []` dispatch with a session at another level runs one-shot at its own level
  - [x] A review with a level and no model: the default reviewer runs at that level
  - [x] Per action: a refused level gives a failed result with the message and no logged traceback
  - [x] Effort: 3

## Task 7 — `--prompt-only` commands carry the level (`pipeline/prompt_renderer.py`)

- [x] **7.1 Rendering** (D7)
  - [x] `_render_dispatch` and `_render_summary` pass an asked level to `resolve_full`, so the existing `--effort` in their commands shows it. An alias's own level is still printed when none was asked
  - [x] One function, here, says why an asked level cannot apply when a dispatch or summary would run in the user's session: its own `model` is a Claude model, or it names none. The renderer raises its text as `PromptOnlyUnsupportedError`, in `_render_dispatch` before the early return for no model. The check in 10.3 calls the same function
  - [x] `_render_review` adds `--effort` to the `sq review` command and passes the level to `_is_recipe_name`. With an asked level, a `ReviewModelError` there is raised as `PromptOnlyUnsupportedError`; without one it is logged as now
- [x] **7.2 The error is handled**
  - [x] `_render_prompt_only_step` in `cli/commands/run.py` prints `EffortRefusedError` like `PromptOnlyUnsupportedError` and exits 1, without a traceback
  - [x] The help text of `--effort` on `_dispatch-run` and `_summary-run` says it is the step's level or the alias's
- [x] **7.3 Tests** in `tests/pipeline/test_prompt_renderer.py`, with the action's config given directly
  - [x] Dispatch, summary and review commands with an asked level
  - [x] A dispatch on `neon-medium` without the key still has `--effort medium`
  - [x] Dispatch and summary on `sonnet`, and with no model: refused with a level, rendered as before without
  - [x] A review on `ember-deepseek` at `medium`: refused, no command
  - [x] `_render_prompt_only_step` with a refused level: exit 1 and the message
  - [x] Effort: 2

**Commit**: `feat: let pipeline actions and prompt-only commands take an asked effort`

## Task 8 — Step types and the loader

- [x] **8.1 Each step type accepts `effort` and forwards it as `step_effort`** (D2). The key is written only when the step has it, so the exact `expand()` tests do not change. `effort` joins each type's set of known keys, which the check in 8.2 and `--strict` both read
  - [x] `dispatch.py`: `DISPATCH_FORWARDED_KEYS` forwards keys under their own names, so `effort` goes in `_KNOWN_KEYS` and is written separately
  - [x] `summary.py`: `_KNOWN_KEYS`
  - [x] `review.py`: `_KNOWN_KEYS`, and `ReviewStepType.expand`
  - [x] `phase.py`: `_KNOWN_KEYS`; the step's key to its dispatch, and the `review:` block's key to its review
  - [x] `fix.py`: `_ALLOWED_KEYS`, the dispatch, and `_review_config`
- [x] **8.2 The loader's check** (`pipeline/loader.py`)
  - [x] `validate_pipeline` calls it outside its `if strict:` branch. It walks each step and its body through `_body_steps`, so `loop`, `each` and `fan_out` bodies are covered
  - [x] `effort` on a step whose type does not list it, or on a `summary` with `restore: true`, is an error with the "has no effect" text
  - [x] The level, and the level in a `review:` block, is filled from the pipeline's param defaults and must be a level. A value that still has a placeholder after that, or whose param is required, is left to the pre-run check
  - [x] `_validate_review_model` passes the step's level on, so a command reviewer whose alias sets no level is accepted when the step sets one
  - [x] `unknown_key_errors` stays strict-only
- [x] **8.3 Tests**
  - [x] Per step type: `expand()` with the key, and without it. `tests/pipeline/steps/test_fix_step.py` pins the known keys and is updated
  - [x] A pipeline param named `effort` and one step with `effort: "{effort}"`: only that step's action has `step_effort`
  - [x] Loader, without `strict`: `effort` on `compact`, `loop`, `each`, `fan_out`, `gate` and a `restore: true` summary; a bad literal; `3`; a bad param default; a bad level in a `review:` block; a bad level inside a loop body and a `fan_out` body
  - [x] With `strict`: `effort` on each step type of 8.1 gives no error
  - [x] Accepted: `effort: ""`, `effort:` with no value, a param default of `""`
  - [x] Effort: 3

## Task 9 — The session opens at the asked level

- [x] **9.1 Classification** (`pipeline/classification.py`, D6)
  - [x] `StepClassification` gets `asked_effort: Effort | None = None` and `one_shot: bool = False`. `one_shot` is true for a dispatch with `allowed_tools: []` and for `fan_out` rows. A level that does not parse is `None` here; the check reports it
  - [x] A property returns the row that opens the session. It picks as `session_effort` does today, except that when a session step has an asked level, one-shot rows are skipped
  - [x] `session_effort` is that row's asked level, else its alias's
    - Decided: a one-shot row that opens the session gives its alias's level, not its own key's, so a key on a no-tools step changes no later step. Under `--strict`, a session that only a pool step needs opens at that step's asked level.
  - [x] `_review_recipe_row` passes the asked level to `resolve_review_model_ref`
- [x] **9.2 The mid-run hook** (`pipeline/executor.py`)
  - [x] It opens the session at the step's own asked level when it has one, else at the alias's as now
  - [x] When a step of the pipeline has the key, it passes over an `allowed_tools: []` dispatch, as `session_effort` does, and the next session step opens the session. Without a key it opens as today
  - [x] It keeps serving only `dispatch`, `summary` and `compact` steps. A phase or `fix` step on a Claude model that finds no session on this path fails with today's message, key or no key
- [x] **9.3 Tests** in `tests/pipeline/test_classification.py` and `tests/cli/commands/test_run_pipeline_lazy.py`
  - [x] First session step with a level: `session_effort` is that level. No key anywhere: every existing `session_effort` test passes unchanged
  - [x] A no-tools dispatch first, or a `fan_out` first, then a session step asking for `low`: `low`. The same pipelines without the key: as today
  - [x] The hook opens at `low` for a step that asks for `low`, also when an `allowed_tools: []` dispatch on `haiku` comes first
  - [x] Effort: 2

## Task 10 — The check before the run

- [x] **10.1 `pipeline/effort_check.py`** (D4). A function takes the definition, the resolved params, the resolver, the pool backend, the working directory and the classification (`None` for prompt-only) and returns every refusal as text
  - [x] It walks steps at every depth through their `body_steps`, and a loop's `resolve:` dispatch, which `body_steps` leaves out; expands each, resolves placeholders, and looks at `dispatch`, `summary` and `review` actions
  - [x] It uses the helpers of `classification.py` (`action_model_candidate`, `_calls_no_new_model` and the action-type sets), made public where needed. `classification.py` does not import it
  - [x] A level that is unknown or still a placeholder, and a level on a model that is still a placeholder, are refused
  - [x] An alias or model id goes through `effort_refusal`; a pool, every member; a review model, through `resolve_review_model_ref` with no template, which checks a recipe's reviewers
  - [x] A `fan_out` body is checked once per model of the step, or per pool member
  - [x] The run's params have `effort` but the definition declares none: refused
- [x] **10.2 The session rules** (D6), only when the classification needs a persistent session
  - [x] A dispatch or summary that runs in the session and asks for a level other than `session_effort`: refused with the conflict text
  - [x] When the opening step's asked level differs from its alias's: each other session dispatch or summary without the key whose alias does not set the session's level is refused with the "would change step" text. `compact` is exempt. Of a pool, only members on a Claude profile count
    - Decided: "differs" is measured against the level the session would open at with no key anywhere. That is the opener's alias's level, except when a no-tools step comes first and the key makes the session skip it. A step whose model is still a placeholder counts as one the key would change.
- [x] **10.3 Prompt-only mode**: with no classification, an asked level on a dispatch or summary that would run in the user's session is refused, with the function from 7.1
- [x] **10.4 Tests** in `tests/pipeline/test_effort_check.py` (new)
  - [x] Two `sonnet` dispatches at `low` and `high`: refused, naming both steps and both levels; both at `low`: accepted
  - [x] First at `low`, a later one on `opus-high` without the key: refused. First at the level its alias already sets: accepted
  - [x] A dispatch in a `loop` in an `each` that conflicts with the session: refused
  - [x] Free of the session's level: a review, an OpenRouter step, an `allowed_tools: []` dispatch
  - [x] A pool with one member that does not take the level, and a `fan_out` list with one: refused, naming the member
  - [x] `{item.effort}` in an `each`, and a level on `{item.model}`: refused
  - [x] Several refusals: all listed in one error
  - [x] No key and no `effort` param: no refusal for any shipped pipeline (parametrized over them)
  - [x] Effort: 3

## Task 11 — The callers of the check

- [x] **11.1 Wire it in**
  - [x] `classify_for_run` (`run_session.py`) runs it after `classify_pipeline` and raises one `ClassificationError` with all texts. This covers a run, a resume, `--dry-run`, `--explain` and `sq review --max`
  - [x] `_handle_prompt_only_init` runs it before `init_run`, prints the texts and exits 1
  - [x] A plain `sq run --resume` with `effort` among its `-p` keys is refused with `INVALID_PARAMETER` before the run is claimed; the text says the resume keeps the run's stored level. The same refusal comes before the `--prompt-only --next --resume` branch, which returns earlier and reads no `-p` either. `--flagged` and `--item` apply `-p` and are checked as a new run
- [x] **11.2 Tests**, in the CLI run tests and one new pipeline test
  - [x] For each row of D2's table, a step with the key runs through the executor with the provider faked, and the test asserts the level on the `AgentConfig` or the session options. `design`, `tasks`, `implement` and `fix` are each run with the step's key and with the `review:` block's key at another level
  - [x] `-p effort=hgh` with `effort: ""` declared exits 1 for `--dry-run` and a run, lists the levels and creates no run; `sq run P6 958 -p effort=low` is refused; plain `--resume -p effort=high` is refused and leaves the run paused, as is `--prompt-only --next --resume <id> -p effort=high`, and without `-p` the stored level is used
  - [x] `--prompt-only` with a level on `sonnet`, and on a dispatch without a model: exit 1, no run created
  - [x] A prompt-only run at `low`, resumed with `sq run --resume` and `--model gemma4`: the step fails with the message
  - [x] Effort: 3

**Commit**: `feat: add an effort key to pipeline steps, checked before the run`

## Task 12 — `--effort` with `--max`

- [x] **12.1 The composed pipeline** (`pipeline/review_revise.py`, D7)
  - [x] `build_review_revise_definition(kind, review_effort=None)` puts `effort` on the leading review step and on the review step in the loop's body, on the copies and never on the loaded pipeline
- [x] **12.2 The command** (`cli/commands/review_revise.py`, `review.py`)
  - [x] `effort` joins `MAX_SUPPORTED_OPTIONS`; `_run_revise_loop_if_requested` and `run_review_revise` pass the level on for `slice`, `tasks` and `code`
- [x] **12.3 Tests** in `tests/pipeline/test_review_revise.py` and `tests/cli/test_review_max_cli.py`
  - [x] With a level, both review steps have it and the revise step does not; without one, the definition is as before
  - [x] `--max 2 --effort low` reaches the builder for each of the three kinds
  - [x] A level the reviewer does not take is refused before the first review
  - [x] Effort: 1

**Commit**: `feat: accept --effort with sq review --max`

## Task 13 — Documentation

- [x] **13.1 `docs/COMMANDS.md`**: `--effort` in the option table of each of the five review commands; which levels exist; that a level the model does not take is refused; `--from` and `--max`
  - Close-out: `docs/COMMANDS.md` had no `review slice` section, so its table was missing the option. The section was added with the command's own options
- [x] **13.2 `docs/PIPELINES.md`**
  - [x] Which steps take `effort:`, the `review:` block, and the param form with `effort: ""`
  - [x] The shared Claude session: one level per run, put the same level on each Claude step, what is refused, and that `compact` follows. This stands next to the key
  - [x] The refusals: `-p effort` on a pipeline without the param and on a plain `--resume`, and Claude steps in `--prompt-only`
  - [x] The rule under "Refused before any model call" for a command reviewer: an alias that sets no effort is refused unless the review or step asks for a level
- [x] **13.3 `effort_levels`** described in `docs/PIPELINES.md`, in its part on model aliases, with the message a user sees when it is missing
- [x] **13.4 `commands/sq/review.md`**: the option, and the list of options that may go with `--max`
- [x] **13.5 `commands/agents/sq-review/SKILL.md`**: the same option, edited by hand
- [x] **13.6 `CHANGELOG.md`**, under Unreleased: the flag, the key and `effort_levels`, closing #357
- [x] **13.7** The docs and command-text tests pass (`tests/docs`, `tests/cli/test_command_gate_text.py`); pinned texts updated
  - Close-out: `uv run pytest tests/docs tests/cli/test_command_gate_text.py tests/cli/test_command_surface.py` passes with the new section
- [x] Effort: 2

**Commit**: `docs: document --effort, the effort key and effort_levels`

## Task 14 — Live checks

Work through the design's Verification Walkthrough with the code of this branch (`uv run sq`). Scratch files go outside the repository. Write the real output of each step into the walkthrough, and correct its text where it differs.

- [x] **14.1** Step 1: a document review at `low` reports `"effort": "low"`
  - Ran walkthrough step 1: `model: claude-haiku-5-5`, `effort: low`
- [x] **14.2** Step 2: the default code review at `medium` reports the recipe's name and `medium`; the Recipe section has the added line
  - Ran step 2: `model: sonnet-high-behavior`, `effort: medium`, and the line `Reviewer effort for this review: medium.`
- [x] **14.3** Step 3: the five refusals, each with a non-zero exit and its reason
  - Ran the five commands of step 3: exit 2 for `hgh`, exit 1 for the other four, each with its reason
- [x] **14.4** Step 4: the two pipeline refusals
  - Ran step 4: `bad.yaml --validate` exits 1 with both errors; `session.yaml --dry-run` exits 1 and names both steps and levels
- [x] **14.5** Step 5: the prompt-only command, then the refusal on `sonnet`. Remove the run record with `sq runs prune {run-id} --yes`
  - Ran step 5: the command has `--effort low`; on `sonnet` it exits 1 and creates no run; `sq runs prune` removed the first run's record
- [x] **14.6** Step 6: the live run. The dispatch's row in `sq stats run` shows `low`, the review's `xhigh`, and the trailer or saved record of the run agrees
  - Ran step 6, again after the fixes below: `sonnet / low` for the dispatch, `haiku-xhigh / xhigh` for the review, and `effort: xhigh` in the review file
- [x] **14.7** One more live review through OpenRouter, `--model glm-flash --effort low`, reports `low`
  - Ran step 7 with the key set: `model: z-ai/glm-5.3-flash`, `effort: low`

Decided: the review of 14.2 read this slice's code and found two real bugs, both fixed with tests in `test_effort_check.py` and `test_run_pipeline_lazy.py`. The lazy hook could open the session at the level of a step whose `"{model}"` is another provider's. The check judged a `summary` with no model by the pipeline's `model:`, which the action does not read. A deep Claude step that asks for a level in a run that opens no session is now refused before the run too. The hook still opens a session for an unfilled `"{model}"` as before, because a deep Claude step without a key may rely on it (criterion 8).

If `OPENROUTER_API_KEY` is not set on this machine, note that under 14.7 and use `--model sol --effort low` instead.

- [x] Effort: 2

## Task 15 — Validation

- [x] **15.1** The full test suite passes, with `ruff format --check`, `ruff check` and `pyright` at zero errors
  - Close-out: ran the whole suite on the final code: 7352 passed in `tests/pipeline` and `tests/cli`, 8486 in the rest, 20 `timing` tests, 0 failed (20 skipped). `ruff format --check`, `ruff check` and `pyright` report nothing
- [x] **15.2** Without the flag or the key nothing changes (criterion 8): the existing `expand()`, `resolve_full`, prompt-only rendering, recipe merge and `session_effort` tests pass with no change to what they assert. Any test whose assertion did change is listed under its task with the decision that reversed it
  - Close-out: read every line `git diff main...HEAD -- tests` removes. Two pinned sets changed, the `--from` options (5.4) and the `fix` step's keys (8.1's tests); the rest are imports and arguments. No other assertion changed
- [x] **15.3** Each functional requirement of the design has a passing test or a recorded walkthrough step
  - [x] 1: `test_review_effort.py`, `test_review_resolve_reviewer.py`, steps 1 and 7. 2: `test_recipe_runner.py`, step 2. 3: `test_effort_keys.py`, `test_effort_pipeline.py`, step 6. 4: steps 3 and 4, `test_run_effort.py`. 5: `test_aliases.py`, `test_effort_check.py`, step 3. 6: `test_effort_check.py`, `test_classification.py`, step 4. 7: `test_review_max_cli.py`, `test_review_background_code.py`, `test_prompt_renderer.py`, step 5. 8: 15.2
- [x] **15.4** `cf validate design` passes for the design; its status and this file's status are updated
  - Ran `cf validate design` on the design: PASS. Both files have `status: complete`
- [x] Effort: 1

**Commit**: `docs: record the slice 958 walkthrough`
