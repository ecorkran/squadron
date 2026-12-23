---
docType: review
layer: project
reviewType: slice
slice: judge-pr-findings-before-posting
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261222
dateUpdated: 20261222
reviewedSha: 98f4578cb457a9446e8821eff042f178388bf7d1
reviewedBlob: dfdf6f23d7b4fae9dfaa43aab6635af8d3ef1da3
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
    chars: 28127
    sha256: e4c2482ebf0cf1f8619eae5566aeb09df50ebbbfd9d9c73215ceb993b080c047
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 29794
    sha256: cd0bffb80859da65ce3d5f33214bc2a53e1fc4037d9cc5acda0133b182d9da97
    whole: true
filesRead:
  - "src/squadron/review/saved_pr_review.py"
  - "src/squadron/review/postable_review.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/data/templates/comb.yaml"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/review/run_cost.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/codehost/models.py"
  - "tests/codehost/test_import_boundaries.py"
  - "src/squadron/review/pr_threads.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/models.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "src/squadron/pr/inputs.py"
  - "src/squadron/recipes/recipe_outcome.py"
searches:
  - "grep def call_comb|class CombCallResult|def parse_decisions|class StageModel|def stage_model|def builtin_template|class CombVerdict|class CombDecision|class RecallFinding|class PostableReview|def drop_findings|def post_review|class ScratchWorktree|def resolve_and_fetch_pull_request|def run_review_with_pr\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/{cli/commands/review_pr*.py,review/pr_*.py,review/run_cost.py,recipes/model_ref.py,recipes/comb_call.py,recipes/stage_config.py,config/keys.py,data/templates/comb.yaml} in /Users/manta/source/repos/manta/squadron"
  - "grep judge in /Users/manta/source/repos/manta/squadron/src"
  - "grep class WorktreeError|class ScratchWorktree|def __init__|def __enter__|def __exit__|def path|class CodeHostError|class ProviderError|class OperatorUnidentifiedError|def render_code_host_error in /Users/manta/source/repos/manta/squadron/src"
  - "grep JUDGE|judge_model|GATE|-gate\\.|-judge\\.|\\*-review|-review\\.\\*|\\{index\\}-review in /Users/manta/source/repos/manta/squadron/src"
  - "grep CONFIG_KEYS|def unset|def set_config|\"unset\"|Unknown config key|def get_config\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def resolve_and_fetch_pull_request|def render_code_host_error|class WorktreeError|class ScratchWorktree|def __init__\\(self, runner|_LOCK|def sweep|head_ref|changed_paths|head_sha|diff_range in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep -review\\.|-judge|-gate\\.|\\*-review|glob\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^from squadron\\.(metrology|recipes|codehost|cli|pipeline)|^import squadron\\.(metrology|recipes|codehost|cli) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^from squadron\\.review|^from squadron\\.recipes|^from squadron\\.metrology|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/__init__.py"
  - "grep from squadron\\.metrology|import squadron\\.metrology in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep from squadron\\.review|import squadron\\.review in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def save_review_result|archive|overwrite|unlink|rename\\(|replace\\(|\\.exists\\(|atomic in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep def _resolve_save_outcome|class SaveOutcome|def _exit_on|class CliPersist|NOT_PERSISTABLE|class SaveOutcomeKind|def run\\(self in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep Posted|total_findings|def compose_summary|squadron-finding|hidden|def unthreaded|class StructuredFinding|def level|class Severity|def verdict_from_severities in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep has tool_use = false|which is unset or empty|has no provider profile|CONFIG_KEYS|commands/sq|review_pr\\.py|len\\(CONFIG_KEYS|300 lines|line_count|source_line|--judge|_refuse_unusable_profile|check_recipe_members in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/COMMANDS.md,README.md,commands/sq/review.md,CHANGELOG.md,DEVLOG.md,docs/PR-MARKERS.md} in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{ANSWERS.yaml,out/*.json} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep len\\(CONFIG_KEYS\\)|sorted\\(CONFIG_KEYS|CONFIG_KEYS\\)\\s*==|set\\(CONFIG_KEYS\\)|CONFIG_KEYS\\.keys|for .* in CONFIG_KEYS|docs/COMMANDS|README in /Users/manta/source/repos/manta/squadron/tests"
  - "grep --from|--drop|--inline|review_pr\\b.*commands|sq review pr|--dry-run in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr.py"
  - "grep sol-r|opus-high|haiku-xhigh|truth|5 of 31|9 of 49|953|ANSWERS in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "list_files {ANSWERS.yaml,out/*.json,comb/**/*.json} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep COMB_TEMPLATE|comb-truth|out/|sol-r|opus-high|ANSWERS|judge\\.sh|OPENROUTER in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "list_files comb/* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep 5 of 31|9 of 49|of 31\\b|of 49\\b|one time in six|1 in 6|one in six in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files user/slices/95[0-9]-*.md in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep opus-high|sol-r|D6|real in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "grep tool_use = false|is unset or empty|no provider profile|could not read the code|verifier '|_refuse_verifiers|validate_recipe_review in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review-|\\-review\\.|glob\\(|reviews_dir|latest.*review in /Users/manta/source/repos/manta/squadron/src/squadron/pr"
  - "grep _REVIEW_FILE_GLOB\\s*=|REVIEW_FILE_GLOB in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep class ReviewResult|cost_usd|cost_basis|duration_seconds|turns|usage|prompt_tokens in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep setting_sources in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep against the diff and the code|judge PR findings|Judge PR findings in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep CONCERN|FAIL|cwd|sandbox|head in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "list_files martian-20261122/* in /Users/manta/.config/squadron"
  - "grep 389|[Jj]udge|diff and the code in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep -gate\\.|-judge\\.|-review\\. in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide"
  - "grep def (test_|).*judge|judge.*template|builtin_template\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep post_saved_review\\(|check_from_options\\(|post_review\\(|config\\\", \\\"list|config list|COMMANDS\\.md|CONFIG_KEYS\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def (call_comb|parse_decisions|stage_model|builtin_template|run_review_with_profile|drop_findings|post_review|resolve_and_fetch_pull_request|check_model_ref|render_code_host_error)\\b|class (ScratchWorktree|CombCallResult|StageModel|RecallFinding|CombVerdict|CombDecision|RunCost|PostableReview|Fetche\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{review_pr,review_pr_from,review_pr_judge,pr_judge,model_ref,comb_call,stage_config,recall_run_models,run_cost,review_client,keys}.py in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/test_import_boundaries.py in /Users/manta/source/repos/manta/squadron"
  - "grep 389|judge in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep class SaveOutcome|def _resolve_save_outcome|def _exit_on|class SaveOutcome|path: |-review\\.|-gate\\.|\\*-review|_review\\.\\*|-review\\.\\*|\\{index\\}-review in /Users/manta/source/repos/manta/squadron/src"
  - "grep judge_model|pr_judge|call_timeout_s|external_reviews_dir|REVIEW_PR in /Users/manta/source/repos/manta/squadron/src"
  - "grep glob\\(|rglob\\(|fnmatch|\\*-review|-review\\.\\*|-gate\\.|\\{index\\}-review|-review\\.code|\\.judge in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _REVIEW_FILE_GLOB\\s*=|def save_review_result|def review_filename|as_json|\\.json\"|suffix in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep _REVIEW_FILE_GLOB\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/review_ingest.py"
  - "grep class SaveOutcome|def _resolve_save_outcome|def _exit_on|SaveOutcome\\(|class CliPersist|def run\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^from squadron\\.(recipes|metrology|codehost|cli)|^import squadron\\.(recipes|metrology|codehost) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep has no provider profile|needs \\w+, which is unset|could not read the code|verifier '|tool_use = false in /Users/manta/source/repos/manta/squadron/tests"
  - "grep squadron\\.metrology|squadron\\.review|^from squadron\\.recipes in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep BENCHMARK_JUDGE_MODEL_KEY|REVIEW_CALL_TIMEOUT_KEY|\"review\\.external_reviews_dir\"|\"benchmark\\.judge_model\"|^[A-Z_]+_KEY = |^[A-Z_]+_KEYS?\\b.*=|def get_config|def set_config|_REGISTRY|KEYS:|unknown config in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep setting_sources|convention_root|CLAUDE\\.md|project_instructions in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep _SKIP_KEYS\\s*=|INJECT_CONVENTIONS_KEY\\s*=|\"review\\.inject_conventions\"|INJECT_CONVENTIONS_KEY: ConfigKey|inject_conventions in /Users/manta/source/repos/manta/squadron/src"
  - "grep RecallFinding\\(|def content_key|def recall_finding|include_bodies\\s*=|class FetchedRange|changed_paths:|head_ref:|head_sha:|def verdict_from_severities|Posted \\{|_Posted|hidden|def counts_text|def compose_summary in /Users/manta/source/repos/manta/squadron/src"
  - "grep Posted |findings\\. in /Users/manta/source/repos/manta/squadron/src/squadron/review/pr_comment.py"
  - "grep def verdict_from_severities|class StructuredFinding|def level|class Severity|class Verdict|CONCERN|FAIL =  in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "list_files {docs/COMMANDS.md,README.md,CHANGELOG.md,commands/sq/review.md,DEVLOG.md,docs/PR-MARKERS.md,project-documents/user/reference/review-recall-results/20261122-martian/*,project-documents/user/slices/953-*.md,project-documents/user/slices/954-*.md,project-documents/user/slices/387-*.md,project-documents\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def unset_config|\"unset\"|command\\(\"unset\"\\)|def unset in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/{ANSWERS,answers}*.yaml in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "grep 5 of 31|9 of 49|31|49|D6|sol-r|opus-high in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "grep ^## |^### |judge|--judge|## 20261|50 PRs in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep COMB_TEMPLATE|CONCERN|FAIL|sandbox|cwd in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "grep fail|FAIL in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "grep include_bodies\\s*=|include_bodies =|reads_files|_SKIP in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep squadron\\.metrology|from squadron import metrology in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^from squadron|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/__init__.py"
  - "grep ^from squadron|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep ^from squadron\\.review|^    from squadron\\.review in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep \\(955\\)|955 |slice 955|\\(954\\)|D14|D15 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep D14|D15|--drop|_Posted|staleness in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md"
  - "list_files project-documents/user/slices/955-*.md in /Users/manta/source/repos/manta/squadron"
  - "grep def project_config_path|def load_config|return .*project|\\.squadron|config\\.toml in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
turns: 121
promptTokens: 7631962
cachedTokens: 7161277
cacheWriteTokens: 470575
completionTokens: 287112
durationSeconds: 1186.1
costUsd: 1.290854
runId: run-20261223-p4-bb6ce1d2
squadronVersion: 0.26.0
findings:
  - id: F001
    severity: concern
    category: state
    summary: "A judged post that fails after the record is written leaves a record of a post that never happened"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:152-156"
  - id: F002
    severity: concern
    category: data-loss
    summary: "A `--from` file whose name lacks `-review.` makes the record overwrite the saved review"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:282-284"
  - id: F003
    severity: concern
    category: correctness
    summary: "The recovery D6 names cannot read the default markdown save"
    location: "src/squadron/review/saved_pr_review.py:94-107"
  - id: F004
    severity: concern
    category: uncategorized
    summary: "A judged post gates on a successful save, which the architecture forbids for posting"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:266"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F005
    severity: concern
    category: integration
    summary: "`call_comb` receives the wrong types, and no converter is named"
    location: "src/squadron/recipes/comb_call.py:64-72"
  - id: F006
    severity: concern
    category: walkthrough
    summary: "`sq config set`, `unset` and `get` raise KeyError for the new key, because the design never registers it"
    location: "src/squadron/config/manager.py:187-188"
  - id: F007
    severity: concern
    category: layering
    summary: "`review/pr_judge.py` gains a dependency on metrology, which the design's boundary statement leaves out"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:119-120"
  - id: F008
    severity: concern
    category: security
    summary: "Finding text reaches the judge with no containment, which the architecture requires for PR-derived text"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:584-586"
  - id: F009
    severity: concern
    category: correctness
    summary: "Threads from an earlier post stay open after a later judged post drops the finding"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:220-222"
  - id: F010
    severity: concern
    category: integration
    summary: "`judge_before_post` raises `typer.Exit`, which would end 388's watch loop"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:400-401"
  - id: F011
    severity: concern
    category: data-loss
    summary: "One record name serves two reviews, and a later judgement overwrites another review's record without archiving it"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:282-286"
  - id: F012
    severity: concern
    category: claim
    summary: "The D10 test cannot make a change to `comb.yaml` visible"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:415-416"
  - id: F013
    severity: concern
    category: proportionality
    summary: "D10 measures two judges across three entries, which more than the decision needs"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:354-375"
  - id: F014
    severity: concern
    category: proportionality
    summary: "The record repeats review fields and uses a subset of the cost fields that already exist"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:296-305"
  - id: F015
    severity: concern
    category: proportionality
    summary: "Sections repeat one another: the interfaces, the component list and the refusal tables are each stated two or three times"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:97-104"
  - id: F016
    severity: fail
    category: security
    summary: "The judge takes its conventions and config from the PR worktree"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:177-180"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F017
    severity: concern
    category: error-handling
    summary: "An answer that names only unknown ids is posted as undecided, which D6 forbids"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:270-274"
  - id: F018
    severity: concern
    category: data-integrity
    summary: "The dry-run hint posts drops with no record and no reasons"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:340-342"
  - id: F019
    severity: concern
    category: architecture
    summary: "A judged new review creates two scratch worktrees in one invocation"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:214-215"
  - id: F020
    severity: concern
    category: consistency
    summary: "`JUDGED_SEVERITIES` redefines a set the code already defines"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:121"
  - id: F021
    severity: concern
    category: testability
    summary: "The judge's public function hides its dependencies and its failure type"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:392-401"
  - id: F022
    severity: concern
    category: under-specification
    summary: "The judge's model alias is never chosen"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:347-349"
  - id: F023
    severity: concern
    category: proportionality
    summary: "The design is overweight: cut these before building"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:364-365"
  - id: F024
    severity: concern
    category: verifiability
    summary: "The walkthrough and the live-post criterion name no PR, so the live steps cannot run as written"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:443"
  - id: F025
    severity: note
    category: integration
    summary: "A new-review judge needs the saved file's path, which `save` does not return"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:142-152"
  - id: F026
    severity: note
    category: dry
    summary: "`JUDGED_SEVERITIES` duplicates `SCORED_SEVERITIES`"
    location: "src/squadron/review/models.py:44"
  - id: F027
    severity: note
    category: claim
    summary: "The design says the plan entry reads \"diff and the code\"; the plan already reads \"changed-file list and the code\""
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:182-183"
  - id: F028
    severity: note
    category: claim
    summary: "`ANSWERS.yaml` is not in the martian folder the design points to"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:68-70"
  - id: F029
    severity: note
    category: claim
    summary: "The risk figures are 953's predictions; the measured results in the same folder show less real among disputed findings"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:554-556"
  - id: F030
    severity: note
    category: under-specification
    summary: "D10 does not pin its reviewer or name the OpenRouter model `judge.sh` needs"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:361-369"
  - id: F031
    severity: note
    category: under-specification
    summary: "`judge_before_post` has no parameter for the injected review call that the tests depend on"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:392-397"
  - id: F032
    severity: note
    category: under-specification
    summary: "The shared alias check must keep 953's exact messages and the `recipe '<name>':` prefix"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:127-130"
  - id: F033
    severity: note
    category: walkthrough
    summary: "Walkthrough step 5 puts the wrong line last"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:493-495"
  - id: F034
    severity: note
    category: claim
    summary: "`kept` means two things"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:298-299"
  - id: F035
    severity: note
    category: failure-mode
    summary: "A truncated judge answer is not an enumerated failure"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:269-270"
  - id: F036
    severity: note
    category: walkthrough
    summary: "Several walkthrough steps can be run without the operator"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:458-462"
  - id: F037
    severity: note
    category: consistency
    summary: "D2 says the plan entry needs editing; it already reads \"changed-file list\""
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:182-183"
  - id: F038
    severity: note
    category: consistency
    summary: "`ANSWERS.yaml` is one level above the folder the design names"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:68-69"
  - id: F039
    severity: note
    category: consistency
    summary: "The D7 cost block omits three keys that `RunCost` emits"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:296-297"
  - id: F040
    severity: note
    category: consistency
    summary: "The frontmatter adds 430 and 953 beyond the plan entry"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:6-10"
  - id: F041
    severity: note
    category: consistency
    summary: "After a judged post the PR summary and the exit code can disagree"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:276-277"
  - id: F042
    severity: note
    category: architecture
    summary: "The PR comment now differs from the artifact, which the architecture says it must not"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:233-234"
---

# Review: slice — slice 389

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.6817 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.6045 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 34 → 24 findings | $0.0046 |

## Findings

### [CONCERN] A judged post that fails after the record is written leaves a record of a post that never happened

The data flow writes the record (line 152) before `post_review` (line 156). D7 says the file "always describes what is posted now" (312-313). But `post_review` can still refuse or fail after that write: identity refusal, a `CodeHostError` on the summary write, or a killed process (`src/squadron/cli/commands/review_pr_post.py:187`, `:216`). The result is a record claiming a judged post that never landed, with nothing to tell a later reader otherwise. Name the continuation: write the judgement before the post, then mark it posted only after `post_review` returns; or drop the "always describes what is posted" claim. Add a test line: "identity refusal after the record write → record marked not posted, or unchanged."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The record is written before the post, so a failed or killed post leaves a record of a post that did not happen" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:282-283)

D7 says the record is "Written before any host write", and D7 also promises "the file always describes what is posted now" (`:312-313`). `post_review` can exit 1 after the record is written: a rejected or timed-out summary write (`cli/commands/review_pr_post.py:111-113`) or a rejected thread write (`:163-164`). The record then describes a post that never happened. The write is also not atomic: a kill during the write truncates the earlier record, which `:315` says must stay. Fix: write the record to a temp file in the same directory and `os.replace` it. After a failed post, either remove the new record or mark it `posted: false`. Name which one, and what a killed run leaves behind.

### [CONCERN] A `--from` file whose name lacks `-review.` makes the record overwrite the saved review

Read literally, "`-review.` replaced by `-judge.` and the extension `.json`" leaves `saved.json` unchanged, so the record is written onto the `--from` file, destroying the review that success criteria 428-429 require to stay byte-identical. The test line at 538-539 says `saved.judge.json`, so the prose and the test disagree and D7 never states the fallback. `str.replace` also rewrites every `-review.` in the name, and GitHub repository names may contain `-review.`, so a qualified name can be mangled. State the fallback (insert `.judge` before the extension), replace only the first occurrence, and refuse when the record path equals the review path.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A renamed saved review is overwritten by its own judge record" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:282-284)

The rule "`-review.` replaced by `-judge.`, extension `.json`" maps `saved.json` to `saved.json`. For a `--from` file without `-review.` in its name, the record would replace the saved review. That breaks the "saved review is byte-identical" criterion (`:428-429`), and the next `--from` would fail. The test at `:538-539` expects `saved.judge.json`, which contradicts the rule. Fix: state the fallback (stem plus `.judge.json`), and refuse when the record path equals the review path.

### [CONCERN] The recovery D6 names cannot read the default markdown save

D6 (243-245) says a failed judge leaves the saved review so the operator can post it "with `--from` … without paying for the review again." A default `sq review pr` saves markdown (`use_json` defaults to false, `src/squadron/cli/commands/review_pr.py:264`), and `load()` reads only JSON: `_read_json` raises "is not JSON … Save the review with `sq review pr --json`." On the default path the recovery D6 promises fails, and the operator pays for a new review. Fix: make the judge-failure message name `--json` when the save was markdown, or have the judged path save JSON. Add a test line: "judge fails on a markdown review → message names `--json`; `--from` on that file exits 1."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The recovery message points to `--from`, which refuses a markdown save" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:243-245)

D6 says a judge failure leaves the review saved so the operator can "post it with `--from` … without paying for the review again". `--from` reads only JSON: `saved_pr_review._read_json` rejects markdown with "is not JSON … Save the review with `sq review pr --json`" (`review/saved_pr_review.py:94-102`). A new review saves markdown by default (`review_pr.py:264`, `:401`; `review/persistence.py:1003`). So the recovery path fails for a default run. Walkthrough step 8 runs `--judge` on the default format. Fix: refuse `--judge` without `--json` in the first D6 table, before the review runs.

### [CONCERN] A judged post gates on a successful save, which the architecture forbids for posting

The architecture says "posting does not gate on a successful save" (197-199). D6 refuses the judged post when the save failed or was "skipped" (266). Today's `review_pr` posts after a failed save (`src/squadron/cli/commands/review_pr.py:495-507`), so with `--judge` the same host failure posts or not depending on one flag. The "skipped" row is also unreachable: `--no-save` is refused with `--judge`, and no other path skips the save. Choose one: judge the review in memory and, when the save failed, put the record where the review would have gone with the failure printed; or keep the gate and record the departure from 197-199.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A judged post refuses to run when the save failed; the architecture says posting never gates on a save" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:266)

The D6 table refuses a judged post when the save failed. The architecture's "Posting is a separate, explicit write" section says posting does not gate on a successful save, and `review_pr.py:495-507` already posts after a failed save. The design departs from that principle without naming the exception. Bringing it back in line means a judged post with no saved file needs another record location, which changes D7. Either keep the gate and record the exception in 380, or define where the record goes for an unsaved review.

### [CONCERN] `call_comb` receives the wrong types, and no converter is named

`call_comb` takes `findings: list[RecallFinding]` and `changed: str`. The data flow (142-147) passes the review's `StructuredFinding`s (`summary`, free-text `category`, no `title` or `content_key`) and `fetched.changed_paths`, a tuple. `RecallFinding` requires `title`, `content_key`, `category: ReviewCategory | None`, and `finding_id`, and `render_findings` reads `f.title` (`comb_call.py:47-53`). No converter is named, and `review/pr_judge.py` may not import `recipes/`, so the conversion belongs in the CLI module. A category outside the enum raises `ValueError` from `ReviewCategory(...)`, which nothing catches. The tuple also breaks the "pyright clean" criterion (447). Name the converter (using `metrology.recall_run_models.content_key` and `None` for unknown categories), join `changed_paths`, and give the `ScratchWorktree` arguments that line 145 omits (`record`, `run_id`, `checkout_cwd`).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The call contract does not match the code it calls" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:146-147)

(a) `changed=fetched.changed_paths` passes a `tuple[str, ...]` (`codehost/models.py:163`), but `call_comb` takes `changed: str` (`recipes/comb_call.py:74`). The prompt would show a Python tuple repr, and pyright would fail, which the Technical Requirements (`:447`) require to be clean. Fix: join the paths with newlines.
(b) `call_comb` takes `RecallFinding`s, which need `content_key`, `title` and `category`. A saved review holds only `StructuredFinding`s (`review/models.py:76-93`: `summary`, string `severity`). The existing converter `recall_findings` (`recipes/recipe_outcome.py:212-228`) takes `ReviewFinding`s, and the design says `review/pr_judge.py` may not import recipes. The design names no conversion and no home for it. Fix: name a conversion in the CLI module.

### [CONCERN] `sq config set`, `unset` and `get` raise KeyError for the new key, because the design never registers it

The design defines only the constant `REVIEW_PR_JUDGE_MODEL_KEY` (126-127). `set_config`, `unset_config` and `get_config` all raise `KeyError` for keys absent from `CONFIG_KEYS` (`manager.py:113-114`, `:187-188`, `:212-213`). Walkthrough steps 1, 2 and 9 and the "names the key" refusal cannot run from a clean install. Add a `ConfigKey(name=…, type_=str, default=None, description=…)` entry in `config/keys.py`, following `BENCHMARK_JUDGE_MODEL_KEY` (D9 cites it), and name it in Development Approach step 2 (572).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`review.pr_judge_model` has no ConfigKey entry, so `sq config set` fails" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:126-127)

`set_config` and `get_config` raise `KeyError` for any key missing from `CONFIG_KEYS` (`config/manager.py:113-114`, `:187-188`). The design lists only the constant. Add a `ConfigKey` entry as `benchmark.judge_model` has (`config/keys.py:758-761`): type `str`, default `None`, with a description. Also state that the key is read from the checkout, not the worktree (see the FAIL above).

### [CONCERN] `review/pr_judge.py` gains a dependency on metrology, which the design's boundary statement leaves out

The design says `review/pr_judge.py` imports nothing from `codehost` or `recipes` (120, 133-134), and the boundary test checks only `codehost` and `squadron.pr` (`tests/codehost/test_import_boundaries.py:29`). But the pure rules take `RecallFinding`, `CombDecision` and `CombVerdict` from `metrology.recall_run_models` (102). Today `review/` imports nothing from `metrology/`, while `metrology/` imports `review` in 24 files, and `metrology/__init__.py` imports `capture`, which imports `review`. The first `review → metrology` edge creates a package cycle and runs against the arch's "types flow from adapter to review." Give `review/pr_judge.py` its own verdict and finding types, and convert to the metrology types in the CLI module.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`review/pr_judge.py` makes the review package depend on metrology" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:102)

`review/` imports nothing from `metrology/`, but `metrology/` imports `review/` in 24 files. The design's `judged_findings` and `dropped_ids` take `RecallFinding` and `CombDecision` from `metrology.recall_run_models` (`:102`). Importing that module runs `metrology/__init__.py`, which loads `capture`, `store` and the rest. The design says `review/` imports nothing from `recipes/` or `codehost/` and says nothing about metrology. The existing boundary test would not catch this, so the layering would break silently. Fix: keep the pure functions on plain types (sent ids, and a verdict enum defined in `review/pr_judge.py`), and convert `CombDecision` in the CLI module.

### [CONCERN] Finding text reaches the judge with no containment, which the architecture requires for PR-derived text

Line 586 says a finding's text "goes into the judge prompt as data." Findings quote the PR's code and comments, so this is PR-provided text reaching a model with read tools. The architecture requires containment, not a label: an outer fence longer than any fence run inside the content, and neutralizing the label, with the policy in one place (`380-arch.pull-request-workflow.md:280-289`). `render_findings` emits the text unfenced (`comb_call.py:47-53`). A string literal or PR comment could tell the judge to drop the finding that flags it. Apply the same fence and neutralizing policy to the `findings` input. That changes the rendered input, not the template, so D10 must measure the fenced input.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Findings reach the judge's prompt with no containment" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:584-586)

The architecture's "Prompt inputs from the PR" section requires the builder to contain PR-derived text in a model prompt: a fence longer than any fence run inside, with the label neutralized. The design says the finding text goes into the prompt "as data" and names no containment. Findings quote PR code and PR text, so injected instructions in a PR comment can reach the judge. Adding fences would change the prompt D2 measured. Fix: decide. Either add containment and let D10 re-measure, or say why these findings need none.

### [CONCERN] Threads from an earlier post stay open after a later judged post drops the finding

D5 says a DROP is "in no thread." 387 skips a finding that already has the operator's thread (`src/squadron/review/pr_threads.py:123-139`, `AlreadyPosted`), so a finding threaded by an earlier post (unjudged, or a judged run on another review) stays open after a later judged post drops it. Squadron never resolves or replies (`380-arch.pull-request-workflow.md:69-73`). Walkthrough step 7 (503-509) checks only the new summary and comments, so it can pass while an open thread for a dropped finding remains. Say so in D5 and the Risk section, scope step 7 to the new post, and add a test line: "finding threaded by an earlier post, dropped by a later judged post → thread left open and reported."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A re-post can leave threads for findings the record now says were dropped" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:312-313)

387 posts threads once per finding and "reopens nothing" (`project-documents/user/architecture/380-slices.pull-request-workflow.md:266-267`), and squadron never resolves or edits threads. A later judged post at the same head that drops a finding it threaded earlier leaves that thread open on the PR, while the record and the summary say it was dropped. "The file always describes what is posted now" is therefore false for threads. Fix: say so in D7 and Risk, and let the record list which threads predate the run.

### [CONCERN] `judge_before_post` raises `typer.Exit`, which would end 388's watch loop

388 polls many PRs unattended (`380-arch.pull-request-workflow.md:363-364`). A helper that raises `typer.Exit(1)` for one PR's judge failure ends the whole loop unless 388 catches the exit per PR. The integration criterion (456) says 388 can call it "without another change here," which holds only if 388 knows to catch click's `Exit`. Return a result (a judged review, or a failure carrying the reason and the saved path). The CLI prints it and exits 1; 388 skips that PR and logs it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "388 cannot call `judge_before_post` as written" (project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:400)

`judge_before_post` raises `typer.Exit(1)` on a judge failure. 388's success criterion says "a review that fails is reported with its PR and error, and the pass continues with the next" (`380-slices.pull-request-workflow.md:294`). A typer exit ends the watch loop. Integration Requirement `:456` claims 388 needs no change here, which is false. Fix: return a failure value from `judge_before_post` and let the CLI decide to exit. The watch loop then reports the PR and moves on.

### [CONCERN] One record name serves two reviews, and a later judgement overwrites another review's record without archiving it

`pr-42-review.code.md` and `pr-42-review.code.json` both map to `pr-42-judge.code.json`. Walkthrough step 8 does exactly this: step 5's record for the JSON review is overwritten by the markdown review's judgement (510-515), and the design accepts that. A re-review with `--json` also overwrites the saved review (the old file is archived by `archive_existing_review`, `src/squadron/review/persistence.py:920-940`), but the record stays beside the new review and describes the old review's ids. This contradicts "one file per judged post" (State Management, line 160) and "always describes what is posted now" (312-313). The project's convention for overwrites is archive-before-overwrite (issue #73); D7 overwrites with no archive. Key the record on the review (its full file name, or its format plus `reviewed_sha`), or archive the prior record with the same helper, and write atomically so "an earlier record stays" (315) holds when a write fails.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The D10 test cannot make a change to `comb.yaml` visible

The test asserts the judge sends `builtin_template("comb")`. The measurement points at the same file (`COMB_TEMPLATE` in `…/20261122-martian/comb.py:12`). Edit the template and both sides move together, so the test still passes while RESULTS.md describes a prompt that no longer ships. Record `builtin_template_hash("comb")` (`src/squadron/recipes/stage_config.py:59-61`) in the RESULTS section and ANSWERS entry, and add a test that fails when the shipped hash differs from the measured one.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D10 measures two judges across three entries, which more than the decision needs

D10 runs 50 PRs through three harness entries with two judges, and requires six metrics per judge plus a dropped-fail split. 388 needs one answer: whether the judge is on by default. RESULTS.md calls sol-r "the most selective and the cheapest" (line 336). The plan rates this slice 3/5 effort (`380-slices.pull-request-workflow.md:336`). Cut to sol-r alone against the no-judge baseline, and add opus-high only if sol-r loses too many real findings. Name the reviewer (see the D10 NOTE).

Reviewer: haiku-xhigh, run 1

### [CONCERN] The record repeats review fields and uses a subset of the cost fields that already exist

Each decision repeats `severity`, `category`, `summary` and `location` from the saved review. `review_file` repeats the filename, and `schema_version` has no reader. The `cost` object omits `cached_tokens`, `cache_write_tokens` and `reasoning_tokens`, which `RunCost.json_fields()` already renders (`src/squadron/review/run_cost.py:115-127`), so the design introduces a second cost shape. Cut `category`, `location`, `review_file` and `schema_version`; keep `id`, `verdict`, `reason` and `summary`; reuse `RunCost.json_fields()`. Keep `pr`, since a reader of the record alone must learn which PR it concerns.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Sections repeat one another: the interfaces, the component list and the refusal tables are each stated two or three times

Interfaces Required (97-104) restates Prerequisites and the component list (110-131). Consumes from Other Slices (411-416) repeats Interfaces Required. Included (59-71) repeats the component list. Success criteria 432-434 restate the D6 tables, and the test list repeats the D5 rows. Keep one interface list (Integration Points), keep the component list as the only file list, and let the D6 tables carry the refusals. About 590 lines is heavy for one flag and one module.

Reviewer: haiku-xhigh, run 1

### [FAIL] The judge takes its conventions and config from the PR worktree

D2 runs the comb with `cwd` set to the scratch worktree and no `convention_root`. `run_review_with_profile` reads the conventions file from `convention_root`, or from `inputs["cwd"]` when that is unset (`review/review_client.py:771`). The comb's `output: decisions` is not a groups template, so `_inject_file_contents` runs (`review_client.py:284-299`), and the conventions block sits outside the `include_bodies` guard. Config is read from the same place: `get_config(..., cwd=worktree)` merges `<worktree>/.squadron.toml` (`config/manager.py:46-48`, `:88-106`). A PR can therefore set `review.inject_conventions = true` in its own file, although the default is False (`config/keys.py:326-329`), and then place its own AGENTS.md or CLAUDE.md in the judge's prompt. The architecture's "Which tree rules load from" section says every convention input comes from the checkout and only the code comes from the worktree. Here a PR author can steer the judge that decides which of their findings get posted. Fix: pass `convention_root=checkout_cwd` through `call_comb`, and read the injection and limit config from the checkout. The config part needs `run_review_with_profile` to take a config root separate from its tool root.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An answer that names only unknown ids is posted as undecided, which D6 forbids

`parse_decisions` sets `any_line` on any parseable decision line, then fills every sent id with UNDECIDED (`recipes/decisions.py:77-81`). `DecisionParse.is_empty` (`:52-55`) is therefore false when the judge answers only unknown ids. A judge that writes `F01: DROP` for `F1` (zero-padded), or renames ids, answers none of the sent findings. Every finding is then posted, exit 0, with one WARNING. That is the "posting everything unjudged" D6 rejects, reached silently. The test at `:534-535` locks in the success result. Fix: count an answer as present only when at least one sent id gets a decision. Anything else is "no decision line", which exits 1 with nothing posted. Add a test for "all lines name unknown ids".

Reviewer: haiku-xhigh, run 2

### [CONCERN] The dry-run hint posts drops with no record and no reasons

The hint `--from FILE --drop …` posts without `--judge`. D1 says "Without it no new code runs", so no record is written. The Value and D5 say the record is where the reasons are read, but for this path the reasons exist only in the dry run's stderr. Fix: point the hint at the `--judge` command (a second model call, with the verdicts possibly different), and say that this is the cost.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A judged new review creates two scratch worktrees in one invocation

The architecture's "Fetching without checkout" section states an invariant of one scratch worktree per review invocation. The design creates the reviewer's worktree (removed at `review_pr.py:475-482`) and then a second one at the same `fetched.head_ref` for the judge. The judge needs a worktree even with `--no-tools`, because the comb always has read tools. Fix: create one worktree in `review_pr` before the review, keep it through the judge, and remove it in the same `ExitStack`. Or amend the invariant and say why.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `JUDGED_SEVERITIES` redefines a set the code already defines

`review/models.py:44` already defines `SCORED_SEVERITIES` as the CONCERN and FAIL set that "a recipe's combs see and a recall run is scored on". `review/addressed/models.py:27` has `CONCERN_PLUS_SEVERITIES` for the same two. The design adds a third definition. The judge must send the same set the comb was measured on, and the project rules say to define such a value once. Fix: reuse `SCORED_SEVERITIES`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The judge's public function hides its dependencies and its failure type

The signature has no review-call or runner parameter, yet Technical Requirements (`:450`) say the review call is injected and faked, and the test plan uses "the fake process runner". `ScratchWorktree` (`codehost/worktree.py:248-256`) needs `runner`, `record`, `run_id` and `checkout_cwd`, but the design writes only `ScratchWorktree(fetched.head_ref)` (`:145`). For a new review, the source of `review_file` is `persist.paths` (`cli/commands/review_recipe.py:42-58`), which the design does not mention. The D6 cost print needs `ProviderError` and `RunCost.from_error`, and the design names neither. Fix: add the injected call, the runner and the run id to the signature, and name the exception handling.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The judge's model alias is never chosen

D9 says the documentation names "the alias D10 measured best", and walkthrough step 2 says "the alias D10 recommends". D10 gives no selection rule, and its last paragraph (`:374-375`) defers the decision to 388. The docs (`docs/COMMANDS.md`, README, `commands/sq/review.md`) cannot be written. Fix: state the rule, for example the alias with the better precision gain at a stated recall loss, or name the alias now.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The design is overweight: cut these before building

Cut, in order of size:
1. D10 measures two judges across three entries, plus a dated RESULTS section and ANSWERS.yaml. The plan asks only for with and without the judge. Measure the alias the design recommends, and use 953's stored votes for the other.
2. The 10-step walkthrough restates the Success Criteria and Test Cases. Keep only the live steps.
3. The Risk Assessment restates D6 and D10.
4. `schema_version` has no reader. Cut it.
5. The D8 "To post exactly this" hint is a new mechanism. Cut it if finding 7 is accepted with the `--judge` command.
6. D2's recipes paragraph (`:189-192`) and D5's rejected-line paragraph (`:233-234`) are rejected alternatives. Cut each to one sentence.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The walkthrough and the live-post criterion name no PR, so the live steps cannot run as written

The criterion "One recorded live `--post --inline --judge` on a real PR" and the walkthrough both say "an open PR you can comment on", with `<n>` throughout. Steps 1–4, 6 and 10 post nothing: refusals, a `--json` save, a dry run and file reads. The agent runs those itself: `sq config unset review.pr_judge_model` then `sq review pr <n> --post --judge` (expect exit 1), `sq review pr <n> --json`, `sq review pr <n> --post --inline --from <file> --judge --dry-run`, and `jq` on the record. Steps 5, 8 and 9 publish comments, so the design must name the PR, or the command that selects one. Step 9 also exercises a refusal, not a judge failure, so name a provider error, such as a bad key, for that case.

Reviewer: haiku-xhigh, run 2

### [NOTE] A new-review judge needs the saved file's path, which `save` does not return

`judge_before_post` takes `review_file`, but on a new review `persist.run` returns a `SaveOutcome`, and the path sits in `CliPersist.paths` (`src/squadron/cli/commands/review_recipe.py:42-58`). Name where the path comes from and that the judge runs only on `SAVED`.

Reviewer: haiku-xhigh, run 1

### [NOTE] `JUDGED_SEVERITIES` duplicates `SCORED_SEVERITIES`

The design says "concern and fail, defined once" (121). `SCORED_SEVERITIES` already holds the same two values. Reuse it, or say why the judge's set must be separate.

Reviewer: haiku-xhigh, run 1

### [NOTE] The design says the plan entry reads "diff and the code"; the plan already reads "changed-file list and the code"

The plan entry says "against the changed-file list and the code at the reviewed sha" (`project-documents/user/architecture/380-slices.pull-request-workflow.md:306-307`). Drop the "it is edited" sentence; the plan already matches D2.

Reviewer: haiku-xhigh, run 1

### [NOTE] `ANSWERS.yaml` is not in the martian folder the design points to

The file is at `project-documents/user/reference/review-recall-results/ANSWERS.yaml`, one level above `20261122-martian/`. Name the path (D10 line 370 has the same ambiguity).

Reviewer: haiku-xhigh, run 1

### [NOTE] The risk figures are 953's predictions; the measured results in the same folder show less real among disputed findings

The design cites 953's predicted 5 of 31 and 9 of 49. RESULTS.md (lines 384-386) measured 2 of 45 real on the public set and 1 of 49 on the ten cases. Cite the measured numbers, and note that the Risk section's "one time in six" is a prediction.

Reviewer: haiku-xhigh, run 1

### [NOTE] D10 does not pin its reviewer or name the OpenRouter model `judge.sh` needs

"The default code review model" is not set anywhere: `default_model_code` defaults to None (`src/squadron/config/keys.py:121-126`). The Mitigation section (561-562) says D10 measures "the reviewer 388 will use," which 388 has not chosen. `judge.sh` takes an OpenRouter model id as its third argument (`…/20261122-martian/judge.sh:3`), and the design says "the judge model of the earlier entries" without naming it. Name the reviewer alias (the stored votes used `haiku-xhigh`, per `…/20261122-martian/README.md:43`) and the OpenRouter id.

Reviewer: haiku-xhigh, run 1

### [NOTE] `judge_before_post` has no parameter for the injected review call that the tests depend on

Technical Requirements (450) says the review call is injected and faked. The signature has no review-call parameter, and `call_comb` needs one (`src/squadron/recipes/comb_call.py:64-72`). Add `review_call` with `run_review_with_profile` as its default, so tests need no module patching.

Reviewer: haiku-xhigh, run 1

### [NOTE] The shared alias check must keep 953's exact messages and the `recipe '<name>':` prefix

`tests/recipes/test_model_ref.py` pins `recipe 'checked': verifier 'ver-ghost'` (234), `verifier 'ver-blind' has tool_use = false` (250), and `verifier 'ver-1' needs {KEY_VARIABLE}` (275). `_refuse` adds the recipe prefix. The shared function must return the reason, with the recipe wrapper adding its prefix and the judge wrapper adding none. The design should say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough step 5 puts the wrong line last

D8 (line 329) prints "Saved judge verdicts to …" during the judge call, before `post_review` prints the summary URL and the `Threads:` counts. "Stderr ends with `Saved judge verdicts to …`, the summary URL and the `Threads:` counts" has the order reversed.

Reviewer: haiku-xhigh, run 1

### [NOTE] `kept` means two things

The record's `counts.kept` and the `Judge (…)` line count judged findings kept, with notes excluded. `_Posted K of T` (`src/squadron/review/pr_comment.py:69-70`) counts everything posted, notes included. A reader comparing step 5's summary with step 6's record sees 3 and 4. Rename the record field (for example `judged_kept`) or state the difference.

Reviewer: haiku-xhigh, run 1

### [NOTE] A truncated judge answer is not an enumerated failure

An answer cut off at the output limit parses as partial, so the missing ids become `UNDECIDED` and are posted unjudged, and D6 never names the case. If the provider reports a stop reason for output limits, treat it as a D6 failure; otherwise say that a partial answer is accepted.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several walkthrough steps can be run without the operator

Only the live posts (steps 5, 8, and the live run) write to the PR, and an operator's go-ahead is right for those. Steps 1–4, 6, 7, 9 and 10 are local, read-only, or refusals that the agent can run where `gh` is authenticated. Say which steps the agent runs.

Reviewer: haiku-xhigh, run 1

### [NOTE] D2 says the plan entry needs editing; it already reads "changed-file list"

`project-documents/user/architecture/380-slices.pull-request-workflow.md:305-307` already says "against the changed-file list and the code at the reviewed sha … not shown the diff". The sentence "it is edited to say" describes a change already made. Delete it.

Reviewer: haiku-xhigh, run 2

### [NOTE] `ANSWERS.yaml` is one level above the folder the design names

The file is at `project-documents/user/reference/review-recall-results/ANSWERS.yaml`, not inside `20261122-martian/`. Give its full path.

Reviewer: haiku-xhigh, run 2

### [NOTE] The D7 cost block omits three keys that `RunCost` emits

`RunCost.json_fields()` (`review/run_cost.py:115-127`) emits nine keys. The example lists six and leaves out `cached_tokens`, `cache_write_tokens` and `reasoning_tokens`. The design says `RunCost` supplies the cost fields, so show all nine, or use `json_fields()` directly.

Reviewer: haiku-xhigh, run 2

### [NOTE] The frontmatter adds 430 and 953 beyond the plan entry

The plan's 389 entry lists 387 and 382 (`380-slices.pull-request-workflow.md:331`). Both extra slices are shipped and the code is used, so this is harmless. Align the plan or note the difference.

Reviewer: haiku-xhigh, run 2

### [NOTE] After a judged post the PR summary and the exit code can disagree

The PR summary can read PASS while `sq review pr` exits with the unjudged FAIL code. 388 posts unattended and may read the exit code. Say so in 388's design, or make the exit follow the posted verdict.

Reviewer: haiku-xhigh, run 2

### [NOTE] The PR comment now differs from the artifact, which the architecture says it must not

The architecture's Envisioned State says drawing the comment and the artifact from the same findings "keeps the comment and the artifact from disagreeing". The slice plan requires the judged post to be a subset, so the design is following the plan. Record the exception in the architecture so the principle is not read as absolute.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 33362 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 121
- Tokens — prompt / cached / cache write / completion / reasoning: 7631962 / 7161277 / 470575 / 287112 / not computed
- Duration: 1186.1 s
- Cost: $1.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
