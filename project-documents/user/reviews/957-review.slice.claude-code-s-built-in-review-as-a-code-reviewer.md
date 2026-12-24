---
docType: review
layer: project
reviewType: slice
slice: claude-code-s-built-in-review-as-a-code-reviewer
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261223
dateUpdated: 20261223
reviewedSha: 45df55ab628fbbff8860806b46333dd7d06db905
reviewedBlob: a4d2b951b6e1ef72b9ebac8c0030bc21a2fc3866
reviewedBlobCurrent: false
parentBlob: 317fa0c0a98d1d54196fd7e48154dd6142fe21e7
parentBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md"
    chars: 28201
    sha256: 99b9d5f1dacb326f8c86ccd2c4707f226b09e88519ae6ce7a493580829bddb89
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/providers/errors.py"
  - "src/squadron/providers/sdk/agent.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude.version"
  - "src/squadron/review/rounds/gating_scope.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/data/models.toml"
  - "tests/recipes/test_identity_pins.py"
  - "src/squadron/recipes/recipe_record.py"
  - "project-documents/user/reference/review-recall-results/20261223-gauntlet/README.md"
  - "src/squadron/providers/sdk/provider.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/config/keys.py"
  - "tests/benchmark/recall/test_recipe.py"
  - "src/squadron/data/pipelines/P56.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/core/models.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/review/rounds/earlier.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/__init__.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/_cli_version.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/_version.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/review/builders/code.py"
searches:
  - "list_files **/{recipe_runner,recipe,model_ref,gating_scope,turn_capture,parsers,errors,base,provider,agent,usage,models,review_client,code,recipe_merge,recipe_record,stage_config,recall_run_models,recipe_review_models}.py in ."
  - "grep \\b(957|956|955|954|953|435|434|946|50)\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "list_files project-documents/user/slices/9*.md in /Users/manta/source/repos/manta/squadron"
  - "grep 957|claude-code|/code-review|built-in review|\\(953\\)|\\(954\\)|\\(955\\)|\\(434\\)|\\(435\\)|\\(956\\) in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep class ReviewerOptions|class Recipe\\b|class Recipe\\(|keep_categories|round_scope|tools:|rules:|def _run_reviewer|class RecipeReviewCall|ProviderError|UNKNOWN|sends_rules|projectRules in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def failure_usage|def stage_usage|def stage_label|class RecipeStageResult|usage|cost in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_outcome.py"
  - "grep parent_tool_use_id|AssistantMessage|\\.error\\b|rate_limit|RateLimit|ResultMessage|model_usage|structured_output|output_format|SystemMessage|subtype|StructuredOutput|def |is_error|usage in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/agent.py"
  - "grep parent_tool_use_id|model_usage|structured_output|output_format|StructuredOutput|setting_sources|permission_mode|disallowed|allowed_tools|unapproved|def |class |ClaudeAgentOptions\\(|system_prompt|version|init in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "grep def api_error_from_reply|def read_result_usage|model_usage|parent_tool_use_id|def translate_sdk_message|def event_blocks|def is_throttle in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep output_format|structured_output|2\\.1\\.357|__version__|parent_tool_use_id: |model_usage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep def collect_turn|deadline|timeout|asyncio.timeout|wait_for in /Users/manta/source/repos/manta/squadron/src/squadron/review/turn_capture.py"
  - "grep class AgentConfig|command|unapproved|permission_mode|setting_sources|allowed_tools|use_default_system_prompt|output|model_config|frozen in /Users/manta/source/repos/manta/squadron/src/squadron/core/models.py"
  - "list_files .venv/lib/python3.13/site-packages/claude_agent_sdk*/** in /Users/manta/source/repos/manta/squadron"
  - "grep claude-agent-sdk|claude_agent_sdk in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep output|structured|parent_tool_use_id|model_usage|class ResultMessage|class ClaudeAgentOptions|disallowed|tools: in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep output_format|json_schema|StructuredOutput in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep \\bfrom\\b|\\bimport\\b in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "grep location_verified|def _location|def .*location|def verify_location|def apply_gating_scope|def resolve_round|def earlier_findings|Outside the change|def _diff_member|diff_membership|changed_lines|def  in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep location_verified|def apply_gating_scope|def resolve_round|def earlier_findings|Outside the change|pre.existing|PRE_EXISTING|def |^[A-Z_]+ = |class  in /Users/manta/source/repos/manta/squadron/src/squadron/review/rounds/gating_scope.py"
  - "grep apply_code_diff_scope|apply_gating_scope|_check_cited_paths|verdict_from_findings\\(|run_review_with_profile\\(|def run_review_with_profile|def run_review\\b|def _run_review|parse_review_output\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep review-model|code-review-model|CODE_DIFF_REVIEW_MODEL|merge:|merge=|params?:|^\\s+- name: merge|dry.run|max-revisions in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep CODE_DIFF_REVIEW_MODEL|code-review-model|review-model|haiku-line-pass|default_review_profile in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/data/recipes/* in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*(\\[|sonnet-high|opus-high|haiku-xhigh|haiku-line-pass)\\b|sonnet-high|opus-high in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep CODE_DIFF_REVIEW_MODEL|haiku-line-pass|review-model|data/recipes|shipped_recipes|recipes_dir|iterdir|glob\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/recipes/test_identity_pins*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def config_key|def key|config_key|template_hash|rules_hash|tool_use|model_dump|asdict|sha256|hash in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep haiku-line-pass|CODE_DIFF_REVIEW_MODEL|review-model.*==|== .*haiku in /Users/manta/source/repos/manta/squadron/tests"
  - "grep verifiers in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\\\u200b|\\\\u200B|zero.width|ZERO_WIDTH|ZWSP|block label in /Users/manta/source/repos/manta/squadron/src/squadron/review/builders/code.py"
  - "list_files {README.md,CHANGELOG.md,docs/COMMANDS.md,docs/PIPELINES.md,project-documents/user/reference/review-recall-results/20261223-gauntlet/README.md,project-documents/user/reference/review-recall-results/20261223-gauntlet/*} in /Users/manta/source/repos/manta/squadron"
  - "grep NOTE|CONCERN|FAIL|severity|max-findings|max_findings|--notes|notes|Severity in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet/review.py"
  - "grep severity|CONCERN|FAIL|nit|pre_existing|comments\\.jsonl|jsonl|max-findings|max_findings|json-schema|diff_read|GIT_CONFIG|--model in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet/builtin.py"
  - "grep def settings|sandbox|permissions|allow|deny|ask|Bash\\( in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet/builtin.py"
  - "grep diff_exclude_patterns|\\*\\.yaml|\\*\\.yml|\\*\\.toml|\\*\\.json|\\*\\.md|docs|CLAUDE in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/code.yaml"
  - "grep class ReviewFinding|class Severity|class VerdictSource|DERIVED|location_verified|outside_change|class ReviewResult|severity:|category:|location: in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep --max\\b|\"--max\"|--no-save|\"--no-save\"|\"-v\"|--dry-run|\"--model\"|--output|def review_code|def code\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep _default_code_model|_code_default|CODE_DIFF_REVIEW_MODEL|def _default_\\w*model|default_code in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep projectRules|project_rules_\\w+|sends_rules|projectRules: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _code_review_model\\(|project_rules|rules_content=|recipe_can_run= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep UNKNOWN|Verdict\\.UNKNOWN|complete in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep complete|UNKNOWN|def merged_verdict|def verdict_from_findings in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep def _run_recipe_part|complete|verdict|success=|ActionResult\\(|raise|return ActionResult in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep diff_exclude|exclude_patterns|exclusions|docs_root|project-documents|docs root|no file|unfiltered|fallback in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep EmptyScope|assert_scope|check_scope|exclude_patterns=|diff_exclude_patterns|scope_check|changed_files_for in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sys\\.argv|argv\\[ in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet"
  - "grep Keychain|keychain|CLAUDE_CONFIG_DIR|CLAUDE_CODE_OAUTH_TOKEN|Not logged in in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _code_review_model|CODE_DIFF_REVIEW_MODEL|code-review-model|review-model.*haiku-line-pass|default.*haiku-line-pass|haiku-line-pass.*default|assert .*\\\"review-model\\\"\\] in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_.*(default|shipped_recipe|no_model|without_model)|LINE_PASS\\b in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep def resolve_round|def earlier_findings|diffTruncated|diffBytesInjected|diffBytes|\"--dry-run\"|dry_run: bool = typer in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep claude_code_version|\"init\"|subtype.*init|CLI version|cli_version in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep claude_code_version|cli_version|\"init\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep version|SystemMessage|subtype in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep FORBIDDEN|forbidden|import_boundar|must not import|may not import|layer in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^\\d+\\. \\[[ x~]\\] \\*\\*\\((434|435)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\[[ x~]\\] \\*\\*\\(43[45]\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep 3bf36b69 in /Users/manta/source/repos/manta/squadron/.git/logs/HEAD"
  - "grep 95|percentile|resampl|bootstrap|random|mean in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet/score.py"
  - "grep 3bf36b69 in /Users/manta/source/repos/manta/squadron/.git"
  - "grep 946|slice 946|946-slice in /Users/manta/source/repos/manta/squadron/.git/logs/HEAD"
  - "grep RecipeReviewCall\\(|def recipe_review_request|RecipeReviewCall\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep REVIEW_CALL_TIMEOUT_KEY\\s*=|review\\.call_timeout|call_timeout_s|REVIEW_CALL_TIMEOUT_S|default=\\s*\\d{3,}.*timeout|timeout.*default in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep review\\.call_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep REVIEW_CALL_TIMEOUT_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep SHIPPED\\b|shipped_recipes_dir\\(\\)\\.glob|iterdir|glob\\( in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_recipe.py"
  - "grep SHIPPED_DIR\\s*=|RECIPES_DIR\\s*= in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_recipe.py"
  - "grep docs[_.]root|docs_dir|docs\\.root|cf_docs|CF_DOCS|context.forge.*docs|user/\\*\\*|project-documents/user\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 957|\\b50\\b.*(effort|model)|choosing effort in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "list_files **/{434,435,946,953,954,955}*.md in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep class ReviewerOptions|class ReviewerCommand|class Recipe\\b|def sends_rules|sends_rules|class RecipeReviewCall|def _run_reviewer|apply_gating_scope|def collect_turn|class ClaudeSDKProvider|class ClaudeSDKAgent|class ProviderError|command_output_schema|unapproved_tools|ReviewNotPerformedError in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{review/command_review,data/recipes/claude-code-review,data/pipelines/P6,data/pipelines/P56,data/pipelines/P456,tests/recipes/test_identity_pins}* in /Users/manta/source/repos/manta/squadron"
  - "grep claude-code|957|Claude Code|built-in review in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep CODE_DIFF_REVIEW_MODEL|review-model|code-review-model|sonnet-high|haiku-line-pass in /Users/manta/source/repos/manta/squadron"
  - "grep CODE_DIFF_REVIEW_MODEL|code-review-model|review-model in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\s*(\\d+\\.|-|\\*)?\\s*.*(Entry|^## |^### |50\\.|^\\s*50\\b) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep def stage_result|def timed|cost|usage|def record|def repeat_count|class StageRun|label\\( in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/stage_run.py"
  - "grep location_verified|def merged_verdict|def verdict_from_findings|def location_path|def location_span|UNVERIFIED_LOCATION =|def _verify|def verify_locations|def _check_location|def check_location in /Users/manta/source/repos/manta/squadron/src"
  - "grep RecipeReviewCall\\(|ReviewerOptions\\(|class ReviewCall|ReviewCall = |CombCall\\( in /Users/manta/source/repos/manta/squadron"
  - "grep def failure_usage|def stage_usage in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_outcome.py"
  - "grep \\.duration_seconds\\s*=|\\.cost_usd\\s*=|\\.telemetry\\s*=|def run_review_with_profile|def run_review\\b|_check_cited_paths\\(|def run_review_with in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep parent_tool_use_id|subagent|structured_output|StructuredOutput|model_usage|output_format|setting_sources|permission_mode|disallowed_tools|allowed_tools|CLAUDE_CODE_DISABLE|auto_memory|mcp_servers|sandbox in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk"
  - "grep class AgentConfig|unapproved|command|allowed_tools|tools:|no_tools|system_prompt|cwd|class .*Config in /Users/manta/source/repos/manta/squadron/src/squadron/core/models.py"
  - "grep recover|def _collect_review|def resolve_cost in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep verifiers|refuse in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep diff_exclude_patterns|projectRules|project_rules|\\\\u200b|zero-width|\\x{200B} in /Users/manta/source/repos/manta/squadron/src"
  - "grep def earlier_findings|def resolve_round|def round_exclusions|Earlier findings|def render_earlier in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep claude-agent-sdk|requires-python in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep 3bf36b69|946 in /Users/manta/source/repos/manta/squadron/.git/logs/HEAD"
  - "grep ruling|no_tools|no-tools|rules_content|rules-content in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep no.tools|rules.content|ruling|--rules|--max|--no-save|\\\"-v\\\"|--notes|--dry-run in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep ruling in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ruling in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep ruling|class RecipePart|def run_recipe_review|def recipe_review_request in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_review.py"
  - "grep run_recipe_cli\\(|Exit\\(code=1\\)|verdict is Verdict.UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "list_files project-documents/user/reference/review-recall-results/20261223-gauntlet/* in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{judge,score,review}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files * in /Users/manta/.config/squadron/gauntlet-20261223"
  - "grep 3bf36b69 in /Users/manta/source/repos/manta/squadron/.git/logs/HEAD"
  - "grep earlier_findings\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _check_diff_membership|def normalize_result_categories|def read_findings|def concern_plus in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep claude_code_version|2\\.1\\.35[0-9] in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "grep haiku-xhigh|haiku-line-pass|sonnet-high in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep argv|add_argument|def main in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet"
  - "grep dry.run in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files **/claude_agent_sdk/__init__.py in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "grep \\[aliases\\.(opus-high|sonnet|sonnet-high)\\]|profile\\s*=\\s*\"sdk\" in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep claude_code_version|model_usage|parent_tool_use_id|__version__|bundled|2\\.1\\.3[0-9][0-9] in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep class ResultMessage|structured_output|class SystemMessage|class RateLimitEvent|__version__ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "list_files **/claude_agent_sdk/{types.py,_version.py,_cli_version.py} in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep class ResultMessage|structured_output|model_usage|parent_tool_use_id|claude_code_version in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep output_format|dontAsk|json_schema in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep dontAsk|_TOOL_LESS_PERMISSION_MODE\\s*=|_DEFAULT_PERMISSION_MODE\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "list_files {src/squadron/data/recipes/*.yaml,src/squadron/metrology/recipe_review_models.py,src/squadron/recipes/recipe_merge.py,docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md,README.md,tests/recipes/test_identity_pins.py} in /Users/manta/source/repos/manta/squadron"
  - "grep def .*outcome|\\\"outcomes\\\"|outcomes in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep stage_section|\\| Stage|Recipe\\b.*section|## Recipe in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep CONCERN|FAIL|resampl|bootstrap|random|percentile|subprocess|\"code\"|--model|--no-save in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet"
  - "grep _check_cited_paths|location_verified|apply_gating_scope\\(|verdict_from_findings|merged_verdict in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _check_cited_paths|from squadron.review.parsers import .*_check in /Users/manta/source/repos/manta/squadron/tests"
  - "grep worktree init|--override|integration_branch in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep def resume|resolved_params|snapshot.*param|recorded.*param|params_snapshot|run_params in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep isdigit\\(\\)|def _slice_code_diff|def _code_diff|diff_for_slice|slice_diff|rev-parse --abbrev-ref|current_branch|target_branch in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def resolve_slice_diff_range in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep docs_root|DOCS_ROOT|docs root|DOCS_DIR|PROJECT_DOCS|project-documents\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def assert_reviewable_scope|assert_reviewable_scope\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep unfiltered|fall back to the unfiltered|no file left|nothing left after|exclude.*fallback|fallback.*exclude in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^status:|^\\*\\*Status|^status in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep model_dump|asdict\\(|sha256|def .*hash|def config_key|config_key\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def test_|PIN|= \"[0-9a-f]{8,}\" in /Users/manta/source/repos/manta/squadron/tests/recipes/test_identity_pins.py"
turns: 200
promptTokens: 18131927
cachedTokens: 17582315
cacheWriteTokens: 549410
completionTokens: 335510
durationSeconds: 1414.8
costUsd: 2.005432
runId: run-20261224-p4-31d5817e
squadronVersion: 0.26.1
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "Feature work filed under the maintenance architecture"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:34-38"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F002
    severity: concern
    category: proportionality
    summary: "The design is heavier than a maintenance slice should be"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:241-252"
  - id: F003
    severity: concern
    category: integration
    summary: "Offered tools differ from the trial's, and the design does not say whether the command needs Agent"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:231-233"
  - id: F004
    severity: concern
    category: error-handling
    summary: "A failed command review records no spend"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:201"
  - id: F005
    severity: concern
    category: accuracy
    summary: "`sq review code` refuses an all-excluded diff before any reviewer runs"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:209 and :389"
  - id: F006
    severity: concern
    category: walkthrough
    summary: "Walkthrough steps 1, 3, 5 and 7 cannot run as written"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:347-357"
  - id: F007
    severity: concern
    category: security
    summary: "Network and write containment is asserted without a test"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:237-239"
  - id: F008
    severity: concern
    category: security
    summary: "In `sq review pr`, the PR's own CLAUDE.md can steer the verdict"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:239"
  - id: F009
    severity: concern
    category: accuracy
    summary: "The rules decision changes the default gate's verdicts, but the design calls it \"change no verdict\""
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:226"
  - id: F010
    severity: concern
    category: architecture
    summary: "The component table omits callers and modules the design changes"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:99-114"
  - id: F011
    severity: concern
    category: testing
    summary: "Existing tests pin the defaults and the shipped set, and the design names none of them"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:296-309"
  - id: F012
    severity: concern
    category: error-handling
    summary: "D10 has no end state when the measurement cannot run"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:264-277"
  - id: F013
    severity: concern
    category: testing
    summary: "A manual release-time check where an automated one fits"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:403"
  - id: F014
    severity: concern
    category: duplication
    summary: "`run_command_review` would re-implement the call lifecycle, and the design misstates what it reuses"
    location: "src/squadron/review/review_client.py:404-435"
  - id: F015
    severity: concern
    category: integration
    summary: "`projectRules` is set from language rules on two recipe paths the design does not list"
    location: "src/squadron/cli/commands/review_recipe.py:97"
  - id: F016
    severity: concern
    category: verification
    summary: "Walkthrough step 5 cannot run as written: the trial script reads its sixth argument as a number"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:262"
  - id: F017
    severity: concern
    category: verification
    summary: "Walkthrough step 3 depends on an environment it does not set"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:334-337"
  - id: F018
    severity: concern
    category: error-handling
    summary: "The new SDK path's failure modes are not enumerated"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:194-199"
  - id: F019
    severity: concern
    category: integration
    summary: "Later-round findings reach the command in a form the design does not name"
    location: "src/squadron/pipeline/actions/review_rounds.py:147"
  - id: F020
    severity: concern
    category: verification
    summary: "D10's pass rule is not the plan's criterion"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:264-267"
  - id: F021
    severity: concern
    category: error-handling
    summary: "An explicit `--rules` file is silently dropped by the command reviewer"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:226"
  - id: F022
    severity: concern
    category: hidden-dependency
    summary: "The read boundary depends on an inline settings block the design does not write"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:232"
  - id: F023
    severity: note
    category: accuracy
    summary: "Module and symbol references that do not match the code"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:289"
  - id: F024
    severity: note
    category: accuracy
    summary: "Trial figures cited here are not in the repo"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:181-183"
  - id: F025
    severity: note
    category: testing
    summary: "The measurement changes more than the rule's baseline suggests"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:264-267"
  - id: F026
    severity: note
    category: docs
    summary: "Stale pipeline comments after the default change"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:309"
  - id: F027
    severity: note
    category: walkthrough
    summary: "Walkthrough step 6 could not be verified here"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:359-369"
  - id: F028
    severity: note
    category: architecture
    summary: "`ReviewNotPerformedError` is placed in the provider layer"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:111"
  - id: F029
    severity: pass
    category: accuracy
    summary: "SDK and agent claims verified"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:68, 85-95, 189"
  - id: F030
    severity: pass
    category: integration
    summary: "Recipe failure path and identity mechanism match the design"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:191-203"
  - id: F031
    severity: pass
    category: scope
    summary: "Scope matches plan entry 50"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:57-61"
  - id: F032
    severity: note
    category: integration
    summary: "Two signatures and one name are left out of the design"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:103"
  - id: F033
    severity: note
    category: state
    summary: "Resuming a paused run after the default changes is not addressed"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:127-129"
  - id: F034
    severity: note
    category: test-case
    summary: "Several decided edge cases have no Test Cases line"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:379-391"
  - id: F035
    severity: note
    category: verification
    summary: "Walkthrough step 6's commit could not be checked here"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:363"
  - id: F036
    severity: note
    category: evidence
    summary: "Some trial counts have no source in the repo"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:210"
  - id: F037
    severity: pass
    category: alignment
    summary: "The severity table agrees with slice 954's gating rule"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:175-187"
  - id: F038
    severity: pass
    category: alignment
    summary: "Dependencies, interfaces and pipeline defaults exist as described"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:63-75"
---

# Review: slice — slice 957

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $1.1208 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.8798 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 28 → 22 findings | $0.0048 |

## Findings

### [CONCERN] Feature work filed under the maintenance architecture

The maintenance architecture excludes "New feature areas (use the appropriate feature initiative)" (900 arch, lines 31-33). This slice adds a new reviewer backend: a `command` recipe option, an SDK output mode and a shipped recipe (lines 48-55, 101-114). It also changes the default gate of every code pipeline. The recipe and review path belongs to the model-benchmark architecture (420-arch.model-benchmark.md:40). Either name the initiative this belongs to or record why maintenance fits. Plan entries 953 to 956 have the same pattern, so the decision should cover the set.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The slice is feature work, which the architecture excludes from this initiative" (project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:34-38)

The architecture says new feature areas "use the appropriate feature initiative" (900-arch lines 31-33). The slice adds a new reviewer kind (a `command` recipe option, an SDK answer mode, a new `review/command_review` package) and changes the default code gate of every code pipeline (design lines 38, 113-114). That is a feature, not tech debt, refactoring, tooling, dependency, bug, or operational work. The slice plan does list it as item 50 under Maintenance Slices (900-slices line 528), so the plan and the architecture disagree. The Project Manager needs to decide whether to move the slice to a feature initiative or record this one as an exception.

### [CONCERN] The design is heavier than a maintenance slice should be

The 900 architecture asks for "lighter-weight given the maintenance nature" (line 41). These parts can be cut without losing a success criterion:
- `cli_version` on the recipe stage record and the recipe-review record (lines 104, 250). Success criteria need the version in the review file only (line 298).
- The "version not reported" branch and its WARNING (line 248). `claude_code_version` is a required `str` in the SDK's init message (`claude_agent_sdk/types.py:1760`), so the pinned SDK cannot produce that case.
- `ReviewerCommand` as a one-member enum (line 101). A constant does the same job.
- The 12-row fact table (lines 83-95). Keep the rows that drive D3, D4, D5 and D7. Move the rest to the trial README.
- Walkthrough step 4 (lines 339-345) repeats the D2 refusals that Test Cases already list (lines 379-391). Keep one list.
- Value (line 42) restates trial figures the trial README already carries. One sentence and a link will do.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Several parts are heavier than the slice needs" (project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:248-250)

The architecture asks for a "lighter-weight" process given the maintenance nature (900-arch line 41). Cut:
- The "version not reported" branch and its WARNING (line 248). The pinned SDK (`pyproject.toml:27`, `>=0.2.204`) bundles CLI 2.1.357, and the SDK documents `claude_code_version` as absent only on CLIs before 2.1.205 (SDK `types.py:1783-1784`). The case cannot occur with this minimum.
- `cli_version` on the stage record (line 250). Plan entry 50 criterion (c) requires the version in the review file, and the review-file line alone satisfies it.
- The 13-row "What the command does" table (lines 83-95) and the trial numbers in Value (line 42) restate the trial README. Keep the rows that drive a decision and link the README for the rest.
- The no-login paragraph (line 277) restates D4.

### [CONCERN] Offered tools differ from the trial's, and the design does not say whether the command needs Agent

The trial's runner passed `--allowedTools Read,Grep,Glob,Agent,Skill,Bash`, so all of them were pre-approved (`review-recall-results/20261223-gauntlet/builtin.py:38`). This design offers Read, Grep, Glob and Bash (line 231) and nothing else. The README says the review runs in a subagent (README line 42), and line 85 says the answer comes from one. Whether `/code-review` needs the Agent tool to start that subagent is not stated. If it does, every review fails with no answer under D4. The provider sets `tools` and `allowed_tools` to the same list on purpose (`providers/sdk/provider.py:102-110`, issue #69). `unapproved_tools` needs Bash offered but not pre-approved, which changes that invariant, and the design does not say so. Name the offered list and the pre-approved list separately, decide Agent with the trial's list in view, and say what changes in the #69 comment. This is unverified until someone runs the command.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The tool offer and pre-approval need a mapping the design does not state" (project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:231)

Today `allowed_tools` sets both the SDK's `tools` and `allowed_tools` from one list (`src/squadron/providers/sdk/provider.py:109-110`), and the strict-MCP setting applies only when `allowed_tools` is set (`provider.py:111-115`). Line 231 needs `tools` = Read, Grep, Glob, Bash and `allowed_tools` = Read, Grep, Glob. Line 112 says only "offer the unapproved tools". State the three-way mapping in D7, and say whether `tools_given` (`provider.py:164-165`) includes Bash. Without it D7's read-only limit is not implemented as written.

### [CONCERN] A failed command review records no spend

Line 201 says the failed stage's spend is recorded through the existing ProviderError path. That path reads cost, telemetry, duration and tool calls from the error (`recipes/recipe_outcome.py:185-198`). The agent attaches telemetry only to errors raised inside `handle_message` (`providers/sdk/agent.py:154-158`). `ReviewNotPerformedError` is raised after the stream completes, in `run_command_review`, so it carries none of that unless the design says so. A command review costs about $0.28 (line 42), and any run-level cost total will undercount without it. Have `run_command_review` attach telemetry, cost, cost basis, duration and tool-call count from its capture before it raises. Add a Test Cases line: "a not-performed review records its cost."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A failed command review records no spend" (project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:201)

Line 201 says the stage's "spend is recorded". A `ProviderError` carries cost, telemetry and duration only when something sets them. `run_review_with_profile`'s except block does (`src/squadron/review/review_client.py:425-429`). The SDK agent attaches telemetry only to an exception raised inside the agent (`src/squadron/providers/sdk/agent.py:155-157`). `ReviewNotPerformedError` is raised after the call returns normally, and `review_client` is unchanged (line 116). `failure_usage` (`src/squadron/recipes/recipe_outcome.py:185-198`) then records no cost and no duration for a billed call. Slice 947's per-run cost cap (900-slices line 506) therefore undercounts. Fix: `run_command_review` attaches the agent's telemetry snapshot, the `resolve_cost` result and the duration to the error before raising, and D4 says so.

### [CONCERN] `sq review code` refuses an all-excluded diff before any reviewer runs

D5 and the Test Case at line 389 say the unfiltered range is sent "as `run_review_with_profile` does." That is true of `review/review_client.py:226-239`. `sq review code` never reaches that code. `cli/commands/review.py:1540-1545` runs `assert_reviewable_scope` with the template's full exclusion list before the recipe starts. `review/git_utils.py:659-675` raises `ALL_EXCLUDED` and the command exits 1. `cli/commands/review_pr.py:368-374` does the same. The command's narrower list never reaches this check, so a diff of only `*.yaml` files is refused, though D5 says the command reviews config files. A docs-only slice is normal, so the Test Case cannot pass as written. Name the pre-flight change, which passes the command's own exclusion list and sends the unfiltered range when that leaves nothing. List the Test Case for both entry points.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The `.md`-only Test Case cannot happen, and the design misstates the existing fallback" (src/squadron/review/builders/code.py:86-93)

Line 209 says the unfiltered range is sent "as `run_review_with_profile` does", and line 389 tests it. Neither holds. `assert_reviewable_scope` (`src/squadron/review/git_utils.py:603-608`) refuses a review whose filtered scope has no files. Both callers run it with the template's exclusions before any model call (`pipeline/actions/review.py:640`, `cli/commands/review.py:1542`). The template excludes `*.md`, so a `.md`-only diff stops with an error. The prompt builder passes the exclusions verbatim into the model's `git diff` instruction (`builders/code.py:86-93`), and nothing falls back to the unfiltered range. Decide which exclusion list the guard uses. If it keeps the template's list, the test expects a refusal. If the command's list decides, the shared guard changes, and the design should say so.

### [CONCERN] Walkthrough steps 1, 3, 5 and 7 cannot run as written

Step 5 passes `"$(which sq)"` (lines 350-351). That is the installed `sq`, and any release from before this slice lacks `claude-code-review`. Step 6 says the worktree needs the slice's own build (lines 359-362). Steps 1, 3 and 7 (lines 318, 334, 374) also use bare `sq`. Use `SQ=$PWD/.venv/bin/sq` throughout.

Step 5 also passes `--notes` as argument 6. The trial's `review.py:8` reads argument 6 as an integer LIMIT, so `int("--notes")` fails. Line 262 says the script "gains an option" but not how it is parsed. Specify the argument parsing.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough step 5 measures whichever `sq` is on PATH" (project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:350-351)

Step 5 passes `"$(which sq)"` to `review.py`, and the trial script runs that binary for every review (`review.py:18`). Step 6 says `SQ` must be the slice branch's own build, because the worktree holds older code. The measurement that sets the default must use the same build. Use `SQ=$PWD/.venv/bin/sq` and pass `$SQ` in step 5.

### [CONCERN] Network and write containment is asserted without a test

Line 237 rejects the OS sandbox and says "the limits above held without it." The trial's runner enforced network denial (`deniedDomains: ["*"]`) and denied writes and reads outside the checkout (`builtin.py:19-21`). The limits in D7 cover file reads (line 232) and git writes (line 92). No test refuses a network call, yet line 239 says the PR path cannot "reach the network." The design's risk section does not list this dependency on Claude Code's Bash read-only classification. Add Test Cases for a refused network command and a refused write. Otherwise drop the network sentence and say the containment is by classification only.

Reviewer: haiku-xhigh, run 1

### [CONCERN] In `sq review pr`, the PR's own CLAUDE.md can steer the verdict

The design has the command read CLAUDE.md from the pull request's checkout, while squadron's own reviewers read the trusted one (line 239). The PR's author controls that file. A CLAUDE.md that says to report nothing changes the verdict of a posted review. The design accepts this in the docs only. Either refuse command reviewers in `sq review pr` until the rules come from the trusted checkout (one refusal in `recipes/model_ref.py`, next to the D2 refusals), or name the risk in Technical Risks.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The rules decision changes the default gate's verdicts, but the design calls it "change no verdict"

Line 226 says sending rules "would add cost and change no verdict." Today the default gate's `haiku-xhigh` reviewer receives the step's rules: `recipes/reviewer_options.py:29-31` returns the step's options unchanged for a reviewer that has none. So a rule break can gate now. Under the design it is reported as `nit` (line 181) and cannot gate. That is a verdict change for every code pipeline that takes the new default, and Technical Risks (lines 397-399) does not list it. Name the change in the risks, measure it in D10's run or with a rule-break fixture, and make an explicit rules input (`--rules`, passed through `cli/commands/review_recipe.py:82`) refuse or warn instead of being dropped without a message.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The component table omits callers and modules the design changes

Each of these is verified in code and missing from the table:
- `benchmark/recall/recipe_dirs.py:28-29` refuses `verifiers` for the case-set benchmark. Line 157 says a command recipe is refused the same way.
- `projectRules` is set from `language_rules` on every recipe run at `cli/commands/review_recipe.py:97`, and at `pipeline/actions/review.py:747` and `:775`. Line 226 requires it to be empty when `sends_rules` is false.
- `recipes/stage_config.py:117-131` (`planned_stages`) hashes the step's template for every reviewer. D8's command template hash (line 250) needs a branch there.
- `recipes/recipe_review.py:82` is the only `RecipeReviewCall` constructor, so `command_call` must be wired there.
- `review/parsers.py` is 1,203 lines, and line 109 exposes its location check. Moving that check to its own module keeps `command_review` from depending on the whole parser.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing tests pin the defaults and the shipped set, and the design names none of them

These fail once the design's changes land, unless the slice updates them:
- `tests/pipeline/test_builtin_pipelines.py:78-84` pins the P6, P56 and P456 defaults. `implement` and `implement-plan` keep `haiku-line-pass`.
- `tests/review/test_model_resolution.py:92` asserts `_code_review_model(None, ...) == "haiku-line-pass"`.
- `tests/cli/test_review_recipe.py:327-346` asserts that a no-model code review runs the line pass.
- `tests/benchmark/recall/test_recipe.py:149-150` requires the shipped recipe files to equal `SHIPPED`. The new `claude-code-review.yaml` fails it.

`tests/recipes/test_identity_pins.py` is unaffected, as line 306 says. Add these edits to the success criteria.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D10 has no end state when the measurement cannot run

D10 says what happens when the rule fails (line 275): the defaults stay and the result is recorded. It does not say what happens when the measurement cannot run. The sandboxes in `~/.config/squadron/gauntlet-20261223/` may be missing, `OPENROUTER_API_KEY` may be absent, the judge may fail, or a run may be killed partway. Then the default-change steps can never be reached, and nothing records why. Say that the defaults stay, that the stopping point and reason are recorded, that unfinished tasks stay unchecked, and that a `BLOCKED:` line names the missing access.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A manual release-time check where an automated one fits

Line 403 says the docs ask the operator to run step 5 before releasing with a newer SDK. That relies on someone remembering, and the run costs spend and an OpenRouter key. Drift can be caught by a test: record the bundled CLI version with the message fixtures (line 307), then fail when the installed SDK reports another version (`claude_agent_sdk/_bundled/claude.version`). The docs line can stay as the explanation.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `run_command_review` would re-implement the call lifecycle, and the design misstates what it reuses

Line 116 says nothing in `run_review_with_profile` applies to a command. Much of it does: the call deadline (`REVIEW_CALL_TIMEOUT_KEY`, line 404), agent create and shutdown (409, 424), turn capture and empty-turn handling through `_collect_review` (411-422), cost resolution (429, 435) and duration (426, 432). Copying it duplicates about 100 lines. Reusing `_collect_review` also brings its recovery turn (`recover=template.output is TemplateOutput.REVIEW`, line 417; logic at 553-555), which line 203 ("There is no second attempt") rules out. Either extract the lifecycle into a helper both call (which changes `review_client.py`, so line 116 must change) or name which steps are copied. In both cases the command path turns recovery off.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `projectRules` is set from language rules on two recipe paths the design does not list

Line 226 says `projectRules` is empty when `Recipe.sends_rules` is false. Two save steps set it from the language rules regardless of recipe: `review_recipe.py:97` (`result.project_rules = list(review.language_rules)`) and `src/squadron/pipeline/actions/review.py:775` (`_run_recipe_part`'s save). Neither file is in the component table (lines 99-114). Once `claude-code-review` is the default, every default review file would claim rules the command never received. Add both files to the table and make them read `sends_rules`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Walkthrough step 5 cannot run as written: the trial script reads its sixth argument as a number

`project-documents/user/reference/review-recall-results/20261223-gauntlet/review.py:8` sets `LIMIT = int(sys.argv[6])`. Step 5 passes `--notes` as the sixth argument, so the script raises before it runs. Line 262 says `review.py` "gains an option that adds NOTE", but that change is in neither the component table (99-114) nor the development approach (411-417). Add the file and its argument parsing to the component table.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Walkthrough step 3 depends on an environment it does not set

The expected output requires that `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN` be unset, but the command does not unset them. If either is exported, the step makes a billed review and the expected failure does not appear. Write it as `env -u ANTHROPIC_API_KEY -u CLAUDE_CODE_OAUTH_TOKEN CLAUDE_CONFIG_DIR=$(mktemp -d) sq review code 955 --model claude-code-review --no-save; echo "exit $?"`. Unverified here: whether a fresh `CLAUDE_CONFIG_DIR` hides a keychain login on macOS.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The new SDK path's failure modes are not enumerated

D4 lists the answer-related failures. It does not say what happens on: (a) the call deadline, which line 74 names only as "the call deadline"; (b) the CLI process exiting or the connection dropping mid-stream; (c) a stream that ends with no `ResultMessage`. Only the first-refused answer is a Test Case (line 382). State each one's error type and that the stage fails, and add a Test Case line for each.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Later-round findings reach the command in a form the design does not name

Line 220 has the command receive "the earlier findings, numbered, each with severity, location and title". The step inputs carry only the rendered markdown table: `later_round_inputs` sets `earlier_findings` to `render_earlier_findings(earlier)` (line 147). The structured type is `EarlierFinding` (`src/squadron/review/rounds/earlier.py:24-36`), which has `finding_id`, `severity`, `location` and `title`. The design does not say whether `request.py` parses the table or receives the list. Line 289 consumes `earlier_findings` from 954 without naming it either. Name the type and the route, for example a field on the call rather than a string input.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D10's pass rule is not the plan's criterion

Plan entry 50 criterion (g) (900-slices line 528) asks for no fewer bugs than 254, "within the run-to-run spread". The rule here passes when the mean reaches 254, or when the 95% interval of (mean − 254) includes zero. That interval comes from resampling over pull requests, which `score.py` does (`random.Random(625)`, score.py:30). The second clause passes a mean below 254 whenever the interval is wide, and the run-to-run spread is never measured. Define the spread the plan names and use it in the rule. Also say how a failed review counts (zero found, or excluded), since step 5 expects 123 scored per run and D4 makes failures visible.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An explicit `--rules` file is silently dropped by the command reviewer

`sq review code --rules FILE` (`src/squadron/cli/commands/review.py:1429`) and a pipeline `rules_content` param (`src/squadron/pipeline/actions/review.py:621`) both reach the recipe's options. The command receives none of it, and D6 says only that project rules are not sent. A rules file the user passed is silently ignored, and once `claude-code-review` is the default this happens on every `--rules` run. The project forbids silent fallback. Refuse a command reviewer with rules content in `validate_recipe_review` (`src/squadron/recipes/model_ref.py:172-209` already refuses `--no-tools` there), and add it to D2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The read boundary depends on an inline settings block the design does not write

Line 232 says reads outside the working directory are refused by an "inline settings block", and reports a test result, but gives neither the settings nor the field that carries them. `AgentConfig.claude_settings` (`src/squadron/core/models.py:90-91`) is the existing inline-settings field, and its comment says it comes from `pipeline.claude_settings`. Read is pre-approved (line 231), so this block is the only limit on reads. Write the JSON in D7, name the field, and say whether a user's `pipeline.claude_settings` can override it. This is part of plan criterion (f).

Reviewer: haiku-xhigh, run 2

### [NOTE] Module and symbol references that do not match the code

- `resolve_round` is in `pipeline/actions/review_rounds.py:176`, not under `review/rounds/`. `earlier_findings` is `earlier_findings_section` in `review/rounds/sections.py:56`. Name these in the Consumes list.
- The Context Forge docs root that the exclusions add is `DOCS_ROOT` in `review/review_client.py` (used at line 85). Name it.
- Line 421 calls `recipe_runner.py` "near or over" the file-size guideline. It is 223 lines. `providers/sdk/agent.py` is 391 lines and is over.

Reviewer: haiku-xhigh, run 1

### [NOTE] Trial figures cited here are not in the repo

The trial README has the headline numbers, and they match: 254, 182, 7 high-severity misses, $0.28, $0.10 and 268 combined. Several figures used to justify decisions are not in it. They sit in raw data outside the repo (README line 52). These include 315 of 637 findings without severity (line 87), 18 of 107 `nit` matches and a third of `important` unmatched (lines 181-183), 11 of 123 reviews at the limit and 6 of 254 found only in excluded files (lines 209-210), all 123 reviews answering (line 203), and "about half" of summaries leading with severity (line 309). Cite where each count lives so a later reader can check it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The measurement changes more than the rule's baseline suggests

The trial's runner used the sandbox, pre-approved Bash, and no exclusions, extra flags or finding cap (`builtin.py:18-21, 38`). The shipped configuration adds all four. The rule compares the shipped path with 254 and does not say which change to revert if it fails. State whether a miss is attributed to the shipped configuration as a whole, or name the order in which to revert the changes.

Reviewer: haiku-xhigh, run 1

### [NOTE] Stale pipeline comments after the default change

`data/pipelines/P6.yaml:8-13` describes `haiku-line-pass` as the default. `implement.yaml:7`, `implement-plan.yaml:7` and `review.yaml:6` point to "the note in P6.yaml." D10 changes P6's default, but the docs list (line 309) does not name these files. Add them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough step 6 could not be verified here

Commit `3bf36b69e` is not in the `HEAD` reflog, and I could not find it another way. The `cf worktree init --range/--override` and `cf config set` flags are also unverified. State how the commit is found (for example `git log --grep`), and confirm the `cf` flags against its guide.

Reviewer: haiku-xhigh, run 1

### [NOTE] `ReviewNotPerformedError` is placed in the provider layer

`providers/errors.py` would hold a review-level error that only `review/command_review/run.py` raises. It can remain a `ProviderError` subclass, which the recipe path needs, and live with the review code. `ContextCeilingError` (`providers/errors.py:84-90`) shows the codebase already puts a pipeline concept there, so this is a choice rather than a defect.

Reviewer: haiku-xhigh, run 1

### [PASS] SDK and agent claims verified

- `claude-agent-sdk` is 0.2.204, the minimum (`pyproject.toml:27`), and its bundled CLI is 2.1.357 (`_bundled/claude.version`).
- `ResultMessage` has `structured_output` and `model_usage` (`types.py:1979-1980`). The usage reader reads only top-level usage, as line 94 says.
- `ClaudeAgentOptions` has `output_format` (`types.py:3092`). The init message has `claude_code_version` (`types.py:1760`).
- Subagent API errors are dropped today (`providers/sdk/api_error.py:36`), as line 189 says.
- Rate-limit events reach the agent's skip-unparseable loop (`providers/sdk/agent.py:194-202`).

Reviewer: haiku-xhigh, run 1

### [PASS] Recipe failure path and identity mechanism match the design

- A `ProviderError` in a recipe reviewer becomes a harness-failure stage with no findings (`recipes/recipe_runner.py:160-168`).
- A single-reviewer recipe with nothing kept and an incomplete verdict is UNKNOWN, and `pipeline/actions/review_recipe.py:202-207` returns `success=False`, so the step fails as line 201 says.
- An incomplete two-reviewer recipe gets FAIL, not PASS (`review/parsers.py:184-189`), as line 390 says.
- Config keys and recipe hashes append optional fields only when set (`metrology/recall_run_models.py:104-105`, `recipes/recipe_review.py` and `recipe_record.py`), so `command` can follow the same pattern and the pins hold.
- `outside_reason` keeps a finding gating when its line citation is unverified (`review/rounds/gating_scope.py:109-110`), and a finding with no line gates when its file is in the diff, as line 386 says.

Reviewer: haiku-xhigh, run 1

### [PASS] Scope matches plan entry 50

The Included, Excluded and success items match plan entry 50 and its baseline criteria (a) to (g). Slices 434, 435, 953, 954 and 955 are all marked `[x]` in their plans. The `sq review pr` default does not change: `_code_review_model` is called only from `review_code` (`cli/commands/review.py:1468, 1616`), so `CODE_DIFF_REVIEW_MODEL` reaches `sq review code` alone.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two signatures and one name are left out of the design

`RecipeReviewCall` is a frozen dataclass with required fields. It is built in one production place (`src/squadron/recipes/recipe_review.py:82-89`) and in four test constructions (`tests/recipes/support.py:220`, `tests/recipes/test_recipe_review.py:71`, `tests/recipes/test_recipe_runner.py:70`, plus `recipe_review.py`). A required `command_call` breaks all of them. Make it optional with default `None`, and name where `run_command_review` is wired. Line 109 says "the location check" without naming it. It is `_check_cited_paths` (`src/squadron/review/parsers.py:452`), and the design should use that name.

Reviewer: haiku-xhigh, run 2

### [NOTE] Resuming a paused run after the default changes is not addressed

Line 129 says there is no new state. A loop paused before the upgrade and resumed after it would run its remaining rounds with the new reviewer, so the reviewer changes mid-loop. I found no persisted parameter snapshot for resume in `src/squadron/pipeline/` (a grep for resolved or recorded params returned none), so this is likely. State whether a resumed run keeps the review model it started with. Otherwise 954's cross-round matching compares findings from two different reviewers.

Reviewer: haiku-xhigh, run 2

### [NOTE] Several decided edge cases have no Test Cases line

Decided in prose with no Test Cases line: `nit` maps to NOTE and does not gate (line 181); `--max-findings all` is always sent (line 210); a config-only later round calls no reviewer (line 213); refused calls are logged at INFO and do not fail the review (line 235); the template and no-diff refusals (line 156). Add one line each. None of these is normal-use failure, so this is a NOTE.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 6's commit could not be checked here

`3bf36b69e` does not appear in `.git/logs/HEAD`, so I could not confirm it exists or that it adds slice 946's design and tasks. I could not run git here.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some trial counts have no source in the repo

"11 of 123 reviews hit the limit" and "6 of its 254 bugs" (line 210), "18 of 107 findings tagged nit" (line 181), "a third of the findings tagged important" (line 183) and "315 of 637 findings" (line 87) are not in the trial README. The README's own Files section points to transcripts outside the repo, in `~/.config/squadron/gauntlet-20261223/`. Name where these numbers come from.

Reviewer: haiku-xhigh, run 2

### [PASS] The severity table agrees with slice 954's gating rule

`_GATING_SEVERITIES` is CONCERN and FAIL, and NOTE is not classified (`src/squadron/review/rounds/gating_scope.py:38`). A span gates only when `location_verified` is true (`gating_scope.py:109`), which is what line 187 says. `apply_gating_scope(result, whole_range, cwd, round_range)` (`gating_scope.py:149-153`) matches the design's use.

Reviewer: haiku-xhigh, run 2

### [PASS] Dependencies, interfaces and pipeline defaults exist as described

Slices 434, 435, 953, 954 and 955 are `status: complete`. The named interfaces exist: `RecipeReviewCall` and `_run_reviewer` (`src/squadron/recipes/recipe_runner.py:57, 145`), `collect_turn` (`src/squadron/review/turn_capture.py:143`), and the SDK provider and agent. The SDK exposes `output_format` and `dontAsk`. The defaults the design changes are where it says: P6 `review-model` (`P6.yaml:14`), P56 and P456 `code-review-model` (`P56.yaml:16`, `P456.yaml:17`), and `CODE_DIFF_REVIEW_MODEL` (`cli/commands/review.py:133`). The identity pins can stay unchanged if `command` is added only when set, as `repeat` is (`src/squadron/recipes/recipe_record.py:136-144`).

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 30861 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 200
- Tokens — prompt / cached / cache write / completion / reasoning: 18131927 / 17582315 / 549410 / 335510 / not computed
- Duration: 1414.8 s
- Cost: $2.01
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

All changes are in the slice design.

- Finding 1 (concern): changed. The Overview says why the slice stays in the maintenance initiative: the slice plan places it there (entry 50) with 953 to 955. The placement itself is kept.
- Finding 2 (concern): changed. Cut `cli_version` from the stage record, the "version not reported" branch, the one-member enum, three rows of the fact table, the trial figures in Value, walkthrough step 4's refusal list, and most of the no-login paragraph.
- Finding 3 (concern): changed. D7 names the offered and pre-approved lists and how the provider maps them, `tools_given` included, and what stays true of #69. The command does not need Agent or Skill: test runs with the four tools reviewed normally.
- Finding 4 (concern): changed. D4: the shared call lifecycle fills the error's telemetry, tool calls, cost and duration from the capture. Test Case added.
- Finding 5 (concern): changed. The review was right that the unfiltered fallback cannot be reached. D5 keeps the existing guard: a diff of only documents or only config files is refused, as for every code reviewer. The Test Case is replaced and covers all three entry points.
- Finding 6 (concern): changed. Every walkthrough step uses the branch's own build through `SQ`. Step 7's expected output is corrected to what the dry run prints.
- Finding 7 (concern): changed. Tested on 20261223: `curl`, `git ls-remote`, `git fetch`, `gh api` and `ping` were refused, and so were writes. D7 lists every refused command, says the limit is Claude Code's own judgment, and walkthrough step 4 repeats the test live.
- Finding 8 (concern): changed. Named in Technical Risks, with its effect on `--post`. Not refused: the plan lets the reviewer be named wherever a code reviewer can be, and the default of `sq review pr` does not change.
- Finding 9 (concern): changed. D6 says the new default stops gating on project rules and how to keep that, and Technical Risks lists it. A caller's own rules are refused (finding 21). It is not measured: the trial's pull requests have no squadron rules to break.
- Finding 10 (concern): changed. The table gains `recipe_dirs.py`, `review_recipe.py`, `pipeline/actions/review.py`, `recipe_review.py` and the `planned_stages` branch. The location check moves to its own module.
- Finding 11 (concern): changed. Technical Requirements names the tests that pin the defaults and the shipped set, and when each changes.
- Finding 12 (concern): changed. D10 says what happens when the measurement cannot be finished.
- Finding 13 (concern): changed. D8: a test fails when the installed SDK's bundled Claude Code version differs from the recorded one. It replaces the instruction in the docs.
- Finding 14 (concern): changed. The call lifecycle moves out of `run_review_with_profile` into a module both use, and the command path has no recovery turn. The sentence saying nothing there applies is corrected.
- Finding 15 (concern): changed. Both files are in the component table and read `sends_rules`.
- Finding 16 (concern): changed. D10 says `--notes` is taken out before the positional arguments are read, and the script is in the component table.
- Finding 17 (concern): changed. Step 3 unsets both variables. An empty `CLAUDE_CONFIG_DIR` was tested on macOS and does hide the login.
- Finding 18 (concern): changed. D4 has a table of the other failures and their error types, with Test Cases for the deadline, the process exit and the missing result message.
- Finding 19 (concern): changed. D6 names the route: the existing `earlier_findings` text, one line per finding, split on newlines. It is a plain list and not a markdown table.
- Finding 20 (concern): changed. The rule is now the plan's: the mean of two runs is at least 254 minus the difference between the runs. Both runs need all 123 reviews, and first-time failures are recorded.
- Finding 21 (concern): changed. D2 refuses a command reviewer when the caller gave rules of its own. With no model named, `sq review code` keeps `haiku-line-pass` for such a review.
- Finding 22 (concern): changed. D7 gives the JSON and the field, and says why the user's `pipeline.claude_settings` cannot override it.
- Finding 23 (note): changed. The location of `resolve_round` and the file-size sentence are corrected.
- Finding 24 (note): no change. The design says these figures come from the trial's stored transcripts.
- Finding 25 (note): no change. D10 judges the shipped configuration as a whole.
- Finding 26 (note): no change to the design. The comments in the pipeline files belong to the commit that changes the defaults.
- Finding 27 (note): no change. The commit exists, and the `cf worktree init` options match its help.
- Finding 28 (note): no change. The review itself calls it a choice, not a defect.
- Finding 29 (pass): no change needed.
- Finding 30 (pass): no change needed.
- Finding 31 (pass): no change needed.
- Finding 32 (note): changed, as part of finding 10: `command_call` is optional and its wiring is named, and `_check_cited_paths` is named.
- Finding 33 (note): no change. Run state stores the run's params, so a resumed run keeps its reviewer.
- Finding 34 (note): no change. These cases are decided in the text.
- Finding 35 (note): no change. Checked with git: `3bf36b69e` is "docs: add slice 946 design and tasks".
- Finding 36 (note): no change, for the reason given under finding 24.
- Finding 37 (pass): no change needed.
- Finding 38 (pass): no change needed.
