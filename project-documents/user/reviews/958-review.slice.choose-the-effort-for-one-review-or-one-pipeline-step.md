---
docType: review
layer: project
reviewType: slice
slice: choose-the-effort-for-one-review-or-one-pipeline-step
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 536f71df710e3439328809c8280b65fd4ea94c67
reviewedBlob: d041c6aebd008fa42dd7778dfdc56f4aa990e0e3
reviewedBlobCurrent: false
parentBlob: 3600c6f746ee86ecf58ca423fc125f2f2d0ff9a7
parentBlobCurrent: true
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 99
injected:
  - key: input
    path: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md"
    chars: 28019
    sha256: 2d5a18406872479565fe1acad5a840df51ea84f1385c2082bb4f36033c668013
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/models/aliases.py"
  - "src/squadron/core/models.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/pipeline/resolver.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/pipeline/usage_capture.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/steps/dispatch.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/review/default_reviewer.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/dispatch_run.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "tests/pipeline/test_known_keys.py"
  - "tests/pipeline/test_classification.py"
  - "tests/cli/commands/test_run_pipeline_lazy.py"
  - "src/squadron/data/models.toml"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/recipes/ember-deepseek.yaml"
  - "src/squadron/data/recipes/claude-code-review.yaml"
  - "src/squadron/data/recipes/sonnet-high-behavior.yaml"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/cli/commands/models_init.py"
  - "src/squadron/pipeline/steps/fix.py"
searches:
  - "list_files project-documents/user/architecture/900-slices*.md in ."
  - "grep _parse_effort|def model_effort|class Effort|applies_effort|effort_levels in ."
  - "list_files **/models.toml in ."
  - "grep ^\\s*(\\[|#|[a-z_]+\\s*=|.*\\bclass\\b.*Effort|def |.*effort) in /Users/manta/source/repos/manta/squadron/src"
  - "grep _parse_effort|def model_effort|class Effort|applies_effort|effort_levels|def effort_refusal|EffortRefusedError in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\d+\\. \\[.\\] \\*\\*\\((51|957|958|931|941|484|434|216|216)\\)|\\(958\\)|\\(957\\)|\\(941\\)|\\(484\\)|\\(434\\)|\\(931\\)|^\\d+\\. \\[.\\] \\*\\*\\(9[5-6]\\d\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep def resolve_full|def resolve_review_model_ref|class RecipeRef|reviewer_effort|class RecipeReviewCall|def recipe_review_request|def _run_reviewer|def _body_steps|def classify_pipeline|def session_effort|session_effort\\(|def build_review_revise_definition|MAX_SUPPORTED_OPTIONS|def _command_alias_reaso\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\[aliases\\.|^model\\s*=|^effort\\s*=|^profile\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep claude-code-review|sonnet-high-behavior|ember-deepseek|haiku-line-pass|P6\\b|name:\\s*P6 in /Users/manta/source/repos/manta/squadron/src"
  - "grep class \\w+\\(.*StepType\\)|known_keys|KNOWN_KEYS|def known_keys|_strict|strict:|unknown key|\"review\"\\s*:|class StepTypeName|= \"(dispatch|design|tasks|implement|fix|review|summary|compact|each|loop|fan_out|commit|phase)\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep known_keys|DISPATCH_FORWARDED_KEYS|_KNOWN_KEYS|EXECUTOR_STEP_KEYS|RESERVED_PARAMS|MAX_SUPPORTED_OPTIONS|build_review_revise_definition|RecipeReviewCall\\(|RecipeRef\\(|resolve_review_model_ref\\(|_parse_effort|model_effort in /Users/manta/source/repos/manta/squadron/tests"
  - "grep resolve_full\\(|ModelResolutionError|except .*ModelResolutionError|def resolve_reviewer|default_reviewer|DEFAULT_REVIEWER|default_review_model|CODE_REVIEW_RECIPE in /Users/manta/source/repos/manta/squadron/src"
  - "grep effort|lazy|def _open|on_session|session_hook|ensure_session|def open_session in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep ^from|^import|PERSISTENT_SESSION_STEP_TYPES\\s*=|_ONE_SHOT_STEP_TYPES\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep def _calls_no_new_model|def _is_one_shot|allowed_tools|one_shot|run_one_shot|ClaudeSDKAgent|persistent in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep \\\"model\\\"|'model'|model_id|models|\\.id|_fan_out_aggregate in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/fan_out.py"
  - "grep fan_out|fan-out|FAN_OUT|branch_model|model_id|resolve_model_alias|model_id_for in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep @review_app\\.command|^def review_\\w+\\(|class SingleModel|effort|def resolve_reviewer|--from|--background|--max|--judge|--prompt-only in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep class SingleModel|effort|class ReviewerRun|runs:|class .*Reviewer in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep check_recipe_members\\(|_command_alias_reason\\(|validate_recipe_review\\(|resolve_review_model_ref\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep allowed_tools|sdk_session|one_shot|ClaudeSDKAgent|session_effort|step_effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep action_config|params\\)|\\*\\*params|merged|\\{\\*\\*params|params\\s*\\| in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def background_review|argv|sys\\.argv|re-?invoke|worker|_worker|--resume|resume.*param|flagged_overrides|item_overrides in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep effort|--model|--profile in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "list_files {tests/cli/test_review_pr_from.py,tests/pipeline/steps/test_fix_step.py,docs/COMMANDS.md,docs/PIPELINES.md,commands/sq/review.md,commands/agents/sq-review/SKILL.md,CHANGELOG.md,pyproject.toml,src/squadron/pipeline/effort_check.py,src/squadron/pipeline/actions/review_recipe.py,src/squadron/recipes/re\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep \\\"--(validate|dry-run|explain|prompt-only|resume|flagged|item|strict|max-cost|producer-only|until)\\\"|\\\"--from\\\"|\\\"--post\\\"|--model.*--from|from_file.*model|\\\"--judge\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep effort|/\\{|f\\\"/|command_line|prompt|def run_command_review|alias in /Users/manta/source/repos/manta/squadron/src/squadron/review/command_review/run.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/review/command_review"
  - "grep prompt_only|classify_for_run\\(|def _run_prompt_only|render_prompt|PromptRenderer\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep @\\w+\\.command\\(\\\"run\\\"|def stats_run|command\\(\\\"run\\\"|add_typer|\\\"run\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep [Ee]ffort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files project-documents/user/slices/{931,434}-slice*.md in /Users/manta/source/repos/manta/squadron"
  - "grep D2|--effort|flag in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/931-slice.tool-heavy-reviews-on-openai-compatible-models-effort-batched-reads-and-per-turn-usage.md"
  - "grep ^(###|##) |Status in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md"
  - "grep session_effort|RESOLVE_KEY\\b.*expand|resolve_cfg|\\.expand\\(|DispatchStepType\\(\\)\\.expand|get_step_type\\(StepTypeName\\.DISPATCH\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep --from|from_file|option|REFUSED|model in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_from.py"
  - "grep RESOLVE_KEY|resolve_cfg|resolve_config|\"resolve\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep def to_dict|\"effort\"|'effort'|\"model\":|\"model\" in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep effort|Effort|def run_stats|def _run_table|column|add_column in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep ReviewResult\\(|model=|effort= in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep effort_sent|effort in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/cli/stats_views.py"
  - "grep \"--no-save\"|\"--output\"|\"--diff\"|\"--effort\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep \"actions\"|\"command\"|json\\.dumps in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def expand|model|DISPATCH|StepTypeName\\.DISPATCH|\\\"dispatch\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/fix.py"
  - "grep class StepInstructions|class ActionInstruction|\"actions\"|actions:|def to_json|def as_json|json\\.dumps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep except \\(?.*(ModelResolutionError|ReviewModelError|MissingKeyError)|except ReviewModelError|except ModelResolutionError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^model:|^profile: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates"
sectionsInDocument: 34
sectionsCovered: 26
sectionsNotCovered:
  - "D1 \u2014 An asked level replaces the alias's level in the resolver"
  - "D2 \u2014 Which steps take the key, and how it reaches the action"
  - "D3 \u2014 `models.toml` says which levels a model takes, and an unknown model is refused"
  - "D4 \u2014 One check, before the run, over every step"
  - "D5 \u2014 On a recipe the level goes to its reviewers, by role"
  - "D6 \u2014 One run's Claude session has one level, and a key never changes another step"
  - "D7 \u2014 `--max`, `--from`, and `--prompt-only`"
  - "D8 \u2014 What review files and records show"
effort: xhigh
turns: 100
promptTokens: 10002976
cachedTokens: 9700065
cacheWriteTokens: 302821
completionTokens: 160482
durationSeconds: 660.1
costUsd: 1.107975
costBasis: provider
runId: run-20261230-p456-7c967283
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: proportionality
    summary: "The design is overweight for a 3/5 maintenance slice"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md#technical-decisions"
  - id: F002
    severity: concern
    category: dependency
    summary: "`effort_check` and classification depend on each other, and Data Flow contradicts D4"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:177-186"
  - id: F003
    severity: concern
    category: consistency
    summary: "\"The first session step\" has two readers that see different steps"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:204-211"
  - id: F004
    severity: concern
    category: consistency
    summary: "The pool rules contradict each other"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:380"
  - id: F005
    severity: concern
    category: integration
    summary: "The always-on effort check is placed where only strict validation runs"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:128"
  - id: F006
    severity: concern
    category: integration
    summary: "Three review-config builders silently drop `effort`"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:82"
  - id: F007
    severity: concern
    category: integration
    summary: "The recipe JSON the walkthrough checks is never populated"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:315-322"
  - id: F008
    severity: concern
    category: error-handling
    summary: "The new refusal error is not in the handlers that must catch it"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:110-114"
  - id: F009
    severity: concern
    category: existing-code
    summary: "\"The one parser\" claim conflicts with the existing `_parse_effort` in `usage_capture`"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:78"
  - id: F010
    severity: concern
    category: existing-code
    summary: "D3 rule 3 describes a review case that cannot occur"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:146-150"
  - id: F011
    severity: concern
    category: existing-tests
    summary: "A new required parameter on `build_review_revise_definition` breaks existing tests"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:90"
  - id: F012
    severity: concern
    category: hidden-dependency
    summary: "Consumed slices are missing from the frontmatter dependencies"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:6-8"
  - id: F013
    severity: note
    category: existing-code
    summary: "`_dispatch-run` and `_summary-run` already have `--effort`"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:221"
  - id: F014
    severity: note
    category: edge-case
    summary: "A `summary` with `restore: true` would drop an asked level silently"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:123"
  - id: F015
    severity: note
    category: docs
    summary: "The docs list omits the starter file that `sq models init` writes"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:297"
  - id: F016
    severity: note
    category: verification
    summary: "The external capability lists cannot be checked from this repo"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:158-173"
  - id: F017
    severity: pass
    category: verification
    summary: "Every alias named in the design exists, and the shipped efforts fall inside their lists"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:158-173"
  - id: F018
    severity: pass
    category: verification
    summary: "Most of the code claims check out"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:112"
  - id: F019
    severity: pass
    category: alignment
    summary: "The design matches plan entry 51"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:32-38"
---

# Review: slice — slice 958

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The design is overweight for a 3/5 maintenance slice

The architecture calls for a lighter process in this initiative and for "small conveniences" (`project-documents/user/architecture/900-arch.maintenance-and-refactoring.md:33,41`). Plan entry 51 is sized 3/5 (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:530`). The design has eight decisions, a new module, a session rule with a change to the lazy hook, recipe plumbing across three dataclasses, and about 45 rows of externally sourced limits. Cuts that keep every plan criterion:
- The D3 table (lines 158–173) could list `effort_levels` only for aliases that shipped templates, recipes and pipelines name (`haiku-xhigh`, `haiku`, `sonnet`, `sonnet-high`, `opus`, `opus-high`, `fable-medium`, `muse-ember`, `deepseek4-flash`, `glm-flash`, `neon-medium`, plus the aliases the tests and walkthrough use). Other aliases stay unset, and the refusal names the user's file, which criterion 5 allows. The remaining rows are data nothing reads.
- Data Flow (lines 93–97) and State Management (lines 99–101) restate D1, D4 and D5. Keep the file list in Component Structure and drop the prose.
- The Overview's history of 931 (line 38) and the Excluded list (lines 57–63) restate the plan. One pointer to plan entry 51 is enough.

### [CONCERN] `effort_check` and classification depend on each other, and Data Flow contradicts D4

D4 has `classify_pipeline` call `effort_check` (line 184; Component table line 86). D6 needs classification's session rules: `PERSISTENT_SESSION_STEP_TYPES` (`pipeline/classification.py:96`), `_calls_no_new_model` (lines 85–91) and `session_effort` (lines 270–282). If `effort_check` imports those at module level, the two modules form an import cycle. If it copies them, the two copies will drift. The design does not say which. Line 97 says `effort_check` "runs with the classification", but D4 (line 180) gives it the definition, the params and the resolver. Put the session predicate in a module both can import, and make line 97 match line 180.

### [CONCERN] "The first session step" has two readers that see different steps

The pre-opened session takes its level from `session_effort`, which reads classification rows (`run_session.py:79`). Those rows see one container level only (`classification.py:542-635`; the design says so at line 182). The mid-run hook sees only top-level steps: `_step_sdk_candidate` returns `None` for containers (`executor.py:909-910`), so the hook never opens a session for a dispatch nested in `each` or `loop` (`executor.py:742-765`). D4's check walks every depth (lines 180–182). A keyed dispatch two levels deep can therefore be the first session step for the check and not for the session opener. Make `session_effort`, the hook and the check use one walk, or state that nested dispatches never open the session.

### [CONCERN] The pool rules contradict each other

Line 180 says the check covers every pool member. Test case line 369 says a pool with a member that does not take the level is refused before the run. Test case line 380 expects a pool member "picked at run time that does not take the level" to fail the step. Pool membership is static (`classification.py:663-664`: pools are classified "by inspecting pool.models statically"). If the check refuses every such pool, line 380 cannot happen, and the guard at line 186 is dead code. Pick one: either the check covers members and lines 380 and 186 go, or it does not and line 369 is wrong.

### [CONCERN] The always-on effort check is placed where only strict validation runs

Line 128 says an `effort` key that nothing reads is an error in every run. Today `unknown_key_errors` is reached only under `if strict:` (`pipeline/loader.py:507-510`). The design says the loader makes "both checks in one place" (`_body_steps`, `loader.py:372`) but does not say the effort check runs outside the strict branch. As written, `sq run bad.yaml --validate` (walkthrough lines 336–343) cannot print `'effort' has no effect on a compact step`. State that the effort check is its own call in `validate_pipeline`, outside `if strict:`, and that `unknown_key_errors` keeps its strict gating.

### [CONCERN] Three review-config builders silently drop `effort`

The Component table (line 82) says `pipeline/steps/*` forward `effort`. Three functions build the review config from a `review:` dict and copy only named keys:
- `pipeline/steps/review.py:89-99` (`ReviewStepType.expand`). The `--max` loop's review step goes through this one.
- `pipeline/steps/phase.py:296-309` (the phase `review:` block, which D2 names at line 124).
- `pipeline/steps/fix.py:55-61` (`_review_config`).

The fix step also rejects any key outside `_ALLOWED_KEYS` (`fix.py:32-34`, `98-99`), so `effort` must join that set, and `tests/pipeline/steps/test_fix_step.py:33-36` pins it. Without changes to these three, the YAML in line 248 is accepted and the level is lost. Name the three in the Component table, and say each forwards `effort` as `step_effort` when it is present.

### [CONCERN] The recipe JSON the walkthrough checks is never populated

Walkthrough step 2 expects `jq '{model, effort}'` on the recipe's JSON to print `"effort": "medium"` (line 322). The merged result is built at `recipes/recipe_merge.py:285-291` with `model=recipe_name` and no effort, and `ReviewResult.to_dict()` emits `self.effort` (`review/models.py:571`). D8 (lines 226–228) sets the level only in the review file and the usage record. Add to D5 or D8 that the merged `ReviewResult.effort` is the reviewer level that was sent.

### [CONCERN] The new refusal error is not in the handlers that must catch it

D1 (line 114) says the three actions report `EffortRefusedError` as a failed result. Two handlers list the errors they catch, and neither includes the new one: `pipeline/actions/review.py:268-279` (`execute`) and `pipeline/actions/dispatch.py:524` (`ModelResolutionError, ModelPoolNotImplemented, KeyError`). On the prompt-only path, `prompt_renderer.py:212` and `:487` raise through `_render_prompt_only_step` (`cli/commands/run.py:975-988`), which catches `ModelResolutionError`, `ModelPoolNotImplemented`, `PoolNotFoundError`, `PromptOnlyUnsupportedError` and `GitEnvironmentError`, but not the new error. Name the tuples to extend, and add a test for each. Keep the fallback at `review.py:586` narrow, as D1 says.

### [CONCERN] "The one parser" claim conflicts with the existing `_parse_effort` in `usage_capture`

The Component table says `_parse_effort` becomes "the one parser of a level". `models/aliases.py:123-131` returns `None` for an unknown value and matches the exact value. `pipeline/usage_capture.py:83-93` is a second `_parse_effort` that raises `ValueError` on an unknown value, accepts an `Effort` instance and ignores case. Both are live: `read_effort_sent` (`usage_capture.py:96-98`) depends on the second. Say which survives, what becomes of the other, and which one parses `effort_levels` and the unknown-level message.

### [CONCERN] D3 rule 3 describes a review case that cannot occur

Rule 3 refuses "a review with no model name at all, since the provider then picks the model". Every built-in review template names a model: `data/templates/slice.yaml:92` (`haiku-xhigh`), `tasks.yaml:83`, `code.yaml:85`, `arch.yaml:144` (`fable-medium`). `default_reviewer()` (`review/default_reviewer.py:29-33`) returns the template's model or the code recipe, and the review action falls back the same way (`actions/review.py:547-549`). The only case that matches is a prompt-only dispatch with no model, where the user's own Claude Code session picks the model (`prompt_renderer.py:206-210`). Restate rule 3 for that case and drop "a review".

### [CONCERN] A new required parameter on `build_review_revise_definition` breaks existing tests

D7 (line 218) says `build_review_revise_definition` takes the reviewer's level. Its signature is `(kind)` (`pipeline/review_revise.py:34`). Nineteen existing call sites in four test files call it with one argument: `tests/pipeline/test_review_revise.py` (16), `test_review_revise_integration.py:72`, `test_command_review_rounds.py:70`, `test_later_round_executor.py:136`. Give the new parameter a default of `None`. The claim at line 296 that existing tests pass unchanged holds only then.

### [CONCERN] Consumed slices are missing from the frontmatter dependencies

The frontmatter and plan entry list 931 and 434. The design also builds on 941 (`build_review_revise_definition`, consumed at lines 218 and 276), 957 (`_command_alias_reason` and the `/code-review` rule in `recipes/model_ref.py:134-148`, the `claude-code-review` recipe, lines 195–197 and 276) and 484 (the `--background` decorator in `cli/commands/review_background.py`, line 276). Nothing here blocks the slice, since the code is in place. D5 changes 957's rule and D7 changes 941's options, so the frontmatter should name them.

### [NOTE] `_dispatch-run` and `_summary-run` already have `--effort`

`cli/commands/dispatch_run.py:34-38` and `summary_run.py:36-39` already take `--effort`, with help text "Reasoning effort of the resolved alias (slice 931)", and the renderer already prints it (`prompt_renderer.py:232`, `:506`). So "931 left the flag and the key out" (line 38) holds only for the user-facing review commands. D7 should say the existing flag gets the asked level or the alias level, and that its help text changes.

### [NOTE] A `summary` with `restore: true` would drop an asked level silently

A `summary` with `restore: true` makes no model call (`classification.py:85-91`), so an `effort:` key on it is read by nothing. Plan criterion (d) says an asked level is never dropped quietly. Add a test case: `effort:` on a `restore: true` summary is refused by the loader.

### [NOTE] The docs list omits the starter file that `sq models init` writes

`cli/commands/models_init.py:27-32` writes a starter with an `effort = "low"` variant. That is the workaround `effort_levels` replaces. Add the file to the documentation list and show `effort_levels` there.

### [NOTE] The external capability lists cannot be checked from this repo

The values in the D3 table come from OpenRouter, Claude Code and provider pages, read 20261230. I could not verify them offline. The implementation should record a dated check against each source before the lists ship.

### [PASS] Every alias named in the design exists, and the shipped efforts fall inside their lists

Every alias in the D3 table, the walkthrough and the test cases is defined in `src/squadron/data/models.toml`. Each shipped alias with its own `effort` is inside its row's list: `haiku-xhigh` (xhigh), `sonnet-high` and `opus-high` (high), `neon-medium` and `fable-medium` (medium), `opus5-high` and `sonnet5-high` (high).

### [PASS] Most of the code claims check out

Verified against the code:
- The `resolve_full` call sites in D1: `dispatch.py:752` and `:1244`, `review.py:583` and `:591`, `summary.py:280`, `prompt_renderer.py:212` and `:487`.
- `review.py:586` falls back only on `ModelResolutionError`.
- The executor merges params under each action's config (`executor.py:1231`), so `step_effort` is needed.
- `--prompt-only` init does not classify.
- The `--from` refusal test pattern exists (`tests/cli/test_review_pr_from.py:235-261`).
- `sq stats run` shows a "Model / effort" column (`cli/stats_views.py:46,157`).
- `--background` re-runs the same argv (`review_background.py:1-6`).
- A fan_out branch passes a model id (`executor.py:2908-2913`).
- The session level survives rotation (`sdk_session.py:188-190`).
- Plain `--resume` reads no `-p` (`run.py:1688-1699`).

### [PASS] The design matches plan entry 51

Issue #357, the dependencies (931, 434), the seven baseline criteria and the exclusions match `project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:530`. The design's decision to exclude `compact` (line 126) falls within the plan's "design decides which step types" delegation. No departure from the plan changes scope or another slice's contract, so no `conflicts-with` tag is used.

### Run Digest

- Response length: 29239 chars
- Response is newline-free: no
- Tool calls made: 99
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 100
- Tokens — prompt / cached / cache write / completion / reasoning: 10002976 / 9700065 / 302821 / 160482 / not computed
- Duration: 660.1 s
- Cost: $1.11 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

- [concern] Finding 1, design overweight: changed in part. Cut Data Flow, State Management, the repeated exclusions and D3's third refusal; the levels table is grouped by level, 10 rows instead of 16. Kept every alias's levels: `--effort` reads them for whichever alias is named, and an alias without a list is refused.
- [concern] Finding 2, `effort_check` and classification depend on each other: changed. `classify_for_run` runs the check after `classify_pipeline`, so the import goes one way. D4 lists the classification as an input, and the contradicting Data Flow text is gone.
- [concern] Finding 3, two readers of the first session step: changed. D6 says the check takes the session's level from the row `session_effort` picks, and that a dispatch two containers deep never opens the session and is only compared with it.
- [concern] Finding 4, pool rules contradict: changed. The check covers every member and the run-time pool case is gone. The guard stays for the one path that skips the check, a `--prompt-only` run resumed with `sq run --resume`; D4 names it and a test case covers it.
- [concern] Finding 5, effort check behind strict validation: changed. D2 says `validate_pipeline` calls it outside `if strict:`, and `unknown_key_errors` stays strict-only.
- [concern] Finding 6, review-config builders drop `effort`: changed. The component table names the three places and `_ALLOWED_KEYS` in `fix.py`.
- [concern] Finding 7, recipe JSON has no effort: changed. D8 has `merge_recipe` set the asked level on the merged `ReviewResult.effort`.
- [concern] Finding 8, refusal error not in the handlers: changed. D1 names the three lists to extend and the summary action's own catch. Test cases cover the action path and the prompt-only path.
- [concern] Finding 9, two parsers: changed. The one in `models/aliases.py` becomes public and parses what a user writes; the one in `usage_capture` reads stored values and stays.
- [concern] Finding 10, D3 rule 3 cannot occur: changed. The rule is cut; D7 already refuses the prompt-only dispatch that names no model.
- [concern] Finding 11, new required parameter breaks tests: changed. `review_effort` is optional and defaults to `None`.
- [concern] Finding 12, dependencies incomplete: changed. 484, 941 and 957 are in the frontmatter and under Prerequisites.
- [note] Finding 13, the hidden commands already have `--effort`: changed in part. The Overview sentence that was too broad is shortened. D7 already says the flag gets the alias's or the asked level; its help text is left to implementation.
- [note] Finding 14, `summary` with `restore: true`: no change. D2's rule that a key nothing reads is an error covers it.
- [note] Finding 15, `sq models init` starter: deferred to implementation; its `effort` example stays valid.
- [note] Finding 16, external lists not checkable offline: no change. D3 gives the sources and the date they were read.
- [pass] Finding 17, aliases exist and shipped efforts are in their lists: no change needed.
- [pass] Finding 18, code claims check out: no change needed.
- [pass] Finding 19, matches plan entry 51: no change needed.
