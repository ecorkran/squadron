---
docType: review
layer: project
reviewType: tasks
slice: a-verifier-decides-which-code-findings-gate
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: ddf934927f672f60d49812a3ea5a88835c09f69d
reviewedBlob: 74a5bebe9f65a4638508708c6013b0cbc34de91c
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md"
    chars: 31850
    sha256: 0abc5991d6aaef290ae7d8087d2baeea1d177903edbdeec4cbe2cd6efce2b540
    whole: true
  - key: against
    path: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
    chars: 28736
    sha256: 234e8be06657c912a0c9c70a98c0201af1a4a14d838219f2c342ad80aa2718a2
    whole: true
filesRead:
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/review/models.py"
  - "tests/recipes/support.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/models/aliases.py"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/models.toml"
  - "src/squadron/data/pipelines/fix-reviewed.yaml"
  - "src/squadron/cli/commands/review.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/batch.py"
  - "project-documents/user/reference/review-recall-cases.md"
  - "project-documents/user/reference/review-recall-cases/squadron-175.yaml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/judge.sh"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e10.py"
  - "tests/benchmark/recall/test_recipe.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "tests/conftest.py"
  - "src/squadron/cli/commands/benchmark_recall_report.py"
  - "tests/pipeline/actions/line_pass_support.py"
  - "tests/recipes/conftest.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "project-documents/user/reference/review-recall-cases/squadron-932.yaml"
  - "tests/recipes/test_identity_pins.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
searches:
  - "list_files **/recipes/*.py in /Users/manta/source/repos/manta/squadron/src"
  - "list_files tests/recipes/*.py in ."
  - "list_files src/squadron/benchmark/recall/*.py in ."
  - "list_files data/recipes/* in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in ."
  - "list_files **/recipes/*.yaml in ."
  - "list_files **/templates/comb.yaml in ."
  - "list_files **/fix-reviewed.yaml in ."
  - "list_files **/verify_stage.py in ."
  - "list_files project-documents/user/reference/review-recall-*.md in ."
  - "grep class StageKind|class CombVerdict|class RecallFinding|class StageOutcome|class StageConfig|DEDUPE|COMB =|REVIEW =|class CombDecision|class Severity|CONCERN|UNDECIDED in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep def run_key|def representative|def merge_group|RunSources|def label_findings|class DedupeRun|class LabeledFinding in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe.py"
  - "grep not_gating|NOT_GATING|NO_GATING|Not gating|gating in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def require_known_model|def resolve_model_alias|def model_allows_tools|def get_profile|api_key_env|def model_max_output_tokens|def model_effort|class UnknownModelAliasError in /Users/manta/source/repos/manta/squadron/src"
  - "grep resolve_review_model_ref|validate_recipe_review|check_recipe_members|load_benchmark_recipes in /Users/manta/source/repos/manta/squadron/src"
  - "grep PINS|haiku-line-pass|REVIEW_TEMPLATE_HASH|recipe_hash in /Users/manta/source/repos/manta/squadron/tests/recipes/test_identity_pins.py"
  - "grep SHIPPED|haiku-line-pass|Known recipes in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _ok_runs|_dedupe_groups|_warn_counts|_run_comb|_counts\\b|_NOT_GATING|_cell\\b|not_gating_count|from squadron\\.recipes\\.(recipe_merge|dedupe_stage|recipe_runner) import in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_to_dict_keys_match_a_single_model_result|haiku-xhigh-x2|haiku-sol-luna\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/benchmark/recall/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/pipeline/actions/{line_pass_support,test_dispatch,test_review_recipe}.py in /Users/manta/source/repos/manta/squadron"
  - "grep StageKind\\.|StageKind\\(|kind == |kind is |\\.kind\\b.*(comb|COMB|review|REVIEW) in /Users/manta/source/repos/manta/squadron/src"
  - "grep STAGE_TEMPLATES|RECORD_TYPE_RECIPE_REVIEW|RecipeReview\\b|\\.recipe_review\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep metrology\\.store_dir|store_dir in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep list_recipe_reviews|stage_identity|def _iter|_iter_records|_warned_unreadable in /Users/manta/source/repos/manta/squadron/src"
  - "grep sol-r|opus-high|tool_use|profile in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep ^params|issue|commit-to|review-model|max-cost|^\\s+- name|^  [a-z-]+:$|^    \\w+: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/fix-reviewed.yaml"
  - "grep commit-to|\"current\"|'current'|CommitTo|COMMIT_TO in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def test_|disputed|Disputed|verify|verifier in /Users/manta/source/repos/manta/squadron/tests/recipes/test_kept_findings.py"
  - "grep class CommitTo|TARGET =|CURRENT =|COMMIT_TO_VALUES in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def test_|^class |verif|Verif|disputed in /Users/manta/source/repos/manta/squadron/tests/recipes/test_kept_findings.py"
  - "grep \"--diff\"|\"--commit\"|\"--no-save\"|\"--model\"|\"--verbose|\\\"-v\\\"|ReviewModelError|stage_section|RECIPE_SECTION_HEADING|Exit|exit_code=1|raise typer.Exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep stage_section|RECIPE_SECTION|recipe_stage|verbose in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep def .*ingest|ingest_review|parse_review_file|def parse_findings|## Findings|\"## Findings\"|Findings heading in /Users/manta/source/repos/manta/squadron/src"
  - "grep exists|isdir|skip|sandbox|base_local|tmp|def  in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep \"sandbox\"|\"base_local\"|\"name\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "list_files **/ANSWERS.yaml in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files * in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/harness-results"
  - "list_files * in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-cases"
  - "list_files * in /Users/manta/.config/squadron/martian-20261122"
  - "grep ^#+ .*Scoring|14 |known bugs|person|hit rule|adjacent|wrong in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-runbook.md"
  - "grep ^## |^### |sandbox|harness|martian-work|\\$WORK|~/.config|/private/tmp|/tmp in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep def get_config|project_config|\\.squadron|config_path|def _project in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep sys.argv|argparse|add_argument|def main|severity|CONCERN|title|environ|output|harness-results|results in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "list_files * in /Users/manta/.config/squadron/martian-20261122/martian-dl/harness/offline/results/anthropic_claude-sonnet-4.5"
  - "grep list\\(StageKind\\)|for .* in StageKind|StageKind\\)|shipped_recipes_dir\\(\\)\\.glob|SHIPPED_DIR\\.glob|data/recipes|haiku-solr-luna|\"dedupe\"\\]|\\\"comb\\\", \\\"dedupe\\\"|'dedupe' in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^#+ .*[Rr]ecipe|^## \\[Unreleased\\]|^### Added|keep_categories|dedupe in /Users/manta/source/repos/manta/squadron"
  - "grep def is_valid|OPENAI_API_KEY|class .*Auth|fallback in /Users/manta/source/repos/manta/squadron/src/squadron/providers/auth.py"
  - "grep Recipe reviews|keep_categories|haiku-line-pass|^#+ .*[Rr]ecipe in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep def production_recipe_dirs|def shipped_recipes_dir|def known_recipe_names|def find_recipe|data_dir\\(|__file__|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_search.py"
  - "grep max-cost|max_cost in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files src/squadron/data/pipelines/P6.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files .venv/bin/sq in /Users/manta/source/repos/manta/squadron"
  - "grep StageKind|\"verify\"|kind.*dedupe in /Users/manta/source/repos/manta/squadron/tests/metrology"
  - "grep StageKind|\"verify\"|kind.*dedupe|DEDUPE|\\bcomb\\b.*review|== \\[|members in /Users/manta/source/repos/manta/squadron/tests/metrology/test_recipe_review_models.py"
  - "grep def recipe_isolation_failure in /Users/manta/source/repos/manta/squadron/src"
  - "grep OPENROUTER_API_KEY|OPENAI_API_KEY|pop\\(|delenv|environ in /Users/manta/source/repos/manta/squadron/tests/conftest.py"
  - "grep out/|logs/|martian|review-recall-results|harness in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep complete: yes|Not gating|NOT_GATING_HEADING|render_stage_section|stage_section ==|== .*stage_section in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files out/* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files logs/* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep def call_comb|class CombCall|def finding_id_at|def parse_decisions|reason|is_empty|class ParsedComb|decisions: in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/comb_call.py"
  - "list_files * in /private/tmp/claude-501/s/315581086409/scratchpad/martian-work/sandbox/keycloak-ke37429"
  - "list_files * in /Users/manta/.config/squadron/martian-20261122/martian-work/sandbox/keycloak-ke37429"
  - "grep recipe_stage_slow_s|call_timeout_s|metrology\\.store_dir in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep \\| Stage \\| Kind|\\| Findings \\||Failed stage|== expected|== EXPECTED|golden|snapshot in /Users/manta/source/repos/manta/squadron/tests"
  - "grep known_recipe_names|shipped_recipes_dir\\(\\)|production_recipe_dirs in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def format_review_markdown|def _cell|class Severity|CONCERN =  in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep _ok_runs|_dedupe_groups|_warn_counts|def _run_comb|NOT_GATING_HEADING|_NO_VALUE|def _cell|def _counts|def pass_through|def apply_comb|def run_decision_stage|def ok_runs in /Users/manta/source/repos/manta/squadron/src"
  - "grep class StageKind|DEDUPE|COMB\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "list_files **/{kept_findings,stage_run,recipe_runner,dedupe_stage,recipe_merge,recipe_outcome,recipe,recipe_record,stage_config,model_ref,verify_stage}.py in /Users/manta/source/repos/manta/squadron/src"
  - "grep combs|dedupe|keep_categories|refus|def load_benchmark_recipes in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/recipe_dirs.py"
  - "grep REPEAT_DEDUPE_REFUSAL|EFFORT_DIFFERS|def build_rows|def chain_counts|flags|StageKind|kind ==|\\.kind in /Users/manta/source/repos/manta/squadron/src"
  - "grep not_gating|NO_GATING_FINDINGS_LINE|No gating findings in /Users/manta/source/repos/manta/squadron/src"
  - "grep stage_section|RECIPE_SECTION_HEADING|## Recipe|verbose in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RECIPE_SECTION_HEADING|stage_section|recipe_section in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/*.{py,sh} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep def resolve_store_dir|store_dir|DEFAULT|_default in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep no_save|no-save in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep \"name\": in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "grep metrology_recipe_sink|recipe_sink|RecipeRecordSink|write_recipe_record|build_recipe_record in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/review-recall-cases/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep ^## |Scoring|14|known bug|person|label in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "list_files {tests/recipes/{support,test_identity_pins,test_kept_findings,test_recipe_options,test_model_ref,test_recipe_merge,test_recipe_record,test_stage_config}.py,tests/benchmark/recall/{test_recipe,test_real_work,test_repeat_dedupe_refusal}.py,tests/pipeline/{test_classification}.py,tests/pipeline/actions\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def test_to_dict_keys_match_a_single_model_result|def stage\\(|def run_scripted|class ScriptedReviewCall|def decisions_text|SHIPPED\\s*=|Known recipes|PINS\\s*[:=]|REVIEW_TEMPLATE_HASH in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^\\[?.*(sol-r|opus-high)|tool_use|api_key_env|^profile|^model\\s*= in /Users/manta/source/repos/manta/squadron/data/models.toml"
  - "grep def get_profile|api_key_env|class Profile|class ProviderProfile|raise KeyError|def model_allows_tools|def require_known_model in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/{models.toml,haiku-line-pass.yaml,comb.yaml,dedupe.yaml} in /Users/manta/source/repos/manta/squadron"
  - "grep sol-r|opus-high|tool_use|api_key_env|^\\[profiles|^\\[aliases|^\\[|profile\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep \\[aliases\\.sol-r\\]|\\[aliases\\.haiku\\]|^profile = \"openrouter\" in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep api_key_env|name=.sdk.|ProfileName\\.SDK|\"sdk\"|\"openrouter\" in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep def get_profile|raise .*Error|raise KeyError|return _PROFILES|_PROFILES\\[ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep assert_never|in StageKind\\b|list\\(StageKind\\)|StageKind\\)\\s*\\)|\\{k\\.value|\"dedupe\", \"comb\"|\\[\"review\", \"comb\"|\"comb\", \"dedupe\" in /Users/manta/source/repos/manta/squadron"
  - "grep StageKind\\.(REVIEW|COMB|DEDUPE)\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep StageKind\\.(REVIEW|COMB|DEDUPE)\\b|RecipeReview\\b|recipe_review in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall"
  - "grep list_recipe_reviews|STAGE_TEMPLATES|build_rows\\(|render_real_work|real_work in /Users/manta/source/repos/manta/squadron/src"
  - "list_files tests/recipes/test_{kept_findings,recipe_options,model_ref,recipe_merge,recipe_record,stage_config,identity_pins}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/benchmark/recall/test_{real_work,repeat_dedupe_refusal,recipe}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/pipeline/actions/{line_pass_support,test_review_recipe,test_dispatch}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/recipes/test_recipe_record.py in /Users/manta/source/repos/manta/squadron"
  - "grep SHIPPED\\b|_ok_runs|_dedupe_groups|_warn_counts|_run_comb|StageKind\\)|model_fields|unknown key|Unknown key|\"verify\"|StageKind\\] in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files sandbox/* in /Users/manta/.config/squadron/martian-20261122/martian-work"
  - "list_files **/{fix-reviewed,P6}*.{yaml,md} in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep \"--diff\"|\"--model\"|\"--commit\"|\"--cwd\"|\"--output-path\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "list_files * in /Users/manta/.config/squadron"
  - "grep commit.to|\"current\"|slice_info|persist|def _save|not_persistable|NOT_PERSISTABLE|paths\\[0\\]|saved in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep commit_to|commit-to in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _save_review|def save_review_file|slice_info is None|if not slice|no slice|slice is None|save_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "list_files * in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep def run_key|def label_findings|reviewer=|reviewer: str \\| None|class DedupeRun|class LabeledFinding|member in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe.py"
  - "list_files {RESULTS.md,ANSWERS.yaml,README.md,judge.sh,e10.py,cases.json,batch.py,run.sh} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files harness-results/* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep ^## |^### |sandbox|harness in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "list_files harness-results in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files {ANSWERS.yaml,comb,comb/*.json} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files * in /Users/manta/.config/squadron/martian-20261122"
  - "list_files **/{ANSWERS.yaml,harness-results} in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files martian-dl/harness/offline/results/*/* in /Users/manta/.config/squadron/martian-20261122"
  - "list_files * in /Users/manta/.config/squadron/martian-20261122/martian-dl"
  - "list_files **/{evaluations,candidates,dedup_groups}.json in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep harness-results in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep class CombDecision|class CombVerdict|reason|class RecallFinding|class StageConfig in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep ^## |Recipe reviews|haiku-line-pass|verifiers|Unreleased|^### Added in /Users/manta/source/repos/manta/squadron"
  - "grep Recipe reviews|keep_categories|dedupe in /Users/manta/source/repos/manta/squadron/docs"
  - "grep max-cost|max_cost in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep load_benchmark_recipes\\(|def .*label.*command|\"label\"|command\\(\"label|command\\(\"run\"|command\\(\"report\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "list_files .venv/bin/{python,python3,sq,pytest,pyright} in /Users/manta/source/repos/manta/squadron"
  - "grep load_dotenv|dotenv|\\.env[\"']|read_dotenv|_read_env_file|parse_env in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Not gating|NOT_GATING_HEADING|not_gating|RECIPE_SECTION|render_stage_section|stage_section in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ### Not gating|NOT_GATING_HEADING|== .*stage_section|stage_section ==|\\| Stage \\| Kind in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"sandbox\"|\"base_local\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
  - "list_files * in /private/tmp/martian-sandbox"
  - "list_files * in /private/tmp/claude-501/s/315581086409/scratchpad/martian-work/sandbox/keycloak-ke37429"
  - "grep candidates\\.json|dedup_groups\\.json|evaluations\\.json|def main|--tool|open\\(.*\"w\"|\\.write_text|json\\.dump in /Users/manta/.config/squadron/martian-20261122/martian-dl/harness/offline/code_review_benchmark"
  - "grep all_candidates\\s*=|all_groups\\s*=|candidates_file\\.exists|json\\.load\\(|existing|skip.*tool|if tool in /Users/manta/.config/squadron/martian-20261122/martian-dl/harness/offline/code_review_benchmark"
  - "grep def |root|remote|rev-list|config|project_id\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/project_id.py"
  - "grep raise|def resolve|def project_id|MetrologyIdentityError|return None in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep MetrologyIdentityError\\(|def resolve_project_id|def project_id_for|def record_context in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 212
promptTokens: 21459094
cachedTokens: 20758968
cacheWriteTokens: 699912
completionTokens: 366562
durationSeconds: 1641.9
costUsd: 2.33644
runId: run-20261214-p5-8be3ef97
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: testing
    summary: "No test pins a no-verify review file byte for byte"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:103"
  - id: F002
    severity: concern
    category: existing-code
    summary: "The benchmark refusal cannot come from the existing refusal as written"
    location: "src/squadron/benchmark/recall/recipe_dirs.py:26"
  - id: F003
    severity: concern
    category: commit-cadence
    summary: "Part E tooling changes are committed under a docs message"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:279"
  - id: F004
    severity: concern
    category: completeness
    summary: "Ten-case results omit the verify cost and the sent/disputed counts"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:309"
  - id: F005
    severity: concern
    category: scope
    summary: "The walkthrough's pipeline step is replaced without changing the design"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:330"
  - id: F006
    severity: concern
    category: correctness
    summary: "Task 4's rename shadows `ok_runs` in `run_dedupe_stage`"
    location: "src/squadron/recipes/dedupe_stage.py:43"
  - id: F007
    severity: concern
    category: correctness
    summary: "The verify row's undecided count omits findings the verifier did not answer"
    location: "src/squadron/recipes/recipe_merge.py:131-148"
  - id: F008
    severity: concern
    category: correctness
    summary: "`--disputed` is read as a category filter, which silently drops every gating comment"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/convert.py:9-13"
  - id: F009
    severity: concern
    category: state
    summary: "A killed `convert.py` run truncates the shared harness data, and no step restores it"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/convert.py:34"
  - id: F010
    severity: note
    category: consistency
    summary: "Task 12's success line contradicts its own bullet"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:170"
  - id: F011
    severity: note
    category: completeness
    summary: "Task 1 misses the comb-only comments in recipe_outcome.py"
    location: "src/squadron/recipes/recipe_outcome.py:50"
  - id: F012
    severity: note
    category: testing
    summary: "Task 4's shared body has no place for `not_combed`"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:84"
  - id: F013
    severity: note
    category: testing
    summary: "The two-verifier test cannot run with the current helpers"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:195"
  - id: F014
    severity: note
    category: testing
    summary: "Task 15 does not test that stages run in `required_stages` order"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:192"
  - id: F015
    severity: note
    category: completeness
    summary: "ANSWERS.yaml is not under martian/"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:319"
  - id: F016
    severity: note
    category: accuracy
    summary: "\"Correct the sandbox path\" in RESULTS.md is imprecise"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md:163"
  - id: F017
    severity: note
    category: completeness
    summary: "The key of `ten-cases.json` is unspecified"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:297"
  - id: F018
    severity: note
    category: scope
    summary: "`git worktree add` writes into the user's own repositories"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:298"
  - id: F019
    severity: note
    category: existing-code
    summary: "`convert.py`'s new option must be removed from positional argv first"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:270"
  - id: F020
    severity: note
    category: completeness
    summary: "The \"Disputed\" table has no caption"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:100"
  - id: F021
    severity: note
    category: proportionality
    summary: "Task 20 specifies more than the design needs"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:267"
  - id: F022
    severity: note
    category: proportionality
    summary: "Task 16 repeats Task 13's refusal test"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:224"
  - id: F023
    severity: note
    category: scope
    summary: "Public-set reviews write to the shared metrology store"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:275"
  - id: F024
    severity: note
    category: traceability
    summary: "Several tasks cite no decision"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:36"
  - id: F025
    severity: note
    category: verification
    summary: "The pinned hashes in Task 3 are unverified"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:69"
  - id: F026
    severity: note
    category: test-coverage
    summary: "`run_decision_stage`'s new failure return and verify wording have no test"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:77-84"
  - id: F027
    severity: note
    category: documentation
    summary: "The stage-field comments are also in `recipe_outcome.py`"
    location: "src/squadron/recipes/recipe_outcome.py:50-52"
  - id: F028
    severity: note
    category: scope
    summary: "Task 13's report refusal should name the set-based report"
    location: "src/squadron/cli/commands/benchmark_recall_report.py:75-82"
  - id: F029
    severity: note
    category: clarity
    summary: "Task 19 should say the base commit is a SHA"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/cases.json:5"
  - id: F030
    severity: note
    category: clarity
    summary: "`ANSWERS.yaml` is not inside `martian/`"
    location: "project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - id: F031
    severity: note
    category: verification
    summary: "Task 27's data check passes on a wrong path"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:344"
  - id: F032
    severity: note
    category: documentation
    summary: "The 50 public-PR reviews write no record, and the plan does not say so"
    location: "src/squadron/recipes/recipe_review.py:156-160"
  - id: F033
    severity: pass
    category: coverage
    summary: "Every design test case maps to a task"
    location: "project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:105-215"
  - id: F034
    severity: pass
    category: verification
    summary: "The P6 substitution in Task 26 is workable"
    location: "src/squadron/data/pipelines/fix-reviewed.yaml:1-35"
  - id: F035
    severity: pass
    category: verification
    summary: "Separate judge calls do not overwrite each other"
    location: "/Users/manta/.config/squadron/martian-20261122/martian-dl/harness/offline/code_review_benchmark/step2_5_dedup_candidates.py:243-258"
---

# Review: tasks — slice 953

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $1.1566 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $1.1782 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 12 → 9 findings | $0.0016 |

## Findings

### [CONCERN] No test pins a no-verify review file byte for byte

Task 5's success line says a recipe with no verify stage "renders byte for byte what it renders today", and the design requires the same of `haiku-line-pass` (slice design line 284). No task compares the rendered file before and after. The existing tests check fragments only: `tests/recipes/test_recipe_merge.py:158` finds the heading and the first table lines, and `tests/cli/test_review_recipe.py:290-291` slices the table. Capture the current Recipe section before Task 5 edits, and add an equality assertion in Task 6.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No test pins the review file's bytes for a recipe with no verifier" (project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:103)

Task 5 (line 103) requires that a recipe with no verify stage renders byte for byte what it renders today, and the design's Functional Requirement (slice line 284) requires the same review file. No task asserts it. Existing tests check fragments: `tests/recipes/test_recipe_merge.py:158` finds the heading and counts four lines, and `tests/cli/test_review_recipe.py:290-292` counts rows. A changed blank line or separator would pass them. Task 5 should snapshot the current `stage_section` for `haiku-line-pass` before the change and assert equality after it.

### [CONCERN] The benchmark refusal cannot come from the existing refusal as written

`_refused_key` returns `None` unless a reviewer has `repeat: 2`, and `load_benchmark_recipes` refuses only when it gets a key (`recipe_dirs.py:26-43`). A recipe with `verifiers` and no repeat passes today. Task 12 (line 169) says to refuse it "through the existing refusal, with verifiers as the key", which does not say the control flow changes. Tasks 13 (line 181) and 16 (line 224) would then fail. Say in Task 12 that `_refused_key` checks `verifiers` first.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The existing refusal does not refuse `haiku-line-pass-verified` for `verifiers`" (src/squadron/benchmark/recall/recipe_dirs.py:26-43)

Task 16 (line 224) requires `load_benchmark_recipes(["haiku-line-pass-verified"], ...)` to be refused, naming `verifiers`. `_refused_key` returns `None` first when every reviewer's `repeat` is below 2 (lines 27-28). The shipped recipe has no repeat, so it is not refused at all. If the `verifiers` check is added after line 29, the message names `dedupe` instead, because this recipe also has `dedupe`. Task 12 (line 169) says "with verifiers as the key" but does not say the check must come first, before the early return. As written, Task 16's test fails.

### [CONCERN] Part E tooling changes are committed under a docs message

Tasks 19 and 20 change `setup.py`, `cases.json`, `run_review.sh`, `batch.py` and `convert.py`, and neither task has a **Commit** marker. The next marker is Task 21's, labelled "docs: add haiku-line-pass-verified reviews of the 50 public PRs" (line 279). The code lands under a docs message and is committed before the runs prove it. Add a marker after Task 20.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Tooling changes from Tasks 19 and 20 ride in Task 21's `docs:` commit" (project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md:263-279)

This file has `**Commit**:` markers, so commits happen only at them. Tasks 19 and 20 change `setup.py`, `cases.json`, `run_review.sh`, `batch.py` and `convert.py`. Task 20 has a tested point (line 271: `convert.py` gives the same entry as before), but no marker. The next marker is Task 21's (line 279), whose message is `docs: add haiku-line-pass-verified reviews of the 50 public PRs`. Tool code and 100 generated files then share one commit with a misleading type. Add a marker after Task 20 with its own message.

### [CONCERN] Ten-case results omit the verify cost and the sent/disputed counts

The design's success criterion (slice design line 285) requires, for both case sets, the verify cost, and walkthrough step 3 (line 312) requires the count sent and disputed. Task 22's `e11.py` prints these for the public set (lines 287–288). Task 24's `e12.py` prints only recall, precision and the disputed list (line 309), and Task 25 requires every number to come from `e11.py` or `e12.py` (line 321). Nothing produces the ten-case verify cost or the sent/disputed counts. Add both to `e12.py` and name them in Task 25.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The walkthrough's pipeline step is replaced without changing the design

The design's walkthrough step 2 runs `sq run P6 <slice>` (slice design line 309). Task 26 runs `fix-reviewed` instead, and says P6 "needs another slice to implement". I could not confirm that. `src/squadron/data/pipelines/P6.yaml` is a complete implement, review and revise pipeline that takes `review-model` (line 14). Either amend the design's walkthrough and record the reason, or run P6 as the design says.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 4's rename shadows `ok_runs` in `run_dedupe_stage`

Task 4 (line 82) renames `_ok_runs` to `ok_runs` and has `dedupe_stage.py` import it. The function already binds a local of that name: `ok_runs = _ok_runs(run, outcomes)` at line 43, used at line 44. Once the import is `ok_runs`, the assignment makes `ok_runs` local to `run_dedupe_stage`, so the right-hand call raises `UnboundLocalError` on every run that reaches dedupe. Task 4 should rename the local in the same step, for example to `reviewed`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The verify row's undecided count omits findings the verifier did not answer

Task 5 (line 95) counts confirmed, disputed and undecided "from KEEP, DROP and UNDECIDED". `decisions_by_finding` (kept_findings.py:69-77) stores only the ids the verifier wrote. `apply_comb` treats a missing decision as UNDECIDED (kept_findings.py:86-87), so a sent finding the verifier skipped is in none of the three counts. A row can read `confirmed 1 / disputed 0 / undecided 0` for two sent findings. The existing comb wording has the same gap. Task 15 (line 205) tests the gate for an omitted finding, but nothing tests the row. The task should define undecided as sent minus KEEP minus DROP, and Task 6 should assert it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--disputed` is read as a category filter, which silently drops every gating comment

`convert.py` reads its arguments by index from `sys.argv`. Task 22 (line 283) defines `sq-verified-all-t` as "the same with `--disputed`". Placed after `title`, the flag becomes `sys.argv[7]`, which line 13 reads as the category list. Line 28 then skips every finding, and the entry gets no gating comments with no error. Task 20 (line 270) says to add the option but not to strip it from `argv` before the positional reads. The task should remove the flag first and fail on any unrecognised argument.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A killed `convert.py` run truncates the shared harness data, and no step restores it

`convert.py` rewrites the harness's `benchmark_data.json` with `json.dump(data, open(data_path, "w"))`. If killed mid-write, the file is left as invalid JSON, and the next run fails at line 14 (`json.load`). The harness does keep `results/benchmark_data.upstream.json`, but Task 22 (lines 281-294) names no recovery step. Write to a temporary file and rename it, or name the restore step.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 12's success line contradicts its own bullet

Line 170 says the refusals "live in model_ref.py only", but line 169 puts one in `recipe_dirs.py`. Reword the line to say which refusal lives where.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1 misses the comb-only comments in recipe_outcome.py

Task 1 (line 54) updates the findings and decisions comments in `recipe_review_models.py` only. The same comb-only wording sits on `RecipeStageResult` at `recipe_outcome.py:50` and `:52`. Add them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4's shared body has no place for `not_combed`

`_run_comb` records `not_combed=passed` on each failure (`recipe_runner.py:242`, `:255`), which feeds the "N not combed" row and the "(not combed: X failed)" mark. The signature `run_decision_stage(run, required, findings)` has no parameter for it. Task 4 also says there is "no test task of its own", but the new verifier wording and the no-findings path are not reached by any existing test. Name the existing tests that pin `not_combed`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The two-verifier test cannot run with the current helpers

`RECIPE_ALIASES` is built from the reviewer and comb constants only (`tests/recipes/conftest.py:15-17`), and so is `RECIPE_TEXT` (`tests/recipes/support.py:41`). `ScriptedReviewCall` raises `KeyError` for an unscripted alias (`support.py:147`). Task 15 should add the verifier aliases to those constants. Task 17 has the same gap in `line_pass_support.py` (lines 44-51), which is keyed by alias.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 15 does not test that stages run in `required_stages` order

Task 14's success line (192) requires the stages to run in `required_stages` order. Task 15's tests (194–213) do not assert it. Add an assertion on the progress order to the two-verifier test.

Reviewer: haiku-xhigh, run 1

### [NOTE] ANSWERS.yaml is not under martian/

The file is `project-documents/user/reference/review-recall-results/ANSWERS.yaml`, one level above `martian/`. Give the full path, so that nobody creates `martian/ANSWERS.yaml`.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Correct the sandbox path" in RESULTS.md is imprecise

The paragraph already names the root, `~/.config/squadron/martian-20261122/`. The sandboxes sit one level below it, in `martian-work/sandbox/`. Say that, rather than "correct" a path that is not wrong.

Reviewer: haiku-xhigh, run 1

### [NOTE] The key of `ten-cases.json` is unspecified

`cases.json` is keyed by PR URL (`setup.py:54`). The ten cases have no URL. The scripts read only the values (`run_review.sh:12-14`, `batch.py:13`), but the task should say what the key is.

Reviewer: haiku-xhigh, run 1

### [NOTE] `git worktree add` writes into the user's own repositories

Adding a worktree writes `.git/worktrees` in the user's checkout, which sits against "Change nothing in the repository's own checkout". Say that the metadata is expected and that Task 24 removes it.

Reviewer: haiku-xhigh, run 1

### [NOTE] `convert.py`'s new option must be removed from positional argv first

`convert.py` reads its arguments by index (`convert.py:9-13`), and Task 22 passes the title and severity positionally. `--disputed` must be stripped before those indexes are read. Task 20 says nothing about this and names no test for the new parser, which the general rules require to use a real saved `.md`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The "Disputed" table has no caption

Lines 97 and 100 call the second table "Disputed", but no caption or heading text is specified. Tests at line 114 and the reads in Task 17 depend on how it is identified. Say whether it is identified by its "Disputed by" header or by a caption line.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 20 specifies more than the design needs

The design asks for a width that wraps no row, escaped cells undone, and the Recipe section saved. Task 20 adds a temporary-name rename, `COLUMNS`, and parsing rules (split on a `|` with no backslash before it, accept `\[` and `[`). Keep the outcome and drop the mechanics the implementer can choose.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 16 repeats Task 13's refusal test

Line 224 tests the `load_benchmark_recipes` refusal that Task 13 (line 181) already covers. Keep one.

Reviewer: haiku-xhigh, run 1

### [NOTE] Public-set reviews write to the shared metrology store

Task 23 isolates its runs with `metrology.store_dir` (line 299). Task 21 does not. Its sandbox reviews appear to write `recipe_review` records to the default store (`src/squadron/metrology/store.py:62-63`). The real-work report filters by project, so they are not counted, but the shared store grows by about 100 records. Say whether that is intended.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several tasks cite no decision

Line 36 says each task cites its decision (D1–D9). Tasks 2, 3, 6, 9, 11, 13, 15, 17, 18, 26 and 27 cite none. The Part headings carry no D-reference for them either.

Reviewer: haiku-xhigh, run 1

### [NOTE] The pinned hashes in Task 3 are unverified

This review had no shell, so the recipe hash and the dedupe config key were not recomputed. Task 3's test fails at once if either is wrong.

Reviewer: haiku-xhigh, run 1

### [NOTE] `run_decision_stage`'s new failure return and verify wording have no test

Task 4 says behaviour does not change and needs no test task. It adds a `None` return on failure and the "the verifier's output" reason. No task tests that reason text. Name a test for it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The stage-field comments are also in `recipe_outcome.py`

Task 1 (line 54) updates the comments in `recipe_review_models.py`. The same two comments appear on `RecipeStageResult` here, which Task 5 edits, but no task names them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 13's report refusal should name the set-based report

Task 13 (line 181) says the `report` command refuses `verifiers`. `load_benchmark_recipes` runs only on the set-based path (line 82, through `run_report`). `--real-work` (lines 75-76) does not call it, and it must keep accepting `haiku-line-pass-verified`, or the D9 flag is unreachable from a recipe name. Say "the set-based report", and add a CLI test that `--real-work` still accepts the recipe.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 19 should say the base commit is a SHA

Task 19 (line 258) says to set `base_local` to "that sandbox's HEAD~1". The file holds full SHAs. Say the SHA from `git rev-parse HEAD~1`.

Reviewer: haiku-xhigh, run 2

### [NOTE] `ANSWERS.yaml` is not inside `martian/`

Task 25 (line 319) names `ANSWERS.yaml` among martian-relative paths. The file sits one level up, beside `20261122-martian/`. Give its full path.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 27's data check passes on a wrong path

The data directories are `src/squadron/data/pipelines` and `src/squadron/data/templates`. Run from the repo root with `data/pipelines/`, `git diff --stat` shows nothing, so the check passes whatever changed. Write the full paths.

Reviewer: haiku-xhigh, run 2

### [NOTE] The 50 public-PR reviews write no record, and the plan does not say so

The sandboxes are fresh `git init` repos with no remote, so the project identity lookup raises `MetrologyIdentityError` (metrology/identity.py:155), and the writer catches it at line 160. Task 21 therefore writes no `recipe_review` record. The ten-case worktrees come from real repositories, which normally have a remote, so their records would reach that project's real-work report. That is why Task 23 sets `metrology.store_dir`. The plan should state this, so that Task 21's success is not read as covering records.

Reviewer: haiku-xhigh, run 2

### [PASS] Every design test case maps to a task

Each line of the design's Test Cases section (slice lines 316-339) is covered by Task 6, 7, 9, 13 or 15. The one gap is the byte-level point above.

Reviewer: haiku-xhigh, run 2

### [PASS] The P6 substitution in Task 26 is workable

`fix-reviewed` takes `review-model` and `commit-to`, and `current` is a valid `commit-to` value (`benchmark/case_runners.py:28-29`). Its review steps have no `slice`, but a review with no slice saves to its step's target (`pipeline/actions/review.py`, `_save_target`), so Task 26's review-file check can be made.

Reviewer: haiku-xhigh, run 2

### [PASS] Separate judge calls do not overwrite each other

The dedupe step loads the existing `dedup_groups.json` before writing and clears a tool only under `--force`. Step 2 loads the existing `candidates.json` as well (lines 189-190). Judging `sq-verified-t` and `sq-verified-all-t` in separate calls therefore adds to the harness's results and does not replace them.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 16693 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 212
- Tokens — prompt / cached / cache write / completion / reasoning: 21459094 / 20758968 / 699912 / 366562 / not computed
- Duration: 1641.9 s
- Cost: $2.34
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- No test pins a no-verify review file byte for byte: fixed. Task 3 now pins the whole rendered Recipe section of the shipped `haiku-line-pass` before any code changes; Task 5's success line requires that pin to pass unchanged.
- The benchmark refusal cannot come from the existing refusal as written: fixed. Task 12 says `_refused_key` checks `verifiers` first and why; Task 13's recipe has `verifiers` and `dedupe` and no `repeat`.
- Part E tooling changes are committed under a docs message: fixed. Task 20 ends with its own `chore:` commit marker, covering Tasks 19 and 20.
- Ten-case results omit the verify cost and the sent/disputed counts: fixed. `e12.py` prints both (Task 24), and Task 25 names them for both case sets.
- The walkthrough's pipeline step is replaced without changing the design: fixed. The design's walkthrough step 2 now runs `fix-reviewed` in a scratch repository and gives the reason: `P6` implements and merges a slice. Task 26 points to it.
- Task 4's rename shadows `ok_runs` in `run_dedupe_stage`: fixed. Task 4 renames the local variable in the same step.
- The verify row's undecided count omits findings the verifier did not answer: rejected as a defect, test added. `parse_decisions` (`recipes/decisions.py`) sets UNDECIDED for every sent id the answer leaves out, so the decisions already hold them. Task 15's omitted-finding test now also checks the row's undecided count.
- `--disputed` is read as a category filter: fixed. Task 20 takes the option out before the positional arguments are read and makes any other `--` argument an error.
- A killed `convert.py` run truncates the shared harness data: fixed. Task 20 has `convert.py` write a temporary file and rename it.
- Task 12's success line contradicts its own bullet: fixed. The line now says which refusal lives in which file.
- Task 1 misses the comb-only comments in recipe_outcome.py: no change; a note asking for added material.
- Task 4's shared body has no place for `not_combed`: no parameter added, because the shared body records the failed stage and has the findings it was sent. Task 4 now says the verifier's wording is first reached in Task 15.
- The two-verifier test cannot run with the current helpers: no change; the rules for every task already say to extend the helpers.
- Task 15 does not test that stages run in `required_stages` order: no change; a note asking for added material.
- ANSWERS.yaml is not under martian/: fixed. Task 25 gives the path.
- "Correct the sandbox path" in RESULTS.md is imprecise: removed. The paragraph's path is right.
- The key of `ten-cases.json` is unspecified: no change; the scripts read only the values.
- `git worktree add` writes into the user's own repositories: fixed. Task 23 now says not to touch the working tree or branches; Task 24 already removes the worktrees and prunes.
- `convert.py`'s new option must be removed from positional argv first: fixed with the `--disputed` finding above.
- The "Disputed" table has no caption: no change; its `Disputed by` column identifies it, as in the design's example.
- Task 20 specifies more than the design needs: the table-splitting rules are removed. The width, the rename and the `\[` note stay, because each prevents a wrong or partial output file.
- Task 16 repeats Task 13's refusal test: removed from Task 16.
- Public-set reviews write to the shared metrology store: rejected. The sandboxes have no git remote, so those reviews write no record, as the last note of this review says.
- Several tasks cite no decision: fixed. The summary no longer says that every task cites one.
- The pinned hashes in Task 3 are unverified: no change. Both values were recomputed from the current code and match.
- `run_decision_stage`'s new failure return and verify wording have no test: no new test; Task 15's failure cases reach both. Task 4 says so for the wording.
- The stage-field comments are also in `recipe_outcome.py`: no change; a note asking for added material.
- Task 13's report refusal should name the set-based report: fixed. Task 13 says `report --set`. No `--real-work` test added.
- Task 19 should say the base commit is a SHA: fixed.
- `ANSWERS.yaml` is not inside `martian/`: fixed, as above.
- Task 27's data check passes on a wrong path: fixed. The paths now start at `src/squadron/`.
- The 50 public-PR reviews write no record, and the plan does not say so: no change; Task 21's success line counts output files only.
- Every design test case maps to a task: pass, no change.
- The P6 substitution in Task 26 is workable: pass, no change.
- Separate judge calls do not overwrite each other: pass, no change.
