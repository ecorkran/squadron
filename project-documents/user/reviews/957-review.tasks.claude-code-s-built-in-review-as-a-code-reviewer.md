---
docType: review
layer: project
reviewType: tasks
slice: claude-code-s-built-in-review-as-a-code-reviewer
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 999ff971ad5b509ded96932f153e24c18dfebbd3
reviewedBlob: 11536b3fa26b57f1fcb854f1e33f7f032e06e879
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 128
injected:
  - key: input
    path: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md"
    chars: 31736
    sha256: bcd463201cd9c609cced970c98a80327ad65d938c44e1d07d43307512773e9fd
    whole: true
  - key: against
    path: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md"
    chars: 35352
    sha256: 606eee77aab37c54fba0ecf443b43c74a2bf77b6e1edff364b8ecd00a754e709
    whole: true
filesRead:
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/providers/sdk/usage.py"
  - "src/squadron/providers/sdk/api_error.py"
  - "src/squadron/providers/sdk/provider.py"
  - "src/squadron/review/turn_capture.py"
  - "src/squadron/providers/sdk/tool_names.py"
  - "src/squadron/providers/errors.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/review/models.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/git_utils.py"
  - "tests/providers/agent_config_sites.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/review/default_reviewer.py"
  - "src/squadron/data/pipelines/review.yaml"
  - "src/squadron/review/rounds/earlier.py"
  - "src/squadron/review/parsers.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/_internal/transport/subprocess_cli.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/providers/sdk/translation.py"
  - "src/squadron/tools/effective.py"
  - "tests/test_import_purity.py"
  - "tests/recipes/test_import_boundary.py"
  - "tests/pipeline/test_classification.py"
  - "tests/recipes/test_identity_pins.py"
  - "src/squadron/recipes/comb_call.py"
searches:
  - "list_files src/squadron/review/**/*.py in ."
  - "list_files src/squadron/providers/**/*.py in ."
  - "list_files src/squadron/recipes/**/*.py in ."
  - "list_files tests/providers/sdk/**/* in ."
  - "list_files tests/recipes/**/*.py in ."
  - "grep _check_cited_paths|_resolve_under|_count_lines|_MAX_LINE_CHECK_BYTES|^def |^UNVERIFIED_LOCATION|^_LOCATION|^location_|^_[A-Z_]+ *=|^[A-Z_]+ *=|^from|^import in src/squadron/review/parsers.py"
  - "grep StructuredOutput|parent_tool_use_id|structured_output|model_usage|claude_code_version|command_output_schema|unapproved_tools|output_format in src/squadron"
  - "grep class ReviewerOptions|class Recipe\\b|class Recipe\\(|tools|rules|sends_rules|allowed_tools in src/squadron/recipes/recipe.py"
  - "grep class ReviewerOptions|class |def  in src/squadron/recipes/reviewer_options.py"
  - "grep class AgentConfig|class |claude_settings|allowed_tools|permission_mode|system_prompt|setting_sources|mcp|auto_memory|memory|effort|output_budget|max_output|cwd|model:|profile in src/squadron/core/models.py"
  - "grep NON_PROSE_SDK_TYPES|def translate_sdk_message|ResultMessage|sdk_type in src/squadron"
  - "grep _KEY\\s*=|_KEY:|^[A-Z_]+_KEY in src/squadron/providers/base.py"
  - "grep ^def |^async def |^class |^from |^import |time\\.|monotonic|perf_counter|shutdown|resolve_effective_tools|TestRunCost in src/squadron/review/review_client.py"
  - "grep resolve_effective_tools in src"
  - "grep TestRunCost|patch\\(|monkeypatch|_MAX_LINE_CHECK_BYTES|squadron\\.review\\.parsers|review\\.parsers in tests/review/test_review_client.py"
  - "grep class RecipeReviewCall|def _run_reviewer|def run_recipe|dedupe_call|ProviderError|except |raise |command|def recipe_review_request|review_call|run_review_with_profile|run_review_with_profile in src/squadron/recipes"
  - "grep def recipe_hash|def _options_content|def planned_stages|template|sha256|rules_hash|def config_key|command in src/squadron/recipes"
  - "grep class StageConfig|def config_key|rules_hash|tool_use|max_output_tokens|template_hash in src/squadron/recipes/stage_config.py"
  - "grep StageConfig|rules_hash|config_key in src/squadron"
  - "grep def _explicit_step_profile|rules_content|def classify|profile in src/squadron/pipeline/classification.py"
  - "grep def _run_review_command|def _classify_or_exit|_classify_or_exit\\(|rules_dir|default_rules|no_rules|--rules|rules_content|projectRules|project_rules in src/squadron/cli"
  - "grep claude_settings|blockReadsOutside|setting_sources in src/squadron"
  - "grep def assert_reviewable_scope|class EmptyScopeError|UNCOMPUTABLE|def resolve_round|class EmptyDiffError|def changed_paths|def render_earlier_findings|DOCS_ROOT\\s*=|def render_stage_section|class RecipeReviewInfo|def merge_recipe|sends_rules|rulesSource|def format_review_markdown|def frontmatter_fields\u2026 in src"
  - "grep SHIPPED|def test_|claude-code|recipe_dirs in tests/benchmark/recall/test_recipe.py"
  - "list_files src/squadron/data/recipes/* in ."
  - "list_files {tests/tools/test_effective_tools.py,tests/providers/test_effort_inventory.py,tests/providers/agent_config_sites.py,tests/recipes/test_identity_pins.py,tests/benchmark/recall/recipe_dirs.py,src/squadron/benchmark/recall/recipe_dirs.py,tests/benchmark/recall/test_repeat_dedupe_refusal.py,tests/provid\u2026 in ."
  - "list_files .venv/lib/*/site-packages/claude_agent_sdk/_cli_version.py in /Users/manta/source/repos/manta/squadron"
  - "grep class RateLimitRejected|def is_throttle|def event_blocks in src/squadron/providers/sdk/rate_limit.py"
  - "grep SQ_LIVE_SDK|HOME|skipif|mark\\.|CLAUDE_CONFIG_DIR|ANTHROPIC_API_KEY in tests/providers/sdk/test_tool_less_live.py"
  - "grep \\\\u200b|\\\\u200B|zero-width|zero width|ZWSP in src/squadron/review/builders/code.py"
  - "grep agent_config_sites|AgentConfig|def test_|SITES|_SITE|\\.py\" in tests/tools/test_effective_tools.py"
  - "grep agent_config_sites|AgentConfig|def test_|SITES|_SITE|effort_inventory|command in tests/providers/test_effort_inventory.py"
  - "grep rules_hash|config_key|class StageConfig|StageConfig\\( in src"
  - "grep ^def |^class |_hash|tool_use in src/squadron/recipes/stage_config.py"
  - "grep check_recipe_members|resolve_review_model_ref|classify_review_model|validate_recipe_review|code_review_model|recipe_can_run in src"
  - "grep review-model|code-review-model|review_model|model:\\s*\\{|name: model|- name: model|default: in src/squadron/data/pipelines"
  - "grep --max\\b|\"--max\"|max_flag|def code_review_model in src/squadron/cli/commands/review.py"
  - "grep (location_path|location_span|location_line|UNVERIFIED_LOCATION|_check_cited_paths|_LOCATION_PATH_RE|_LOCATION_LINE_RE|_resolve_under|_count_lines|_MAX_LINE_CHECK_BYTES|_OUTSIDE_ROOT_REASON|_UNREADABLE_REASON) in src"
  - "grep (location_path|location_span|location_line|UNVERIFIED_LOCATION|_check_cited_paths|_MAX_LINE_CHECK_BYTES|_resolve_under|_count_lines|review\\.parsers) in tests"
  - "grep __cli_version__|def receive_response|ResultMessage|break|return in .venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep output_format|structured_output|StructuredOutput|json_schema in .venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep schema|extra_args|json-schema|jsonSchema in .venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep class ClaudeAgentOptions|^    [a-z_]+: .*=|extra_args|setting_sources|allowed_tools|tools: in .venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep class ClaudeAgentOptions in .venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep cmd.extend|--json|--setting|extra_args|--allowedTools|--tools|--permission-mode|--settings|--system-prompt in .venv/lib/python3.13/site-packages/claude_agent_sdk/_internal/transport/subprocess_cli.py"
  - "grep output_format|structured_output in .venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep class ModelUsage|inputTokens|outputTokens|cacheReadInputTokens|cacheCreationInputTokens|costUSD|contextWindow in .venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep DOCS_ROOT|project-documents/\\*|docs_root in src/squadron"
  - "grep model_usage|never read|modelUsage in tests/providers/sdk/test_usage.py"
  - "grep rules_content|recipe_review_request|recipe_runner|options=|project_rules|language_rules|sends_rules|_explicit_step_profile in src/squadron/pipeline/actions/review.py"
  - "grep recipe_review_request|run_recipe_review|options=|rules_content|language_rules in src/squadron/cli/commands/review_recipe.py"
  - "grep recipe_review_request\\(|run_recipe_review\\(|RecipeReviewCall\\( in src"
  - "grep _run_recipe_part|review_recipe|from squadron.pipeline.actions.review_recipe|project_rules|projectRules in src/squadron/pipeline/actions/review.py"
  - "grep categories_normalized|class ReviewCategory|class Severity|location_verified:|def to_dict in src/squadron/review/models.py"
  - "grep ReviewCategory in src/squadron/review/categories.py"
  - "grep ^## |Recipe review|Recipe reviews|command in docs/PIPELINES.md"
  - "grep ^## \\[|Unreleased in CHANGELOG.md"
  - "list_files project-documents/user/reference/review-recall-results/* in ."
  - "grep command|unknown|extra|forbid in tests/recipes/test_reviewer_options.py"
  - "grep \\bcommand\\b in tests/recipes"
  - "grep began with a severity|began with \\[|half .*summar|summaries? (began|start)|severity tag in project-documents/user/reference"
  - "grep ^#+ .*(25|26)|^## 2[56]|^### 2[56]|Claude Code|code-review in project-documents/user/reference/review-recall-results/RESULTS.md"
  - "grep warning|_logger|logger\\.|log\\.|def timed|def stage_result|def record in src/squadron/recipes/stage_run.py"
  - "grep load_benchmark_recipes\\( in src"
  - "grep ember-deepseek|sonnet-high-behavior|haiku-sol-luna in tests"
  - "grep Known recipes|known_recipe_names|shipped_recipes_dir\\(\\) in tests"
  - "grep max_lines|MAX_LINES|file.size|line count|len\\(.*splitlines|over the .* guideline|import-linter|forbidden|must not import|imports? .*recipes in tests"
  - "grep rules_content|RULES_CONTENT_KEY|options\\[|\\.options|call_options in src/squadron/recipes"
  - "grep claude_code_version in .venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,README.md,CHANGELOG.md,tests/providers/sdk/fixtures/README.md,project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md} in ."
  - "grep PermissionMode\\s*=|dontAsk|bypassPermissions in .venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep import .*StageConfig|from squadron.metrology.recall_run_models import|StageConfig,|    StageConfig$ in src/squadron/recipes/stage_config.py"
  - "grep model_usage|parent_tool_use_id|subagent in tests/providers/sdk"
  - "grep Severity\\.|CONCERN|FAIL|NOTE|location_verified|Outside the change in src/squadron/review/rounds/gating_scope.py"
sectionsInDocument: 18
sectionsCovered: 18
effort: xhigh
turns: 129
promptTokens: 12223687
cachedTokens: 11880469
cacheWriteTokens: 343100
completionTokens: 197149
durationSeconds: 765.2
costUsd: 1.315123
costBasis: provider
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: contradiction
    summary: "Task 1.1 leaves open whether a later round with no earlier findings gets the instruction"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:59"
  - id: F002
    severity: concern
    category: missing-input
    summary: "Task 3.3's builder is missing the alias capability that `resolve_effective_tools` requires"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:97-98"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Task 3.4 registers the command path in a helper that cannot reach it until Task 8"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:101"
  - id: F004
    severity: concern
    category: wiring
    summary: "`StageConfig.command` is never populated, yet Task 14.3 asserts the record carries it"
    location: "src/squadron/recipes/stage_config.py:64-85"
  - id: F005
    severity: concern
    category: coverage
    summary: "A design test case has no task test: no model, so squadron's reviewer runs with the rules"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:259"
  - id: F006
    severity: concern
    category: fidelity
    summary: "Task 4.2 lets synthetic streams stand in for recorded ones, against the design"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:118"
  - id: F007
    severity: concern
    category: fixture-fidelity
    summary: "Task 4.3's placeholders would collapse the message ids that Task 5 counts"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:120"
  - id: F008
    severity: concern
    category: boundary
    summary: "Task 7.3 does not define the boundary between `agent_call.py` and `run_review_with_profile`"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:172-175"
  - id: F009
    severity: concern
    category: size
    summary: "Task 14 is too large to finish as one unit"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:276-291"
  - id: F010
    severity: note
    category: wiring
    summary: "`RecipeReviewInfo.sends_rules` has no named caller"
    location: "src/squadron/recipes/recipe_review.py:205"
  - id: F011
    severity: note
    category: coverage
    summary: "D10 says the recipe also works with `--max`, and no task tests it"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:300"
  - id: F012
    severity: note
    category: edge-case
    summary: "D5's docs-root exclusion is conditional in the design but not in Task 1.2"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:62"
  - id: F013
    severity: note
    category: edge-case
    summary: "Task 6's per-call reset may drop the CLI version on a second attempt"
    location: "src/squadron/providers/sdk/agent.py:136-145"
  - id: F014
    severity: note
    category: edge-case
    summary: "Task 9.1's \"no result text\" check depends on a translation fallback"
    location: "src/squadron/providers/sdk/translation.py:102-103"
  - id: F015
    severity: note
    category: sequencing
    summary: "Task 2.2 imports a name that Task 7.1 moves"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:78"
  - id: F016
    severity: note
    category: coverage
    summary: "Task 12 leaves two other `resolve_review_model_ref` call sites unmentioned"
    location: "src/squadron/pipeline/loader.py:550"
  - id: F017
    severity: note
    category: granularity
    summary: "Task 2.3 is one function kept as its own sub-task"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:79"
  - id: F018
    severity: note
    category: scope
    summary: "Task 17.5 (DEVLOG) is not a design criterion"
    location: "project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md:326"
---

# Review: tasks — slice 957

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 1.1 leaves open whether a later round with no earlier findings gets the instruction

Line 59 says added text "appears only when there are earlier findings or a ruling", then says the `(none)` from `render_earlier_findings` "counts as no findings, but the instruction to report only defects in this diff's lines stays". For a later round with no earlier findings and no ruling, these two clauses disagree. Design D6 (slice lines 242–243) makes that instruction part of the later-round text. Task 1.3's "later round" case is therefore undecidable. State the rule for that case and add it to 1.3. `render_earlier_findings` returns `(none)` for an empty list (`src/squadron/review/rounds/earlier.py:131-132`).

### [CONCERN] Task 3.3's builder is missing the alias capability that `resolve_effective_tools` requires

The builder's listed inputs are cwd, profile, model, effort and output budget, and the tools "pass through `resolve_effective_tools`". That function requires `model_allows_tools: bool` and `suppressed: bool` as keyword arguments with no defaults (`src/squadron/tools/effective.py:38-43`). The builder cannot call it without the alias's `tool_use` value, and "an emptied list raises" has no meaning without it. Existing callers pass the value (`src/squadron/review/review_client.py:258-265`), and `_run_reviewer` has it as `model.allows_tools` (`src/squadron/recipes/recipe_runner.py:155`). Add `model_allows_tools` to the builder's inputs and state that `suppressed` is False.

### [CONCERN] Task 3.4 registers the command path in a helper that cannot reach it until Task 8

`tests/providers/agent_config_sites.py` drives each real one-shot path until `ClaudeSDKProvider.create_agent` is called (`capture_config`, lines 27–40). The command review's entry point, `run_command_review`, is built in Task 8, after Task 3. As written, 3.4 either registers a path that does not exist yet, or captures the bare builder, which tests less than the other registered paths. Move that registration into Task 8, or state the bare-builder approach explicitly.

### [CONCERN] `StageConfig.command` is never populated, yet Task 14.3 asserts the record carries it

Task 10.2 says `StageConfig` gains `command`. It does not say the class lives in `src/squadron/metrology/recall_run_models.py:77-106`, and nothing says `stage_config()` or `alias_stage_config()` should set it from `ReviewerOptions.command`. `stage_config()` builds `StageConfig(...)` without it today (lines 78–84). So `command` stays None for every stage, and the "the record has `command`" check in Task 14.3 (task line 281) fails. Name the file, and state that `stage_config()` takes the command from the reviewer's options.

### [CONCERN] A design test case has no task test: no model, so squadron's reviewer runs with the rules

Design line 421 lists two cases for `--rules FILE`: refused with `--model claude-code-review`, and "with no model: squadron's reviewer runs with the rules, as today." Task 12.3 tests only the refused case, and neither 12.3 nor 13.3 tests the other. Add a `sq review code --rules FILE` run without `--model` that asserts the default reviewer receives the rules, or name the existing test that already covers it.

### [CONCERN] Task 4.2 lets synthetic streams stand in for recorded ones, against the design

The fallback builds the `diff_read: false`, no-answer, top-level and login streams by editing the good one. Design line 339 requires the answer tests to use "message streams recorded from real runs", and the task itself says the design governs (task line 39). Live runs are pre-authorized, so nothing forces the fallback. A failed live capture should be a reported gap, not a substitute fixture, so the tests do not pass on edited output.

### [CONCERN] Task 4.3's placeholders would collapse the message ids that Task 5 counts

4.3 replaces message ids with placeholders. Task 5.1 counts turns as distinct message ids, and 5.4 asserts "message ids" on the good stream (line 141). A single placeholder for every message id gives one turn and fails both. Require one distinct placeholder per distinct id, and a check that the sanitized stream keeps the original count of distinct ids.

### [CONCERN] Task 7.3 does not define the boundary between `agent_call.py` and `run_review_with_profile`

7.3 moves the lifecycle and "stamping" to `agent_call.py`, but does not say what the module takes or returns, or which result fields stay. `injected_files`, `diff_injection` and `conventions_source` come from prompt building and must stay (`src/squadron/review/review_client.py:450-452`). `impose_diff_coverage` must run after the telemetry stamps: its own comment says "Must run after tool_calls_made/failed_tool_calls above" (`review_client.py:454-456`). A split that moves the coverage checks ahead of the stamps would change behaviour. Name the interface, and say the coverage imposition stays after the stamps.

### [CONCERN] Task 14 is too large to finish as one unit

Task 14 adds the recipe file and the `SHIPPED` entry, runs about eight cases across two CLI paths and the pipeline, resolves four shipped pipelines plus a user's, and builds a P6-shaped multi-round test with real git, a scripted client, a judge and a reviser. It carries one effort figure and one commit. Split it: 14a is 14.1–14.3 (recipe, `SHIPPED`, entry-point tests, commit); 14b is 14.4–14.5 (pipeline resolution and the later-round loop, commit).

### [NOTE] `RecipeReviewInfo.sends_rules` has no named caller

Task 13.2 says `merge_recipe` sets `sends_rules` "from a new keyword" but does not say who passes it. The only call is `merge_recipe(outcome, request.recipe.name, template.name, request.input_files)`. Name the change: pass `request.recipe.sends_rules`. Otherwise the default of True leaves `rulesSource` wrong for command recipes.

### [NOTE] D10 says the recipe also works with `--max`, and no task tests it

`--max` goes through `_run_revise_loop_if_requested` (`src/squadron/cli/commands/review.py:731-756`), which passes the model name on to `run_review_revise`. No task test covers it, and the success criteria do not name it. Add one case to 14.3, or drop "also with `--max`" from D10. I did not trace `run_review_revise` to confirm that it accepts a recipe.

### [NOTE] D5's docs-root exclusion is conditional in the design but not in Task 1.2

D5 (slice line 231) excludes the docs root "when it exists". Task 1.2 excludes it "when the caller says to exclude it". The existing code gates the same note on the directory (`src/squadron/review/review_client.py:83-85`). Excluding a missing path changes nothing, so this is minor; carry the condition or say it is not needed.

### [NOTE] Task 6's per-call reset may drop the CLI version on a second attempt

`handle_message` resets its state on every call, and 6.1 resets the answer reader the same way. The version comes from the `init` message, which I believe appears once per CLI session; I did not confirm that against a recording. On a second attempt on the same connection, the reader then has no version. The value survives only if `collect_turn` keeps an earlier non-None value, which 5.3's "read when stamped" implies but no test names. Add a test that a second attempt's answer still reports the version.

### [NOTE] Task 9.1's "no result text" check depends on a translation fallback

Task 9.1 (line 204) treats "no result text" as "no result message". That holds because `_translate_result` falls back to `str(msg)` when `result` is empty, so the text is never empty. Anyone who takes the text from the SDK's `result` field would get the opposite answer for an empty result. State that the check is a "result message seen" flag.

### [NOTE] Task 2.2 imports a name that Task 7.1 moves

2.2 needs `UNVERIFIED_LOCATION`, which lives in `parsers.py` until 7.1 moves it. 7.1's "every module" rule covers `answer.py`, so nothing breaks, but say which import Task 2 uses so the implementer does not guess.

### [NOTE] Task 12 leaves two other `resolve_review_model_ref` call sites unmentioned

`pipeline/loader.py:550` and `pipeline/prompt_renderer.py:252` call `resolve_review_model_ref` without a caller-rules flag. With the default of False they do not refuse, so the refusal happens at classification and at runtime, which is acceptable. Say that they stay unchanged, so no one adds the flag there.

### [NOTE] Task 2.3 is one function kept as its own sub-task

2.3 is a single hash function. It could fold into 2.2 without loss.

### [NOTE] Task 17.5 (DEVLOG) is not a design criterion

It is a project-process item rather than a design requirement. Keep it only if the project requires a DEVLOG entry per slice.

### Run Digest

- Response length: 28864 chars
- Response is newline-free: no
- Tool calls made: 128
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 129
- Tokens — prompt / cached / cache write / completion / reasoning: 12223687 / 11880469 / 343100 / 197149 / not computed
- Duration: 765.2 s
- Cost: $1.32 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18
