---
docType: review
layer: project
reviewType: slice
slice: claude-code-s-built-in-review-as-a-code-reviewer
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 999ff971ad5b509ded96932f153e24c18dfebbd3
reviewedBlob: d31faab207e36a84bc5dea77c1ec7f7b9a0ebee8
reviewedBlobCurrent: true
parentBlob: 805444271ff5fc351b6c129a3d464be3328d1c0b
parentBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 87
injected:
  - key: input
    path: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md"
    chars: 35352
    sha256: 606eee77aab37c54fba0ecf443b43c74a2bf77b6e1edff364b8ecd00a754e709
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/core/models.py"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/review/turn_capture.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/providers/errors.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/providers/sdk/provider.py"
  - "src/squadron/review/rounds/gating_scope.py"
  - "tests/review/test_template_sdk_regression.py"
  - "tests/benchmark/recall/test_recipe.py"
  - "src/squadron/review/default_reviewer.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/stage_config.py"
  - "tests/recipes/test_identity_pins.py"
  - "src/squadron/review/models.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/_cli_version.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/review/rules.py"
  - "src/squadron/review/rounds/earlier.py"
  - "src/squadron/pipeline/loop_config.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/cli/commands/review.py"
searches:
  - "list_files **/{recipes/recipe.py,recipes/recipe_runner.py,recipes/recipe_review.py,recipes/model_ref.py,recipes/recipe_record.py,recipes/stage_config.py,recipes/recipe_merge.py,review/turn_capture.py,review/parsers.py,review/review_client.py,review/default_reviewer.py,review/rounds/gating_scope.py,core/models.\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep class ReviewerOptions|class RecipeReviewCall|def _run_reviewer|def recipe_review_request|class TurnCapture|def collect_turn|def apply_gating_scope|def _check_cited_paths|class AgentConfig|class ProviderError|class ProviderTimeoutError|class ProviderAPIError|def verdict_from_findings|def render_earli\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep class ReviewerOptions|class RecipeReviewCall|def _run_reviewer|def recipe_review_request|class TurnCapture|def collect_turn|def apply_gating_scope|def _check_cited_paths|class AgentConfig|class ProviderError|class ProviderTimeoutError|class ProviderAPIError|def verdict_from_findings|def render_earli\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep _check_cited_paths|location_verified in /Users/manta/source/repos/manta/squadron"
  - "grep \\bdefault_rules\\b|\\brules_dir\\b|rules_content|allowed_tools|claude_settings|unapproved|tools_given|#69 in /Users/manta/source/repos/manta/squadron/src"
  - "grep def timed|def reviewer_call_options|def run_review_with_profile|def recipe_review_request|HARNESS_FAILURE|UNKNOWN|def stage_result|def run_verify_stages|allowed_tools|max_output_tokens|cost_usd|duration_s in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep async def run_review_with_profile|def run_review_with_profile|_run_review_with_profile|create_agent|shutdown|collect_turn|attach|cost_usd|duration_seconds|EmptyFinalTurnError|recovery|FINISH_REVIEW_PROMPT in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep parent_tool_use_id|api_error|rate_limit|RateLimit|model_usage|modelUsage|total_cost|init|subtype|is_error|StructuredOutput|structured_output|output_format|claude_code_version|cli_version|tools=|allowed_tools|permission_mode|claude_settings|setting_sources|auto_memory|num_turns|ResultMessage|Assistan\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk"
  - "grep claude_settings\\s*=|claude_settings=|CLAUDE_SETTINGS_KEY|pipeline\\.claude_settings in /Users/manta/source/repos/manta/squadron/src"
  - "grep #69|issue 69|issue #69|tools_given|\\[\\\"tools\\\"\\]|kwargs\\[.tools.\\]|options\\.tools|\\.tools ==|allowed_tools == in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\\\u200b|\\u200b|zero-width|zero width|ZWSP|ZERO_WIDTH|_ZWSP in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"tools\"\\]|\\.tools\\b|allowed_tools|unapproved in /Users/manta/source/repos/manta/squadron/tests/providers/sdk"
  - "grep apply_gating_scope\\(|apply_code_diff_scope\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep #69|issue 69|\\(69\\)|69\\) in /Users/manta/source/repos/manta/squadron"
  - "grep SHIPPED|def test_|recipe_dirs|refuse in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_recipe.py"
  - "grep gating_scope|apply_code_diff_scope|apply_gating_scope in /Users/manta/source/repos/manta/squadron/src"
  - "grep review-model|code-review-model|sonnet-high-behavior|BUILTIN_DEFAULT|DEFAULT_REVIEWER|def default_review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"--max-findings\"|max-findings|\"--no-save\"|\"--max\"|\"-v\"|\"--model\"|\"--rules-dir\"|\"--rules\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def _refuse|_refuse\\(|def resolve_recipe_models|def recipe_model|tool_use|profile|effort|def |tools in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/model_ref.py"
  - "grep def |template_hash|config_key|recipe_hash|sha256|command in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_record.py"
  - "list_files tests/**/{test_identity_pins.py,test_default_reviewer.py,test_model_resolution.py,test_builtin_pipelines.py,test_tool_less_live.py,test_command*.py} in /Users/manta/source/repos/manta/squadron"
  - "grep fields\\(|__dataclass_fields__|model_fields|config_key|StageConfig\\(|ReviewResult\\(\\)\\.model_dump|set\\(.*fields|== \\{\"|keys\\(\\) ==|sorted\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"default_rules\"|\"rules_dir\"|rules_content|diff_exclude_patterns|CONFIG_FORMATS|\\*\\.yml|\"\\*\\.toml\"|docs_root|docs root|context.forge|context_forge|CONTEXT_FORGE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep successful_tool_calls|def failed_tool_calls|class Severity|class Verdict|class VerdictSource|DERIVED|CONCERN =|NOTE =|PASS =|FAIL =|Failed stage|Recipe\\b.*section in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 2\\.1\\.357|0\\.2\\.204|claude-agent-sdk|claude_code_version|bundled in /Users/manta/source/repos/manta/squadron"
  - "grep claude_code_version|_bundled|__version__|\"version\" in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "list_files **/claude_agent_sdk*/METADATA in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "list_files *.py in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep claude_code_version|_bundled|cli_version|CLI_VERSION|2\\.1\\.3 in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "list_files _bundled/* in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep convention_root|--post|def review_pr|def review_code|slice_index|\"post\"|post_flag|--no-save in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep SQ_LIVE_SDK|skipif|mark\\.live in /Users/manta/source/repos/manta/squadron/tests/providers/sdk/test_tool_less_live.py"
  - "list_files {README.md,CHANGELOG.md,docs/COMMANDS.md,docs/PIPELINES.md,src/squadron/data/recipes/sonnet-high-behavior.yaml,src/squadron/data/pipelines/review.yaml,src/squadron/review/agent_call.py,src/squadron/review/cited_paths.py,src/squadron/providers/sdk/command_answer.py} in /Users/manta/source/repos/manta/squadron"
  - "grep model|-p |params|default in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/review.yaml"
  - "grep verifiers|refuse in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall"
  - "grep def review_code|def code_review_model|def review_pr|slice:|typer\\.Argument in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep diff_exclude_patterns|^\\s*-\\s*\"?\\*\\.|DOCS_ROOT\\s*=|docs_root in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep rules_content|allowed_tools|rules_path|rules_dir|language_rules in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep rulesSource|projectRules in /Users/manta/source/repos/manta/squadron/tests"
  - "grep archiv|\\.prev|\\.bak|superseded|replaced in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep Exit\\(code=|exit_code|UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep output_format|structured_output|dontAsk|claude_code_version|model_usage|parent_tool_use_id in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep claude_code_version|cli_version|\"init\"|subtype in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_internal/message_parser.py"
  - "grep review_client\\.(collect_turn|_collect_review|get_positive_int_config|time|resolve_cost|provider|run_review_with_profile|TurnCapture|ProviderError|EmptyFinalTurnError|budget_exhausted|describe_system_prompt|_log|impose_)|\"squadron\\.review\\.review_client\\.[A-Za-z_]+\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep get_provider\\(|ensure_provider_loaded\\(|get_profile\\(|create_agent\\(|_write_prompt_log\\(|provider = |provider\\.create_agent in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep GATING|gating|class ReviewCategory|= \" in /Users/manta/source/repos/manta/squadron/src/squadron/core/finding_categories.py"
  - "grep category in /Users/manta/source/repos/manta/squadron/src/squadron/review/rounds"
  - "grep Verdict\\.FAIL|Verdict\\.CONCERNS|exhaust|pause|max_rounds|rounds run out|out of rounds in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_rounds.py"
  - "grep \\.category\\b.*\\.location|\\.location.*\\.category|same_location|carried_from\\s*=|def .*repeat|def .*carried in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Verdict\\.FAIL|Verdict\\.CONCERNS in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files project-documents/user/architecture/900-slices*.md in /Users/manta/source/repos/manta/squadron"
  - "grep 957|claude-code|/code-review|built-in review|Claude Code's built-in|^\\|?\\s*50\\b|maintenance in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep .{0,260}(957|claude-code-s-built-in|Claude Code's built-in|\\b434\\b|\\b435\\b|\\b953\\b|\\b954\\b|\\b955\\b|\\b956\\b).{0,260} in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep 263|271|\\b289\\b|\\b139\\b|111 of|114|115 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/RESULTS.md"
  - "grep def resolve_slice|slice_branch|slice-\\{|branch.*slice|empty.*scope|nothing to review|no changes|merge-base|\\.\\.\\. in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep \"rules_dir\"|\"default_rules\"|rules_dir\\b.*ConfigKey|name=\"rules_dir\" in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep def resolve_round|earlier_findings in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
sectionsInDocument: 36
sectionsCovered: 35
sectionsNotCovered:
  - "D9 \u2014 No shipped recipe adds a second reviewer"
effort: xhigh
turns: 88
promptTokens: 6958102
cachedTokens: 6704648
cacheWriteTokens: 253368
completionTokens: 165547
durationSeconds: 657.5
costUsd: 0.835956
costBasis: provider
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: alignment
    summary: "A new reviewer backend is placed in the maintenance initiative against the architecture's feature-area rule"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:40"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F002
    severity: concern
    category: proportionality
    summary: "The design is heavier than a maintenance slice allows"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md"
  - id: F003
    severity: concern
    category: under-specification
    summary: "The rules refusal has no mechanism, and a content check would refuse ordinary projects"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:161"
  - id: F004
    severity: concern
    category: correctness
    summary: "The rate-limit case contradicts the SDK agent, and the answer rule does not cover a re-sent command"
    location: "src/squadron/providers/sdk/agent.py:294-321"
  - id: F005
    severity: concern
    category: process-handoff
    summary: "Two steps hand restore and cleanup to the operator"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:365"
  - id: F006
    severity: concern
    category: security
    summary: "`sq review pr --post` can publish a PASS steered by the PR author"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:273"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The stream recorder and the recorded streams have no owner or location"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:106"
  - id: F008
    severity: note
    category: existing-code
    summary: "The #69 pointer is wrong, and the tool vocabulary is unspecified"
    location: "src/squadron/providers/sdk/provider.py:102-108"
  - id: F009
    severity: note
    category: layering
    summary: "`ReviewNotPerformedError` is a review concept placed in the provider package"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:112"
  - id: F010
    severity: note
    category: error-handling
    summary: "Exceptions outside ProviderError on the command path abort the recipe, not the stage"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:212"
  - id: F011
    severity: note
    category: test-coverage
    summary: "Test Cases omit decided behaviours"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:401-423"
  - id: F012
    severity: note
    category: state
    summary: "\"No new state\" conflicts with the new persisted `command` field"
    location: "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md:132"
---

# Review: slice — slice 957

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A new reviewer backend is placed in the maintenance initiative against the architecture's feature-area rule

The architecture sends "New feature areas" to a feature initiative and admits only "small conveniences over existing commands, files and config" (900-arch line 33). This slice adds a reviewer backend: a new answer path in `providers/sdk`, a four-module `review/command_review/` package, a new recipe, and a separate tool-limit regime. Line 40 acknowledges the tension and keeps plan entry 50's placement. That placement is the PM's decision, so the PM should confirm it or move entry 50.

The cleaner split is Development Approach step 3 (line 448): the call-lifecycle and cited-path moves, "with no change in behavior", are refactoring that the maintenance scope covers. That part can land as its own maintenance slice, and the feature can take whichever placement the PM picks.

### [CONCERN] The design is heavier than a maintenance slice allows

900-arch line 41 asks for "lighter-weight" maintenance slices. This design has ten decisions, 19 component rows, 21 test cases, four walkthrough steps that call the SDK live (1, 3, 4, 5), and Effort 3/5 (line 46). Cuts that keep every requirement:
- Lines 84–93 restate the trial. Keep the consequences and point to RESULTS for the evidence.
- Line 233 repeats the 11-review and 268/289 figures. Point to RESULTS 25.
- Line 306 is the history of a dropped version. It belongs in the changelog.
- Lines 298–302 restate existing routes such as `--model` and `review-model`. One sentence is enough.
- Lines 429–433 and 437–440 repeat D5 through D8. Keep only the CLAUDE.md steer and the SDK-update risk.
- Line 315 offers `command_output_schema` "for any later command". Nothing else uses it, so name it for the command review.
- Walkthrough step 6 (393–399) duplicates a unit test. Step 4 (376–382) repeats the D7 matrix (265–269), which the live test already holds. Steps 1 and 5 are two live reviews of one path.

### [CONCERN] The rules refusal has no mechanism, and a content check would refuse ordinary projects

D2 (line 161) refuses caller-given rules but not rules squadron finds. D6 (lines 249–253) says project rules are neither sent nor refused. At the entry points both arrive as one `rules_content`: `recipes/recipe_review.py:82–89` carries the options into `RecipeReviewCall`. With no flag, the pipeline still resolves the project's own `rules` or `.claude/rules` directory (`review/rules.py:50–51`; `pipeline/actions/review.py:645–647`), and that content reaches the review (line 689).

The obvious implementation of line 107's "same arguments as `run_review_with_profile`" is a `rules_content is not None` check. It would refuse the command in any project with a rules directory, which contradicts D6. The refusal should key on the source. `RulesSource` (`review/rules.py:29–47`) separates flag, file and config from project, user and template, and `cli/commands/review.py:1542–1572` shows where each arrives. Add a test case: a project with its own rules directory and no rules flag runs the command, with `projectRules` empty and `rulesSource` `none`.

### [CONCERN] The rate-limit case contradicts the SDK agent, and the answer rule does not cover a re-sent command

Test case line 423 says a rejected rate-limit event during a command run is "handled as for any SDK review ... and the command is not sent again". The agent's default query mode does the opposite. `RateLimitRejected` is a `ClaudeSDKError` (`rate_limit.py:56`), so the loop at 294–321 reruns `sdk_query` with the same prompt, up to `max_rate_limit_retries`. Two effects the design does not state:
- The retry does not reset `_tool_calls_made`, `_failed_tool_calls` or `_telemetry`. Only `handle_message` resets them (agent.py:140–145). So the aborted send's calls count toward "no tool call succeeded", which line 225 limits to the attempt that answered.
- A re-sent command can produce two subagent answers in one call. Line 194 says "takes the last", and line 404 says the first refused answer is skipped. The design never says whether "last" means last valid, or what an invalid last answer does.

Fix: reword line 423 to say the agent re-sends the command and each send's spend counts. Reset the per-send counts, and define the answer rule.

### [CONCERN] Two steps hand restore and cleanup to the operator

Step 2 (line 365) says "Restore the old file with `git restore` and delete the copy", and step 5 (line 391) says "Put slice 955's review file back as in step 2". The agent can run both. The archive path is deterministic (`review/persistence.py:920–952`: `<reviews>/archive/<name>`, with a stamped generation when one exists). Write the commands: `git restore -- <review file>`, remove the archived copy this run wrote, then `git status --short`.

Separately, step 1 reviews slice 955, which is complete. I could not verify that `sq review code 955` finds a diff for a merged slice. The design should confirm that or use a slice that has one.

### [CONCERN] `sq review pr --post` can publish a PASS steered by the PR author

D10 (line 300) names `sq review pr --model claude-code-review` as a supported route. Line 273 and the risk at line 432 accept that the command reads the PR's own CLAUDE.md. The code confirms it: the reviewer runs in the scratch worktree of the PR head (`cli/commands/review_pr.py:460–478`, `519–529`), and `--post` publishes the saved review (`review_pr.py:276`). The only mitigation is documentation (lines 438, 440). A PR whose CLAUDE.md says to report nothing can get a PASS posted.

The posting exclusion at line 60 is not breached, since the design adds no posting. The recipe does make posting a PASS reachable. Fix: add a D2 refusal for `sq review pr` with a command reviewer, with its reason, and a test case for it. If the PM accepts the risk instead, D7 should say so and name the `--post` case.

### [CONCERN] The stream recorder and the recorded streams have no owner or location

Line 106 says the config builder is "used by the review, the stream recorder and the live test". No row, module or path for a recorder exists in Component Structure, and Development Approach step 1 (line 446) says only "Record the message streams". The answer tests (line 339) need recorded streams. The version guard (line 286) compares the SDK's bundled version with "the one the recorded message streams came from". The design does not say where streams are stored, in what format, which tool writes them, or where the recorded version lives.

The bundled version is readable as `claude_agent_sdk._cli_version.__cli_version__` (2.1.357), so the guard is feasible, but the design should name that source. Add a component row for the recorder and the fixture path.

### [NOTE] The #69 pointer is wrong, and the tool vocabulary is unspecified

Line 259 says the two tool lists "stay equal, as #69 requires; the comment there says so". The comment says `tools` and `allowed_tools` answer different questions and are both set on purpose. It does not require equality. Equality is pinned by `tests/review/test_template_sdk_regression.py:101–116` for the `code` template, where unapproved tools are empty.

Line 258 also writes the tools in Claude names (Read, Grep, Glob, Bash). `AgentConfig.allowed_tools` takes canonical names and translates them once (`provider.py:99–101`), and an unmapped name raises. Say that `unapproved_tools` goes through the same translation, and give the canonical names (`read_file`, `list_files`, `grep`, `bash`; see `test_template_sdk_regression.py:89` and `tests/providers/sdk/test_provider.py:65, 81`).

### [NOTE] `ReviewNotPerformedError` is a review concept placed in the provider package

Only review code raises it (`run_command_review`, line 205). `ContextCeilingError` (`providers/errors.py:84–90`) is precedent for a failure kind kept in providers, so this is a choice rather than a violation. Either move it to `review/command_review/`, where it is still a `ProviderError` subclass and `_run_reviewer` catches it (`recipes/recipe_runner.py:160–168`), or say why providers owns it.

### [NOTE] Exceptions outside ProviderError on the command path abort the recipe, not the stage

`_run_reviewer` turns only `ProviderError` into a failed stage (`recipes/recipe_runner.py:160–168`). Anything else raised on the command path, such as answer mapping or cited-path reads, escapes `run_recipe`. The recipe review then writes an aborted record and re-raises (`recipes/recipe_review.py:10–11`). D4 lists the I/O failures but not these. State whether such errors are bugs that propagate, or are wrapped as `ReviewNotPerformedError`.

### [NOTE] Test Cases omit decided behaviours

Decided but absent: connection drop and invalid JSON (line 222), the benchmark refusal (line 162), and the `default_rules` refusal (line 161). The rules-discovery case belongs with the rules finding above, where it is a concern. The others are notes.

### [NOTE] "No new state" conflicts with the new persisted `command` field

Line 132 says "No new state", then says the recipe record's stage config gains `command`. That is one new persisted field, written only when set. Say so.

### Run Digest

- Response length: 28471 chars
- Response is newline-free: no
- Tool calls made: 87
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 88
- Tokens — prompt / cached / cache write / completion / reasoning: 6958102 / 6704648 / 253368 / 165547 / not computed
- Duration: 657.5 s
- Cost: $0.84 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 12
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 12
- Finding-shaped matches — surviving validation: 12
