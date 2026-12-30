---
docType: review
layer: project
reviewType: tasks
slice: choose-the-effort-for-one-review-or-one-pipeline-step
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 936972357e1d97f4f864f5e9d2725766caf3ed8a
reviewedBlob: 6c144ef6022a92de4ae3e8aa156867918653b863
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md"
    chars: 26904
    sha256: fa658a8f610533f563e873cd7e4e3737502d60e1eee70c40322b65570b350f3f
    whole: true
  - key: against
    path: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md"
    chars: 29612
    sha256: 8b9c07b4e42387a7f630e40de266a472bffffa2bdc06ec72164d8b858cc1ce28
    whole: true
filesRead:
  - "src/squadron/models/aliases.py"
  - "src/squadron/pipeline/resolver.py"
  - "src/squadron/pipeline/usage_capture.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/models.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/run_session.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/data/recipes/sonnet-high-behavior.yaml"
  - "src/squadron/data/recipes/ember-deepseek.yaml"
  - "src/squadron/data/recipes/claude-code-review.yaml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "tests/pipeline/test_known_keys.py"
  - "tests/cli/test_models_init.py"
  - "tests/cli/test_command_surface.py"
  - "src/squadron/data/models.toml"
  - "docs/PIPELINES.md"
  - "src/squadron/pipeline/steps/loop.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
searches:
  - "grep def (_parse_effort|parse_effort|model_effort|model_effort_levels|effort_refusal|models_toml_path|_extract_metadata)\\b|class (ModelAlias|ModelResolutionError|Effort)\\b|class Effort\\(|effort_levels in /Users/manta/source/repos/manta/squadron/src"
  - "grep def resolve_full|def _resolve_pool|def resolve\\(|class ResolvedModel|class SingleModel|def resolve_reviewer|def _classify_or_exit|def _run_review_command|MAX_SUPPORTED_OPTIONS|REVIEW_RUN_OPTIONS|CLASSIFICATION_FAILED|def printed_failure in /Users/manta/source/repos/manta/squadron/src"
  - "grep class RecipeRef|def resolve_review_model_ref|def validate_recipe_review|def check_recipe_members|def _command_alias_reason|class RecipeReviewCall|def recipe_review_request|def run_recipe_review|def _run_reviewer|def merge_recipe|def render_stage_section|def recipe_usage_record|def run_recipe_part|de\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep class Effort|none = |low = |xhigh = |medium = |high =  in /Users/manta/source/repos/manta/squadron/src/squadron/core/models.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep --effort|effort:  in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def recipe_usage_record|effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep resolve_reviewer\\(|_run_review_command\\(|_classify_or_exit\\(|resolve_review_model_ref\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep _MODEL_OPTION_HELP|no_save: bool = typer.Option|\"--no-save\"|def review_(slice|arch|tasks|code|pr)\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep judge|resolve_reviewer\\(|_run_review_command\\(|model_flag=|--from|REVIEW_RUN in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep class StepClassification|class ClassificationError|def session_effort|def _review_recipe_row|def classify_pipeline|def action_model_candidate|def _calls_no_new_model|^_[A-Z_]+ = |^[A-Z_]+ = frozenset|^[A-Z_]+ = \\(|def classify_|def _row|one_shot|allowed_tools|fan_out|def session_|def .*session.*\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep def classify_for_run|classify_pipeline\\(|ClassificationError|session_effort|def _handle_prompt_only_init|init_run\\(|INVALID_PARAMETER|--flagged|--item|prompt_only|def _render_prompt_only_step|EffortRefusedError|PromptOnlyUnsupportedError in /Users/manta/source/repos/manta/squadron/src"
  - "grep classify_for_run\\(|classify_pipeline\\(|def _run_pipeline_sdk|def _run_pipeline\\b|def _handle_prompt_only_init|def _render_prompt_only_step|def _assemble_params|def _resume_params|def _set_run_options in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def |^class |PromptOnlyUnsupportedError\\(|resolve_full\\(|--effort|model_effort|_is_recipe_name|resolve_review_model_ref in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep session_effort|open_pipeline_session|lazy|_mid_run|def _open|effort=|opens? the session|ensure_session|sdk_session in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def _first_sdk_candidate|def _sdk_candidate|sdk_candidate|def _step_needs_sdk|def _is_sdk_step in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def _dispatch_via_agent|def _dispatch_via_session|resolve_full\\(|set_model|except \\(|ModelResolutionError|def execute|expected|_EXPECTED|def _resolve_alias|def _classify_recipe|resolve_review_model_ref|def _resolve in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep def expand|_ALLOWED_KEYS|def _review_config|_dispatch|step_effort|class .*StepType|\"model\"|\"review\"|\"effort\"|review_config|def _body_steps|def unknown_key_errors|def validate_pipeline|def _validate_review_model|if strict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep known_keys|EXECUTOR_STEP_KEYS|RESERVED_PARAMS|def reserved_param_error|_KNOWN_KEYS|_ALLOWED_KEYS in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ^\\[aliases\\.|^effort|^model = |^profile =  in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep sonnet-high-behavior|haiku-line-pass|ember-deepseek|claude-code-review in /Users/manta/source/repos/manta/squadron"
  - "list_files **/*.toml in /Users/manta/source/repos/manta/squadron/src/squadron/data/recipes"
  - "list_files **/P6* in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep effort|^params:|^  model: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def default_reviewer|def default_code_reviewer|sonnet-high-behavior|claude-code-review|_CODE in /Users/manta/source/repos/manta/squadron/src/squadron/review/default_reviewer.py"
  - "grep _parse_effort|RESERVED_PARAMS|accepts \\[|accepts ['\\[]|MAX_SUPPORTED_OPTIONS|REVIEW_RUN_OPTIONS|REFUSED_OPTIONS|needs an alias that sets an effort|no --effort|Only the Claude|define a variant|effort in /Users/manta/source/repos/manta/squadron/tests"
  - "grep models\\.toml in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _parse_effort|RESERVED_PARAMS|accepts \\[|MAX_SUPPORTED_OPTIONS|REVIEW_RUN_OPTIONS|REFUSED_OPTIONS|needs an alias that sets an effort|EXECUTOR_STEP_KEYS|known_keys in /Users/manta/source/repos/manta/squadron/tests"
  - "grep models_toml|header|Slice 931|effort in /Users/manta/source/repos/manta/squadron/tests/cli/test_models_init.py"
  - "grep resolve_full|session_effort|build_review_revise_definition|_command_alias_reason|needs an alias|sets an effort|recipe_usage_record|RecipeReviewCall\\(|recipe_review_request\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep RecipeReviewCall\\(|recipe_review_request\\(|render_stage_section\\(|check_recipe_members|validate_recipe_review\\(|resolve_review_model_ref\\(|_run_reviewer in /Users/manta/source/repos/manta/squadron/tests"
  - "grep cannot be used with --max|unsupported|MAX_SUPPORTED|--max.*refus|refus.*--max|_OPTIONS|options_refused|refused option in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "list_files **/{test_command_gate_text.py,test_review_max_cli.py,test_review_revise.py,test_review_resolve_reviewer.py,test_review_background*.py,test_review_pr_from.py,test_run_pipeline_lazy.py,test_prompt_renderer.py,test_resolver_pools.py,test_recipe_runner.py,test_command_reviewer.py,test_model_ref.py,test_\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/docs/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep parametrize|MAX|max_supported|refus|unsupported in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_max_cli.py"
  - "grep example|\\[aliases\\.|# effort|def build_starter_text|def leading_comment_block|effort in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/models_init.py"
  - "grep Refused before any model call|^## Unreleased|^## \\[Unreleased\\]|closing|#357|max_output_tokens in /Users/manta/source/repos/manta/squadron"
  - "list_files {commands/sq/review.md,commands/agents/sq-review/SKILL.md,docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep models\\.toml|tool_use|max_output_tokens|reasoning effort in /Users/manta/source/repos/manta/squadron/docs"
  - "grep models\\.toml in /Users/manta/source/repos/manta/squadron/docs"
  - "grep recipe_usage_record\\(|recipe_review_request\\(|resolve_review_model_ref\\(|RecipeReviewRequest\\(|def _request|ref\\.|_request\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep recipe_review_request\\(|_request\\(|RecipeRef|resolve_review_model_ref|def run_recipe_cli in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/review/command_review"
  - "grep \\\"prune\\\"|def prune|\\\"--yes\\\"|command\\(\\\"run\\\"|add_typer\\(.*stats|name=\\\"run\\\"|@stats_app\\.command\\(\\\"run|\\\"run\\\"\\) in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep OPENROUTER_API_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def default_runs_dir|def runs_dir|DEFAULT_RUNS|\\.squadron/runs|\\\"runs\\\"|runs_dir\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep _dispatch_via_session\\(|_dispatch_via_agent\\(|def _dispatch\\b|def _use_session|sdk_session|is_sdk|allowed_tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep alias_errors|raise ClassificationError|def _collect_unknown_template|def _require_review_template in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep 956|958|0\\.26\\.15 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^## \\[0\\.26\\.1[0-9]\\]|^## \\[Unreleased\\] in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep def body_steps|def inner_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep EffortRefusedError|asked_effort|effort_check|step_effort|def parse_effort|effort_refusal|model_effort_levels|one_shot|asked_effort in /Users/manta/source/repos/manta/squadron"
  - "grep EffortRefusedError|asked_effort|effort_check|step_effort|def parse_effort|effort_refusal|model_effort_levels|reviewer_effort|asked_effort in /Users/manta/source/repos/manta/squadron/src"
  - "grep class OutputMode|^\\s+[A-Z_]+ = \"[a-z]+\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_output.py"
  - "grep load_builtin_aliases\\(\\)\\[|get_all_aliases\\(\\)\\[[^]]+\\] ==|== \\{\\s*\\\"profile\\\"|keys\\(\\) ==|set\\(.*aliases.*\\) ==|len\\(load_builtin_aliases|len\\(get_all_aliases in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def (_parse_effort|parse_effort|model_effort|resolve_full|_resolve_pool|resolve|resolve_review_model_ref|validate_recipe_review|check_recipe_members|_command_alias_reason|recipe_review_request|_run_reviewer|merge_recipe|render_stage_section|run_recipe_review|recipe_usage_record|run_recipe_part|resol\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep MAX_SUPPORTED_OPTIONS|REVIEW_RUN_OPTIONS|RESERVED_PARAMS|class RecipeReviewCall|class RecipeRef|class StepClassification|class ResolvedModel|class ModelAlias|class EffortRefusedError|class ModelResolutionError|class PromptOnlyUnsupportedError|INVALID_PARAMETER|CLASSIFICATION_FAILED in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\[aliases\\.([^\\]]+)\\]|^model = |^profile = |^effort = |^\\[recipes|^# |^#\\s*(Effort|effort) in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "list_files {tests/models/test_aliases.py,tests/cli/test_models_init.py,tests/pipeline/test_resolver.py,tests/pipeline/test_resolver_pools.py,tests/pipeline/test_prompt_renderer.py,tests/cli/test_review_resolve_reviewer.py,tests/cli/test_review_pr_from.py,tests/cli/test_review_background*.py,tests/pipeline/step\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep claude-code-review|sonnet-high-behavior|ember-deepseek|haiku-line-pass in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,commands/sq/review.md,commands/agents/sq-review/SKILL.md,CHANGELOG.md,src/squadron/cli/commands/models_init.py} in /Users/manta/source/repos/manta/squadron"
  - "grep claude-code-review|reviewer|dedupe|comb|verif|model:|command: in /Users/manta/source/repos/manta/squadron/src/squadron/data/recipes"
  - "grep resolve_full\\(|resolve_review_model_ref\\(|ModelResolutionError|PromptOnlyUnsupportedError|set_model\\(|session_effort|model_effort\\(|_parse_effort|RESERVED_PARAMS|build_review_revise_definition\\(|_validate_review_model\\(|recipe_review_request\\(|merge_recipe\\(|recipe_usage_record\\(|_is_recipe_name\\(|S\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep resolve_full\\(|ModelResolutionError|PromptOnlyUnsupportedError|set_model\\(|model_effort\\(|_parse_effort|RESERVED_PARAMS|_validate_review_model\\(|recipe_review_request\\(|merge_recipe\\(|recipe_usage_record\\(|_is_recipe_name\\(|_ALLOWED_KEYS|def _review_config|def expand in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep EXECUTOR_STEP_KEYS\\s*=|known_keys\\s*=|_ALLOWED_KEYS\\s*=|def _run_revise_loop_if_requested|def run_review_revise|def review_(slice|arch|tasks|code|pr)\\b|judge_model|def _judge|_resolve_model\\(|def _resolve_model_and_profile|MAX_SUPPORTED_OPTIONS|--max in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _step_sdk_candidate|def _connect_lazy_session|one_shot|allowed_tools.*\\[\\]|_calls_no_new_model\\(|def _is_one_shot|ALLOWED_TOOLS_KEY in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep session_effort|EXECUTOR_STEP_KEYS = |Refused before any model call|--effort|models\\.toml|## Unreleased|^## \\[?Unreleased|prune|--yes in /Users/manta/source/repos/manta/squadron"
  - "grep RESERVED_PARAMS|MAX_SUPPORTED_OPTIONS|REVIEW_RUN_OPTIONS|known_keys|reviewer_effort|RecipeRef\\(|build_review_revise_definition|_parse_effort|_is_recipe_name|_validate_review_model in /Users/manta/source/repos/manta/squadron/tests"
  - "grep known_keys|== \\{|frozenset\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_known_keys.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/docs"
  - "grep \\-\\-max|may go with|options (that|which)  in /Users/manta/source/repos/manta/squadron/commands/sq/review.md"
  - "grep sq-review|SKILL\\.md|def _request\\b|\"--effort\"|--effort in /Users/manta/source/repos/manta/squadron"
  - "grep fan_out|FAN_OUT|# \\[aliases|# ?\\[aliases\\.|max_output_tokens|effort in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve_review_model_ref\\(|validate_recipe_review\\(|check_recipe_members\\(|classify_review_model\\(|_command_alias_reason\\(|render_stage_section\\(|resolve_reviewer\\(|_classify_or_exit\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve|classify|_check|preflight|refuse|def start_background|def _start in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_background.py"
  - "grep claude-code-review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep claude-code-review|_parse_effort in /Users/manta/source/repos/manta/squadron/tests"
  - "grep 956|958|\\b(49|50|51)\\b.*slice|slice.*\\b(49|50|51)\\b|357 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep choose-the-effort|effort per review|956|958 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep --help|get_command|typer|options?_table|COMMANDS\\.md|params in /Users/manta/source/repos/manta/squadron/tests/docs"
  - "grep ^(combs|verifiers|dedupe|reviewers): in /Users/manta/source/repos/manta/squadron/src/squadron/data/recipes"
  - "grep effort in /Users/manta/source/repos/manta/squadron/docs"
turns: 160
promptTokens: 18097172
cachedTokens: 17516102
cacheWriteTokens: 580872
completionTokens: 325115
durationSeconds: 1298.1
costUsd: 1.953891
runId: run-20261230-p456-7c967283
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: proportionality
    summary: "Task 10 is too large for one task"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:233-264"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A recipe reviewer's level refusal has no stated exception type, so it can escape classification uncollected"
    location: "src/squadron/pipeline/classification.py:498-527"
  - id: F003
    severity: concern
    category: sequencing
    summary: "`sq run --prompt-only --next --resume <id> -p effort=…` silently drops the level"
    location: "src/squadron/cli/commands/run.py:1558-1560"
  - id: F004
    severity: concern
    category: sequencing
    summary: "The mid-run session hook does not open at the level of a design, tasks, implement or fix step"
    location: "src/squadron/pipeline/executor.py:889-910"
  - id: F005
    severity: concern
    category: sequencing
    summary: "Task 8.1 does not add `effort` to the step types' known-key sets, so `--strict` rejects every effort key"
    location: "src/squadron/pipeline/loader.py:358"
  - id: F006
    severity: concern
    category: sequencing
    summary: "Mid-run hook opens the session at a one-shot step's level, contrary to D6"
    location: "src/squadron/pipeline/executor.py:755"
  - id: F007
    severity: concern
    category: error-handling
    summary: "Prompt-only recipe refusal is swallowed by `_is_recipe_name`"
    location: "src/squadron/pipeline/prompt_renderer.py:250"
  - id: F008
    severity: concern
    category: coverage
    summary: "Combs and verifiers have no test that they keep their own level"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:111-118"
  - id: F009
    severity: concern
    category: coverage
    summary: "D2 rows are tested only at `expand()`, not at the sent level"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:211-216"
  - id: F010
    severity: concern
    category: duplication
    summary: "The prompt-only refusal is written in two places"
    location: "src/squadron/pipeline/prompt_renderer.py:206"
  - id: F011
    severity: concern
    category: commit-cadence
    summary: "Commit markers sit after nearly every task, and some are too small to commit alone"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:81-93"
  - id: F012
    severity: note
    category: dry
    summary: "The prompt-only session refusal is written twice, in Task 7.1 and Task 10.3"
    location: "src/squadron/pipeline/prompt_renderer.py:206-215"
  - id: F013
    severity: note
    category: specification
    summary: "Task 11.1 does not say which copy receives the loop body's key"
    location: "src/squadron/pipeline/review_revise.py:52-53, 94-118"
  - id: F014
    severity: note
    category: naming
    summary: "Task 1.1 calls `usage_capture`'s function the \"same name\", but the rename leaves it under the old name"
    location: "src/squadron/pipeline/usage_capture.py:83"
  - id: F015
    severity: note
    category: docs
    summary: "Task 5.1 adds a user-facing message that the design's message table lacks"
    location: "src/squadron/cli/commands/review.py:916-956"
  - id: F016
    severity: note
    category: test-coverage
    summary: "Task 7.1 does not repeat the \"pass the level only when asked\" rule, which keeps a renderer test unchanged"
    location: "tests/pipeline/test_prompt_renderer.py:567"
  - id: F017
    severity: note
    category: edge-case
    summary: "`loop: resolve:` accepts any dispatch key, so `effort` there would be sent unchecked"
    location: "src/squadron/pipeline/steps/loop.py:284-290"
  - id: F018
    severity: note
    category: docs
    summary: "Task 10.4 calls `--flagged` and `--item` \"not affected\", but they are checked"
    location: "src/squadron/cli/commands/run.py:1672-1686"
  - id: F019
    severity: note
    category: specification
    summary: "Task 4.3 does not say how the level reaches `render_stage_section`"
    location: "src/squadron/recipes/recipe_merge.py:221-252"
  - id: F020
    severity: note
    category: docs
    summary: "Task 4.1 gives no text for a `none` level on a command reviewer"
    location: "src/squadron/recipes/model_ref.py:146-147"
  - id: F021
    severity: note
    category: scope
    summary: "Task 2.2 (the starter file's example) is outside the design's list of updated files"
    location: "src/squadron/cli/commands/models_init.py:23-32"
  - id: F022
    severity: note
    category: test-coverage
    summary: "Task 10.5 has no automated check of the `sq run --validate` exit code for an unknown level"
    location: "src/squadron/cli/commands/run.py:1599-1615"
  - id: F023
    severity: note
    category: docs
    summary: "Task 12.3 does not name a document"
    location: "docs/PIPELINES.md:1190-1223"
  - id: F024
    severity: note
    category: test-coverage
    summary: "`tests/cli/test_command_surface.py` is not named in Task 12.7, and Task 12.4 does not say which section gets the option"
    location: "tests/cli/test_command_surface.py:27-31"
  - id: F025
    severity: pass
    category: coverage
    summary: "Every success criterion, every Test Case line and decisions D1–D8 map to tasks"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:51-321"
  - id: F026
    severity: pass
    category: accuracy
    summary: "The code, file and test claims in the task file match the repository"
    location: "src/squadron/pipeline/resolver.py:179-212; src/squadron/recipes/model_ref.py:62-148; src/squadron/cli/commands/review.py:853-972; src/squadron/pipeline/actions/dispatch.py:524-667"
  - id: F027
    severity: pass
    category: sequencing
    summary: "Sequencing and commit markers are sound"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:39, 81, 93, 120, 147, 177, 195, 264, 278, 295, 321"
  - id: F028
    severity: note
    category: clarity
    summary: "The Claude 5.x wildcard row is not enumerated in Task 2.1"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:72"
  - id: F029
    severity: note
    category: design-consistency
    summary: "Task 5.1's \"needs a model\" message is not in the design's messages table"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:127"
  - id: F030
    severity: note
    category: naming
    summary: "`_parse_effort` in `usage_capture` is not \"the same name\" after the rename"
    location: "src/squadron/pipeline/usage_capture.py:83"
  - id: F031
    severity: note
    category: design-consistency
    summary: "\"Of a pool, only members on a Claude profile count\" is not a recorded decision"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:244"
  - id: F032
    severity: note
    category: error-handling
    summary: "Under `--strict`, an `effort` key on a non-listing step gets two errors"
    location: "src/squadron/pipeline/loader.py:507"
  - id: F033
    severity: note
    category: clarity
    summary: "Task 10.4 says `--flagged` and `--item` are \"not affected\", which is not what D2 says"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:249"
  - id: F034
    severity: note
    category: docs
    summary: "Task 12.3 does not name the file that documents aliases"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:288"
  - id: F035
    severity: note
    category: live-checks
    summary: "Task 13.7's fallback has no stop line if `sol` also lacks credentials"
    location: "project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:309"
---

# Review: tasks — slice 958

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $1.2538 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.6983 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 11 findings | $0.0018 |

## Findings

### [CONCERN] Task 10 is too large for one task

Task 10 has five sub-sections. It creates a new module with a five-part rule, adds the session rules and a prompt-only path, changes four callers, and has ten test bullets, several of them CLI scenarios. Tasks 8 to 10 also share one commit across roughly fifteen files (line 39). Split Task 10 into 10a (`effort_check.py` and the session rules, with unit tests) and 10b (the callers and CLI tests). Keep the single commit at the end of 10b, as line 39 requires.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 10 is too large for one task and is committed as one block with Tasks 8 and 9" (project-documents/user/tasks/958-tasks.choose-the-effort-for-one-review-or-one-pipeline-step.md:233-264)

Task 10 has five subtasks: a new module with three rule families, three callers, a CLI refusal, and nine test bullets (lines 250–262). The commit at line 264 covers Tasks 8, 9 and 10 together, so nothing is committed between them. Split Task 10 into one task for `effort_check` with its session and prompt-only rules and their tests (10.1–10.3), and one for the callers and CLI refusals (10.4 and the CLI tests). Keep the single commit at the end, since the rationale on line 39 still holds.

### [CONCERN] A recipe reviewer's level refusal has no stated exception type, so it can escape classification uncollected

Tasks 4.1 and 9.1 pass the level into `resolve_review_model_ref` but do not say which exception a recipe refusal raises. `_review_recipe_row` catches only `ReviewModelError` (line 525) and collects it into `alias_errors`, which `classify_pipeline` raises as one error at lines 802-807. An `EffortRefusedError` (a `ValueError`, not a `ReviewModelError`, per Task 1.2 and D1) would escape as a raw exception. `run.py:611` catches only `ClassificationError`, so `sq run`, `--dry-run` and `--explain` would print a traceback, and the "every refusal in one error" rule in Task 10.5 would fail. Task 4.1 should say that a recipe's level refusal is raised as `ReviewModelError` through `_refuse`, as the member checks are.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `sq run --prompt-only --next --resume <id> -p effort=…` silently drops the level

Task 10.4 places the `-p effort` refusal in the plain `--resume` path. The `--prompt-only --next --resume` branch returns at run.py:1558-1560, before the resume block at line 1688. It calls `_handle_prompt_only_next(resume, model, verbosity=verbose)` (signature at run.py:1068-1072), which takes no `param`. So `-p effort=high` is ignored with no message. D2 (design line 129) refuses `-p` on any resume that reads none, and the parent plan's baseline (d) (project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:530) says an asked level is never dropped quietly. Task 10.4 should cover this branch too.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The mid-run session hook does not open at the level of a design, tasks, implement or fix step

Task 9.2 says the hook opens "at the step's own asked level". The hook takes its candidate from `_step_sdk_candidate` (called at executor.py:743), which returns `None` unless `step.step_type` is `dispatch`, `summary` or `compact` (lines 909-910). A `design`, `tasks`, `implement` or `fix` step therefore never supplies its level. Criterion 6 (design line 281) requires the session to open at the first session step's level. As I read the code, such a step on the resume path would then reach the guard at dispatch.py:647-658 and fail, or the session would open at a later step's alias level. Task 9.2 should say how the asked level of those step types is read, and Task 9.3 should name a design-step case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 8.1 does not add `effort` to the step types' known-key sets, so `--strict` rejects every effort key

`unknown_key_errors` (loader.py:341-369) reports each key that is not in `step_impl.known_keys` as an error under `--strict` (`--validate` calls it at run.py:1608). The sets are `_KNOWN_KEYS` in `steps/dispatch.py:38`, `steps/summary.py:11`, `steps/review.py:11`, `steps/phase.py:46`, and `_ALLOWED_KEYS` in `steps/fix.py:32`. Task 8.1 names only `fix.py`'s set. Task 8.2's "a step whose type does not list it" check reads these same sets. As written, strict validation reports `unknown key 'effort'` on each of these step types, and Task 8.3's loader tests are explicitly "without `strict`", so nothing catches it. Task 8.1 should name each set, and 8.3 should add a strict case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Mid-run hook opens the session at a one-shot step's level, contrary to D6

Task 9.2 (line 226) makes the hook open the session at the step's own asked level, else at the alias's level. It does not use the row that `session_effort` picks (Task 9.1, lines 222–223). `_step_sdk_candidate` (executor.py:889–926) returns any SDK dispatch, including `allowed_tools: []` ones, and those always take the one-shot route (dispatch.py:659–667). So in `[dispatch allowed_tools: [] on haiku, dispatch on sonnet with effort: low]`, the hook opens at haiku's alias level, and the `sonnet` step then fails at Task 6.2's mismatch check (line 160). D6 (design lines 199, 203) says the one-shot step is not the opener and the session opens at `low`. The eager path reads `session_effort` (run_session.py:79), but the hook also runs on paths that don't classify, such as `sq run --resume` of a prompt-only run (design line 176), and under LAZY pool classification. Task 9.3 tests the no-tools-first case only through `session_effort` (line 229) and the hook only for a step that asks (line 230). Make the hook use the same row as `session_effort`, and add a hook test for the no-tools-first case. This also bears on FR6 (design line 281).

Reviewer: haiku-xhigh, run 2

### [CONCERN] Prompt-only recipe refusal is swallowed by `_is_recipe_name`

Task 7.1 (line 184) passes the asked level into `_is_recipe_name`. That function catches `ReviewModelError`, logs it, and returns `False` (lines 264–266). The caller then falls through to `resolver.resolve` (lines 290–304), which also logs and continues, so the rendered `sq review` command carries the refused level with only a log line as the sign of refusal. The init-time check (Task 10.1, line 239) normally refuses such a recipe first, so this is latent. Still, D7 (line 213) and FR5 (design line 280) require a refusal, and the project forbids silent fallbacks. Have the level's refusal re-raise, for example as `PromptOnlyUnsupportedError`, instead of being caught here.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Combs and verifiers have no test that they keep their own level

FR2 (design line 277) says the level reaches "every reviewer and no other stage". The parent plan's baseline (b) (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:530`) names combs, verifiers, dedupe and the judge as keeping their own levels. Task 4.5 tests only the dedupe call on `haiku` in `haiku-line-pass`, which has no comb or verifier. Nothing tests a comb or verifier. Add cases for `haiku-sol-luna` (comb `luna-r`) and `haiku-line-pass-verified` (verifiers `sol-r`, `opus-high`), each at `low`, checking that those stages keep their aliases' levels.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D2 rows are tested only at `expand()`, not at the sent level

The design's Technical Requirements (design line 288) say tests for each D2 row "assert on the `AgentConfig.effort` or session options that would be sent". Task 8.3 (line 212) checks `expand()` output only, and Task 6.5 (line 170) feeds the action params directly. No test follows a `design`, `tasks`, `implement` or `fix` step's `effort`, or a `review:` block's `effort`, from `expand` through the action to the sent `AgentConfig`. A key that `phase.py` or `fix.py` drops between those two points would pass every test. Add a pipeline-level test per row that asserts the sent level.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The prompt-only refusal is written in two places

Task 7.1 (line 183) makes the renderer raise `PromptOnlyUnsupportedError` for an asked level on a session step. Task 10.3 (line 245) refuses the same case in the check before init. Two owners of one rule can diverge. The task also does not say where the new refusal goes in `_render_dispatch`, which returns early at lines 206–210 for a dispatch with no model, before any resolve call. Name one owner (the check) and have the renderer rely on it or call the same function. Put the no-model case explicitly in whichever owner is kept. The project rule against duplicated logic applies.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Commit markers sit after nearly every task, and some are too small to commit alone

There are ten markers for fourteen tasks (lines 81, 93, 120, 147, 177, 195, 264, 278, 295, 321). Task 3's commit (line 93) adds an argument that no caller passes until Task 5, so the commit is working but has no effect. Merge Tasks 1–4 into one marker, keep one after Task 5 (the first user-visible flag), put one after Tasks 6–7, keep the Tasks 8–10 block and the markers after 11, 12 and 14. The file's rule is "not after every task".

Reviewer: haiku-xhigh, run 2

### [NOTE] The prompt-only session refusal is written twice, in Task 7.1 and Task 10.3

Task 7.1 has `_render_dispatch` and `_render_summary` raise `PromptOnlyUnsupportedError` for a Claude step with a level (lines 181-184). Task 10.3 has the check refuse the same case (line 245). The check runs first in `_handle_prompt_only_init`, but the renderer is also the only refusal on the `--next` path (see above). Name one helper that both call, so the rule is written once.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 11.1 does not say which copy receives the loop body's key

`_body_review_config` returns `reviews[0].config` from the loaded pipeline's own step objects. Task 11.1 says to put `effort` on "the review step in the loop's body, on the copies", but not which structure to edit. Writing into the returned dict would change the loaded pipeline. The task should name the deep-copied `loop_config["steps"]` entry.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1.1 calls `usage_capture`'s function the "same name", but the rename leaves it under the old name

`usage_capture._parse_effort` is private and raises on unknown values. The `aliases.py` function (aliases.py:123) is lenient and returns `None`. Task 1.1 renames the latter to `parse_effort`, so the two names differ after the change. Say that `usage_capture._parse_effort` stays as it is.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 5.1 adds a user-facing message that the design's message table lacks

`--effort needs a model; pass --model` appears only in Task 5.1 (line 127). The design's Messages table (lines 250-262) is the source for message texts, and the task file's own rule (lines 40-41) says decisions are recorded in the design. Add the text to the design.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 7.1 does not repeat the "pass the level only when asked" rule, which keeps a renderer test unchanged

The test sets `resolve_full.side_effect` to a lambda that accepts only `action_model` and `step_model`. If `_render_dispatch` and `_render_summary` (prompt_renderer.py:212, 487) pass `effort=` on every call, the test raises `TypeError`. Design D1 (line 107) states the rule, but Task 7.1 does not. Repeat it there, as Task 6.5 does.

Reviewer: haiku-xhigh, run 1

### [NOTE] `loop: resolve:` accepts any dispatch key, so `effort` there would be sent unchecked

`loop.resolve` accepts every key in `dispatch_type.known_keys` (loop.py:287). Once Task 8.1 adds `effort` to dispatch's keys, `resolve: {effort: X}` passes validation and expands to `step_effort`. The check in Task 10.1 walks `body_steps`, which does not include `resolve`, so that level is never checked. This is not normal use. Either reject `effort` in `resolve` or add `resolve` to the walk.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10.4 calls `--flagged` and `--item` "not affected", but they are checked

D2 (design line 129) says `--resume` with `--flagged` or `--item` applies `-p`, so it is checked as a new run. Both call `_run_pipeline_sdk`, which classifies at run.py:608. "Not affected" can read as "no check". Say "not refused by the plain-resume rule, and checked as a new run".

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4.3 does not say how the level reaches `render_stage_section`

`render_stage_section(outcome, recipe_name, verdict)` has no level parameter, and `merge_recipe` calls it (recipe_merge.py:282). Task 4.3 says the section gets a line but does not say to add a parameter. A junior would add one, but the task should say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4.1 gives no text for a `none` level on a command reviewer

`_command_alias_reason` returns "needs an alias that sets an effort level" for `Effort.none` (line 146-147). With `--effort none`, the user did set a level, so the text is wrong. Task 4.1 should give the asked-level text.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2.2 (the starter file's example) is outside the design's list of updated files

The design's Updated list (line 291) names the `models.toml` header, not the starter's example. The starter is built from the header by `build_starter_text`, and the header test (tests/cli/test_models_init.py:38-43) already enforces the field names. Task 2.2 traces to no success criterion. Cut it or name the criterion it serves.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10.5 has no automated check of the `sq run --validate` exit code for an unknown level

Criterion 4 (design line 279) names `sq run --validate`. Task 8.3 tests `validate_pipeline` as a function, and Task 13.4 checks the CLI only live. Add one CLI test: `--validate` on a pipeline with `effort: hgh` exits 1 and lists the levels.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 12.3 does not name a document

Task 12.3 says "where `models.toml` aliases are documented". No page lists alias fields. The `models.toml` header (lines 5-26) does, and PIPELINES.md has a short section at line 1190. Name the place.

Reviewer: haiku-xhigh, run 1

### [NOTE] `tests/cli/test_command_surface.py` is not named in Task 12.7, and Task 12.4 does not say which section gets the option

That test requires every long flag of `review pr` to appear in the `## Subcommand: pr` section of `commands/sq/review.md`, and the reverse. Task 12.4 says only "the option". Name the section and add the test to 12.7.

Reviewer: haiku-xhigh, run 1

### [PASS] Every success criterion, every Test Case line and decisions D1–D8 map to tasks

I checked criteria 1–8, the technical and integration requirements, and all 24 Test Case lines (design 358–381) against the tasks. Each is covered, with the gaps noted above. No task traces to nothing, apart from Task 2.2.

Reviewer: haiku-xhigh, run 1

### [PASS] The code, file and test claims in the task file match the repository

Confirmed: `resolve_full` and `_resolve_pool` signatures and `ResolvedModel.effort`; `RecipeRef`, `check_recipe_members`, `_command_alias_reason`, `resolve_review_model_ref`; `resolve_reviewer`, `_classify_or_exit`, `SingleModel`, `_run_review_command`; the dispatch expected-error tuple and both dispatch routes; `REVIEW_RUN_OPTIONS` (11 entries, as pinned); `MAX_SUPPORTED_OPTIONS`; `--effort` already on `_dispatch-run` and `_summary-run`; the named tests and fixtures, including `sonnet-high-behavior`, `ember-deepseek` (refused at `medium` via `deepseek4-flash`), `haiku-line-pass` and `P6` (no `effort` param). Only the `_parse_effort` naming differs, noted above.

Reviewer: haiku-xhigh, run 1

### [PASS] Sequencing and commit markers are sound

Dependencies run forward (1→14), with no circular imports: `step_effort.py` imports only `core` and `models`, and classification does not import the check. Commits fall at working, tested points (2, 3, 4, 5, 6, 7, 8–10, 11, 12, 14), not after every task. The existing pins are named or covered: `test_review_pr_from.py:251` (count), `test_fix_step.py:33`, `test_models_init.py:38-43` (header), and the `resolve_full`/`expand` call shapes.

Reviewer: haiku-xhigh, run 1

### [NOTE] The Claude 5.x wildcard row is not enumerated in Task 2.1

The design row "every Claude alias on a 5.x model" (design line 153) names no aliases. Task 2.1 says "every alias in D3's table". In `models.toml` the set is twelve aliases: `fable` (48), `opus5` (62), `opus` (55), `sonnet5` (83), `sonnet` (76), `haiku` (97), `haiku-xhigh` (106), `sonnet-high` (114), `sonnet5-high` (122), `opus-high` (130), `opus5-high` (138), `fable-medium` (146). List them in Task 2.1, because a missed alias is refused with "no list" and no test would catch it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 5.1's "needs a model" message is not in the design's messages table

`--effort needs a model; pass --model` is a new user-visible message. It is not in the design's API Contracts table (design lines 254–262), and it is not among the decisions the Context Summary says were made here (lines 40–45). Add the row to the design.

Reviewer: haiku-xhigh, run 2

### [NOTE] `_parse_effort` in `usage_capture` is not "the same name" after the rename

Task 1.1 (line 54) renames `aliases._parse_effort` to `parse_effort` and says the function "of the same name" in `usage_capture` stays. That function is `_parse_effort` (private), so the names diverge after the rename. The two behave differently: the alias parser matches exactly and returns `None` (`aliases.py:123`), while the stored-value parser strips, lowercases and raises. Say that the two stay separate and under which names, so no one unifies them.

Reviewer: haiku-xhigh, run 2

### [NOTE] "Of a pool, only members on a Claude profile count" is not a recorded decision

D6 (design lines 196–197) has no pool rule. The rule is reasonable, but it is a design decision and is not among the decisions listed at lines 40–45. Record it in the design, or say why it follows from D6.

Reviewer: haiku-xhigh, run 2

### [NOTE] Under `--strict`, an `effort` key on a non-listing step gets two errors

`validate_pipeline` runs `unknown_key_errors` under `strict` (lines 507–511), which reports `effort` as an unknown key (loader.py:358). Task 8.2 (line 207) also adds the "has no effect" error unconditionally. So `--strict` reports the same key twice. Exclude `effort` from `unknown_key_errors`, or state that the new error replaces it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 10.4 says `--flagged` and `--item` are "not affected", which is not what D2 says

D2 (design line 129) says `--resume` with `--flagged` or `--item` applies `-p`, "so there it is checked as in a new run". Task 10.4 reads as though those paths skip the check. Say they are checked like a new run and only the plain resume refuses.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 12.3 does not name the file that documents aliases

"Where `models.toml` aliases are documented" could be `docs/PIPELINES.md` (lines 1190–1223, which describe aliases and `models.toml`) or another document. Name the file.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 13.7's fallback has no stop line if `sol` also lacks credentials

If `OPENROUTER_API_KEY` is unset, the task falls back to `--model sol`. `sol` uses the `openai-oauth` profile (`models.toml:171–173`), which needs a ChatGPT login. If that is also missing, the task gives no next step. Say to write a `BLOCKED:` line under 13.7 in that case.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 20079 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 160
- Tokens — prompt / cached / cache write / completion / reasoning: 18097172 / 17516102 / 580872 / 325115 / not computed
- Duration: 1298.1 s
- Cost: $1.95
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers are the new ones: Task 10 was split, so the former Tasks 11 to 14 are now 12 to 15.

- [concern] Finding 1, Task 10 too large: changed. Task 10 is the check, its rules and unit tests; the new Task 11 is the callers and CLI tests. Tasks 8 to 11 share one commit.
- [concern] Finding 2, recipe refusal has no exception type: changed. Task 4.1 raises it through `_refuse` as a `ReviewModelError`, which every caller already handles.
- [concern] Finding 3, `--prompt-only --next --resume` drops `-p effort`: changed. Task 11.1 refuses it before that branch, with a test; D2 in the design says so.
- [concern] Finding 4, mid-run hook and phase steps: kept. The hook has never served phase or `fix` steps; a Claude one that finds no session there already fails with a message, so no level is dropped. Task 9.2 now states this limit.
- [concern] Finding 5, known-key sets: changed. Task 8.1 names each set, and 8.3 has a `strict` test.
- [concern] Finding 6, hook opens at a one-shot step's level: changed. With a key in the pipeline the hook passes over an `allowed_tools: []` dispatch, as `session_effort` does. Test added in 9.3, sentence in D6.
- [concern] Finding 7, refusal swallowed by `_is_recipe_name`: changed. With an asked level the error is raised as `PromptOnlyUnsupportedError`; test added.
- [concern] Finding 8, combs and verifiers untested: changed. Task 4.5 adds `haiku-sol-luna` and `haiku-line-pass-verified`.
- [concern] Finding 9, D2 rows tested only at `expand()`: changed. Task 11.2 runs each row through the executor and asserts the level sent.
- [concern] Finding 10, prompt-only refusal in two places: changed. One function in `prompt_renderer.py` holds the rule, including the no-model case; the renderer and the check both call it.
- [concern] Finding 11, too many small commits: changed. Tasks 1 to 3 share a marker, and so do 6 and 7; eight markers remain.
- [note] Finding 12, same refusal written twice: changed with finding 10.
- [note] Finding 13, which copy gets the loop key: no change. Task 12.1 already says the copies and never the loaded pipeline.
- [note] Finding 14, "same name" after the rename: corrected in Task 1.1.
- [note] Finding 15, message missing from the design's table: corrected. The row is added, since the task file says the texts are there.
- [note] Finding 16, pass the level only when asked: no change. D1 states the rule for the renderer's calls too.
- [note] Finding 17, `loop: resolve:` is not walked: corrected. Task 10.1 claimed every depth; it now names the `resolve:` dispatch.
- [note] Finding 18, `--flagged` and `--item` "not affected": corrected in Task 11.1.
- [note] Finding 19, how the level reaches `render_stage_section`: no change; left to implementation.
- [note] Finding 20, text for `none` on a command reviewer: no change; left to implementation.
- [note] Finding 21, starter file outside the design: cut. The starter copies the header, which documents the field.
- [note] Finding 22, no CLI test of `--validate`: no change. Task 8.3 tests the validator and Task 14.4 runs the command.
- [note] Finding 23, Task 13.3 names no document: corrected to `docs/PIPELINES.md`.
- [note] Finding 24, `test_command_surface.py` not named: no change. The rule on existing tests covers it.
- [pass] Finding 25, criteria and decisions map to tasks: no change needed.
- [pass] Finding 26, code claims match: no change needed.
- [pass] Finding 27, sequencing is sound: no change needed; fewer markers after finding 11.
- [note] Finding 28, Claude 5.x aliases not listed: no change. The rule "every Claude alias on a 5.x model" is checkable against `models.toml`.
- [note] Finding 29, same as finding 15: corrected there.
- [note] Finding 30, same as finding 14: corrected there.
- [note] Finding 31, pool members on a Claude profile: no change. It follows from D6, whose rule is about steps in the Claude session.
- [note] Finding 32, two errors under `--strict`: no change. Both are true and the exit code is the same.
- [note] Finding 33, same as finding 18: corrected there.
- [note] Finding 34, same as finding 23: corrected there.
- [note] Finding 35, no stop line if `sol` has no login: no change. The general `BLOCKED:` rule covers missing credentials.
