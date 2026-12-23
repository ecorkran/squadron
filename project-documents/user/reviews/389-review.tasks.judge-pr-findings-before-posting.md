---
docType: review
layer: project
reviewType: tasks
slice: judge-pr-findings-before-posting
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261223
dateUpdated: 20261223
reviewedSha: 412e9f846a23bac65e5e55aac22539aceff7b9fa
reviewedBlob: 7542a34f41c56c0cf1e0e4bfa533db3112f4b1f2
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md"
    chars: 32071
    sha256: 1ad241fd42bf4fb71732e7ac5528302a9bd2742fba8bf0cb3029b1d1530198c7
    whole: true
  - key: against
    path: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
    chars: 38102
    sha256: 4fdc7280f875961b13b543b503ab10c702ea5136f804de7f5c0149a849a937a5
    whole: true
filesRead:
  - "src/squadron/review/postable_review.py"
  - "src/squadron/review/saved_pr_review.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/models.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "project-documents/user/reference/review-recall-results/20261222-models56/judge.sh"
  - "project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/out/squadron-175-lp-new-1.json"
  - "tests/cli/test_command_surface.py"
  - "tests/cli/test_review_pr_worktree.py"
  - "tests/cli/conftest.py"
  - "src/squadron/models/aliases.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/core/file_write.py"
  - "tests/codehost/test_import_boundaries.py"
  - "tests/cli/test_review_pr_from.py"
  - "tests/cli/test_command_gate_text.py"
  - "tests/cli/test_install_commands.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/review/run_cost.py"
  - "src/squadron/cli/commands/review.py"
  - "project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "src/squadron/data/models.toml"
  - "CHANGELOG.md"
  - "tests/recipes/support.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/cli/commands/benchmark_run.py"
  - "src/squadron/review/coverage.py"
  - "src/squadron/review/section_coverage.py"
  - "src/squadron/config/keys.py"
  - "tests/recipes/conftest.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e14.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e13.py"
  - "project-documents/user/reference/review-recall-results/20261222-models56/README.md"
  - "src/squadron/providers/errors.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/out/amoeba-122-lp-new-1.json"
  - "commands/sq/review.md"
  - "src/squadron/benchmark/recall/scoring_select.py"
searches:
  - "list_files **/{postable_review,saved_pr_review,model_ref,recipe_outcome,comb_call,stage_config,review_pr,review_pr_from,review_recipe,coverage,models,keys,file_write,pr_judge,refusal}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{test_review_pr_worktree,test_review_pr_persistence,test_saved_pr_review,test_model_ref,test_recipe_outcome,test_review_pr_from,test_command_surface,test_import_boundaries,test_rich_escape_guard}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep class CliPersist|def run\\(|def paths|_paths|_outcome|self\\._ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep PostableReview\\(|_refuse\\b|_refuse_unusable_profile|_refuse_verifiers|from squadron.cli.commands.review_pr_from import|review_pr_from\\._refuse in /Users/manta/source/repos/manta/squadron"
  - "grep def recall_findings|def _recall_finding|SCORED_SEVERITIES|COVERAGE_CATEGORY\\s*=|def map_historical_category|def merged_verdict|def verdict_from_severities|class StructuredFinding|class ReviewResult|def to_dict|def level|class Level|class Severity\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep recipe: |complete|json_fields|def save_review_result|class RecipeOutcome|class .*Recipe.*: in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep class RunCost|def from_error|def format_usd|class ProviderError|class DecisionParse|def parse_decisions|class CombDecision|def call_comb|class ReviewCall|ReviewCall =|class StageModel|def builtin_template|def stage_model|COMB_TEMPLATE_NAME\\s*=|def finding_id_at|def map_historical_category|def archiv\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _resolve_save_outcome|def _exit_on|def _run_review_command|persist\\.|CliPersist|paths in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "list_files * in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files {judge.sh,judge_sdk_proxy.py,convert.py,comb.py,e13.py,e14.py,e16.py,run_review.sh,cases.json,ANSWERS.yaml,RESULTS.md,README.md} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "list_files {commands/sq/review.md,commands/agents/sq-review/SKILL.md,docs/COMMANDS.md,README.md,CHANGELOG.md,DEVLOG.md} in /Users/manta/source/repos/manta/squadron"
  - "list_files out/*-lp-new-*.json in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files {comb,harness-results}/**/* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep judged|lpnew|ENTRY|convert\\.py|\\$\\{?ENTRY|for .* in|claude-sonnet-5-5|judge_sdk_proxy|OUT|harness-results in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261222-models56/judge.sh"
  - "grep comb|kept|argv|sys\\.argv|harness-results|def main|decisions in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "grep kept|decisions|def main|argv|outdir|\"comb\"|comb/|\\.part|json\\.dump|findings in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "list_files **/harness-results in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep \"(structured_findings|reviewed_sha|complete|pr|summary|description|findings|outside_change)\": in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out/squadron-175-lp-new-1.json"
  - "grep ^\\s*\"(structured_findings|reviewed_sha|complete|pr|outside_change|findings|verdict|model)\": in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out/squadron-175-lp-new-1.json"
  - "list_files **/{helpers,pr_judge_support,pr_worktree_support}.py in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class _HybridRunner|def _run_git|def _rev_parse|def _ok\\b|def _patch_host_with_hybrid_runner|def real_checkout|def pr_review_repo|class ScriptedReviewCall|def decisions_text|def provider_error|def _provider_error|def _error|def pr_review_repo|def make_.*error|ProviderError\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files {tests/cli/conftest.py,tests/cli/pr_*.py,tests/recipes/support.py,tests/recipes/conftest.py,tests/config/*.py,tests/load/test_worktree_concurrency.py} in /Users/manta/source/repos/manta/squadron"
  - "grep CONFIG_KEYS|len\\(|benchmark\\.judge_model|def test_|expected|== \\{|sorted\\( in /Users/manta/source/repos/manta/squadron/tests/config/test_keys.py"
  - "grep caplog|logger|record\\.name|getLogger|_refuse|refuse in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_from.py"
  - "grep def conventions_injected|def hosts_file|def cli_runner|def patch_config_paths|def patched_host|def pr_review_repo|def real_checkout|def _mock_sdk_agent|def save_review_result|def review_result|def project_config in /Users/manta/source/repos/manta/squadron/tests"
  - "grep BENCHMARK_JUDGE_MODEL_KEY|REVIEW_RECIPE_STAGE_SLOW_KEY|class ConfigKey|DOCUMENT_MAX_LINES_KEY|def _key|CONFIG_KEYS\\s*[:=] in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep json_fields|reviewed_sha|set\\(.*keys\\(\\)\\)|\\.keys\\(\\)\\s*==|== set\\(|sorted\\(.*keys|\\\"structured_findings\\\"\\]|assert set\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep COMMANDS\\.md|CHANGELOG|README\\.md|SKILL\\.md|sq-review|Review keys|config keys|CONFIG_KEYS\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Do not re-run|Subcommand: pr|--from|--drop|--post in /Users/manta/source/repos/manta/squadron/commands"
  - "grep def run_cost|def _exit_on|def _resolve_save_outcome|class SaveOutcome|SaveOutcome =|UNKNOWN|typer\\.Exit\\(code=1\\)|def _run_review_command in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "list_files **/{harness-results,results} in /Users/manta/.config/squadron/martian-20261122"
  - "grep \"sandbox\"|\"name\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "grep _Posted|hidden|Threads:|total_findings|def post_review in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep Posted |_Posted|of \\{total|findings\\._|total_findings in /Users/manta/source/repos/manta/squadron/src"
  - "grep harness-results in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "list_files * in /Users/manta/.config/squadron"
  - "list_files harness-results/**/* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep ^other_models|sol-r|^meta:|updated:|GPT-6\\.1|gpt-6\\.2-sol in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "grep ^## |^### |^- \\*\\*|^\\d{8}|^Date|^\\*\\*Date|20261223|^## 2026 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep sol-r in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^## |^### |Review keys|pr_judge|benchmark\\.judge_model|review\\.call_timeout_s|review\\.max_file_size_bytes in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep ^## \\[Unreleased\\]|^### Added|^## \\[0\\.26\\.1\\]|^## \\[ in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep StructuredFinding\\(|uncategorized|UNCATEGORIZED|def map_historical_category|return NormalizedCategory\\(|class NormalizedCategory in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep line_count|MAX_LINES|max_lines|300 lines|_LINE_LIMIT|source_size|review_pr\\.py|review_pr_from\\.py|review_pr_from\\._|cli\\.commands\\.review_pr\\.(ScratchWorktree|persist|CliPersist|_exit_on) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def |monkeypatch|patch|aliases|get_all_aliases|models\\.toml|profile in /Users/manta/source/repos/manta/squadron/tests/recipes/conftest.py"
  - "grep --no-tools|fix_hint= in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/worktree.py"
  - "grep diff --name-only|base_local|changed|def main|sys\\.argv|OPENROUTER|cases\\.json in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "grep OPENROUTER|source|\\.env|export in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "grep missing|error|title|argv in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/e14.py"
  - "grep class FakeProcessRunner|class ProcessTimedOutError|raise ProcessTimedOutError|ProcessTimedOutError in /Users/manta/source/repos/manta/squadron"
  - "grep FakeProcessRunner in /Users/manta/source/repos/manta/squadron/tests"
  - "grep cli_runner|CliRunner|invoke\\(|save_review_result\\(|def test_ in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_persistence.py"
  - "grep glob\\([\"'](\\*\\.json|\\*|\\*\\.md)[\"']\\)|glob\\([\"']\\*-review\\.|\\*-review\\.\\*|rglob\\([\"']\\*\\.json|-review\\.\\*|\"-review\\.\"|'-review\\.' in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep -judge\\.|\"-judge\"|'-judge'|judge\\.\\{|-judge\\{ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^#{1,4} .*([Pp]ull request|PR)|^#{1,4} .*[Ss]ub|sq review pr in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep post_saved_review|check_from_options|persist\\.run|_exit_on|apply_judgement|judge in /Users/manta/source/repos/manta/squadron/tests"
  - "grep post_saved_review|check_from_options|review_pr\\.persist|_exit_on\\b in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep def (_refuse_verifiers|_refuse_unusable_profile|_refuse|recall_findings|drop_findings|archive_existing_review|write_new_file|builtin_template|stage_model|resolve_model_alias|format_usd|verdict_from_severities|merged_verdict|parse_decisions|call_comb|run_review_with_profile)\\b|class (ScratchWorktree|\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep COMB_TEMPLATE_NAME|COVERAGE_CATEGORY|SCORED_SEVERITIES|REVIEW_PR_JUDGE|benchmark\\.judge_model|JUDGE_MODEL in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{review_pr*.py,pr_judge*.py,refusal.py,postable_review.py,saved_pr_review.py,recipe_outcome.py,model_ref.py,stage_config.py,comb_call.py,review_recipe.py,coverage.py,file_write.py,keys.py} in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (_run_review_command|_exit_on|_resolve_save_outcome)|class SaveOutcome|UNKNOWN|Exit\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep SCORED_SEVERITIES|COVERAGE_CATEGORY|class StructuredFinding|class ReviewResult|class ReviewFinding|def level|def to_dict|complete|structured_findings|uncategorized|map_historical_category|class Severity|class Verdict|recipe: in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep impose_section_coverage|section_coverage\\(|def impose_|impose_diff_coverage\\(|impose_output_coverage\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep run_review_with_profile|setting_sources_override|convention_root in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep require_coverage|require-coverage in /Users/manta/source/repos/manta/squadron"
  - "grep def (model_allows_tools|require_known_model|resolve_model_alias|model_effort|model_max_output_tokens|get_all_aliases)|class UnknownModelAliasError|raise UnknownModelAliasError|tool_use|def _alias_entry|def get_alias in /Users/manta/source/repos/manta/squadron/src/squadron/models/aliases.py"
  - "grep json_fields|as_json|def save_review_result|def _json_payload|to_dict\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep PostableReview\\(|PostableReview\\b.*\\( in /Users/manta/source/repos/manta/squadron"
  - "grep def real_checkout|def _HybridRunner|class _HybridRunner|def _run_git|def _rev_parse|def _ok\\b|def _patch_host_with_hybrid_runner|def _payload|def _pr_payload|def _review_payload|def _.*payload|real_checkout in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def (ScriptedReviewCall|decisions_text|provider_error|.*ProviderError.*)|class ScriptedReviewCall|def .*error.*\\( in /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "list_files {commands/sq/review.md,commands/agents/sq-review/SKILL.md,tests/cli/test_command_surface.py,tests/codehost/test_import_boundaries.py,tests/cli/conftest.py,tests/recipes/conftest.py,tests/recipes/support.py,tests/review/test_saved_pr_review.py,tests/cli/test_review_pr_persistence.py,tests/recipes/tes\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep len\\(CONFIG_KEYS\\)|len\\(keys|CONFIG_KEYS\\)\\s*==|set\\(CONFIG_KEYS|CONFIG_KEYS\\b.*==|== len\\(|keys\\(\\)\\s*== in /Users/manta/source/repos/manta/squadron/tests"
  - "grep CONFIG_KEYS|benchmark\\.judge_model|judge_model in /Users/manta/source/repos/manta/squadron/tests"
  - "grep judge_model|JUDGE_MODEL|class ConfigKey|CONFIG_KEYS\\s*[:=]|def _str_key|ConfigKeyType|STRING in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep ^def |^    def  in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "list_files project-documents/user/reference/review-recall-results/{20261122-martian,20261222-models56}/* in /Users/manta/source/repos/manta/squadron"
  - "grep sol-r|gpt-6\\.2-sol|gpt-6\\.1-sol in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"name\": in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "list_files out/*-lp-new-1.json in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep lp-new|haiku-line-pass|kept|sandbox|head in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "grep harness-results|claude-sonnet-5-5|sonnet-5-5 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep harness-results|three result|result files in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep sol-r|other_models|GPT-6\\.1|gpt-6\\.1|updated: in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "list_files harness-results/** in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep class (RateLimitError|ProviderTimeoutError|ProviderError|ProcessTimedOutError|WorktreeError|CodeHostError)\\b|fix_hint|raise ProcessTimedOutError|ProcessTimedOutError|def __enter__|def __init__ in /Users/manta/source/repos/manta/squadron/src"
  - "grep class RateLimitError|RateLimitError\\b.*import|import.*RateLimitError|def map_historical_category|uncategorized in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RateLimitError|APITimeoutError|except openai|from openai import in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep pr_review_repo|def cli_runner|def _pr_review|^def |^@pytest.fixture in /Users/manta/source/repos/manta/squadron/tests/cli/conftest.py"
  - "grep pr_review_repo in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _refuse|review_pr_from|caplog\\.records|\\.name ==|logger|set\\(payload|keys\\(\\)|== \\{\\\"|sorted\\(payload|json_fields|== PostableReview|PostableReview\\(|== set\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep structured_findings|\\\"verdict\\\"\\]|keys\\(\\)|set\\(data|set\\(json|== sorted|expected_keys|JSON_KEYS|KEYS in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_persistence.py"
  - "grep Subcommand|re-run|retry|--from|--drop|--inline|--post|--json|--no-save in /Users/manta/source/repos/manta/squadron/commands/sq/review.md"
  - "grep Subcommand|re-run|retry|--from|--drop|--inline|--post|--json|--no-save|^# |^##  in /Users/manta/source/repos/manta/squadron/commands/agents/sq-review/SKILL.md"
  - "grep sq-review|SKILL\\.md|agents/sq-review in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^## |Unreleased|### Added|pull request|Pull request|pull requests in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep ^#+ |review\\.pr_judge|benchmark\\.judge_model|review\\.call_timeout_s|sq review pr|## Review keys|Review keys in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep def test_|assert |REVIEW|_LONG|max|len\\( in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_gate_text.py"
  - "grep Pass `--inline`|Pass `--post`|--drop IDS|only when the operator typed in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"structured_findings\"|\"description\"|\"location\"|\"file_ref\"|\"pr\"|\"reviewed_sha\"|\"complete\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out/amoeba-122-lp-new-1.json"
  - "grep file_ref\\s*=|file_ref= in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep \"structured_findings\"|\"reviewed_sha\"|\"pr\":|\"complete\":|\"summary\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/out/amoeba-122-lp-new-1.json"
  - "grep \"\"\"|class |def test_|assert_called|call_args|persist in /Users/manta/source/repos/manta/squadron/tests/recipes/test_recipe_outcome.py"
  - "grep rglob\\(|glob\\(\"\\*\\.py\"\\)|MAX_LINES|max_lines|300 lines|line_count|splitlines\\(\\)\\) >|len\\(.*splitlines\\(\\)\\)\\s*<= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep set\\(data\\)|set\\(payload\\)|set\\(parsed\\)|data\\.keys\\(\\)|payload\\.keys\\(\\)|== set\\(|sorted\\(data|sorted\\(payload|keys\\(\\)\\)\\s*== in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _exit_on|persist\\.|CliPersist|save_review_result.*assert|assert_called_once_with\\(.*json_fields in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep glob\\(\\s*[\"'](\\*\\.json|\\*\\*/\\*\\.json|\\*|\\*\\.md|\\*\\.\\w+)[\"']|rglob\\(\\s*[\"']\\*\\.json|glob\\(\"\\*-review|-gate\\.|\"-gate\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep def read_record_dict|\\\"complete\\\"|'complete'|complete\\\": in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _refuse_unusable_profile|_refuse_verifiers|from squadron\\.recipes\\.model_ref import|model_ref\\._refuse in /Users/manta/source/repos/manta/squadron"
  - "grep has no provider profile|needs .* which is unset or empty|has tool_use = false|could not read the code|verifier ' in /Users/manta/source/repos/manta/squadron/tests"
  - "grep scoring_select|SCORING_SELECT|StageCall\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep COMMANDS\\.md|CHANGELOG|README\\.md|Unreleased in /Users/manta/source/repos/manta/squadron/tests"
turns: 206
promptTokens: 17792326
cachedTokens: 17145153
cacheWriteTokens: 646981
completionTokens: 358858
durationSeconds: 1442.4
costUsd: 2.135861
runId: run-20261223-p5-3f4c8d9e
squadronVersion: 0.26.1
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Commit markers follow almost every task, and several tasks are too small to commit alone"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:110"
  - id: F002
    severity: concern
    category: coverage
    summary: "No task tests `--dry-run --judge` on a new review"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:384"
  - id: F003
    severity: concern
    category: sizing
    summary: "Task 15 bundles four different jobs under one marker and is too large for one unit"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:429"
  - id: F004
    severity: concern
    category: coverage
    summary: "Tools-path worktree removal after a provider error or an unparseable answer is not tested"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:387"
  - id: F005
    severity: concern
    category: duplication
    summary: "Task 6.1 writes helpers the codebase already has"
    location: "src/squadron/recipes/kept_findings.py:42"
  - id: F006
    severity: concern
    category: requirements-gap
    summary: "`run_judge` never passes the changed-file list, and no test checks it"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:276"
  - id: F007
    severity: concern
    category: requirements-gap
    summary: "The printed retry command is refused as written"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:305"
  - id: F008
    severity: concern
    category: requirements-gap
    summary: "A kept command-file sentence contradicts the markdown retry rule"
    location: "commands/sq/review.md:281"
  - id: F009
    severity: concern
    category: test-spec
    summary: "The \"no review post\" test line contradicts the design"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:359"
  - id: F010
    severity: note
    category: ambiguity
    summary: "Task 15.2 does not say how the `@COMB` suffix is split"
    location: "project-documents/user/reference/review-recall-results/20261222-models56/judge.sh:13"
  - id: F011
    severity: note
    category: existing-code
    summary: "Task 1's move list omits the `GITHUB` constant that `real_checkout` uses"
    location: "tests/cli/test_review_pr_worktree.py:32"
  - id: F012
    severity: note
    category: ambiguity
    summary: "Task 5.1 does not say how `_recall_finding` takes a `StructuredFinding`"
    location: "src/squadron/recipes/recipe_outcome.py:217"
  - id: F013
    severity: note
    category: lint
    summary: "Task 8.1 leaves unused imports that fail `ruff check`"
    location: "src/squadron/cli/commands/review_pr_from.py:15"
  - id: F014
    severity: note
    category: ordering
    summary: "Task 9.1 says \"the table's order\", but Task 3 checks tool use before the profile"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:250"
  - id: F015
    severity: note
    category: hazard
    summary: "Task 10.1's argument list does not match the `ScratchWorktree` signature"
    location: "src/squadron/codehost/worktree.py:248"
  - id: F016
    severity: note
    category: test-infra
    summary: "The alias fixture that Tasks 9.2 and 12.2 imitate is not visible from `tests/cli`"
    location: "tests/recipes/conftest.py:22"
  - id: F017
    severity: note
    category: ambiguity
    summary: "Task 16.2 does not name the `ANSWERS.yaml` path"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:462"
  - id: F018
    severity: note
    category: docs
    summary: "Task 17 says to add to `### Added` under `[Unreleased]`, which has no such heading"
    location: "CHANGELOG.md:16"
  - id: F019
    severity: note
    category: coverage
    summary: "Design D2's \"cannot judge a saved review\" sentence has no task"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:196"
  - id: F020
    severity: note
    category: sizing
    summary: "Task 12 is large for one effort-3 task"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:328"
  - id: F021
    severity: pass
    category: existing-tests
    summary: "No existing test the plan leaves out is broken by its changes"
    location: "tests/cli/test_command_surface.py:92"
  - id: F022
    severity: pass
    category: sequencing
    summary: "Calling `persist.run` twice is safe"
    location: "src/squadron/cli/commands/review_recipe.py:55"
  - id: F023
    severity: pass
    category: harness
    summary: "The benchmark inputs match Tasks 14–16"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/out/squadron-175-lp-new-1.json:98"
  - id: F024
    severity: pass
    category: consistency
    summary: "The verdict and exit rules match the code the plan extends"
    location: "src/squadron/cli/commands/review.py:490"
  - id: F025
    severity: pass
    category: process
    summary: "No hand-off to the Project Manager, and no push or merge of the slice or target branch"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:494"
  - id: F026
    severity: note
    category: duplication
    summary: "`complete` logic is already written in `gating_scope.py`"
    location: "src/squadron/review/rounds/gating_scope.py:131"
  - id: F027
    severity: note
    category: duplication
    summary: "The cost helper repeats `RunCost._cost`"
    location: "src/squadron/review/run_cost.py:129"
  - id: F028
    severity: note
    category: error-messages
    summary: "An unknown-alias typo reads as \"no provider profile\""
    location: "src/squadron/recipes/model_ref.py:162"
  - id: F029
    severity: note
    category: test-support
    summary: "The alias fixture in `tests/recipes` is not visible to `tests/cli`"
    location: "tests/recipes/conftest.py:21"
  - id: F030
    severity: note
    category: proportionality
    summary: "The conditional split of the record model cannot trigger"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:222"
  - id: F031
    severity: note
    category: sequencing
    summary: "Tasks 12 and 13 share a commit, and the StageModel source is unnamed"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:330"
  - id: F032
    severity: note
    category: test-coverage
    summary: "The \"nothing to judge\" branch has no test"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:308"
  - id: F033
    severity: note
    category: clarity
    summary: "Task 19.3 says to copy files without naming a destination"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:507"
  - id: F034
    severity: note
    category: test-spec
    summary: "Task 5.2's equality test needs `location` set in its fixture"
    location: "src/squadron/recipes/recipe_outcome.py:217-228"
  - id: F035
    severity: note
    category: coverage
    summary: "\"A recipe with combs or verifiers cannot judge a saved review\" has no task"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:196"
  - id: F036
    severity: note
    category: code-structure
    summary: "`review_pr` is already about 285 lines"
    location: "src/squadron/cli/commands/review_pr.py:224-509"
  - id: F037
    severity: note
    category: proportionality
    summary: "Task 12.3 repeats cases that 10.2, 11.2 and 6.2 already cover"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:354"
  - id: F038
    severity: note
    category: behavior
    summary: "Task 8 changes the logger name of the refusal record"
    location: "src/squadron/cli/commands/review_pr_from.py:43-47"
  - id: F039
    severity: note
    category: test-spec
    summary: "Task 14.2's \"cost is not zero\" fails when the provider reports no cost"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:424"
  - id: F040
    severity: pass
    category: coverage
    summary: "Every design test case and success criterion has a task"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:623"
  - id: F041
    severity: pass
    category: existing-code
    summary: "The Facts section matches the code"
    location: "project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:58"
  - id: F042
    severity: pass
    category: existing-tests
    summary: "Pinned texts survive the planned refactors"
    location: "tests/recipes/test_model_ref.py:250"
---

# Review: tasks — slice 389

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $1.1093 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $1.0256 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 11 → 9 findings | $0.0009 |

## Findings

### [CONCERN] Commit markers follow almost every task, and several tasks are too small to commit alone

Seventeen `**Commit**:` markers sit at lines 110, 131, 147, 159, 174, 213, 232, 244, 263, 287, 326, 402, 427, 453, 467, 480 and 516, for 18 tasks. Only Tasks 12 and 18 have none. The commit rule is markers at working, tested points, not after every task. Task 7's record model has no caller until Task 11, and Task 8's `refuse` helper has its first caller in Task 9. Tasks 3, 4 and 5 are effort-1 units that do not stand alone. Suggested grouping: 3+4+5 in one commit, 7 into 11, 8 into 9, and 16 into 17. That gives about 11 commits, each still tested.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Commit markers sit after nearly every task" (project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:110)

Seventeen of 19 tasks end with a `**Commit**:` marker (lines 110, 131, 147, 159, 174, 213, 232, 244, 263, 287, 326, 402, 427, 453, 467, 480, 516). Only Task 12 (folded into 13) and Task 18 have none. That is the after-every-task pattern. Several markers follow effort-1 tasks (3, 4, 5, 8) that are not tested points on their own. Put markers at working points instead: after 5, after 7, after 11, after 13, after 16, and after 17. The markers at lines 427 and 453 are typed `test:` but commit a harness script and result files under `project-documents/`; use `docs:`.

### [CONCERN] No task tests `--dry-run --judge` on a new review

The design criterion at `project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:522-524` covers `--dry-run --judge` in general: zero host writes, no record file, verdict lines on stderr, and stdout equal to 387's dry run after the same drops. Task 12.3 (line 362) tests it only with `--from`. The bullets of Task 13.2 (lines 386–400) have no dry-run case. A new review's dry run still saves the review (`_persist` ignores `dry_run`) and runs the judge before `apply_judgement(dry_run=True)`. Add a 13.2 bullet for that path.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "New-review `--dry-run --judge` has no test" (project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md:384)

The design's success criterion (slice design lines 522-524) says `--dry-run --judge` makes zero host writes, writes no record, prints the verdict lines to stderr, and matches 387's dry run with the same ids dropped. Task 12.3 tests this only on the `--from` path. Task 13.2 has no dry-run case, and 13.1 does not name `dry_run` for `apply_judgement`. An implementation that omits it writes a record during a dry run, and no test fails. Add the case to 13.2 and name the argument in 13.1. (`post_review` already receives `dry_run` in `review_pr.py:503`.)

### [CONCERN] Task 15 bundles four different jobs under one marker and is too large for one unit

Task 15 runs 100 live judge calls (15.1), edits a script in another benchmark folder and scores four harness entries (15.2), and writes a new analysis script `e16.py` whose counts must reconcile with the files (15.3). Only 15.2 has an effort figure. Nothing in 15.3 is verified before the commit at line 453. Split it into judge and score (15.1 and 15.2), and the `e16.py` analysis with its reconciliation check (15.3), each with its own verification.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Tools-path worktree removal after a provider error or an unparseable answer is not tested

The design criterion (slice lines 519–521) says the worktree the judge used is removed after success, after a provider error and after an unparseable answer. Task 13.2 line 387 says only "the worktree is gone after". Lines 394–395 cover a `RuntimeError` only. Task 10.2 line 283 checks only that `run_judge` does not remove a worktree it was given. On the tools path, removal is done by the `ExitStack` in `review_pr.py:475-482`, and no task asserts it after a provider error or an unparseable answer. Name those outcomes in 13.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 6.1 writes helpers the codebase already has

`comb_input` (line 42) already selects the findings that start a comb chain: CONCERN and FAIL, through `SCORED_SEVERITIES`. `decisions_by_finding` (line 72) already maps a comb's `F1..Fn` decisions back to finding ids. Task 6.1 asks for `judged_findings` and the positional map as new code (lines 179 and 189–190). The cost text exists too: `RunCost._cost()` (`src/squadron/review/run_cost.py:129`) and `COST_NOT_REPORTED` (line 32) already produce "not reported" and the `format_usd` text. Task 6.1 line 185 asks for a new helper with the same strings. The project rules forbid duplicate logic. Reuse these, adding only the coverage exclusion, or say why the new code is needed.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `run_judge` never passes the changed-file list, and no test checks it

Task 10.1 says to run `judge_review` with `asyncio.run` but never says to pass `fetched.changed_paths` as `changed_paths`. The design's API contract says `run_judge` passes it (slice design lines 470-471). Neither 10.1 nor 10.2 asserts it: 10.2 checks `convention_root`, `setting_sources_override`, the `cwd` and the worktree's lifetime. An implementer who passes `[]` gets a comb with an empty `changed_files`, which breaks D2's "code the change did not touch" criterion, and no test fails. Add the argument to 10.1 and assert the changed paths in the call's inputs in 10.2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The printed retry command is refused as written

`judge_failure` names the retry as `--from FILE --judge`. The same form is in 12.1 (lines 344-345) and in D6. `check_from_options` refuses `--from` without `--post` (src/squadron/cli/commands/review_pr_from.py:63-64), so a user who runs the hint gets a refusal. The hint also has no PR target: with none, `resolve_and_fetch_pull_request` uses the current branch's PR, and only the file-key check stops a mismatch. The hint should be the full command, `sq review pr <n> --post --from FILE --judge`, with `--inline` when the original used it. Have 11.2 assert that the message contains `--post`, the file name and `--judge`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A kept command-file sentence contradicts the markdown retry rule

Task 12.1 (lines 344-346) makes a markdown judge retry "a new review, only when the operator asks", and says the sentence "Do not re-run the review to retry the post" stays. `tests/cli/test_command_gate_text.py:136` pins that sentence in both command files, so it cannot be removed. Read together, the two rules conflict for a markdown judge failure. Keep the sentence verbatim and add the operator-asked exception beside it. Also say that a session runs the `--from FILE --judge` retry only when the operator asks, since it carries `--post`, which `review.md:279` allows only when typed.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The "no review post" test line contradicts the design

Task 12.3 says "Every sent finding dropped, notes left → PASS, no review post, the notes in the summary." The design (slice design lines 625-626) says "no inline threads; the summary is posted and lists the notes." Read literally, "no review post" means nothing is posted, which contradicts "the summary is posted". Reword to "no inline thread; the summary is posted with the notes".

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 15.2 does not say how the `@COMB` suffix is split

`judge.sh` passes `"${e#*=}"` to `convert.py` as the reviewer list. For an entry `LABEL:RUN@COMB`, that list would carry `@COMB`, and `convert.py` would look for a file named with it. Task 15.2 (lines 434–436) says the comb folder goes "in place of -" but does not say to split the suffix first. The `e14.py` "missing" count would show the error, so it is recoverable.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1's move list omits the `GITHUB` constant that `real_checkout` uses

The fixture that moves to `conftest` (line 143) calls `_run_git` (moved) and uses `GITHUB` in its remote URL (line 165). Task 1.1 (lines 99–103) lists the helpers to move but not `GITHUB`. It also does not say how `tests/cli/conftest.py` imports from `tests/cli/pr_worktree_support.py`. Add both.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 5.1 does not say how `_recall_finding` takes a `StructuredFinding`

`_recall_finding` takes a `ReviewFinding` and reads `.title` and `.severity.value`. A `StructuredFinding` has `summary` and `level`. Task 5.1 (lines 166–167) says the two forms "share the field building" without saying what the shared function takes. Also, `StructuredFinding.location` is `location or file_ref` (`src/squadron/review/models.py:581`), while `ReviewFinding.location` is not. The 5.2 equality therefore holds for the planned fixture but not for a finding that has only a `file_ref`. Say which location the comb text uses.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 8.1 leaves unused imports that fail `ruff check`

After `_refuse` moves, `Console` (line 15), `escape` (line 16), `logging` (line 9) and `_logger` (line 24) have no other use in the file. Task 8.1 does not say to remove them, and the task requires `ruff check` before the commit. Name them in 8.1.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 9.1 says "the table's order", but Task 3 checks tool use before the profile

D6's table (slice lines 283–286) lists the unknown or profile-less alias before the `tool_use` refusal. Task 3.1 (lines 136–138) and the existing verifier code (`src/squadron/recipes/model_ref.py:145-151`) check `tool_use` first. The two orders differ only for an alias with both problems. Pick one and state it in 9.1.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10.1's argument list does not match the `ScratchWorktree` signature

Task 10.1 (lines 271–272) lists `runner, record, fetched.head_ref, checkout_cwd` and then the run id. The signature is `(runner, record, head_ref, run_id, checkout_cwd, root=None)`. `run_id` and `checkout_cwd` are both `str`, so a positional call that follows the list type-checks and runs, but the worktree path comes out wrong. Name the arguments by keyword.

Reviewer: haiku-xhigh, run 1

### [NOTE] The alias fixture that Tasks 9.2 and 12.2 imitate is not visible from `tests/cli`

`recipe_aliases` patches `aliases.load_user_aliases`, but it lives in `tests/recipes/conftest.py`, so tests under `tests/cli` cannot use it. Task 9.2 (lines 257–258) and Task 12.2 (lines 349–350) say "as tests/recipes/conftest.py does". Say to add the same patch as a fixture in `tests/cli/conftest.py`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 16.2 does not name the `ANSWERS.yaml` path

The file is `project-documents/user/reference/review-recall-results/ANSWERS.yaml`, one level above the folder that 16.1 and 16.3 name. Task 16.2 does not say which, so a reader could create a second file inside `20261122-martian/`. Give the path.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 17 says to add to `### Added` under `[Unreleased]`, which has no such heading

The `[Unreleased]` section is empty. Task 17 (line 476) should say to create `### Added` there.

Reviewer: haiku-xhigh, run 1

### [NOTE] Design D2's "cannot judge a saved review" sentence has no task

D2 says "A recipe with `combs` or `verifiers` stays available, but cannot judge a saved review." No task implements or tests it. Read as "a recipe name cannot be the judge", Task 9.1's alias check already refuses it, because `stage_model` raises for a name that is not an alias (`src/squadron/recipes/stage_config.py:96-100`). The design should say so, or a task should test it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 12 is large for one effort-3 task

Task 12 covers the `--from` wiring (12.1), the command-file edits, a support module (12.2) and 13 integration cases (12.3, lines 355–370). Consider splitting 12.3 into a refusal set and a record-and-post set, so each can be checked on its own.

Reviewer: haiku-xhigh, run 1

### [PASS] No existing test the plan leaves out is broken by its changes

The command-surface drift test reads only `review.md`'s `## Subcommand: pr`, which Task 12.1 updates. The gate-text test (`tests/cli/test_command_gate_text.py:134`) pins the "Do not re-run" sentence, which Task 12.1 keeps. `test_review_pr_from.py` pins refusal text in output, not logger names, and no test mocks `post_saved_review`. No test pins the saved-JSON key set. `test_json_fields_are_the_pr_and_its_reviewed_sha` (`tests/cli/test_review_pr_persistence.py:216`) pins `PrTarget.json_fields()`, which the plan leaves unchanged. No test constructs `PostableReview` or imports `_refuse_unusable_profile`.

Reviewer: haiku-xhigh, run 1

### [PASS] Calling `persist.run` twice is safe

`CliPersist.run` already saves once and returns the cached outcome, so Task 13.1's second call before `run_judge` needs no change.

Reviewer: haiku-xhigh, run 1

### [PASS] The benchmark inputs match Tasks 14–16

The stored `lp-new` files have `findings` and `structured_findings` (ids `F001`…, lowercase severity, no `description`), and no `pr`, `reviewed_sha` or `complete`, as Task 14.1 assumes. `harness-results/claude-sonnet-5-5/` holds the three result files, `run_review.sh` loads `.env`, `e14.py` prints the missing and errors counts, and `ANSWERS.yaml` has `meta.other_models.sol-r` = `openai/gpt-6.1-sol`. `models.toml:262` maps `sol-r` to `openai/gpt-6.2-sol`, as Task 16 says.

Reviewer: haiku-xhigh, run 1

### [PASS] The verdict and exit rules match the code the plan extends

`_exit_on` maps FAIL to 2 and UNKNOWN or an unsaved review to 1, as Task 13.1 assumes. `merged_verdict` (`src/squadron/review/parsers.py:184`) gives UNKNOWN or FAIL for an incomplete review, the rule Task 11.2 relies on. `_run_review_command` exits 1 on an UNKNOWN recipe review before `review_pr` reaches the judge (`review.py:926-927`), as the Facts section says.

Reviewer: haiku-xhigh, run 1

### [PASS] No hand-off to the Project Manager, and no push or merge of the slice or target branch

The only outward action is a scratch branch `scratch/389-judge` from `origin/main`, deleted in 19.3. No task merges or pushes the slice or target branch, and no step waits on the Project Manager.

Reviewer: haiku-xhigh, run 1

### [NOTE] `complete` logic is already written in `gating_scope.py`

Task 2.1 adds one function for `complete`, but `gating_scope.py:131` already computes `result.recipe.complete if result.recipe is not None else True`. Make the new function the single place and point `gating_scope` at it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The cost helper repeats `RunCost._cost`

Task 6.1's cost helper (`cost $0.04` through `format_usd`, or `cost not reported`) repeats `RunCost._cost`, which does the same but adds the basis. Make `_cost` public with the basis optional and reuse it.

Reviewer: haiku-xhigh, run 2

### [NOTE] An unknown-alias typo reads as "no provider profile"

Task 3.1 keeps today's text, so `judge 'no-such-alias' has no provider profile` points at the profile, not the name. `require_known_model` already exists and could give "is unknown" for names that are not aliases. D6 only asks that the alias be named, so this is a note.

Reviewer: haiku-xhigh, run 2

### [NOTE] The alias fixture in `tests/recipes` is not visible to `tests/cli`

Task 9.2 says aliases are patched "as tests/recipes/conftest.py does". The `recipe_aliases` fixture lives in `tests/recipes/` and does not reach `tests/cli/`. The 9.2 tests must repeat the `load_user_aliases` monkeypatch, or the fixture must move to a shared conftest.

Reviewer: haiku-xhigh, run 2

### [NOTE] The conditional split of the record model cannot trigger

Task 7.1 says to move the record to `recipes/pr_judge_record.py` if the module passes about 300 lines. By the plan's own content, `pr_judge.py` holds `judged_findings`, `Judgement`, `JudgeError`, the cost helper, `judge_review` and `JudgeRecord`, about 120 lines. Drop the conditional and the matching boundary-case edit in Task 6.

Reviewer: haiku-xhigh, run 2

### [NOTE] Tasks 12 and 13 share a commit, and the StageModel source is unnamed

The shared commit spans about 22 test bullets (12.3 and 13.2). Task 13.1 uses the `StageModel` that 12.1 produces but does not name the variable or where it is set. Name both.

Reviewer: haiku-xhigh, run 2

### [NOTE] The "nothing to judge" branch has no test

Task 11.1's no-decisions branch (one line printed, no record, no warning, verdict still set when incomplete) has no bullet in 11.2. Task 12.3's "no concern or fail" case checks writes only, not the printed line or the absence of a warning.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 19.3 says to copy files without naming a destination

"Copy what 19.4 needs" gives no destination, and 19.4 names no file. The DEVLOG entry needs only the PR URLs and counts, which the task file already records. Name the destination or drop the copy.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 5.2's equality test needs `location` set in its fixture

`recall_findings` uses `finding.location` alone (line 225). The new `StructuredFinding` form takes `location or file_ref` (src/squadron/review/models.py:581). Stored code reviews have `file_ref: null`, so the two agree on real data. A fixture that sets only `file_ref` would fail the equality.

Reviewer: haiku-xhigh, run 2

### [NOTE] "A recipe with combs or verifiers cannot judge a saved review" has no task

D2 says such a recipe "cannot judge a saved review." Nothing in the plan states or tests it. It follows from the alias check, since a recipe name is not an alias and has no profile, but no test names it.

Reviewer: haiku-xhigh, run 2

### [NOTE] `review_pr` is already about 285 lines

The function runs from line 224 to 509, well over the ~50-line guideline before this slice. Task 13.1 adds about 25 lines. Keep the judge sequence in the one helper it names and add no more inline logic.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 12.3 repeats cases that 10.2, 11.2 and 6.2 already cover

The worktree failure and timeout, unwritable record and `F9: KEEP`-only cases appear at unit level and again at CLI level. The D6 exit contract is CLI-level, so some repetition is needed. Limit 12.3 to exit code, writes and the WARNING, and drop repeated internal checks.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 8 changes the logger name of the refusal record

Task 8 says "no behavior change", but moving `_refuse` changes the logger from `squadron.cli.commands.review_pr_from` to `squadron.cli.commands.refusal`. No test matches on the name, so it is harmless. Say so in 8.1 so a reviewer does not chase it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 14.2's "cost is not zero" fails when the provider reports no cost

A provider that reports no cost gives `cost_usd` null, which D8 prints as "cost not reported". Write the check as "not null, or the line reads cost not reported".

Reviewer: haiku-xhigh, run 2

### [PASS] Every design test case and success criterion has a task

I checked each of the design's test cases (lines 623-659) and functional, technical and integration criteria against Tasks 2, 6, 9-13 and 18-19. Each maps to a bullet. The only partial gap is the new-review dry run (CONCERN above) and the nothing-to-judge print line (NOTE above).

Reviewer: haiku-xhigh, run 2

### [PASS] The Facts section matches the code

I checked `CliPersist` (saves once, `review_recipe.py:55-58`), the UNKNOWN exit in `_run_review_command` (`review.py:926-927`), the `PostableReview` construction sites, `StructuredFinding.level`, `builtin_template` and `stage_model`, `ReviewCall`, `test_command_surface.py`, `HybridRunner`, and the stored-review claims (stored `structured_findings` lack `description`, as the plan says). All hold.

Reviewer: haiku-xhigh, run 2

### [PASS] Pinned texts survive the planned refactors

The verifier refusal texts pinned at `test_model_ref.py:250-251` and `:275` keep their wording under the shared function, as Task 3.1 requires. The command-surface test and the import-boundary test are both named in the plan and match its changes. No other test pins a count or key set that these changes break.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 20679 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 206
- Tokens — prompt / cached / cache write / completion / reasoning: 17792326 / 17145153 / 646981 / 358858 / not computed
- Duration: 1442.4 s
- Cost: $2.14
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

1. Fixed: markers now sit at working points. Tasks 3-5, 6-7, 8-9, 10-11, 12-13 and 17-18 share one each; the benchmark commits are typed `docs:`.
2. Fixed: 13.1 passes `dry_run` to `apply_judgement`; 13.2 tests `--dry-run --judge` on a new review.
3. Fixed: Task 15 is judge and score only. The `e16.py` analysis is Task 16 with its own check and marker; later tasks are renumbered to 20.
4. Fixed: 13.2 checks that the tools-path worktree is gone after success, a provider error and an answer with no decision.
5. Fixed: 6.1 reuses `decisions_by_finding` (Task 5 keeps the review's own ids so it applies) and `RunCost._cost`, renamed `cost_text`; D8's example line now shows the cost basis. `judged_findings` stays, because `comb_input` takes recall findings, where the coverage category is already mapped to `other`; 6.1 says so.
6. Fixed: 10.1 passes `fetched.changed_paths`; 10.2 checks the call's `changed_files` input.
7. Fixed: the retry text for a new review is the whole command with the PR's URL, `--post`, and `--inline` when given; with `--from` it says to run the same command again. 11.1, 11.2, 12.1 and D6 updated.
8. Fixed: 12.1 and D6 say a session runs either retry only when the operator asks, beside the pinned sentence, which stays word for word.
9. Fixed: 12.3 reads "no inline threads; the summary is posted and lists the notes".
10. Note, no change: `ENTRY=LABEL:RUN@COMB` with the comb folder passed in place of `-` already implies the split.
11. Note, no change: the constant moves with the code that uses it.
12. Note, no change: Task 5 leaves the shared function's parameters to the implementer; the comb text uses the structured finding's own location.
13. Note, no change: `ruff check` before the commit catches the unused imports.
14. Fixed: 9.1 no longer claims the table's order; it states the order used.
15. Fixed: 10.1 lists the arguments in the signature's order.
16. Note, no change: 9.2 says to patch as that conftest does, not to use its fixture.
17. Fixed: Task 17.2 names `../ANSWERS.yaml`.
18. Fixed: Task 18 says a new `### Added`.
19. Note, no change: a recipe name is not an alias, so 9.1's alias check refuses it.
20. Note, no change: Task 12 is one path through one command.
21. Pass.
22. Pass.
23. Pass.
24. Pass.
25. Pass.
26. Note, no change: `gating_scope.py` is outside this slice's change.
27. Fixed with 5: no new cost helper.
28. Note, no change: D6 asks only that the alias be named, and the text is shared with 953's verifiers.
29. Note, no change: same as 16.
30. Fixed: the conditional split of the record model is removed.
31. Note, no change: Task 12 says why the two tasks share a commit, and 12.1 names what `check_judge_options` returns.
32. Note, no change: 11.2 covers the verdict with nothing judged and 12.3 the missing record.
33. Fixed: the copy step is removed; 20.2 already records the counts.
34. Note, no change: 5.2's findings are located.
35. Note, no change: same as 19.
36. Note, no change: 13.1 already keeps the judge logic in one helper and its own module.
37. Note, no change: 12.3 checks the command's exit code, writes and WARNING, which the unit tests cannot.
38. Note, no change: no test or caller reads the logger's name.
39. Note, no change: `sol-r` has alias pricing, so a call that reports tokens has a cost.
40. Pass.
41. Pass.
42. Pass.
