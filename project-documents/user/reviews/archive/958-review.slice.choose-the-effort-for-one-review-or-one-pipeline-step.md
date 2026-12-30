---
docType: review
layer: project
reviewType: slice
slice: choose-the-effort-for-one-review-or-one-pipeline-step
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 0e34be1df09c7803ad072cf55905befd48442950
reviewedBlob: 626f85d3981a74be0bc49875e4f1e7db802d913e
reviewedBlobCurrent: false
parentBlob: 3600c6f746ee86ecf58ca423fc125f2f2d0ff9a7
parentBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md"
    chars: 25257
    sha256: ab304a002b4e915fa4a0e4122efe21479e9c4c5640b10a8c2e13b22ec72fbfd5
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/core/models.py"
  - "src/squadron/models/aliases.py"
  - "src/squadron/data/models.toml"
  - "src/squadron/review/default_reviewer.py"
  - "src/squadron/data/recipes/claude-code-review.yaml"
  - "src/squadron/providers/openai/provider.py"
  - "src/squadron/pipeline/resolver.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/context_rotation.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/cli/commands/run.py"
  - "tests/pipeline/test_known_keys.py"
  - "tests/providers/test_effort_inventory.py"
  - "src/squadron/cli/commands/models_init.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/recipes/ember-deepseek.yaml"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/pipeline/actions/summary.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/pipeline/writer_trailer.py"
  - "src/squadron/cli/commands/review_output.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "tests/cli/test_review_pr_from.py"
  - "src/squadron/cli/commands/dispatch_run.py"
  - "tests/pipeline/actions/test_dispatch_usage.py"
  - "tests/pipeline/steps/test_summary.py"
  - "src/squadron/data/recipes/sonnet-high-behavior.yaml"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/cli/commands/stats.py"
  - "tests/cli/test_command_gate_text.py"
searches:
  - "grep class Effort\\b|applies_effort|def model_effort|class ResolvedModel|class RecipeRef|class RecipeReviewCall|def resolve_review_model_ref|def resolve_full|def classify_pipeline|session_effort|def open_pipeline_session|def _body_steps|def build_review_revise_definition|def expand\\b|step_effort in ."
  - "list_files **/{models/effort.py,models/aliases.py,data/models.toml,pipeline/effort_check.py,pipeline/control_params.py,pipeline/loader.py,pipeline/sdk_session.py,pipeline/classification.py,recipes/model_ref.py,recipes/recipe_runner.py} in ."
  - "list_files project-documents/user/slices/*plan* in ."
  - "grep class Effort\\b|applies_effort|def model_effort|class ResolvedModel|class RecipeRef|class RecipeReviewCall|def resolve_review_model_ref|def resolve_full|def classify_pipeline|session_effort|def open_pipeline_session|def _body_steps|def build_review_revise_definition|def expand\\b|step_effort|class Pro\u2026 in src/squadron"
  - "list_files project-documents/user/slices/*958* in ."
  - "grep \\b51\\b.*(effort|Effort)|effort.*\\b357\\b|#357|357 in project-documents/user"
  - "grep effort|958|357|thinking in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^5[0-9]\\. |^\\d+\\. \\[.\\] \\*\\*\\(9[0-9]{2}\\)|choose the effort|per review|per pipeline step in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep applies_effort|ProviderCapabilities\\(|register_provider|class \\w+Provider in src/squadron/providers"
  - "grep sonnet-high-behavior|claude-code-review|haiku-line-pass|ember-deepseek in src/squadron"
  - "grep GEMINI|gemini in src/squadron/providers"
  - "grep gemini|GEMINI|openrouter|OPENROUTER|provider_type|ProviderType\\. in src/squadron/providers/profiles.py"
  - "grep RecipeReviewCall|def run_recipe|effort|/code-review|command in src/squadron/recipes/recipe_runner.py"
  - "grep effort in src/squadron/pipeline/sdk_session.py"
  - "grep effort|-p\\b|params in src/squadron/pipeline/run_session.py"
  - "grep def (rotate|reseed|_rotate|_reseed|_connect|_open|reconnect|_build)\\w*|self\\.effort|effort=|sdk_effort_options in src/squadron/pipeline"
  - "grep def _step_sdk_candidate|def _seeded_options|base_options|def seed_context|def set_model|def _reconnect|ClaudeSDKClient\\( in src/squadron/pipeline"
  - "grep merged_params|params\\[|\\*\\*params|action_config|config\\.update|\\{\\*\\* in src/squadron/pipeline/executor.py"
  - "grep strict|unknown key|unknown_key|_body_steps|def \\w+|KNOWN_|ALLOWED_|allowed_keys|reserved_param_error in src/squadron/pipeline/loader.py"
  - "grep reserved_param_error|not declared|undeclared|declared param|def _parse_param|def parse_params|-p in src/squadron"
  - "grep EXECUTOR_STEP_KEYS\\s*=|known_keys\\s*[:=]|known_keys = frozenset|\"effort\"|'effort' in src/squadron/pipeline"
  - "grep known_keys in src/squadron/pipeline/steps"
  - "grep _KNOWN_KEYS|_ALLOWED_KEYS|REVIEW_KEY|review_block|\\\"review\\\"|'review'|def _review|template|\\\"model\\\"|step_model|\\\"template\\\" in src/squadron/pipeline/steps/phase.py"
  - "grep _KNOWN_KEYS\\s*=|_ALLOWED_KEYS\\s*=|frozenset\\(\\{ in src/squadron/pipeline/steps"
  - "grep DISPATCH_FORWARDED_KEYS|MODEL_KEY|effort|resolve_full|resolver\\.resolve|ModelResolutionError|EffortRefused in src/squadron/pipeline/steps/dispatch.py"
  - "grep resolve_full|resolve\\(|ModelResolutionError|effort|resolve_review_model_ref|resolve_reviewer|ModelResolver\\( in src/squadron/pipeline/actions/review.py"
  - "grep resolve_full|\\.resolve\\(|resolve_model|model_effort|effort|_resolve_model|def _resolve in src/squadron/pipeline/actions/dispatch.py"
  - "grep resolve_full|\\.resolve\\(|model_effort|effort in src/squadron/pipeline/actions/summary.py"
  - "grep no_tools|declares_no_tools|allowed_tools|ALLOWED_TOOLS|PERSISTENT_SESSION_STEP_TYPES\\s*=|_SESSION_MODEL_ACTION_TYPES\\s*=|_calls_no_new_model in src/squadron/pipeline/classification.py"
  - "grep def declares_no_tools|def _calls_no_new_model in src/squadron"
  - "grep StepClass\\.SDK_REQUIRED|def _classify_alias|def _classify_row|def _step_class|NO_TOOLS|no_tools in src/squadron/pipeline/classification.py"
  - "grep def resolve_reviewer|SingleModel|model_effort|effort|class SingleModel|def _max|--max|--from|--judge|--background|--prompt-only|--no-save|--output-path|--diff|--model|def review_(slice|arch|tasks|code|pr) in src/squadron/cli/commands"
  - "grep _dispatch-run|_summary-run|\"--model\"|'--model'|--model in src/squadron/pipeline/prompt_renderer.py"
  - "grep _dispatch-run|_summary-run|def dispatch_run|def summary_run in src/squadron/cli"
  - "grep effort|--model|model: str|profile: str in src/squadron/cli/commands/dispatch_run.py"
  - "grep effort|model: str|def summary_run in src/squadron/cli/commands/summary_run.py"
  - "grep \"stats\"|def stats|@app.command\\(\"run\"|def run_command|--validate|--prompt-only|--dry-run|--explain|--strict in src/squadron/cli"
  - "grep \"actions\"|'actions'|actions=|def stats_run|command\\(\\\"run\\\"|command\\(\\\"slice\\\"|@stats_app|name=\\\"run\\\"|\\\"run\\\"\\) in src/squadron"
  - "grep resume|--param|params in src/squadron/cli/commands/run.py"
  - "grep param_list|_assemble_params\\(|resume_params in src/squadron/cli/commands/run.py"
  - "grep \"--param\"|--param.*resume|resume.*--param|cannot be combined with --resume|param_pairs\\( in src/squadron/cli/commands/run.py"
  - "grep if resume|resume is not None|if param|param and resume|param\\) in src/squadron/cli/commands/run.py"
  - "grep known_keys|RESERVED_PARAMS|MAX_SUPPORTED_OPTIONS|REFUSED_OPTIONS|REVISE_PIPELINE_BY_KIND|load_builtin_aliases|data/models\\.toml|docs/COMMANDS|commands/sq|PIPELINES\\.md|def test_.*expand|StepClassification\\(|session_effort|ResolvedModel\\( in tests"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,commands/sq/review.md,CHANGELOG.md,src/squadron/data/commands/sq/review.md,src/squadron/data/**/review.md} in /Users/manta/source/repos/manta/squadron"
  - "grep effort|Effort in tests/providers/test_effort_inventory.py"
  - "grep MAX_SUPPORTED_OPTIONS|REFUSED_OPTIONS|RESERVED_PARAMS|reserved_param_error|known_keys|REVISE_PIPELINE_BY_KIND|\"effort\"|effort in tests/docs"
  - "grep effort|tool_use|max_output_tokens in src/squadron/cli/commands"
  - "grep MAX_SUPPORTED_OPTIONS|REFUSED_OPTIONS|RESERVED_PARAMS|set\\(RESERVED|== \\{\"|== frozenset|len\\(RESERVED|reserved_param_error\\( in tests"
  - "grep def sdk_effort_options|thinking|Effort\\.none|effort in src/squadron/providers/sdk/provider.py"
  - "grep 2\\.1\\.357|supported_efforts|reasoning_effort|applies_effort in /Users/manta/source/repos/manta/squadron/src"
  - "grep f\"/\\{|\"/\"|command_review|def _command_text|\\{command\\}|effort in src/squadron/review/command_review"
  - "grep effort in src/squadron/stats"
  - "grep \"--output\"|OutputMode\\.FILE|FILE = \"file\"|class OutputMode in src/squadron/cli/commands/review_output.py"
  - "grep effort in src/squadron/cli/commands/stats.py"
  - "grep effort in src/squadron/cli"
  - "grep effort in src/squadron/cli/stats_views.py"
  - "grep no --effort|--effort flag|no effort flag|alias.*effort|define (another|a) .*alias.*effort|effort.*alias in /Users/manta/source/repos/manta/squadron"
  - "grep stage_config\\(|def stage_config|config_key|stage_identity in src"
  - "grep classify_pipeline\\(|classify_for_run|def _prompt_only|def prompt_only_init|def render_prompt_only|trailer in src/squadron"
  - "grep _dispatch_via_agent\\(|_dispatch_via_session\\(|def _route|explicit|_agent_profile_name\\(|if .*profile.*:$ in src/squadron/pipeline/actions/dispatch.py"
  - "grep def body_steps|def inner_steps|def expand in src/squadron/pipeline/steps/fan_out.py"
  - "grep use_session|DispatchRoute\\.|def dispatch_route|class DispatchRoute in src/squadron/pipeline/actions"
  - "grep _run_branch\\(|model_ids|resolve_model_alias\\(|\\.resolve\\(|resolve_full\\( in src/squadron/pipeline/executor.py"
  - "grep ^from squadron\\.models|^from squadron\\.pipeline|^import squadron\\.models|from squadron\\.models\\.aliases in src/squadron/providers"
  - "grep ^from squadron\\.providers|^from squadron\\.pipeline in src/squadron/models"
  - "grep def resolve_full\\(|def resolve_review_model_ref\\(|def open_pipeline_session\\(|def classify_pipeline\\(|def resolve\\(self|lambda .*resolve_full|resolve_full= in tests"
  - "grep resolve_full\\.assert|resolve_review_model_ref\\.assert|open_pipeline_session\\.assert|assert_called_once_with\\(.*effort|call_args.*effort in tests"
  - "grep D2.*(flag|--effort)|--effort.*(alias|D2)|no .--effort. flag in project-documents/user/slices"
  - "grep def is_sdk_profile in src/squadron/providers"
  - "grep class Effort\\b|applies_effort|reviewer_effort|session_effort|def open_pipeline_session|def resolve_full|def resolve_review_model_ref|class RecipeRef\\b|class RecipeReviewCall|def run_recipe\\b|def run_recipe_review|def classify_pipeline|def _body_steps|step_effort|def build_review_revise_definition|cl\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files **/*900-slices* in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files **/{effort,aliases,models,resolver,classification,sdk_session,control_params,loader,prompt_renderer,effort_check,model_ref,recipe_runner,recipe_review,recipe_merge}.{py,toml} in /Users/manta/source/repos/manta/squadron"
  - "grep class Effort\\b|applies_effort|reviewer_effort|session_effort|def open_pipeline_session|def resolve_full|def resolve_review_model_ref|class RecipeRef\\b|class RecipeReviewCall|def run_recipe\\b|def run_recipe_review|def classify_pipeline|def _body_steps|step_effort|def build_review_revise_definition|cl\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\b(51|958|357)\\b|effort|Future Slices in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep ^def |^class |^_[A-Z_]+ *[:=]|lru_cache|get_all_aliases\\(\\)|_load_|user.*shipped|merge in /Users/manta/source/repos/manta/squadron/src/squadron/models/aliases.py"
  - "grep fan_out|model_id|\"models\"|branch in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/fan_out.py"
  - "list_files src/squadron/pipeline/steps/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep PERSISTENT_SESSION_STEP_TYPES|_ONE_SHOT_STEP_TYPES|_SESSION_MODEL_ACTION_TYPES|allowed_tools|def _calls_no_new_model|def _classify_container|def _classify_inner|container_path=|body_steps|_body_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep effort|_dispatch_via_agent\\(|_dispatch_via_session\\(|def execute|params\\[|params\\.get\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep params=|merged|\\*\\*params|config\\.params|dict\\(params|def _build_action_context|ActionContext\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep applies_effort|effort in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep _dispatch-run|_summary-run|prompt_only|prompt-only|def _render_dispatch|def _render_summary|def _render_review|sdk|is_sdk|Claude in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep def rotate|def compact|def seed_context|open_pipeline_session\\(|def _connect|ClaudeSDKClient\\(|self\\.effort|effort= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep ^def |^async def |@app\\.command|@review_app|_from|--from|--max|max_rounds|background|model_effort|SingleModel\\(|resolve_reviewer\\(|ModelResolutionError|judge|--model|\"--output\"|--no-save|def _run_review_command|def resolve_reviewer in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep argv|sys\\.argv|forward|command_line|_build_args|def background_review|OPTION_HELP|def _worker_command|subprocess|--model|model_flag|\"--from\"|--from in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_background.py"
  - "grep def review_pr|\"--from\"|from_file|--from|refuse.*model|--model.*from|cannot be used with|--judge in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep ModelResolutionError|default_code_reviewer|default reviewer|except .*Error in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{haiku-line-pass,ember-deepseek,sonnet-high-behavior,claude-code-review,P6,P4,comb,recipe*}*.{yaml,toml,md,json} in /Users/manta/source/repos/manta/squadron/src"
  - "grep class RecipeRef|class RecipeReviewCall|def run_recipe\\b|def run_recipe_review|def resolve_review_model_ref|reviewer_effort|effort in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep ModelResolutionError|ReviewModelError|default_code_reviewer|resolve_review_model_ref in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep except BaseException|except Exception|except ActionError|action\\.execute\\(|\\.execute\\(ctx|\\.execute\\(context in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \\.execute\\(|except Exception|except ProviderError|except \\(|_execute_step_once\\(|def _run_action in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep reply_from|cancelled|rejected|def _run_step_actions|def execute_pipeline|def _execute_fan_out_step|ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/__init__.py"
  - "grep def execute_stamped|async def execute_stamped in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _step_sdk_candidate|def _connect_lazy_session|def _resolve_session_level|effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_session.py"
  - "grep _KNOWN_KEYS|def unknown_key_errors|def expand|step_type\\b.*=|class .*StepType|def body_steps|def inner_steps|register\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep known_keys|_KNOWN_KEYS|RESERVED_PARAMS|RecipeRef\\(|ResolvedModel\\(|REVIEW_RUN_OPTIONS|unknown key|build_review_revise_definition|_dispatch-run|--effort|effort_levels|models_toml_path|session_effort in /Users/manta/source/repos/manta/squadron/tests"
  - "grep known_keys|_KNOWN_KEYS|== \\{|frozenset\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps"
  - "grep \"--effort\"|effort: str|effort: Effort|def _dispatch_run|def dispatch_run|_summary-run|def summary_run in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def default_code_reviewer|sonnet-high-behavior|haiku-line-pass|def default_reviewer|def default_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep def default_code_reviewer|def default_reviewer|CODE_RECIPE|DEFAULT_CODE|recipe_can_run in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep \"--prompt-only\"|\"--validate\"|\"--explain\"|\"--dry-run\"|\"--strict\"|\"-p\", \"--param\"|\"--param\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md,commands/sq/review.md,src/squadron/data/commands/sq/review.md,.claude/commands/sq/review.md} in /Users/manta/source/repos/manta/squadron"
  - "grep add_typer\\(.*stats|\"stats\"|name=\"stats\"|def stats_run|\"run\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep no_tools|declares_no_tools|allowed|tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep resume in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def resume_params|def record_resume_model|def _apply_resume_model|resume_params in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep param in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep param_list|param_pairs|_apply_param_overrides\\(|refuse.*--param|--param.*resume|--resume.*--param in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep classify_pipeline\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep run_session import|def classify_for_run|def _classify in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep classify_for_run\\(|prompt_only in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep effort|def to_dict|\"model\" in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep def to_json|\"actions\"|actions= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep def run_usage_report|def render_run_report|effort in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def render_run_report|def run_report_json|\"effort\"|\\beffort\\b.*add_column|add_column\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def render_run_report|def run_usage_report|def run_report_json in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _RUN_COLUMNS\\s*=|def _model_cell|def _usage_cells|_USAGE_COLUMNS\\s*=|effort in /Users/manta/source/repos/manta/squadron/src/squadron/cli/stats_views.py"
  - "grep gemini|ProviderType\\.|provider= in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep class .*Provider|capabilities|applies_effort|applies_output_budget in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep from squadron\\.(models|providers)|import squadron\\.(models|providers) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep squadron\\.models|squadron\\.pipeline|squadron\\.providers in /Users/manta/source/repos/manta/squadron/src/squadron/models"
  - "grep from squadron\\.models|import squadron\\.models in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "list_files {src/squadron/data/**/review.md,.claude/**/review.md,src/squadron/data/commands/**/*.md} in /Users/manta/source/repos/manta/squadron"
  - "grep commands/sq/review\\.md|sq/review\\.md|generated from|install-commands in /Users/manta/source/repos/manta/squadron"
  - "grep review\\.md|COMMANDS\\.md|PIPELINES\\.md|models\\.toml in /Users/manta/source/repos/manta/squadron/tests"
  - "grep sq-review|SKILL\\.md|generated|regenerat in /Users/manta/source/repos/manta/squadron"
  - "grep trailer|Effort-|effort.*commit|commit.*effort in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def start_review|start_review|def start_pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/mcp_server"
  - "grep unknown_key_errors\\(|strict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep start_pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/mcp_server"
turns: 236
promptTokens: 26421637
cachedTokens: 25781312
cacheWriteTokens: 640045
completionTokens: 317019
durationSeconds: 1323.6
costUsd: 2.422823
runId: run-20261230-p456-7c967283
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "A plain `sq run --resume` drops `-p`, so the D6 resume test cannot pass"
    location: "src/squadron/cli/commands/run.py:1689-1712"
  - id: F002
    severity: concern
    category: correctness
    summary: "A session opened mid-run by the executor's lazy hook uses the alias's level"
    location: "src/squadron/pipeline/executor.py:742-757"
  - id: F003
    severity: concern
    category: test-coverage
    summary: "Gemini levels are deferred, and `neon-medium` already breaks the design's own test"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:292"
  - id: F004
    severity: concern
    category: proportionality
    summary: "Proportionality: cut before implementation"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md#technical-decisions"
  - id: F005
    severity: fail
    category: correctness
    summary: "The D6 session exemptions do not match classification or the runtime"
    location: "src/squadron/pipeline/classification.py:270-282"
  - id: F006
    severity: concern
    category: correctness
    summary: "The `effort_levels` lookup order defeats \"a user's alias needs no change\""
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:145-146"
  - id: F007
    severity: concern
    category: integration
    summary: "Recipe reviewer levels reach `run_recipe` through a plan the design does not describe"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:100"
  - id: F008
    severity: concern
    category: correctness
    summary: "The 957 rule checks the alias's level, not the asked level"
    location: "src/squadron/recipes/model_ref.py:146-147"
  - id: F009
    severity: concern
    category: error-handling
    summary: "The default-reviewer fallback and the pool path drop the asked level"
    location: "src/squadron/pipeline/actions/review.py:582-591"
  - id: F010
    severity: concern
    category: test-coverage
    summary: "Existing tests pin the `resolve_full` call shape"
    location: "tests/pipeline/actions/test_review_action.py:322"
  - id: F011
    severity: concern
    category: integration
    summary: "`--max` refuses `--effort` until its allow-list changes"
    location: "src/squadron/cli/commands/review_revise.py:44-47"
  - id: F012
    severity: concern
    category: error-handling
    summary: "`effort_levels` has no failure handling for malformed values or \"takes no level\""
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:145-152"
  - id: F013
    severity: concern
    category: test-coverage
    summary: "A bad `-p effort` value on the command line has no Test Cases line"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:366-378"
  - id: F014
    severity: concern
    category: scope
    summary: "D6 lets one step's key lower steps that do not ask, against plan entry 51"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:203"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F015
    severity: concern
    category: compatibility
    summary: "`--effort` on `_dispatch-run` and `_summary-run` already means the alias's level"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:215"
  - id: F016
    severity: concern
    category: correctness
    summary: "The runtime guard cannot tell an asked level from an alias level"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:183"
  - id: F017
    severity: concern
    category: error-handling
    summary: "`EffortRefusedError` escapes the action handlers as written"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:183"
  - id: F018
    severity: concern
    category: correctness
    summary: "A dispatch with `effort:` and no `model:` drops the level in prompt-only mode"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:215"
  - id: F019
    severity: concern
    category: testing
    summary: "An existing test pins the refused-option table, and adding `--effort` breaks it"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:213"
  - id: F020
    severity: concern
    category: testing
    summary: "An existing test pins `fix`'s known keys, and D2 adds `effort` to `fix`"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:125"
  - id: F021
    severity: concern
    category: maintainability
    summary: "The new `parse_effort` duplicates a parser that already exists"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:84"
  - id: F022
    severity: concern
    category: completeness
    summary: "The component table leaves out files the decisions change"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:82-96"
  - id: F023
    severity: note
    category: error-handling
    summary: "`EffortRefusedError` has no handler in the actions"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:115"
  - id: F024
    severity: note
    category: docs
    summary: "The `models.toml` header and the `models init` template go stale"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:85"
  - id: F025
    severity: note
    category: dependencies
    summary: "Frontmatter dependencies and interfaces are incomplete"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:6-9"
  - id: F026
    severity: note
    category: alignment
    summary: "The slice's placement rests on the \"small conveniences\" clause"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md#overview"
  - id: F027
    severity: note
    category: alignment
    summary: "`--prompt-only` refuses Claude dispatches, where plan (f) says \"carry\""
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:215"
  - id: F028
    severity: note
    category: test-coverage
    summary: "Some decided behaviors have no Test Cases line"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:366-378"
  - id: F029
    severity: note
    category: docs
    summary: "The generated copies of the review command doc are not named"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:294"
  - id: F030
    severity: pass
    category: alignment
    summary: "Dependencies, effort rating and exclusions match plan entry 51"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:6-8"
  - id: F031
    severity: pass
    category: correctness
    summary: "Session rotation keeps the level, as D6 says"
    location: "src/squadron/pipeline/sdk_session.py:732-744"
  - id: F032
    severity: pass
    category: correctness
    summary: "Classification goes one level into containers, and `--prompt-only` does not classify"
    location: "src/squadron/pipeline/classification.py:581-586"
  - id: F033
    severity: pass
    category: correctness
    summary: "The commit trailer already shows the level sent, as D8 says"
    location: "src/squadron/pipeline/writer_trailer.py:33-37"
  - id: F034
    severity: pass
    category: correctness
    summary: "`--background` needs nothing, as D7 says"
    location: "src/squadron/cli/commands/review_background.py:4-5"
  - id: F035
    severity: note
    category: API
    summary: "`effort_refusal` takes no alias name, but its messages need one"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:84"
  - id: F036
    severity: note
    category: clarity
    summary: "D3's lookup order conflicts with the test at line 378"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:145"
  - id: F037
    severity: note
    category: error-message
    summary: "The message for a literal model id points at an alias that does not exist"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:258"
  - id: F038
    severity: note
    category: dependency-direction
    summary: "`models/` would gain its first dependency on `providers/`"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:84"
  - id: F039
    severity: note
    category: completeness
    summary: "The \"generated copies\" of the command are not named"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:294"
  - id: F040
    severity: note
    category: error-handling
    summary: "A `--background` refusal surfaces only after the start document is printed"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:214"
  - id: F041
    severity: note
    category: scope
    summary: "Placement is allowed, but the size is what needs watching"
    location: "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:31-37"
---

# Review: slice — slice 958

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $1.1018 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $1.3175 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 26 → 22 findings | $0.0035 |

## Findings

### [FAIL] A plain `sq run --resume` drops `-p`, so the D6 resume test cannot pass

The plain resume branch builds its params only from stored run state: `_resume_params(state, definition, resume_from, decision, instructions, model)` (run.py:1711). That function takes no `param` (run.py:359-368). Only the `--flagged` and `--item` branches apply `-p` (run.py:1672-1684). So `sq run --resume <id> -p effort=high` ignores the value with no message. Design line 377 expects that resume to open the session at `high`. Plan criterion (d) says an asked effort is "never dropped quietly" (900-slices line 530). The design must decide: apply `-p effort` on a plain resume through the same check, or refuse `-p` on a plain resume. Line 377 is wrong as written.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Plain `sq run --resume` silently ignores `-p`; the design contradicts itself on resume" (project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:377)

The test case at line 377 says `-p effort=high` on a resume opens the session at `high`. State Management (line 106) says a resume keeps the stored level. The code agrees with the second: `src/squadron/cli/commands/run.py:1689-1728` builds `resume_params` from stored state and never applies `--param`. `-p` is applied only on the flagged and item resume paths (run.py:1674, 1682). So the value vanishes without error, which is the quiet drop D2 (line 135) exists to prevent. Decide whether plain `--resume` refuses `-p effort`, or applies it and records it.

### [CONCERN] A session opened mid-run by the executor's lazy hook uses the alias's level

When no session was opened at start, the hook connects before the first SDK step with `effort=model_effort(sdk_candidate)` (line 755). D6 (line 201) says the session opens at the first step's asked level. D4 (line 183) says a conflict is refused before the run starts. Through this hook the session opens at the alias level, and a conflicting asked level is refused only inside the action, at run time. The design names `executor.py` in the component table (line 93) but not this hook. `_step_sdk_candidate` (executor.py:889-926) should return the asked level with the candidate, and the hook should use it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The lazily opened session takes the alias's level, not the asked level" (project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:201)

When no session was opened at classification time, `executor.py:752-757` connects one mid-run with `effort=model_effort(sdk_candidate)`, and the docstring at `executor.py:1066-1067` calls that "the first step's alias effort." D6 (line 201) and the component row (line 93) say the session opens at the first step's asked level, and name only `classify_pipeline`. A pool step that opens the session lazily therefore loses its key. Add this path to D6 and say what happens to the asked level.

### [CONCERN] Gemini levels are deferred, and `neon-medium` already breaks the design's own test

`neon-medium` sets `effort = "medium"` on a Gemini alias (src/squadron/data/models.toml:307-314). Line 170 leaves the Gemini lists "unset where the page does not say", and line 169 defers the openai-oauth lists to implementation. Line 292 requires a shipped alias's own effort to be in its list "when it has one". With an unset list, `neon-medium` either fails or passes only because the check is vacuous. Decide the Gemini list now (the alias's own comment says medium), or name the exemption. Eleven aliases (4 openai-oauth, 3 openai, 4 gemini) have no levels in the design, and it depends on that data.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The shipped `effort_levels` data is deferred, and one alias the design names has no row" (project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md:169-170)

Lines 169-170 say "Read during implementation" for the openai-oauth, openai and gemini aliases. Under case 3 (line 152), an alias with no list is refused, so these rows decide what `--effort` does for eleven aliases. `neon-medium` carries its own `effort = "medium"` (`models.toml:307-311`) and appears in no row. The test at line 292 ("each shipped alias's own effort is in its list when it has one") therefore has no list to check for that alias. Fill in the values now, or state that these aliases stay unset.

### [CONCERN] Proportionality: cut before implementation

The architecture asks for "lighter-weight" process in maintenance slices (900-arch.maintenance-and-refactoring.md:41), and the plan rates this 3/5. The design has eight decisions, a 13-row component table naming about twenty files, a four-case refusal taxonomy, and a 13-row table of levels for about fifty shipped aliases. Cuts that keep every requirement:
1. D3 case 1 (line 147) cannot fire. Every provider class that exists declares `applies_effort` (src/squadron/providers/openai/provider.py:37, codex/provider.py:28, sdk/provider.py:69). Drop it, or mark it future.
2. `parse_effort` (line 84) duplicates `_parse_effort` (src/squadron/models/aliases.py:123-131). Reuse one parser.
3. "Interfaces Required" (lines 71-76) restates the component table. Cut it.
4. Walkthrough steps 3-5 repeat the refusals in Test Cases (lines 368-377). Keep one copy.
5. The "Read during implementation" rows (lines 169-170) are decisions. Make them now, or leave them unset.
6. Shorten the three "Rejected:" paragraphs (lines 117, 172, 207) to one sentence each.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The design is heavier than the slice needs" (project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md)

The architecture asks for "lighter-weight" slices in maintenance work (900-arch.maintenance-and-refactoring.md:41). This design has eight decisions and about 25 touch points. Cut or defer:
- The "Provides to Other Slices" entries (lines 268-269) export `effort_refusal` and `parse_effort` for #355. The plan excludes #355 (line 58), so nothing uses those exports. Keep them private until #355 is scheduled.
- The new `models/effort.py` module (line 84) goes; see the duplicate-parser finding above.
- The D2 "Params" paragraph (lines 133-135) holds edge cases that belong as one-line Test Cases (lines 366-378). Only two of the four have lines: the unresolved-placeholder refusal and the `-p`-on-undeclared refusal are missing.
- The deferred data rows (lines 169-170) are either filled now or left unset, as above.

### [FAIL] The D6 session exemptions do not match classification or the runtime

Design line 205 says `allowed_tools: []` dispatches and `fan_out` branches are not session steps, and that a no-tools dispatch's asked level "does not set the session's". The code disagrees in two ways.
- A no-tools dispatch on an SDK alias is classified `SDK_REQUIRED` (`_classify_alias`, classification.py:360-369; `_run_profile`, 388-392). `session_effort` (270-282) reads the first such row's alias level, and `needs_persistent_session` counts it. At runtime the dispatch does run one-shot (dispatch.py:644, 659), so the classifier and the runtime disagree.
- A `fan_out` literal list of SDK aliases yields `dispatch` `SDK_REQUIRED` rows (classification.py:560-576). At runtime each branch passes a model id with no profile (`resolver.resolve`, executor.py:2881). `is_sdk_profile(None)` is True (providers/profiles.py:183-191), so `use_session` is true and the branch takes the session route (dispatch.py:659-667).

Test line 375 cannot pass as written. A first no-tools dispatch with another level sets the session's level, and a later step asking for a different level is refused against it. A fan-out branch that asks a different level is caught only by the runtime guard, not before the run. The design must say that classification skips no-tools rows for `session_effort` and the conflict check, and must state what a `fan_out` branch's asked level does in a session.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `effort_levels` lookup order defeats "a user's alias needs no change"

"Looked up by model id, in the user's aliases first and then the shipped ones" reads as: the first user alias with that model id wins, even without a list, and then case 3 refuses. Line 146 promises "needs no change", and test line 378 expects the shipped list to be used. Existing installs are the case that matters. The `models.toml` header (src/squadron/data/models.toml:25) tells users to define `glm-flash-low` for the model id of `glm-flash`. That alias has no `effort_levels`, so `--effort high` on it would be refused by case 3 even though shipped `glm-flash` lists `high`. The rule should say "the first alias with that model id that sets `effort_levels`".

Reviewer: haiku-xhigh, run 1

### [CONCERN] Recipe reviewer levels reach `run_recipe` through a plan the design does not describe

Line 100 says "from there nothing is new" after `RecipeRef`. In fact a reviewer's level is read in `_run_reviewer` from `run.models[reviewer]` (src/squadron/recipes/recipe_runner.py:162-172). That is a `StageModel` built by `stage_model()` from the alias's own level (src/squadron/recipes/stage_config.py:99-111). `RecipeRef` never reaches `run_recipe`, which takes a `Recipe` and a plan. `classify_review_model` builds `RecipeRef` without any level (src/squadron/recipes/model_ref.py:98). The design must say who builds the plan with the asked level for reviewers, confirm that combs, verifiers and dedupe keep their own levels, and say what `RecipeReviewCall` carries (line 75). Lines 188 and 196 need the same path.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 957 rule checks the alias's level, not the asked level

Design line 194 says the asked level is "the one checked by the existing rule". The rule (`_command_alias_reason`, model_ref.py:134-148) reads `model_effort(reviewer)`, the alias's own level. So `--effort low` on `claude-code-review`, with an alias that sets no level, is refused with "needs an alias that sets an effort level". `--effort none` passes this rule, and fails only at run time in `command_line` (src/squadron/review/command_review/request.py:86-87). That is a `ValueError` which `ReviewAction` does not list (src/squadron/pipeline/actions/review.py:268-279). The asked level must be passed into `_command_alias_reason`, `check_recipe_members` and `validate_recipe_review`. The rule text in docs/PIPELINES.md:396 changes with it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The default-reviewer fallback and the pool path drop the asked level

`_resolve_alias` calls `resolve_full(action_model, step_model, ...)` (583). On `ModelResolutionError` it falls back to `resolve_full(default, step_model, ...)` (591). Neither call takes a level in the design's text. A review step with `effort: low` and no model would run its default reviewer at that reviewer's own level, with no message. Plan (d) forbids that. `_resolve_pool` (src/squadron/pipeline/resolver.py:212-260) resolves the picked alias inside its own branch, so the level must be threaded through it too. Design line 94 names no call sites. The design should list every resolve call that takes a level: review.py:553, 583 and 591; dispatch.py:640 (the two-tuple `resolve`), 752 and 1244; summary.py:280; prompt_renderer.py:212 and 292; and `_resolve_pool`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing tests pin the `resolve_full` call shape

Exact assertions break if an action passes `effort=` unconditionally: test_review_action.py:322 and 418 (`assert_called_once_with("opus", None, profile_source=False)`), tests/pipeline/actions/test_dispatch.py:110 (`assert_called_with("opus", "sonnet")`), tests/pipeline/actions/test_summary.py:310, and tests/pipeline/test_findings_addressed_judge.py:226 and 536. Success criterion 8 (line 286) says nothing changes without a key. The design should say the argument is passed only when a level was asked, or name these assertions as ones it updates.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `--max` refuses `--effort` until its allow-list changes

`MAX_SUPPORTED_OPTIONS` allows six options. Any other option is refused, "by default" (comment at lines 44-46). D7 (line 212) and success criterion 7 (line 285) need `--max` to carry `--effort`, but the design does not say to add `effort` to the set. Implementers will hit a refusal the design never mentions.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `effort_levels` has no failure handling for malformed values or "takes no level"

`effort_levels` is a new field read from user and shipped TOML. The design does not say what happens to a non-list value, an entry that is not a level (for example `["hgh"]`), or an empty list. The precedent for a bad alias field is a warning and a skip (src/squadron/models/aliases.py:93-106). If a bad `effort_levels` is skipped this way, the user is told to "add effort_levels" when they already did. D3's rationale (line 143) cites Haiku 4.5, which "takes no level", but the design has no representation for that. `[]` is not defined, and neither is its message. Each case needs its result and a Test Cases line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A bad `-p effort` value on the command line has no Test Cases line

Line 133 says a `-p` value is checked before the run starts. A typo such as `-p effort=hgh` is normal use, and no Test Cases line covers it. Add: "`-p effort=hgh` on a pipeline that declares `effort: ""`: `--validate`, `--dry-run` and a real run exit 1, list the levels, and start no run."

Reviewer: haiku-xhigh, run 1

### [CONCERN] D6 lets one step's key lower steps that do not ask, against plan entry 51

Plan entry 51 says the key "overrides the alias for that review or step only" (900-slices.maintenance-and-refactoring.md:529). Line 203 says `effort: low` on the first Claude step "also lowers later Claude steps that have no key." The alias-driven session level already does this, but a key should not change steps it is not on. Bringing this back in line means either refusing a later no-key step whose alias sets another level, or giving the key's step its own session. Either changes this slice's behavior, so it needs a decision before tasks are written.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--effort` on `_dispatch-run` and `_summary-run` already means the alias's level

`src/squadron/cli/commands/dispatch_run.py:34-38` documents `--effort` as "Reasoning effort of the resolved alias", and `summary_run.py:36-38` does the same. `prompt_renderer.py:232` emits the alias's own level through that flag, and `tests/cli/commands/test_dispatch_run.py:216-242` pins it. D7 says the flag now carries the asked level, and D3 (line 152) says an alias's own level is not checked. Both cannot hold for one flag. If the check applies, a prompt-only command for `neon-medium` (own `effort = "medium"`, `models.toml:311`; its list is undecided, line 170) is refused, which breaks criterion 8 (line 286). If it does not apply, asked levels pass unchecked. Use a separate flag, or say how the origin is told apart.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The runtime guard cannot tell an asked level from an alias level

D4 says a session step "fails before its call if the session runs at another level." D6 (line 203) keeps a warning for an alias mismatch. But `ResolvedModel` (`src/squadron/pipeline/resolver.py:46-71`) has no provenance, and `usage_capture.effort_for_session` (`usage_capture.py:235-245`) returns the session's level with a warning. `tests/pipeline/actions/test_dispatch_usage.py:179-195` pins that warn-once behavior for an alias mismatch. The design does not say how the action tells an asked mismatch (fail) from an alias mismatch (warn). `usage_capture.py` is also missing from the component table.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `EffortRefusedError` escapes the action handlers as written

D1 (line 115) correctly keeps the error out of `ModelResolutionError`, so the review fallback at `review.py:582-591` does not catch it. But `DispatchStepType.execute`'s except list (`dispatch.py:514-530`) covers `ProviderError`, `ModelResolutionError`, `ModelPoolNotImplemented`, `KeyError`, and other named types, not this one. The design never says whether a runtime refusal becomes `ActionResult(success=False)` or is raised. A pool-picked level refusal would surface as an uncaught exception. Name the catch in each action and the result it returns.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A dispatch with `effort:` and no `model:` drops the level in prompt-only mode

`prompt_renderer.py:206-210` returns an instruction with no command when the step names no model, before the effort is read at lines 232-240. Nothing in D2 or D7 covers this. Plan criterion (d) forbids a quiet drop. Specify whether the key is refused in prompt-only when no model is named, or whether the run's model is resolved and rendered.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An existing test pins the refused-option table, and adding `--effort` breaks it

`tests/cli/test_review_pr_from.py:249-251` asserts `len(REVIEW_RUN_OPTIONS) == 11` and list equality against `_OPTION_VALUES`. Adding `("effort", "--effort")` to `REVIEW_RUN_OPTIONS` (`review_pr_from.py:38-50`) fails both assertions. Neither the Test Cases section nor the Technical Requirements mention updating this test.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An existing test pins `fix`'s known keys, and D2 adds `effort` to `fix`

`tests/pipeline/steps/test_fix_step.py:33-36` asserts `FixStepType().known_keys` equals exactly `{issue, model, issue-file, commit-to, outside-text, review}`. D2 gives `fix` the `effort:` key, which fails that assertion. The design does not name the test update.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The new `parse_effort` duplicates a parser that already exists

`models/aliases.py:123-131` already has `_parse_effort(raw)`, which maps a string to `Effort` and returns `None` otherwise. Alias parsing already uses it (`aliases.py:93-106`). `Effort` itself lives in `src/squadron/core/models.py:41`, not in `models/`. A second `parse_effort` in a new `models/effort.py` repeats that logic, against the project's DRY rule. Reuse or promote `_parse_effort` and keep only the error-listing wrapper.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The component table leaves out files the decisions change

- `recipes/stage_config.py:108` sets `StageModel.effort = model_effort(alias)`, and `recipe_runner.py:172` reads it for every stage. D5 changes review stages only, so this file is in scope.
- `pipeline/review_revise.py:34`: `build_review_revise_definition(kind)` takes only the kind. D7 (line 212) puts the level on two nodes, so it needs a new parameter. The `cli/commands/review*.py` row does not match this file.
- `cli/commands/dispatch_run.py` and `summary_run.py` (D7, line 215) need changes to their `--effort` meaning.
- `pipeline/usage_capture.py` (D4 guard, line 183) needs changes.

Reviewer: haiku-xhigh, run 2

### [NOTE] `EffortRefusedError` has no handler in the actions

D1 gives the refusal its own type and keeps the default fallback from catching it. It does not say how the actions report it. `ReviewAction.execute` lists the errors it turns into failed results (src/squadron/pipeline/actions/review.py:268-279). Any other error reaches the generic handler at 296-298, which logs a traceback as an "unexpected error". Add the type to that list. The runtime pool guard (line 183) needs the same handling.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `models.toml` header and the `models init` template go stale

Line 85 says the comment that there is no `--effort` flag goes from `models/aliases.py` and `data/models.toml`. That comment is only in src/squadron/models/aliases.py:55-56. The models.toml header (lines 20-26) says "Only the fixed-effort Claude variants below set it". That is already false because of `neon-medium`, and it advises defining `glm-flash-low`, which becomes the wrong advice. `sq models init` copies this header (src/squadron/cli/commands/models_init.py:15-17). Its example (lines 27-32) shows `effort` but not `effort_levels`. Name the lines to rewrite.

Reviewer: haiku-xhigh, run 1

### [NOTE] Frontmatter dependencies and interfaces are incomplete

Integration (lines 271-273) consumes 941, 957 and 484, and D5 and D7 depend on their rules. Only 931 and 434 are listed (lines 6-8 and 66-69). Everything listed is complete, so nothing blocks. The frontmatter `interfaces: []` (line 9) conflicts with "Provides to Other Slices" (lines 266-269), which names `effort_refusal`, `parse_effort` and `effort_levels`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The slice's placement rests on the "small conveniences" clause

The architecture keeps new feature areas out of maintenance and allows "small conveniences over existing commands, files and config" (900-arch.maintenance-and-refactoring.md:33). The plan places entry 51 here (900-slices line 530), so placement is consistent with the plan. The design fits the clause as a convenience only. A new refusal model and a session-level rule change go beyond that, so the cuts above are what keep it in scope.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--prompt-only` refuses Claude dispatches, where plan (f) says "carry"

Plan (f) (900-slices line 530) says `sq run --prompt-only` and the commands it prints carry the level. D7 refuses a Claude dispatch or summary there, because the user's Claude Code session cannot take a level. Plan (d) allows a refusal with the reason, so this is consistent. D7 should say that (f) is met by refusing those, so no one reads (f) as requiring a command for them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Some decided behaviors have no Test Cases line

Add one line each for: `--judge` keeping its own level (line 213), `--max` carrying `--effort` (line 212), and the `--from` refusal (line 213, covered only by walkthrough step 3).

Reviewer: haiku-xhigh, run 1

### [NOTE] The generated copies of the review command doc are not named

Line 294 names "`commands/sq/review.md` and its generated copies". I found `commands/sq/review.md` and no other `review.md` under `src/squadron/data`. Name the copies, or the command that generates them.

Reviewer: haiku-xhigh, run 1

### [PASS] Dependencies, effort rating and exclusions match plan entry 51

Plan line 530 lists [931, 434] and Effort 3/5. The design's Excluded list (lines 56-62) matches the plan's "not in this slice" sentence. Each baseline criterion (a)-(g) has a design line: (a) 286, (b) 190 and 280, (c) 282, (d) 113 and 201, (e) 220, (f) 214-215, (g) 241. The design merges or pushes nothing.

Reviewer: haiku-xhigh, run 1

### [PASS] Session rotation keeps the level, as D6 says

`_reconnect` builds its client from `base_options`, which carry `sdk_effort_options(effort)` (sdk_session.py:801). Design line 106 holds.

Reviewer: haiku-xhigh, run 1

### [PASS] Classification goes one level into containers, and `--prompt-only` does not classify

`_classify_container_inner` expands only the inner step's own actions and does not recurse into its body, as D4 (line 179) says. `classify_for_run` is reached only from the run paths (src/squadron/cli/commands/run.py:598, 608), as D4 (line 181) says.

Reviewer: haiku-xhigh, run 1

### [PASS] The commit trailer already shows the level sent, as D8 says

`writer_models` appends the sent level in parentheses, for example `claude-sonnet-5-5 (high)`. Design line 220 holds.

Reviewer: haiku-xhigh, run 1

### [PASS] `--background` needs nothing, as D7 says

The worker "runs the same command line as an ordinary review". `--effort` is not in `REFUSED_OPTIONS` (lines 49-56). Design line 214 holds.

Reviewer: haiku-xhigh, run 1

### [NOTE] `effort_refusal` takes no alias name, but its messages need one

Line 84 gives `effort_refusal(model, profile, effort)`. The messages at lines 257-258 use `{alias}` and `{name}`, and the lookup is by model id (line 145). Add the alias name to the signature, or accept messages that do not name it.

Reviewer: haiku-xhigh, run 2

### [NOTE] D3's lookup order conflicts with the test at line 378

Line 145 reads as "user's aliases first, then shipped, first match wins". Line 378 says a user alias without `effort_levels` falls back to the shipped list. The test settles it, but line 145 should say "first alias that sets a list".

Reviewer: haiku-xhigh, run 2

### [NOTE] The message for a literal model id points at an alias that does not exist

A literal model id with a profile source is accepted without an alias (`src/squadron/models/aliases.py:263-274`). The message "add effort_levels to its alias" cannot be followed for such an id.

Reviewer: haiku-xhigh, run 2

### [NOTE] `models/` would gain its first dependency on `providers/`

Case 1 of `effort_refusal` reads provider capabilities (line 147). Today `models/` imports only `core` (`models/aliases.py:15-16`), and nothing in `providers/` imports `models/`. This is not a cycle, but it is a new edge. Keep the provider check in `pipeline/effort_check.py`, or accept the edge explicitly.

Reviewer: haiku-xhigh, run 2

### [NOTE] The "generated copies" of the command are not named

`tests/cli/test_command_gate_text.py:18-22` pairs `commands/sq/review.md` with `commands/agents/sq-review/SKILL.md`, the Codex twin, and I found no generator. Name both files and say whether the twin is edited by hand.

Reviewer: haiku-xhigh, run 2

### [NOTE] A `--background` refusal surfaces only after the start document is printed

`review_background.py:121-136` checks only the refused options before printing the start document. Level resolution happens in the worker, so a level the model does not take is reported after the caller has already printed a successful start. Consider calling the refusal check in `_check_options`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Placement is allowed, but the size is what needs watching

The architecture allows "small conveniences over existing commands, files and config" in this initiative (900-arch.maintenance-and-refactoring.md:33). Placement is therefore fine. The concern is size, handled in the proportionality finding above.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 26766 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 236
- Tokens — prompt / cached / cache write / completion / reasoning: 26421637 / 25781312 / 640045 / 317019 / not computed
- Duration: 1323.6 s
- Cost: $2.42
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
