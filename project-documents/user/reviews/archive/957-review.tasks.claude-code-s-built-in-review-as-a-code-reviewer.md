---
docType: review
layer: project
reviewType: tasks
slice: claude-code-s-built-in-review-as-a-code-reviewer
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261223
dateUpdated: 20261223
reviewedSha: ac8f902dedc0dd6416e5c5960b6c0ff04cf8d3d7
reviewedBlob: 1f902854c19e28b432f9960aa08039c4846d1a87
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 144
injected:
  - key: input
    path: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md"
    chars: 37464
    sha256: a84172510e1bc7ba5614fc743fcb2bc5ec36a2ab27cdec477145d9674912dd45
    whole: true
  - key: against
    path: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md"
    chars: 38896
    sha256: c5f520750dc5a2aa018fde1e045f6a737f5dbabbeeae9e2115de59ba6d076b09
    whole: true
filesRead:
  - "src/squadron/review/parsers.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/core/models.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/_cli_version.py"
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/providers/sdk/api_error.py"
  - "src/squadron/review/turn_capture.py"
  - "tests/review/test_review_client.py"
  - "tests/review/test_parsers.py"
  - "tests/providers/agent_config_sites.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/save_target.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/data/templates/code.yaml"
  - "project-documents/user/reference/review-recall-results/20261223-gauntlet/review.py"
  - "project-documents/user/reference/review-recall-results/20261223-gauntlet/score.py"
  - "project-documents/user/reference/review-recall-results/20261223-gauntlet/judge.py"
  - "/Users/manta/.config/squadron/gauntlet-20261223/judge-haiku-line-pass-1.jsonl"
  - "/Users/manta/.config/squadron/gauntlet-20261223/judge-builtin-claude-sonnet-5-6-high-1.jsonl"
  - "/Users/manta/.config/squadron/gauntlet-20261223/work/cases.json"
  - "/Users/manta/.config/squadron/gauntlet-20261223/work/haiku-line-pass-1-comments.jsonl"
  - "/Users/manta/.config/squadron/gauntlet-20261223/work/builtin-claude-sonnet-5-6-high-1-comments.jsonl"
  - "tests/review/test_review_template_defaults.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/models.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/providers/sdk/tool_names.py"
  - "tests/providers/test_profile_credentials_sites.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/data/pipelines/P6.yaml"
searches:
  - "grep _check_cited_paths|_resolve_under|_count_lines|_MAX_LINE_CHECK_BYTES|UNVERIFIED_LOCATION|def location_path|def location_span|def location_line in /Users/manta/source/repos/manta/squadron"
  - "grep from squadron\\.review\\.parsers import|from \\.parsers import|from \\.\\.parsers import|review\\.parsers in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/review/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep _check_cited_paths|_resolve_under|_count_lines|_MAX_LINE_CHECK_BYTES|def location_path|def location_span|def location_line|^UNVERIFIED_LOCATION|_LINE_|_PATH_|_SPAN in /Users/manta/source/repos/manta/squadron/src"
  - "grep _check_cited_paths|_resolve_under|_count_lines|_MAX_LINE_CHECK_BYTES in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review-model|code-review-model|haiku-line-pass|reviewer P6 runs|The reviewer in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep CODE_DIFF_REVIEW_MODEL|_code_review_model|validate_max_options|def _run_review_command|def _classify_or_exit|default_rules|--no-rules|--rules-dir|rules_dir in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def run_review_revise|resolve_review_model_ref|recipe|rules|default_rules in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_revise.py"
  - "grep MAX_SUPPORTED_OPTIONS in /Users/manta/source/repos/manta/squadron/src"
  - "grep _explicit_step_profile|def classify_for_run|rules_content in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ^def |^class |no_tools|tool_use|allows_tools|verifiers|tools|has_diff|template\\.name|BuiltinReviewTemplate in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/model_ref.py"
  - "grep ^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep def failure_usage|def stage_usage|def stage_result|def timed|WARNING|_logger\\.(warning|error)|logger\\.(warning|error)|def repeat_count|async def timed in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep ^def |^async def |^class |^[A-Z_]+ = |^_[A-Z_]+ = |TestRunCost|time\\. in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep AgentConfig\\( in /Users/manta/source/repos/manta/squadron"
  - "grep permission_mode|setting_sources|hooks|diff_exclude_patterns|allowed_tools|tool_use|model:|effort|^name:|tool_exclude in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/code.yaml"
  - "grep def create_agent|allowed_tools|tools_given|tools=|output_format|claude_settings|auto_memory|setting_sources|#69|permission_mode|use_default_system_prompt|translate|def _sdk_tools in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "list_files src/squadron/providers/sdk/*.py in ."
  - "list_files .venv/lib/python*/site-packages/claude_agent_sdk/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep claude_settings|auto_memory|pipeline\\.claude_settings in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep output_format|structured_output|model_usage|parent_tool_use_id|class ResultMessage|class AssistantMessage|class SystemMessage|class RateLimitEvent|__cli_version__|class TaskMessage|class ProcessError|class CLIConnectionError|class CLINotFoundError in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep output_format|structured_output|model_usage|parent_tool_use_id|class ResultMessage|class AssistantMessage|class RateLimitEvent|class SystemMessage in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep output_format|structured_output|model_usage|class ResultMessage|__cli_version__ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_internal"
  - "grep ^def |^class |^    (async )?def |^[A-Z_]+ = |^_[A-Z_a-z]+ = |model_usage|SessionCostMeter|read_result_usage|api_error_from_reply|parent_tool_use_id|StructuredOutput|<synthetic>|num_turns|tool_calls|tools_given in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/agent.py"
  - "grep class RateLimitRejected|def is_throttle|def event_blocks in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/rate_limit.py"
  - "grep ProviderRateLimitError|ProviderError\\)|client.*exhaust|exhaust.*client|max_rate_limit_retries in /Users/manta/source/repos/manta/squadron/tests/providers/sdk"
  - "grep class TestRunCost|patch\\(.*time|review_client\\.time|squadron\\.review\\.review_client\\.|received answers from more than one|was given tools|requested model|model_substituted|caplog.*review_client|name == \"squadron\\.review\\.review_client\"|getLogger\\(\"squadron\\.review\\.review_client\"\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep r\\.name|\\.name ==|record\\.name|logger ==|\\.name in in /Users/manta/source/repos/manta/squadron/tests/review/test_review_client.py"
  - "list_files tests/providers/agent_config_sites.py in /Users/manta/source/repos/manta/squadron"
  - "grep _SITES|agent_config_sites|def test_|_CALLS|settings|credentials in /Users/manta/source/repos/manta/squadron/tests/providers/test_effort_inventory.py"
  - "grep agent_config_sites|_agent_config_tool_sites|_SANCTIONED|sanctioned|def test_|_SITES in /Users/manta/source/repos/manta/squadron/tests/tools/test_effective_tools.py"
  - "grep agent_config_sites in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class StageConfig|def config_key|rules_hash|template_hash|tool_use|max_output_tokens|def stage_key|_CONFIG_KEY|config_key\\( in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep RecipeReviewInfo|rulesSource|projectRules|rules_source|projectRules in /Users/manta/source/repos/manta/squadron/src"
  - "grep rulesSource|projectRules|def _frontmatter|def render_frontmatter|def frontmatter|def _render in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep RulesSource|NONE =|FILE =|PROJECT|class RulesSource in /Users/manta/source/repos/manta/squadron/src/squadron/review/rules.py"
  - "grep DOCS_ROOT|def changed_paths|def assert_reviewable_scope|class EmptyScopeError|UNCOMPUTABLE|class EmptyDiffError|def resolve_round|def verdict_from_findings|def render_earlier_findings|def resolve_effective_tools|def extract_diff_paths|def _run_git_diff_filenames|def normalize_result_categories in /Users/manta/source/repos/manta/squadron/src"
  - "grep earlier_findings|\"\\(none\\)\"|\\(none\\)|ruling in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep u200b|200B|zero-width|ZWSP|\\\\u200 in /Users/manta/source/repos/manta/squadron/src/squadron/review/builders/code.py"
  - "grep haiku-line-pass|review-model|code-review-model|P6 runs|reviewer P6|implement.yaml|implement-plan.yaml in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "list_files project-documents/user/reference/review-recall-results/20261223-gauntlet/** in /Users/manta/source/repos/manta/squadron"
  - "grep 182|254|268|289|92\\.7|88%|63% in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet/README.md"
  - "list_files * in /Users/manta/.config/squadron/gauntlet-20261223"
  - "list_files judge-*.jsonl in /Users/manta/.config/squadron/gauntlet-20261223/work"
  - "list_files * in /Users/manta/.config/squadron/gauntlet-20261223/repo/bench/final-test"
  - "grep SHIPPED|def production|def load|verifiers|dedupe|keep_categories|refuse in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/recipe_dirs.py"
  - "grep SHIPPED|def test_|claude|cwd|run_recipe|every shipped|for .* in SHIPPED in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_recipe.py"
  - "grep haiku-line-pass|CODE_DIFF_REVIEW_MODEL|_code_review_model in /Users/manta/source/repos/manta/squadron/tests"
  - "grep haiku-line-pass|CODE_DIFF_REVIEW_MODEL|_code_review_model in /Users/manta/source/repos/manta/squadron/tests"
  - "grep test_review_pipeline_defaults_to_the_p6_code_reviewer|def test_.*p6 in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_loader.py"
  - "grep language_rules|projectRules|rules_source|RulesSource\\. in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep class ReviewResult|def to_dict|def successful_tool_calls|def model_substituted|def __post_init__|^@dataclass|project_rules|recipe:|tool_calls:|failed_tool_calls in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep ^class |def __init__|self\\.(telemetry|cost_usd|cost_basis|duration_seconds|tool_calls_made|failed_tool_calls) in /Users/manta/source/repos/manta/squadron/src/squadron/providers/errors.py"
  - "list_files tests/providers/sdk/{fixtures/**,test_tool_less_live.py,test_provider.py,test_agent.py,test_api_error_reply.py,test_settings_policy.py} in /Users/manta/source/repos/manta/squadron"
  - "grep SQ_LIVE_SDK|HOME|pytest.mark|skipif|environ in /Users/manta/source/repos/manta/squadron/tests/providers/sdk/test_tool_less_live.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/agent.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_runner.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ResultMessage|def translate_sdk_message|SDK_RESULT_TYPE|result\\b.*content|sdk_type|\\.result in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/translation.py"
  - "grep class Effort|^    none|^    low|^    medium|^    high|^    xhigh in /Users/manta/source/repos/manta/squadron/src/squadron/core/models.py"
  - "grep def model_allows_tools|def resolve_model_alias|def model_effort|def require_known_model|class UnknownModelAliasError|sdk|def model_max_output_tokens in /Users/manta/source/repos/manta/squadron/src/squadron/models/aliases.py"
  - "grep sonnet-high|opus-high in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep class ModelUsage|inputTokens|outputTokens|cacheReadInputTokens|cacheCreationInputTokens|costUSD|contextWindow in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep PermissionMode = |dontAsk|bypassPermissions in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep _DEFAULT_PERMISSION_MODE|_TOOL_LESS_PERMISSION_MODE|tools_given|TOOLS_GIVEN|unapproved in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "list_files tests/pipeline/test_later_round_executor.py in /Users/manta/source/repos/manta/squadron"
  - "grep class VerdictSource|DERIVED|class Verdict\\b|UNKNOWN =  in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "list_files tests/{review/test_turn_capture.py,recipes/test_model_ref.py,benchmark/recall/test_repeat_dedupe_refusal.py,recipes/test_recipe_merge.py,pipeline/actions/test_review_recipe.py,cli/test_review_recipe.py,recipes/test_hand_run_entry.py} in /Users/manta/source/repos/manta/squadron"
  - "list_files .git/refs/heads/{946-slice*,parked-957-946,scratch-957-p6} in /Users/manta/source/repos/manta/squadron"
  - "list_files .git/worktrees/* in /Users/manta/source/repos/manta/squadron"
  - "grep 946-slice|parked-957|scratch-957|3bf36b69e|8f856b42 in /Users/manta/source/repos/manta/squadron/.git/packed-refs"
  - "grep ^(3bf36b69e|8f856b42) in /Users/manta/source/repos/manta/squadron/.git/logs/HEAD"
  - "grep def test_.*(no_model|default|without_model|no_model_flag|shipped)|LINE_PASS in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep credentials|hooks|\\bmode\\b in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "grep def profile_credentials in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^_MOD|_MOD = |_MOD\\b in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_usage_capture.py"
  - "grep patch\\(\\s*f?\"?\\{?_?P\\}?\\.(\\w+)|patch\\(\"squadron\\.review\\.review_client\\.[a-zA-Z_]+|patch\\(f\"\\{_P\\}\\.[a-zA-Z_.]+\" in /Users/manta/source/repos/manta/squadron/tests/review/test_review_client.py"
  - "grep review_client\\.(resolve_cost|TurnCapture|collect_turn|time|asyncio|budget_exhausted|_collect_review|impose_|SessionCostMeter)|\\{_P\\}\\.(resolve_cost|TurnCapture|collect_turn|time|_collect_review) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^## \\[Unreleased\\]|^### Changed|^### Added|^## \\[0\\.26\\.1\\]|^## \\[0\\.26\\.0\\] in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep ^#+ .*(Recipe|recipe|Code review|sq review code|haiku-line-pass|Pipelines) in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep haiku-line-pass|CODE_DIFF|line-pass in /Users/manta/source/repos/manta/squadron"
  - "grep summar|began with|severity tag|every summary|half in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261223-gauntlet/README.md"
  - "grep allowed_tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep \\b(50|51|952|955|956|957)\\b.*(\\||\\.)|957|956 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep def refuse_changed_reviewer|refuse_changed_reviewer in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep LoopReviewer\\(|def loop_reviewer|review-model|LOOP_PIPELINES|def _loop_reviewer|resolve_model_alias|model_effort|model_allows_tools in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "list_files src/squadron/data/recipes/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep load_benchmark_recipes|load_recipes\\(|load_recipe\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep rules_hash|\"tool_use\":|'tool_use':|config_key in /Users/manta/source/repos/manta/squadron/tests"
  - "grep [\"']rules_content[\"']\\s*[:=]|\\\"rules_content\\\"|'rules_content'|rules_content= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep assert_reviewable_scope|EmptyScopeError in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 20
sectionsCovered: 20
effort: xhigh
turns: 145
promptTokens: 21842139
cachedTokens: 21429472
cacheWriteTokens: 412483
completionTokens: 217475
durationSeconds: 908.2
costUsd: 1.909509
costBasis: provider
runId: run-20261224-p5-c0c3ae69
squadronVersion: 0.26.1
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Task 12.2 names the wrong place for `rulesSource`"
    location: "src/squadron/review/save_target.py:149-154"
  - id: F002
    severity: concern
    category: coverage
    summary: "Task 12.2 leaves `sq review pr` out"
    location: "src/squadron/cli/commands/review_pr.py:385-389"
  - id: F003
    severity: concern
    category: correctness
    summary: "Task 5.5 expects a rate-limit error that client mode never raises"
    location: "src/squadron/providers/sdk/agent.py:352-382"
  - id: F004
    severity: concern
    category: correctness
    summary: "Task 3.3 leaves out the builder's working directory and credentials"
    location: "src/squadron/providers/sdk/provider.py:116-117"
  - id: F005
    severity: concern
    category: correctness
    summary: "Task 8.3 does not set the error's duration or priced cost"
    location: "src/squadron/recipes/recipe_outcome.py:185-198"
  - id: F006
    severity: concern
    category: correctness
    summary: "Task 4.2 may record a login stream that is not a login failure"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:118-121"
  - id: F007
    severity: concern
    category: correctness
    summary: "Task 11.2's refusal list misses the `rules_dir` config key"
    location: "src/squadron/review/rules.py:85-88"
  - id: F008
    severity: concern
    category: correctness
    summary: "Task 16.2 leaves `score.py` counting failed reviews and crashing on cut-off JSON"
    location: "project-documents/user/reference/review-recall-results/20261223-gauntlet/score.py:12"
  - id: F009
    severity: concern
    category: sizing
    summary: "Task 5 is too large for one task"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:135-156"
  - id: F010
    severity: note
    category: wiring
    summary: "Task 3.2 does not say how the agent learns it is in a command run"
    location: "src/squadron/providers/sdk/provider.py:155-166"
  - id: F011
    severity: note
    category: correctness
    summary: "Task 12.2 does not say how `merge_recipe` learns `sends_rules`"
    location: "src/squadron/recipes/recipe_merge.py:250-252"
  - id: F012
    severity: note
    category: correctness
    summary: "Task 16.2 does not say how to join severity to judged rows"
    location: "project-documents/user/reference/review-recall-results/20261223-gauntlet/score.py:16-21"
  - id: F013
    severity: note
    category: coverage
    summary: "Task 13.2 gives an unnamed check"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:274"
  - id: F014
    severity: note
    category: sizing
    summary: "Some tasks are finer than they need to be"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:125-126"
  - id: F015
    severity: note
    category: sizing
    summary: "Two more files that this task adds logic to are over the size guideline"
    location: "src/squadron/cli/commands/review.py:1"
  - id: F016
    severity: note
    category: correctness
    summary: "`--max` drops `default_rules` silently under the new default"
    location: "src/squadron/cli/commands/review.py:1468"
  - id: F017
    severity: pass
    category: coverage
    summary: "Design test cases are all covered by tasks"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:436-458"
  - id: F018
    severity: pass
    category: coverage
    summary: "Default-change sites and the named pin tests exist"
    location: "src/squadron/data/pipelines/P6.yaml:14"
---

# Review: tasks — slice 957

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 12.2 names the wrong place for `rulesSource`

`review/persistence.py` never writes `rulesSource`. It renders the `frontmatter_fields()` that each save target returns (persistence.py:517-523). The targets take `rulesSource` from the `rules_source` they were built with (save_target.py:153, 207, 258). Changing persistence.py therefore cannot produce `rulesSource: none`. The value has to change where the targets are built: `pipeline/actions/review.py:1020` and `:1026` (`settings.rules_source`), and `cli/commands/review.py:1597` (`SliceTarget(... rules_source=rules_source)`). Task 12.2 (task file lines 263–265) and the design's component table (design line 116) both name persistence.py. Task 12.3 (line 268) asserts `rulesSource: none`, which this change would not produce. The fix is to have 12.2 build the target with `RulesSource.NONE` when `sends_rules` is false, at those three sites.

### [CONCERN] Task 12.2 leaves `sq review pr` out

`sq review pr` resolves rules from the PR checkout (review_pr.py:385–389), passes them to `_run_review_command` (review_pr.py:469), and writes `rulesSource` through `PrTarget` (review_pr.py:188, constructed at :450). Task 12.2 names only `review_recipe.py` and `pipeline/actions/review.py`, and 12.3 tests "both entry points" (line 268). A command recipe named in `sq review pr --model claude-code-review`, in a project with rules, would therefore write `rulesSource` as `project` or `file`. D6 forbids that (design line 256). Task 12.2 should add `PrTarget`, and 12.3 should add a `sq review pr` case.

### [CONCERN] Task 5.5 expects a rate-limit error that client mode never raises

In client mode the exhausted retry re-raises the `ClaudeSDKError` (agent.py:372). The outer `except (…, ClaudeSDKError)` at :380 then converts it to a plain `ProviderError`. Only query mode maps a throttle to `ProviderRateLimitError` (agent.py:323–324). The existing tests that expect `ProviderRateLimitError` (test_agent.py:736–747 and :771–773) patch `_QUERY`. `RateLimitRejected` is a `ClaudeSDKError` (rate_limit.py:56). Task 5.5 (line 152) asserts `ProviderRateLimitError` in client mode, but no task changes that mapping. D3 says every other SDK call is unchanged (design line 197), and changing the mapping would alter ordinary reviews. The task should either add a command-only mapping or expect `ProviderError`.

### [CONCERN] Task 3.3 leaves out the builder's working directory and credentials

`create_agent` sets the SDK's working directory only from `config.cwd` (provider.py:116–117). Without it the command runs in the process's directory. In `sq review pr` the checkout is a separate worktree (review_pr.py:459–481 passes it as `review_cwd`). The command could then review and read CLAUDE.md from the wrong repository, and D7's "CLAUDE.md from the pull request" would not hold. Task 3.3 (lines 100–103) names no inputs. Task 3.4 (line 104) registers the builder in `tests/providers/test_profile_credentials_sites.py`, which requires credentials to contain `profile_credentials(profile)` and `mode`. Task 3.3 does not say to include them. The task should name the builder's inputs (review cwd, profile, model, effort, output budget) and its credentials.

### [CONCERN] Task 8.3 does not set the error's duration or priced cost

`failure_usage` reads `error.duration_seconds`, `error.cost_basis` and `error.tool_calls_made` (recipe_outcome.py:188–197). `agent_call` sets duration, cost and basis only in its `ProviderError` branch (review_client.py:425–430 today). A `ReviewNotPerformedError` raised by `run.py` after the lifecycle returns never reaches that branch. Task 8.3 (lines 203–204) adds telemetry and the tool-call count only. Tasks 8.4 (line 207) and 9.4 (line 232) still assert duration and cost on the error. The task should say that `run.py` sets `duration_seconds` from its own start, prices the summed cost with `resolve_cost`, and sets `cost_basis`.

### [CONCERN] Task 4.2 may record a login stream that is not a login failure

Task 4.2 records the login failure with "an empty CLAUDE_CONFIG_DIR". The design's walkthrough step 3 (design lines 377–382) also unsets `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN`, and its note says the empty directory hid the login only on macOS. If either variable is set, the recording succeeds and the fixture is not a login failure. The environment handling should be copied into 4.2.

### [CONCERN] Task 11.2's refusal list misses the `rules_dir` config key

With no flag, `resolve_rules_dir` reads the `rules_dir` config key (rules.py:85–88; config/keys.py:130–135). Task 11.2 (line 251) and D2 (design line 164) name `--rules`, `--rules-dir` and `default_rules` only. A user with `rules_dir` set would get the command with those rules silently dropped, which D2 forbids. The key's description ("Default rules directory for auto-detected language rules") does not settle whether it is caller-given. The task should decide whether `rules_dir` refuses like `default_rules` or counts as found by squadron, and say which.

### [CONCERN] Task 16.2 leaves `score.py` counting failed reviews and crashing on cut-off JSON

`score.py` loads every existing `WORK/<label>/*.json` with `json.loads` (line 12). An UNKNOWN review is therefore counted, and a cut-off file stops the script. D10 (design line 303) says the script counts such files as no review. Task 16.1 covers `review.py` only (task lines 315–318), and 16.2 (line 319) does not mention failed reviews. Task 16.2 should say that `score.py` skips and reports UNKNOWN and unparseable files, and 16.3 should check it.

### [CONCERN] Task 5 is too large for one task

Task 5 spans five source files (`agent.py`, `api_error.py`, `usage.py`, `turn_capture.py`, and the new `command_answer.py`) and six test groups in two test files. 5.1, 5.2 and 5.4 are readers that can be tested alone, and 5.3 and 5.5 depend on them. Splitting into a readers task (5.1, 5.2, 5.4 with their tests) and an agent-wiring task (5.3, 5.5, 5.6) would make each one completable on its own.

### [NOTE] Task 3.2 does not say how the agent learns it is in a command run

Tasks 5.1 and 5.3 change agent behavior "in a command run" and read `command_output_schema`. But `ClaudeSDKAgent` is built only from options, mode and `agent_kwargs` (provider.py:155–166) and never sees `AgentConfig`. Task 3.2 should name the flag or schema that goes into `agent_kwargs`.

### [NOTE] Task 12.2 does not say how `merge_recipe` learns `sends_rules`

Task 12.2 says `RecipeReviewInfo.sends_rules` "is set by `merge_recipe`". But `merge_recipe` takes only the outcome, a name and a template name, and it has no recipe to read the flag from. It needs a new argument, which the task should name.

### [NOTE] Task 16.2 does not say how to join severity to judged rows

Judged rows carry `comment`, an index into that PR's comments in file order (judge.py:24–25, 53). "The count without NOTE findings" needs each index's severity from `<label>-comments.jsonl`, read in the same order. Task 16.2 should say so.

### [NOTE] Task 13.2 gives an unnamed check

"Check that no test runs every shipped recipe in a way a command recipe cannot" names no test. `tests/benchmark/recall/test_recipe.py:147–152` does load every shipped recipe. Naming the tests would make the check completable.

### [NOTE] Some tasks are finer than they need to be

4.4 (the loader) and 4.5 (the README section) are one line each and could fold into 4.1–4.3. 1.2 (the exclusion list) could fold into 1.1. This is cosmetic.

### [NOTE] Two more files that this task adds logic to are over the size guideline

The task's guideline names `sdk/agent.py` (391 lines), `review_client.py` (940) and `parsers.py` (1,203). `cli/commands/review.py` is 1,648 lines and `pipeline/actions/review.py` is 1,150. Tasks 11.2 and 12.2 add logic to both. That logic should go in new modules, as the guideline asks for the three named files.

### [NOTE] `--max` drops `default_rules` silently under the new default

`_run_revise_loop_if_requested` runs before the rules and recipe code, and `default_rules` is read only on the non-`--max` path (review.py:1557). Under `--max`, the command reviewer therefore gets no `default_rules`. The current `haiku-line-pass` default does the same, so this is not a regression, and 18.1 accepts it. D2 says a command recipe must not drop rules silently, so the docs in 15.1 should say this.

### [PASS] Design test cases are all covered by tasks

All 22 cases map to a task. 5.5 and 8.4 cover the answer and failure cases, 1.3 the `--fix` text, 13.3 the gating and refusal cases, 7.3 PASS and the `.yaml` exclusion, 9.4 the two-reviewer and failed-stage cases, 11.3 `--rules`, and 5.5 the rate-limit event.

### [PASS] Default-change sites and the named pin tests exist

`review-model` is at `P6.yaml:14`, `code-review-model` at `P56.yaml:16` and `P456.yaml:17`, and `CODE_DIFF_REVIEW_MODEL` at `cli/commands/review.py:133`. The named pins exist at `test_builtin_pipelines.py:78–84`, `test_model_resolution.py:92–108`, `test_review_recipe.py:327` and `:339`, and `test_loader.py:50–55`.

### Run Digest

- Response length: 41757 chars
- Response is newline-free: no
- Tool calls made: 144
- Tool calls failed: 3
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 145
- Tokens — prompt / cached / cache write / completion / reasoning: 21842139 / 21429472 / 412483 / 217475 / not computed
- Duration: 908.2 s
- Cost: $1.91 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

Splitting Task 5 moved every later task up by one. The numbers here are the new ones.

- Finding 1 (wrong place for `rulesSource`): rejected. `format_review_markdown` in `persistence.py` renders what every target's `frontmatter_fields()` returns (line 690), so replacing the key there gives `rulesSource: none` for all of them. Task 13.2 now names the function and says why the places that build the targets do not change.
- Finding 2 (`sq review pr` left out): changed. The code path is shared: `sq review pr` runs `run_recipe_cli`, and `PrTarget`'s fields are rendered in the same function. The test was missing, so Task 13.3 now covers `sq review code`, `sq review pr` and a pipeline review.
- Finding 3 (rate-limit error in client mode): changed. Task 6.2 expects the plain `ProviderError` that client mode raises for every review; the mapping is not touched.
- Finding 4 (builder's working directory and credentials): changed. Task 3.3 names the inputs (`cwd`, profile, model, effort, output budget) and the credentials; Task 3.5 checks `cwd`.
- Finding 5 (duration and priced cost): changed. Task 9.1 says both attempts and all four checks run inside the turns `agent_call.py` awaits, so its `ProviderError` branch sets duration, cost and basis. `run.py` does not price anything itself.
- Finding 6 (login stream): changed. Task 4.2 also unsets `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN`, and the stream must contain the login message.
- Finding 7 (`rules_dir` config key): changed. It does not refuse: it says where a project's rules are, so those rules count as found by squadron. Said in D2 and Task 12.2, tested in Task 12.3.
- Finding 8 (`score.py` and failed reviews): changed, in `review.py`. It deletes the JSON of a failed or cut-off review, so `score.py` never reads one. Task 17.1, checked in 17.3, and D10.
- Finding 9 (Task 5 too large): changed. Split into Task 5 (the readers and `TurnCapture`) and Task 6 (the agent), each with its own tests.
- Finding 10 (how the agent knows, note): changed. The text said the agent reads the config, which it never sees. Task 6.1 now says it looks at `output_format` in its options.
- Finding 11 (`merge_recipe` and `sends_rules`, note): changed. Task 13.2 says it is a new keyword.
- Finding 12 (joining severity to judged rows, note): no change; a note adds no material.
- Finding 13 (unnamed check, note): changed. The check is removed from Task 14.2; the test runs cover it.
- Finding 14 (tasks finer than needed, note): no change; cosmetic.
- Finding 15 (two more large files, note): no change. Those two get a parameter and a condition each, not new logic.
- Finding 16 (`--max` and `default_rules`, note): no change. The loop does not read the key today either, and Task 19.1 says so.
- Finding 17 (design test cases covered, pass): no change needed.
- Finding 18 (default sites and pin tests exist, pass): no change needed.
