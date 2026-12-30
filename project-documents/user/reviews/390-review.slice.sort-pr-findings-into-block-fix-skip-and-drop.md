---
docType: review
layer: project
reviewType: slice
slice: sort-pr-findings-into-block-fix-skip-and-drop
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: aaaa74cc908e42c0fec40402dbce87760e76bdf0
reviewedBlob: ed281ceeb655da76b0291e8163a6e84066e56de8
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md"
    chars: 27113
    sha256: 0ad869424537dd07c034ac5c635fc181de76f30a13140a76e0308052c6a17508
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 30319
    sha256: cc301ec7077e9ea61a6882d58e8db8c09266e3d5a153ebfc487c646ad171ab6e
    whole: true
filesRead:
  - "src/squadron/recipes/pr_judge.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/decisions.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/triage4.yaml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/triage_pr.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/triage_set.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e18.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py"
  - "src/squadron/review/postable_review.py"
  - "src/squadron/review/saved_pr_review.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/cli/commands/review_pr_start.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/review/pr_threads.py"
  - "src/squadron/review/pr_unthreaded.py"
  - "src/squadron/review/pr_thread_placement.py"
  - "src/squadron/cli/commands/review_pr_inline.py"
  - "src/squadron/review/pr_markers.py"
  - "tests/codehost/test_import_boundaries.py"
  - "src/squadron/review/default_reviewer.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/diff_files.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/review/coverage.py"
  - "src/squadron/cli/commands/review.py"
  - "tests/review/test_templates.py"
  - "tests/review/test_tool_exclusions.py"
  - "tests/providers/codex/test_agent.py"
  - "src/squadron/cli/commands/review_progress.py"
  - "src/squadron/review/builders/code.py"
  - "src/squadron/data/models.toml"
  - "tests/benchmark/recall/test_decisions.py"
  - "src/squadron/data/templates/comb.yaml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "CHANGELOG.md"
searches:
  - "list_files src/squadron/**/*.py in ."
  - "grep merged_verdict_from_severities|neutralize_marker|classify_review_model|describe_cut_files|cap_sections|omit_all|split_diff_by_file|PR_JUDGE_MODEL|pr_judge_model|REVIEW_PR_JUDGE_MODEL_KEY|max_total_injection_bytes|max_file_size_bytes in src"
  - "list_files src/squadron/{review,recipes,cli/commands,config,codehost}/**/*.py in ."
  - "list_files src/squadron/data/templates/*.yaml in ."
  - "list_files project-documents/user/reference/review-recall-results/**/* in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in ."
  - "grep triage4|sort-findings|judge_pr|triage_pr|triage_set|e18\\.py|sort_set in /Users/manta/source/repos/manta/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep pr_judge|PR_JUDGE|judge_model|REVIEW_PR_JUDGE|--judge|judge_review|apply_judgement|run_judge|JudgeRecord|judged_findings|check_judge_options|drop_findings|new_review_retry|CombVerdict\\.(KEEP|DROP)|VERDICT_WORDS|parse_decisions in /Users/manta/source/repos/manta/squadron"
  - "grep pr_judge|PR_JUDGE|pr_judge_model|--judge|judge_review|apply_judgement|run_judge|JudgeRecord|judged_findings|check_judge_options|new_review_retry|CombVerdict\\.(KEEP|DROP)|VERDICT_WORDS|parse_decisions|changed_paths= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep pr_judge_model|PR_JUDGE|judge_model|REVIEW_PR_JUDGE in /Users/manta/source/repos/manta/squadron/src"
  - "grep pr_judge_model|PR_JUDGE|--judge|sq review pr.*judge in /Users/manta/source/repos/manta/squadron"
  - "grep pr_judge|PR_JUDGE|judge in /Users/manta/source/repos/manta/squadron/tests/config"
  - "grep judge|pr_judge in /Users/manta/source/repos/manta/squadron/tests/cli/test_refusal.py"
  - "grep class CombVerdict|class CombDecision|UNDECIDED|KEEP|class RecallFinding in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep class Verdict|class Severity|UNKNOWN|class StructuredFinding|def level|COVERAGE_CATEGORY =|SCORED_SEVERITIES in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep data/templates|data_dir\\(\\)|load_all_templates|glob\\(\"\\*\\.yaml\"\\)|templates/\\*\\.yaml|COMB_TEMPLATE_NAME in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\s*\\\"?sonnet\\\"?\\s*[:=]|sonnet-high\\b|\\\"sonnet\\\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\[aliases\\.(sonnet|haiku)[a-z0-9-]*\\]|^\\[aliases\\.sonnet\\] in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep list_templates\\(\\)|builtin_dir|sort-findings|== \\{\"|template_names|len\\(list_templates|expected_templates|BuiltinReviewTemplate in /Users/manta/source/repos/manta/squadron/tests"
  - "grep sonnet56|1,?405|sonnet-high-1|pr_judge_before_posting|alias|triage4|sort in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/comb/triage4*/*.json in ."
  - "grep 1,?405|1405 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "grep (?:\\\\n|^)\\W{0,6}F\\d+\\W{0,6}(?:Block|Fix|Skip|Drop|block|fix|skip|drop)\\b.{0,20} in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb/triage4-sonnet56"
  - "grep \\\\n\\s*F\\d+[^\\\\\\n]{0,40}?\\b(BLOCK|FIX|SKIP|DROP)\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb/triage4-sonnet56"
  - "grep def _run_git_diff\\b|def _run_git_diff\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep GIT_TIMEOUT|_TIMEOUT_S\\s*=|git_timeout|TIMEOUT_S\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class FetchedRange|diff_range|head_sha|head_ref|changed_paths|class ScratchWorktree|def __init__|def __enter__|def path|class PullRequestRecord in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep timeout in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/refs.py"
  - "grep def _exit_on|UNKNOWN|Exit\\(code in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def _exit_on|Unknown config key|def exit_code_for|def verdict_exit in /Users/manta/source/repos/manta/squadron/src"
  - "grep def model_allows_tools|def resolve_model_alias|def require_known_model|def model_effort|raise UnknownModelAliasError|def get_all_aliases in /Users/manta/source/repos/manta/squadron/src/squadron/models/aliases.py"
  - "grep requires --post|needs a model|pr_judge_model|--from requires|judge is unset|nothing to judge|Judge \\(|Verdict: |judge_review\\(|changed_paths= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep 390|Sort PR findings|Block|Skip in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep pr_judge_before_posting|sonnet56|sort in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "list_files project-documents/user/reference/review-recall-results/*.md in ."
  - "grep 248|236|sonnet56-123|triage4|BLOCK|Skip|critical or high in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep 248|236|sort|Block|BLOCK|triage4|sonnet56 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep from squadron\\.recipes|import squadron\\.recipes in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def is_judge|is_judge\\b.*=|judge.*output|class ReviewTemplate|def list_templates in /Users/manta/source/repos/manta/squadron/src/squadron/review/templates/__init__.py"
  - "grep list_templates|sorted\\(.*templates|len\\(.*templates|\"comb\"|'comb' in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Deliberately NO tool_exclude_patterns in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates"
  - "grep def set_|def unset|except KeyError|Exit\\(|Unknown|not a known|unknown config in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/config.py"
  - "grep verdict in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_progress.py"
  - "grep verdict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/background_review.py"
  - "grep ^model:|^output:|^name:|^setting_sources:|^allowed_tools:|^permission_mode:|^judge: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates"
  - "list_files work/cases.json in /Users/manta/.config/squadron/gauntlet-20261223"
  - "list_files batch123/sonnet-high-1.jsonl in /Users/manta/.config/squadron/gauntlet-20261223"
  - "list_files work/sonnet-high-1/*.json in /Users/manta/.config/squadron/gauntlet-20261223"
  - "grep \\\\nF\\d+[^\\\\]{0,200}(?:\u2014|\u2013| - )\\s*\\**(?:BLOCK|FIX|SKIP|DROP)\\**[.!]?\\s*\\\\n in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb/triage4-sonnet56"
  - "grep \\\\nF\\d+\\W{0,4}(?:BLOCK|FIX|SKIP|DROP)\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/comb/triage4-sonnet56"
  - "grep judge in /Users/manta/source/repos/manta/squadron/tests/cli/conftest.py"
  - "grep pr_judge_model|REVIEW_PR_JUDGE|judge_model=|set_config|CONFIG_KEYS in /Users/manta/source/repos/manta/squadron/tests/cli/pr_judge_support.py"
  - "grep likel|effect|severity|how often|trigger in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/comb.yaml"
  - "grep def (unset|remove|delete)_config|def set_config|raise KeyError|CONFIG_KEYS\\[key\\]|if key not in CONFIG_KEYS in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep judge in /Users/manta/source/repos/manta/squadron/src"
  - "grep pr_judge_model|PR_JUDGE|REVIEW_PR_JUDGE in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/review/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/recipes/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/commands/review_pr*.py in /Users/manta/source/repos/manta/squadron"
  - "grep class CombVerdict|class CombDecision|UNDECIDED|class RecallFinding in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep from squadron\\.recipes|import squadron\\.recipes in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def merged_verdict_from_severities|def drop_findings|class PostableReview|def post_review|def neutralize_marker|class SummaryOnlyReason|SKIPPED|def describe_cut_files|def cap_sections|def omit_all|def split_diff_by_file|max_file_size_bytes|max_total_injection_bytes in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _run_git_diff|def _truncate|exclude_patterns|def inject_files|_SKIP_KEYS = in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep classify_review_model|def stage_model|def unusable_alias_reason|def missing_key_reason in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"sonnet\"|sonnet-high-behavior|\"haiku\"|^sonnet|^\\[sonnet|^\\[haiku|^\\[sonnet-high-behavior in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/sonnet-high-behavior* in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\[?\"?(sonnet|haiku)\"?\\]?\\s*(:|=|$)|^\\s*(sonnet|haiku)\\s*:\\s*$|^\\[(sonnet|haiku)\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sonnet-high\\b|\\bsonnet\\s*=|\\[aliases\\.sonnet|\\\"sonnet\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep judge|Exit\\(|exit_code|verdict|def |requires --post|needs --post|--post in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep judge|--post|requires|refuse\\(|Exit|exit|verdict in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_from.py"
  - "grep judge|--post|background|refuse\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_start.py"
  - "grep def _exit_on|def _exit_code|Verdict\\.(FAIL|UNKNOWN|CONCERNS)|code=2|code=1|code=0|use_json =|output: str|\"--json\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def _exit_on|def exit_code_for|def exit_for_verdict in /Users/manta/source/repos/manta/squadron/src"
  - "grep parse_decisions|decisions_by_finding|VERDICT_WORDS|judge_record_path|JudgeRecord|JudgeDecision|Judgement\\(|dropped_ids|check_judge_options|judge_review\\(|call_comb\\(|SummaryOnlyReason\\.|plan_threads\\(|thread_body\\(|unthreaded_block\\(|compose_summary\\( in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep (?i)(^|[\\s*_\\`\\-\\[])(keep|drop|skip|fix|block)\\s+[a-z] in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/fixtures/decisions"
  - "list_files project-documents/user/reference/review-recall-results/**/{triage4.yaml,e18.py,triage_set.py,judge_pr.py,triage_pr.py,sort_set.py,RESULTS.md,ANSWERS.yaml} in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{triage4.yaml,comb.yaml,sort-findings.yaml,judge-findings-addressed.yaml} in /Users/manta/source/repos/manta/squadron"
  - "grep change|render|findings|diff|exclude|git in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/triage_pr.py"
  - "grep ^from|^import|def |judge_pr|triage_pr|render|shape|json in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/triage_set.py"
  - "grep ^from|^import|triage_pr|judge_pr|def |sonnet|model in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py"
  - "grep background in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep class FetchedRange|diff_range|head_sha|head_ref|changed_paths in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/models.py"
  - "grep def reviewed_marker|def thread_marker|def neutralize_marker in /Users/manta/source/repos/manta/squadron/src/squadron/review/pr_markers.py"
  - "grep judge|post|refus|REFUSED|not supported|cannot be used in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_background.py"
  - "grep judge|--post|background.*post|post.*background in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_background_pr_end.py"
  - "grep judge|JUDGE_FAILED|judge_failed in /Users/manta/source/repos/manta/squadron/src"
  - "grep --judge in /Users/manta/source/repos/manta/squadron"
  - "grep describe_cut_files\\(|DiffFileInjection\\.from_files|def from_files|def cut|def omitted in /Users/manta/source/repos/manta/squadron/src"
  - "grep use_json|\"--json\"|output: str = |output_path|\"--output\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep def refuse|def check_from_options|requires --post|--from requires in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_from.py"
  - "grep class ReviewCall|ReviewCall = |def run_review_with_profile|setting_sources_override|convention_root in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep 236|248|\\b110\\b|\\b190\\b|\\b1,?405\\b|\\b123\\b|sonnet in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "list_files project-documents/user/reference/review-recall-results/20261223-gauntlet/*sonnet-high-1* in /Users/manta/source/repos/manta/squadron"
  - "list_files gauntlet-20261223/* in /Users/manta/.config/squadron"
  - "list_files **/*sonnet-high-1* in /Users/manta/.config/squadron/gauntlet-20261223"
  - "grep sonnet-high-1 in /Users/manta/.config/squadron/gauntlet-20261223/run-all.sh"
  - "grep sonnet-high-1 in /Users/manta/.config/squadron/gauntlet-20261223/batch123.sh"
  - "grep def write_new_file|os\\.replace|tempfile|O_EXCL|rename|fsync|def archive_existing_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep def write_new_file|def archive_existing_review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep -judge\\.|\\*-judge|judge\\.\\*|\\.json\\.json in /Users/manta/source/repos/manta/squadron/src"
  - "grep def test_|pr_comment|postable_review|saved_pr_review|REVIEW_PACKAGE|glob|rglob|walk|recipes in /Users/manta/source/repos/manta/squadron/tests/codehost/test_import_boundaries.py"
  - "grep (?i)F\\d+\\W{0,6}(keep|drop)\\s+[a-z]\\w* in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/fixtures/decisions"
  - "grep (keep|drop)[^\\\\\"]{0,3}[a-z] in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/fixtures/decisions/claude-opus-high-307-haiku-xhigh-1.json"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/triage-20261224/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/**/triage-20261224* in /Users/manta/source/repos/manta/squadron"
  - "grep 390|Sort PR|UNDECIDED|undecided|no answer|Block|Skip in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep 957 in /Users/manta/source/repos/manta/squadron/DEVLOG.md"
  - "grep 957 in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep REVIEW_RUN_OPTIONS in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ReviewFinding\\(|location=|severity=|COVERAGE_CATEGORY in /Users/manta/source/repos/manta/squadron/src/squadron/review/coverage.py"
  - "grep COMB_TEMPLATE_NAME|def builtin_template|data/templates|\"templates\"|templates_dir|def load_all_templates in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^## \\[|^## \\d|^## v|^## Unreleased in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep Unknown config key in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep BLOCK|FIX|SKIP|parse|decisions|UNDECIDED|re\\.compile|def triage_one in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/triage_pr.py"
  - "grep api_key_env|\"sdk\"|name=\"sdk\"|sdk\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep PROFILES|\\\"(anthropic|claude|default|sdk)\\\"|name=\\\"sdk\\\"|ProviderType\\.SDK|api_key_env= in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep judge in /Users/manta/source/repos/manta/squadron/src/squadron/mcp_server"
  - "grep pr_judge_before_posting in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
turns: 196
promptTokens: 19745060
cachedTokens: 19104715
cacheWriteTokens: 640125
completionTokens: 352063
durationSeconds: 1478.5
costUsd: 2.180418
runId: run-20261227-p4-4c026509
squadronVersion: 0.26.6
findings:
  - id: F001
    severity: concern
    category: security
    summary: "PR-authored diff reaches the judge with no containment, and its answer can turn FAIL into PASS"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:550"
  - id: F002
    severity: concern
    category: configuration
    summary: "Removing `review.pr_judge_model` silently changes existing users' judge and leaves a config line only a hand edit can remove"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:199"
  - id: F003
    severity: concern
    category: tests
    summary: "Existing tests that this design breaks are not named"
    location: "tests/config/test_cli_config.py:194"
  - id: F004
    severity: concern
    category: correctness
    summary: "The parse-parity claim names the wrong parser, and its rule is new"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/triage_pr.py:23"
  - id: F005
    severity: concern
    category: duplication
    summary: "D4 re-implements the diff sizing that `review_client.py` already has"
    location: "src/squadron/review/review_client.py:675"
  - id: F006
    severity: concern
    category: contract
    summary: "Re-judged findings leave threads that contradict the summary, and tools cannot see the change"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:294"
  - id: F007
    severity: concern
    category: error-handling
    summary: "D4's git-diff failure contract cannot be met by reusing the review's diff helper"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:216"
  - id: F008
    severity: concern
    category: consistency
    summary: "A background `--judge` job reports the reviewer's verdict while its exit code follows the sorted verdict"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:83"
  - id: F009
    severity: concern
    category: tests
    summary: "The new template fails the built-in template classification test"
    location: "tests/review/test_tool_exclusions.py:62"
  - id: F010
    severity: concern
    category: verification
    summary: "Walkthrough step 7 names no folder, and the scorer prints zero rows without an error"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:515"
  - id: F011
    severity: concern
    category: measurement
    summary: "The D11 pass rule and the scorer disagree about UNDECIDED and about severity"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:364"
  - id: F012
    severity: concern
    category: scope
    summary: "The D11 bar is 230; the slice plan says 236"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:364"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Overweight: duplicated output, parallel answer types, an unrequested \"Not sorted\" list, and extra RESULTS metrics"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:326"
  - id: F014
    severity: concern
    category: alignment
    summary: "The posted verdict can differ from the saved review's verdict"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:240-242"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F015
    severity: concern
    category: integration
    summary: "The four answers can't be carried by the comb parser's types"
    location: "src/squadron/recipes/decisions.py:20"
  - id: F016
    severity: concern
    category: integration
    summary: "The hidden list still carries the coverage finding and can't rank Blocks first"
    location: "src/squadron/review/pr_unthreaded.py:65-72"
  - id: F017
    severity: concern
    category: integration
    summary: "Sorted answers have no path into the thread planner or the thread text"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:288-293"
  - id: F018
    severity: concern
    category: sequencing
    summary: "`--judge` without `--post` needs two guards the design doesn't name"
    location: "src/squadron/cli/commands/review_pr.py:600-613"
  - id: F019
    severity: concern
    category: accuracy
    summary: "`classify_review_model` does not refuse a recipe"
    location: "src/squadron/recipes/model_ref.py:97-98"
  - id: F020
    severity: concern
    category: error-handling
    summary: "An unanswered finding reads the same as a judged Fix in the post"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:346-347"
  - id: F021
    severity: concern
    category: architecture
    summary: "`apply_sort` and `PostableReview` form an import cycle"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:113-118"
  - id: F022
    severity: note
    category: under-specification
    summary: "The four-word parse's return type is unspecified"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:124"
  - id: F023
    severity: note
    category: under-specification
    summary: "Trial scripts and the results file are ambiguous"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:376"
  - id: F024
    severity: note
    category: behavior
    summary: "The exit-code statement omits the unsaved case, and `--from --judge` exits 0 on FAIL"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:240"
  - id: F025
    severity: note
    category: tests
    summary: "Test Cases omit three handled behaviors"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:520"
  - id: F026
    severity: note
    category: error-handling
    summary: "Reason text has no length cap, and an oversize summary fails the post after the judge has run"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:276"
  - id: F027
    severity: note
    category: under-specification
    summary: "`--from --judge` needs a post flag passed in, not only a changed refusal"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:171"
  - id: F028
    severity: note
    category: structure
    summary: "`review_pr.py` is already past the size guideline, and the design adds to it"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:576"
  - id: F029
    severity: pass
    category: architecture
    summary: "Dependency directions and import boundaries hold"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:136"
  - id: F030
    severity: pass
    category: dependencies
    summary: "Prerequisite symbols and the `sonnet` alias match the design"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:92"
  - id: F031
    severity: pass
    category: templates
    summary: "The new template's inputs and loading match the trial and the loader"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:181"
  - id: F032
    severity: note
    category: accuracy
    summary: "D5's exit-code rule leaves out the save-outcome rule"
    location: "src/squadron/cli/commands/review.py:550-553"
  - id: F033
    severity: note
    category: alignment
    summary: "`--from --judge --post` posts a FAIL and still exits 0"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:241-242"
  - id: F034
    severity: note
    category: proportionality
    summary: "The print listing duplicates the record file (cut candidate)"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:323-341"
  - id: F035
    severity: note
    category: tests
    summary: "A markdown review cannot be retried, and the design doesn't test it"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:539-540"
  - id: F036
    severity: note
    category: nfr
    summary: "The new `git diff` call has no named timeout"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:216"
  - id: F037
    severity: note
    category: docs
    summary: "The harness folder is not named in the walkthrough"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:515"
  - id: F038
    severity: note
    category: consistency
    summary: "D2 says only three things differ from `triage4.yaml`, but the `model:` key goes too"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:181-184"
  - id: F039
    severity: note
    category: integration
    summary: "Which verdicts mean \"hold\" for 388 is not stated"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:414-415"
  - id: F040
    severity: note
    category: integration
    summary: "`--from --judge` refuses a file whose completeness is unknown, and the design doesn't say so"
    location: "src/squadron/cli/commands/review_pr_from.py:91-92"
  - id: F041
    severity: note
    category: sequencing
    summary: "Preview and post each rerun the judge"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:494-507"
  - id: F042
    severity: note
    category: docs
    summary: "Release classification"
    location: "project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:579"
---

# Review: slice — slice 390

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $1.0763 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $1.0998 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 26 → 21 findings | $0.0043 |

## Findings

### [CONCERN] PR-authored diff reaches the judge with no containment, and its answer can turn FAIL into PASS

The template puts the diff under `## The change` as bare `{change}` text (`triage4.yaml:74-76`, copied by D2 at line 181). The diff is the PR author's text, and a comment in it can argue a finding away. The design's own risk section says "a wrong answer can now turn FAIL into PASS" (550-552) and defers the outside-contributor case to 388 (556-558). The architecture says PR-supplied text is untrusted and reaches the model only in a fenced block the builder owns, with an outer fence longer than any run inside the content and the label neutralized (380 lines 282-291: "Containment is the builder's job, not the label's"). This design adds a second prompt path with none of that, and the findings text quotes PR code too. Fix: fence `change` and the findings text under the same containment policy, and state it in D2 and D4.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The PR's diff goes into the verdict gate unfenced" (project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:550-552)

The judge's `change` input is the PR's diff as plain text (lines 206-207). Risk (lines 550-552) says a comment in the diff can argue a finding away and turn FAIL into PASS. Mitigations (lines 554-558) are the record, D11 and 388's design, and none constrains the input. The architecture's "Prompt inputs from the PR" rule requires PR-written text to reach the model as one labeled fence whose outer fence is longer than any inner run, because "containment is the builder's job." The diff is PR-written text, and `review_client.py:627` puts it in a plain fence. Either fence and label it, which changes D2's measured input and means re-running D11, or record the risk as accepted in the architecture's terms. The same exposure exists in 389's judge and in the review itself.

### [CONCERN] Removing `review.pr_judge_model` silently changes existing users' judge and leaves a config line only a hand edit can remove

389 told users to set this key (`CHANGELOG.md:78`). After the change, `load_config` logs one "Unknown config key" warning and ignores the value (`src/squadron/config/manager.py:98,106`). `--judge` then runs `sonnet` with no message at the point of use, which the project rule against silent fallbacks forbids. `unset_config` raises `KeyError` for the key (`src/squadron/config/manager.py:212-213`), so the CLI cannot remove the line, and D3 has the CHANGELOG tell the user to edit the file by hand. Fix: `--judge` refuses, naming the removed key, when the raw user or project config still sets it, and `sq config unset` keeps working for it. The check must read the TOML directly, because the merged config drops the key.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A stale config key silently changes the judge's model on upgrade" (project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:199-201)

`review.pr_judge_model` shipped in 0.26.2 (CHANGELOG.md:75-78). An operator who set it, say to `sol-r`, will have `--judge` call `sonnet` after the upgrade. The only signal is the generic `Unknown config key ... — ignoring` warning (`config/manager.py:98`, `:106`), which doesn't mention the model. The design also hands the fix to the operator ("delete the line by hand"). The project rule is "Never use silent fallback values. Fail explicitly," and the architecture says "Never surprise the operator." The fix is one check: `--judge` refuses while the removed key is set and names the line to delete. That is the single special case the design declined, and it is worth adding.

### [CONCERN] Existing tests that this design breaks are not named

Line 572 says 389's keep/drop tests are rewritten and 384's and 387's stay. It does not name the tests that pin the removed key or the changed refusals, so an implementer could finish with a red suite:
- `tests/config/test_cli_config.py:194-197` sets and reads `review.pr_judge_model`.
- `tests/config/test_keys.py:22,303,358-364` imports and asserts the key's entry.
- `tests/cli/pr_judge_support.py:17,95` imports `REVIEW_PR_JUDGE_MODEL_KEY` and calls `set_config` with it through `configure_judge`, which the judge fixtures use (`tests/cli/conftest.py:310-323`).
- `tests/cli/commands/test_review_start_failures.py:245-252` pins "--judge requires --post" and "--judge needs a model: ... is unset".
- `tests/cli/test_review_pr_judge_options.py:46` expects `--judge` without `--post` to be refused, which D1 reverses.
- `tests/recipes/test_pr_judge.py:80-83` and `tests/cli/test_review_pr_judge_run.py:135` pass `changed_paths`, which D4 replaces.

Fix: list these in Implementation Notes, and say the judge harness stops setting the removed key.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Removing `review.pr_judge_model` breaks eight test modules the design doesn't list" (tests/cli/pr_judge_support.py:17)

The design removes `REVIEW_PR_JUDGE_MODEL_KEY` (`config/keys.py:36`, `:755-764`) and says only "389's tests of keep and drop are rewritten" (line 572). These also reference the key: `tests/cli/pr_judge_support.py:17,95` (the fixture base for the judge tests, so one import error fails every judge module); `tests/cli/commands/test_review_start_failures.py:25,100,252`; `tests/cli/test_review_background_pr_end.py:15,121`; `tests/cli/test_review_pr_judge_from.py:18,379`; `tests/cli/test_review_pr_judge_new.py:19,305`; `tests/cli/test_review_pr_judge_options.py:12,33,61,98,104,120` (which also calls `check_judge_options(post=...)`); `tests/config/test_cli_config.py:194-197`; `tests/config/test_keys.py:22,361-364`. `tests/recipes/test_pr_judge.py` and `tests/cli/test_review_pr_judge_apply.py` also pin `CombVerdict`. Each needs a line saying what it becomes.

### [CONCERN] The parse-parity claim names the wrong parser, and its rule is new

The design says the four-word comb grammar "reads all 1,405 answers stored from the trial as the trial's own parser did" (351-352). The trial's parser is `LINE` (`triage_pr.py:23`): case-sensitive uppercase words, with the verdict word directly after the id only and no verdict-at-end form. The comb grammar is case-insensitive (`src/squadron/recipes/decisions.py:89`) and also reads verdict-at-end lines (`:33-37`). D10's capital-or-separator rule (353-354) is a third rule that neither parser has. I checked the 50 outputs in `comb/triage4-sonnet56/` and found no mixed-case or verdict-at-end answers, so those parse the same. The 123-review outputs are not in the repo, and no document contains "1,405". Fix: say the rule is new, and add a test that parses each stored `raw_output` (the trial's JSON keeps it, `triage_pr.py:53`) and asserts equality with its stored `decisions`. Test Requirements (455) asks only that the parse not fail.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The "trial's own parser" named for D10 is a different regex" (project-documents/user/slices/390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md:351-354)

D10 says the four-word grammar reads all 1,405 stored answers "as the trial's own parser did." The trial did not use the comb grammar. Its parser is the case-sensitive regex at `project-documents/user/reference/review-recall-results/20261122-martian/triage_pr.py:23`: `^\W*(F\d+)\b\W*?\b(BLOCK|FIX|MENTION|SKIP|DROP)\b[\s*:—–-]*(.*)$`. It accepts only capital words and lists MENTION. D10's rule (lowercase accepted before a separator) is neither parser. D11's pass gate (lines 364-366) depends on this parser, so the design should name the trial regex as the reference and list the stored outputs where the two differ. The 1,405 count can't be checked here because the `triage-20261224` outputs aren't in the repo.

### [CONCERN] D4 re-implements the diff sizing that `review_client.py` already has

Line 119 adds to `review/diff_files.py` "the function that makes the prompt's diff text (D4)", and D4 (209-215) describes a per-file cap, a total-size omission, a WARNING and a cut-file notice. The review path already does all of that: it splits and caps sections, applies `_add_injection`'s total-limit check with `omit_all` as fallback and a WARNING (`review_client.py:619-625, 685-698`), and calls `describe_cut_files` (`:731-734`). Fix: extract that block into a function that both the review and the judge call, and do not write a second copy.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D4 adds a second diff-injection path beside the one the review already has" (src/squadron/review/review_client.py:675-698)

The review already splits the diff per file, caps each section at `review.max_file_size_bytes`, omits the diff past `review.max_total_injection_bytes`, builds the `DiffInjection`, logs the WARNING, and prepends `describe_cut_files` (`review_client.py:610-628`, `675-698`, `732-734`). D4 asks for a new function in `review/diff_files.py` that does the same. The architecture's "one review engine ... inherits every fix" rule makes that a drift risk, for example for the #278 fix. The existing `_run_git_diff` (`review_client.py:780-808`) can't be reused as-is: it applies exclusions, returns `None` on failure instead of raising, and has no timeout. The design should extract the size-and-omit branch into one function both paths call, and say that the judge's git call is separate: unfiltered, raising `JudgeError`, with a named timeout.

### [CONCERN] Re-judged findings leave threads that contradict the summary, and tools cannot see the change

D7 says an old thread "keeps its text and the updated summary has the current answer" (294-296). The code does not surface that change to a tool. A finding with a matching thread goes to `AlreadyPosted` (`src/squadron/review/pr_threads.py:173-175`), and the hidden list reads only `plan.summary_only` (`src/squadron/review/pr_unthreaded.py:65-72`), so it appears in neither. Two cases follow. A finding that was Fix (thread says "does not block") and is now Block has no `blocks: true` entry anywhere. A finding that was Block (thread says "blocks merge") and is now Skip keeps an open blocking thread while the summary and reviewed marker say PASS. Squadron never resolves threads (architecture lines 74-76), and 390 promises tools "threads that say whether they block" (lines 414-417). Fix: say which source a tool reads when a thread disagrees, and put a Block that has a contradicting older thread into the hidden list with `blocks: true`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D4's git-diff failure contract cannot be met by reusing the review's diff helper

D4 says a diff git cannot compute is a `JudgeError`, and Test Cases line 536 adds timeouts. The existing helper, `_run_git_diff`, returns `None` on a non-zero exit (`src/squadron/review/review_client.py:805-807`), on an empty diff (808) and on OSError (809-811). It takes no timeout. The review path treats `None` as "nothing changed" (`review_client.py:680-683`), which would give the judge an empty change. `run_judge` has no diff step today, and its only `ProcessTimedOutError` catch wraps the worktree (`src/squadron/cli/commands/review_pr_judge.py:126`). Fix: run `git diff FetchedRange.diff_range` through the injected runner with `timeout=GIT_QUERY_TIMEOUT_SECONDS`, as `src/squadron/codehost/refs.py:244` does. Raise `JudgeError` on a non-zero return and on `ProcessTimedOutError`, and log a WARNING. The architecture requires every git call bounded by the existing timeout (380 line 239) and every named failure logged at WARNING or higher (380 lines 140-144).

Reviewer: haiku-xhigh, run 1

### [CONCERN] A background `--judge` job reports the reviewer's verdict while its exit code follows the sorted verdict

D1 lets `--background` take `--judge` (line 176), and D5 says the exit code uses the sorted verdict (240-242). The Excluded section says the background record keeps the reviewer's verdict (83-85). For the same run, `note_saved` records `result.verdict` and severity counts from the unsorted findings (`src/squadron/cli/commands/review_progress.py:183-193`). So `sq runs wait --json` can show CONCERNS with counts while the job exits 0, or FAIL with a PASS record. The agreement criterion (433-434) covers only the judge record. Fix: pass the sorted verdict and counts to `job.saved`, or refuse `--background` with `--judge` until that is done.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new template fails the built-in template classification test

`test_every_builtin_template_is_classified` requires every `data/templates/*.yaml` to appear in `EXCLUDING_TEMPLATES` or `NON_EXCLUDING_TEMPLATES` (lines 34-44, 62-71). `sort-findings.yaml` is in neither, so the test fails. Adding it to `NON_EXCLUDING_TEMPLATES` also requires a reason, and the YAML body must contain the exact phrase "Deliberately NO tool_exclude_patterns" (lines 89-94). D2 (181-184) describes only the name, description and header differences. Fix: add the entry, and keep the phrase in the template's header in D2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Walkthrough step 7 names no folder, and the scorer prints zero rows without an error

Step 7 runs `e18.py <folder with sort_set.py's output>` and expects the `sonnet56-123` table. `e18.py` reads `T / name / f"{case['name']}.json"`, with `name` from its SETS table (`project-documents/user/reference/review-recall-results/20261122-martian/e18.py:21,31`). The folder therefore needs a `sonnet56-123/` subfolder. `triage_set.py` writes straight into OUT_DIR (`triage_set.py:17-22`), and the design does not say sort_set writes into `<folder>/sonnet56-123/`. With a bare folder, every review is skipped (`e18.py:31-33`) and the scorer prints "sonnet56-123: 0 of N reviews" (line 55) with no error.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The D11 pass rule and the scorer disagree about UNDECIDED and about severity

The rule counts bugs "in Block or Fix" (364). The shipped code treats UNDECIDED as Fix (346-347), and 315-316 stores it as such. `e18.py` gives UNDECIDED its own pile (line 10), counts each bug under its best pile (line 52), and prints UNDECIDED separately (56-59). A bug whose only answer is UNDECIDED is therefore a miss in the scorer but is posted as Fix. Severity is inconsistent too: D11 says "high-severity" (364-365, 371), the walkthrough expects "0 critical or high" (517-518), and `e18.py:11` checks critical and high. Fix: state that UNDECIDED counts as Fix in the criterion, and use one severity word throughout.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The D11 bar is 230; the slice plan says 236

The plan's criterion is "236 of the 248 bugs in Block or Fix" (`project-documents/user/architecture/380-slices.pull-request-workflow.md:365-366`). The design lowers it to 230 with a margin of 6 "for run-to-run variation" (364-366). The margin is asserted, not measured. Fix: keep 236, or state that the design lowers the plan's figure and give the measured variation that justifies it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Overweight: duplicated output, parallel answer types, an unrequested "Not sorted" list, and extra RESULTS metrics

Cut or defer:
- D9 prints every answer on stderr (326-336), and the record file holds the same entries (D8, 301-321). The walkthrough reads both. Keep one line with counts, the verdict and the saved path.
- Five types carry one (answer, reason) per id: `Judgement`, `FindingSort`, `SortDecision`, the record's `JudgeDecision` and `CombDecision`. Keep one in `review/` and let `Judgement` hold it, or drop `Judgement`.
- D6's "Not sorted" section (265-267) lists notes and passes that nobody acts on. Keep only the coverage finding, or drop the section.
- D11's RESULTS table adds "the share of findings with the trial's answer" (372-373), which the plan does not ask for.

The plan's criteria (plan lines 360-367) need none of these.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The posted verdict can differ from the saved review's verdict

D5 puts the sorted verdict in the posted summary, the reviewed marker, the record and the exit code, while "the saved review keeps the reviewer's verdict." The architecture says the comment is composed "from the same ReviewResult the artifact is written from ... Drawing both from the same structured findings is what keeps the comment and the artifact from disagreeing" (arch lines 197-199). The plan's success criterion ("the saved review is unchanged") pulls the other way, so the Project Manager has to decide between them. The design should name that decision and say what a reader of the artifact sees beside a different posted verdict.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The four answers can't be carried by the comb parser's types

`VERDICT_WORDS` maps to `CombVerdict` (`decisions.py:20-23`), and `_parse_line` returns `CombDecision(verdict=CombVerdict)` (`decisions.py:89-93`). `CombVerdict` has only KEEP, DROP and UNDECIDED (`metrology/recall_run_models.py:44-47`), and `CombDecision.verdict` is typed to it (`:139-143`). `decisions_by_finding` is typed the same way (`recipes/kept_findings.py:72-74`). The design says the grammar "takes a word table" (line 124) and that `recipes/sort_call.py` has "the four-word parse" (line 127). That is two parse homes and no type for BLOCK, FIX or SKIP. The design must say how the grammar returns a generic answer type while the comb's `CombDecision` reads stay unchanged, which the design requires (lines 80-82) and which its parser tests pin (lines 453-454).

Reviewer: haiku-xhigh, run 2

### [CONCERN] The hidden list still carries the coverage finding and can't rank Blocks first

`_listed` keeps any summary-only entry whose reason is in `_LISTED_REASONS` and whose level is FAIL or CONCERN, sorted by the reviewer's severity (`pr_unthreaded.py:22-26`, `65-72`). The coverage finding is CONCERN with `location=None` (`review/coverage.py:103-109`), so it gets reason NO_LOCATION and is listed today. D7 says the hidden list holds only Block and Fix, Blocks first (lines 297-298). Neither holds with the current code: a reviewer's fail-level Fix would sort above a concern-level Block, and the coverage finding would still be listed. The design needs a sorted-only rule: list Block and Fix, rank by answer, and leave the no-judge output unchanged.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Sorted answers have no path into the thread planner or the thread text

D7 needs each Block or Fix thread to open with `[blocks merge]` or `[does not block]`, and Skip to get no thread. Today `plan_threads(findings, added, existing, pr_key, sha, model)` takes no sort (`review/pr_threads.py:150-157`), `thread_body` takes no answer (`pr_threads.py:87-95`), and `place_finding` sees one finding (`review/pr_thread_placement.py:34`). The design names the files (lines 121-122) but not the new parameters, nor whether SKIPPED is set in `plan_threads` or in `place_finding`. Tests call `plan_threads` positionally and `thread_body` by keyword (`tests/review/test_pr_threads.py:69-96`), so a required new parameter breaks 387's tests. The new parameters need defaults.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--judge` without `--post` needs two guards the design doesn't name

In `review_pr.py`, `apply_judgement` and `verdict = review.verdict` run only inside `if post:` (lines 600-613). The exit code comes from `result.verdict` (line 598) unless the judge reassigns it. So `--judge` alone would not write the record, would not sort the exit code, and would exit on the reviewer's verdict. In `review_pr_from.py`, `post_saved_review` calls `post_review` unconditionally (line 129), and `check_from_options` refuses `--from` without `--post` (line 61). D1 and the Data Flow (lines 142-144) show the guard, but no change is named. The success criterion for zero host writes (lines 438-439) fails against the code as it stands. The design should say: pass `post` into `post_saved_review`, call `post_review` only under it, and build the `PostableReview` outside the `if post` branch.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `classify_review_model` does not refuse a recipe

D3 (lines 196-197) says a recipe's name "is refused with a message that says so, by `classify_review_model`." For a recipe it returns `RecipeRef` (`model_ref.py:97-98`). It raises only for an unknown name or a name that is both a recipe and an alias (`:93-96`, `:100-102`). The refusal therefore has to be coded in `check_judge_options` with an `isinstance(ref, RecipeRef)` check. The refusal-table row (lines 406-407) and walkthrough step 1 (lines 474-478) depend on it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An unanswered finding reads the same as a judged Fix in the post

The plan fixes the treatment ("a finding the pass does not mention is treated as Fix"), and the design follows it. But D6 lists an UNDECIDED finding under "Worth fixing" with no reason line (line 279), and D7 gives its thread the same first line as a judged Fix. A reader can't tell an unanswered finding from a judged Fix, and an unjudged reviewer `fail` can leave the verdict at PASS (D5). The project forbids silent fallback values. The treatment can stay, but the summary line and the thread should say the judge did not answer it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `apply_sort` and `PostableReview` form an import cycle

`apply_sort(review, sort)` lives in `review/finding_sort.py` (line 117) and attaches the sort to a `PostableReview`, so `finding_sort` imports `postable_review`. `PostableReview` gains `sort: FindingSort | None` (line 118), so `postable_review` imports `finding_sort`. That is a cycle inside `review/`. Keep `FindingSort`, `SortDecision` and `SortAnswer` in a leaf module that imports nothing from `postable_review`, and put `apply_sort` in `saved_pr_review.py` (which already builds a `PostableReview` from `drop_findings`) or in `recipes/pr_judge.py`. The rest of the dependency direction holds: nothing in `review/` imports codehost, and the new module passes the boundary test, which walks the whole `review/` tree.

Reviewer: haiku-xhigh, run 2

### [NOTE] The four-word parse's return type is unspecified

`DecisionParse.decisions` is `dict[str, CombDecision]`, and `CombDecision.verdict` is a `CombVerdict`, which has only KEEP, DROP and UNDECIDED (`src/squadron/metrology/recall_run_models.py:44-47, 139-143`). `parse_decisions` fills missing ids with `CombVerdict.UNDECIDED` (`src/squadron/recipes/decisions.py:80`). Line 124 says only that the grammar "takes a word table". Name the generic parser, the enum it returns, and that `CombDecision` is unchanged.

Reviewer: haiku-xhigh, run 1

### [NOTE] Trial scripts and the results file are ambiguous

Line 376 says `judge_pr.py` "no longer runs" and `triage_pr.py` "imports its helpers, so it stays". `triage_pr.py:13` imports `HERE, REVIEWER, git, postable` from `judge_pr.py`, and `judge_pr.py:70-76` calls `judge_review(..., changed_paths=...)`, which D4 changes. Say whether `judge_pr.py` is kept (as a dead call) or its helpers move. Line 372 says "RESULTS.md … of user/reference/review-recall-results/", but there are two: `review-recall-results/RESULTS.md` and `20261122-martian/RESULTS.md`, where the trial is recorded (line 666). Name one. Also, the D2 test reads a prompt from `project-documents/`, a folder whose trial file is marked "Not shipped" (`triage4.yaml:2`). Say whether the test depends on it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The exit-code statement omits the unsaved case, and `--from --judge` exits 0 on FAIL

Line 241 gives "2 for FAIL, 1 for UNKNOWN, else 0". `_exit_on` also exits 1 when the review was not saved (`src/squadron/cli/commands/review.py:549-553`). Line 242 keeps `--from` at exit 0 as today (387 D14), so an agent that gates on exit code for `--from --judge` sees 0 on a Block. Name both cases, and say that agents read the record or stderr for `--from`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test Cases omit three handled behaviors

Missing one-line cases for: a record that cannot be written gives exit 1, with the review saved and nothing posted (line 321); `--from FILE --judge` with a PR head that has moved is refused before the judge (the existing check at `src/squadron/cli/commands/review_pr_from.py:104-109`); and a finding whose answer changes from Fix to Block after an earlier post (see the first finding).

Reviewer: haiku-xhigh, run 1

### [NOTE] Reason text has no length cap, and an oversize summary fails the post after the judge has run

The Skipped, Block and Fix sections carry model reasons (D6, 276-278) with no length limit. `_summary_body` raises when the body exceeds the host limit (`src/squadron/cli/commands/review_pr_inline.py:75-79`), and that happens after the judge has spent money and the record is written. Name a cap on each reason, or state that the post fails and the record stays.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--from --judge` needs a post flag passed in, not only a changed refusal

Lines 169-170 say `--judge` without `--post` writes nothing to the host, and criterion 438-439 requires zero host writes. `post_saved_review` calls `post_review` unconditionally (`src/squadron/cli/commands/review_pr_from.py:129-137`), and `check_from_options` refuses only when neither flag is given (`:60-61`). Name the flag passed into `post_saved_review`, and skip `post_review` when it is off.

Reviewer: haiku-xhigh, run 1

### [NOTE] `review_pr.py` is already past the size guideline, and the design adds to it

The file is 626 lines, and `review_pr` is one function of about 370 lines (`src/squadron/cli/commands/review_pr.py:254-626`). Lines 576-577 say to add the option and the moved judge call there. Name the block that moves out, for example the judge-and-post tail that now has to run with or without `--post` (`review_pr.py:600-612`).

Reviewer: haiku-xhigh, run 1

### [PASS] Dependency directions and import boundaries hold

`src/squadron/review/` imports nothing from `recipes`, and the design keeps it that way. It adds no codehost import. `tests/codehost/test_import_boundaries.py:87-88` walks every `review/*.py` with rglob, so `review/finding_sort.py` is covered as line 457 says.

Reviewer: haiku-xhigh, run 1

### [PASS] Prerequisite symbols and the `sonnet` alias match the design

The 389 and 387 symbols exist: `recipes/pr_judge.py` (JudgeError, Judgement, JudgeRecord, judge_review), `cli/commands/review_pr_judge.py` (run_judge, apply_judgement) and `review/saved_pr_review.py:142` (drop_findings). The `sonnet` alias resolves to `claude-sonnet-5-6` on the `sdk` profile with no effort (`src/squadron/data/models.toml:76-81`), as D3 says. The D11 inputs are present under `~/.config/squadron/gauntlet-20261223/`: `work/cases.json`, `batch123/sonnet-high-1.jsonl` and `work/sonnet-high-1/*.json`.

Reviewer: haiku-xhigh, run 1

### [PASS] The new template's inputs and loading match the trial and the loader

`triage4.yaml` takes `findings`, `change` and optional `cwd`, the names `call_sort` must send (`triage_pr.py:37`). `builtin_template` loads from `data/templates/<name>.yaml` (`src/squadron/recipes/stage_config.py:53-57`), and `dedupe.yaml` ships without a `model:` key, so D2's omission is valid. The copied `setting_sources: []` satisfies `tests/review/test_templates.py:601-603`.

Reviewer: haiku-xhigh, run 1

### [NOTE] D5's exit-code rule leaves out the save-outcome rule

D5 (line 241) says "2 for FAIL, 1 for UNKNOWN, else 0." `_exit_on` also exits 1 when the save is UNSAVED (`review.py:552-553`). Keeping `_exit_on` preserves this, but the design's summary of the rule is incomplete.

Reviewer: haiku-xhigh, run 2

### [NOTE] `--from --judge --post` posts a FAIL and still exits 0

D5 says `--from` exits 0 "when it did what was asked, as today." A post-from-file that posts a Block verdict of FAIL exits 0, while a new review with the same verdict exits 2. The behavior matches today's `--from`, so it is not a defect, but a script that posts from a saved file gets no gate. Say so in the CLI help or docs.

Reviewer: haiku-xhigh, run 2

### [NOTE] The print listing duplicates the record file (cut candidate)

D9 prints one entry per sent finding with its reason, and the design itself says an agent "reads this or the record file." The record holds the same reasons. The cut: print the counts line, the verdict and the record path, and leave the per-finding lines to the record. Walkthrough step 2 would change with it.

Reviewer: haiku-xhigh, run 2

### [NOTE] A markdown review cannot be retried, and the design doesn't test it

`--json` is off by default (`review_pr.py:294`), so `--judge` without `--post` usually saves markdown. `--from` reads only JSON (`review_pr_judge.py:199-203`), so a judge failure on a markdown review means a new paid review. The existing docs already say this (`docs/COMMANDS.md:219`, `commands/sq/review.md:303`). The design's only retry test uses JSON. Add one line: judge fails on markdown → retry is a new review, named.

Reviewer: haiku-xhigh, run 2

### [NOTE] The new `git diff` call has no named timeout

D4 names the failure (`JudgeError`) and the test (line 536) names a timeout, but no bound. The architecture says every git call is bounded by the existing git timeout. Name the constant.

Reviewer: haiku-xhigh, run 2

### [NOTE] The harness folder is not named in the walkthrough

Step 7 runs `<harness folder>/e18.py`. The scripts are in `project-documents/user/reference/review-recall-results/20261122-martian/` (`e18.py`, `triage_set.py`, `judge_pr.py`, `triage_pr.py`, `triage4.yaml`). Name the path in D11 and in step 7.

Reviewer: haiku-xhigh, run 2

### [NOTE] D2 says only three things differ from `triage4.yaml`, but the `model:` key goes too

D2 says "only the name, the description and the header comment differ, and it has no `model:` key." The removal is a fourth difference. `triage4.yaml:58` has `model: sonnet`. Say that the key is removed too.

Reviewer: haiku-xhigh, run 2

### [NOTE] Which verdicts mean "hold" for 388 is not stated

The design says the verdict "says whether to hold the pull request." Only FAIL is stated to hold. CONCERNS (coverage) and UNKNOWN (incomplete review) have no stated meaning for 388, and 388 gates on that.

Reviewer: haiku-xhigh, run 2

### [NOTE] `--from --judge` refuses a file whose completeness is unknown, and the design doesn't say so

Existing code refuses `--judge` on a saved file that doesn't record whether its review was complete. The design's Data Flow (lines 143-144) doesn't mention it. Old saved files will fail with that message.

Reviewer: haiku-xhigh, run 2

### [NOTE] Preview and post each rerun the judge

Walkthrough steps 4 and 5 each run a fresh judge call on the same saved review, so the preview and the post can disagree. The design should say that the preview is a preview of one run.

Reviewer: haiku-xhigh, run 2

### [NOTE] Release classification

The design says "Release is a patch." `--judge` and `review.pr_judge_model` shipped in 0.26.2 (CHANGELOG.md:75-78), so removing the key and changing the meaning of `--judge` reach existing users. The version class is the Project Manager's call; name it there.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 31697 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 196
- Tokens — prompt / cached / cache write / completion / reasoning: 19745060 / 19104715 / 640125 / 352063 / not computed
- Duration: 1478.5 s
- Cost: $2.18
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Design = `390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md`.

1. Fixed. D4 fences and labels the diff with the function that fences the pull request's title and body; D11 measures the prompt with the fence. Findings stay as 389 sends them: they are the reviewer's text. The risk section says a fence does not stop persuasion.
2. Fixed. `--judge` without `--judge-model` refuses while a config file sets the removed key, and `sq config unset` still removes it (D3, refusal table, a test case).
3. Fixed. Implementation Notes list the affected test files and what changes in each.
4. Fixed. D10 says the rule is new, names the trial's pattern and requires a test against the stored decisions. The rule was run on all 1,669 stored answers with no difference. Contrary to the finding, the 123 outputs are in the repository (`triage-20261224/sonnet56-123/`).
5. Fixed. D4 moves the review's sizing code into one function that both callers use.
6. Fixed. A Block that already has a thread goes in the hidden list with `blocks: true`, and `docs/PR-MARKERS.md` gets the rule that the summary is current (D7, a test case).
7. Fixed. D4 gives the judge its own git call through the injected runner with `GIT_QUERY_TIMEOUT_SECONDS`, a WARNING and `JudgeError`.
8. Intended. `reviews[].verdict` describes the saved file, and `sq runs wait` exits by completion, not by verdict (`docs/COMMANDS.md`). The Excluded section now explains this and says where the sorted verdict is.
9. Fixed. D2 requires the header sentence and the entry in `test_tool_exclusions.py`.
10. Fixed. D11 and step 7 name the folders, and step 7 requires `123 of 123 reviews`.
11. Fixed. `sort_set.py` writes `UNDECIDED` as Fix and prints the count; the wording is "critical or high" throughout.
12. Fixed. The plan asks for a result close to 236, not 236. D11 says the margin is chosen and not measured, and the plan entry now has 230.
13. Fixed in part. `Judgement` holds the `FindingSort` instead of its own decisions, and the share-of-agreement figure is cut. Kept: the printed entries (the record has only ids, and `--no-save` writes none) and "Not sorted" (notes and the coverage finding are posted today, and dropping them would hide them).
14. Fixed. The Project Manager already decided both halves in the plan entry. D5 names that and says what a reader sees; the architecture document has the exception.
15. Fixed. The line reader becomes generic; `parse_decisions` wraps it, and `CombVerdict` and `CombDecision` are unchanged.
16. Fixed. A sorted review's hidden list is chosen and ranked by answer, without the coverage finding (D7, a test case).
17. Fixed. `plan_threads` and `thread_body` get parameters that default to `None`; `plan_threads` decides `skipped`, and `place_finding` does not change.
18. Fixed. The component list names both guards: what moves out of `if post:`, and the `post` parameter of `post_saved_review`.
19. Fixed. D3 says `check_judge_options` refuses a `RecipeRef`.
20. Fixed. The summary and the thread say the judge gave no answer (D6, D10).
21. Fixed. `finding_sort.py` is a leaf, and `apply_sort` is in `saved_pr_review.py`.
22. Fixed with 15.
23. Corrected in part: the design names which `RESULTS.md`. The rest was already stated: `judge_pr.py` stays and no longer runs, and D2's test reads `triage4.yaml`.
24. Corrected. D5 has the unsaved case and says `--from` exits 0 also for a `FAIL`.
25. No change beyond 6, which adds the Fix-to-Block case. The other two are existing 389 behavior with tests.
26. No change. An oversize summary already fails the post with a message, and the record stays.
27. Fixed with 18.
28. No change. The design already keeps additions to `review_pr.py` to the option and the judge call.
29. Pass, no change.
30. Pass, no change.
31. Pass, no change.
32. Corrected with 24.
33. Corrected with 24.
34. No change: the entries are kept for the reasons under 13.
35. No change. This is existing behavior and already documented.
36. Fixed with 7.
37. Fixed with 10.
38. No change. The sentence already says the template has no `model:` key.
39. No change. What 388 does with each verdict is 388's design.
40. No change. This is an existing 389 refusal that the slice leaves alone.
41. No change. 389 D8 already says a later run calls the judge again.
42. No change. The versioning rules have the agent choose the bump, and a changed option on an existing command is a patch.
