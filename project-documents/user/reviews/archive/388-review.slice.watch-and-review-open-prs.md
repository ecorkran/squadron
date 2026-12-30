---
docType: review
layer: project
reviewType: slice
slice: watch-and-review-open-prs
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/388-slice.watch-and-review-open-prs.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 8e0ddb18d127b0c8174eef0b76609a0432b58b4f
reviewedBlob: a31a894979d6820312526cf4ef7deaca9a503eae
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md"
    chars: 28742
    sha256: d57251d39da07c155ce208de725420f49c5637ca0a3bbb5ba1a530090331c4c2
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 31125
    sha256: 9addc04efbd34bb1d4555904488314c5a220d8f82e6bcfaf22a6861781b8cb04
    whole: true
filesRead:
  - "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "src/squadron/cli/background/start.py"
  - "src/squadron/pipeline/background_review.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/pipeline/start_failure_kind.py"
  - "src/squadron/cli/commands/review_start_checks.py"
  - "src/squadron/cli/commands/review_pr_start.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/codehost/github_cli.py"
  - "src/squadron/codehost/github_queries.py"
  - "src/squadron/codehost/github_parse.py"
  - "tests/codehost/fixtures/gh/README.md"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/review/pr_markers.py"
  - "docs/PR-MARKERS.md"
  - "src/squadron/cli/commands/review_pr_inline.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/cli/commands/review.py"
  - ".gitmodules"
  - "src/squadron/data/recipes/claude-code-review.yaml"
  - "src/squadron/cli/background/credentials.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/providers/auth.py"
  - "tests/cli/background/stand_in_gh.py"
  - "src/squadron/cli/commands/review_background.py"
  - "tests/cli/pr_post_support.py"
  - "tests/codehost/fixtures/gh/user.json"
  - "tests/cli/test_review_pr_judge_new.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/tools/builtin/bash_tool.py"
  - "src/squadron/pipeline/review_job.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/codehost/models.py"
  - "tests/cli/pr_inline_support.py"
  - "CHANGELOG.md"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/providers/codex/agent.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/config/manager.py"
searches:
  - "grep 388|391|watch in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "list_files src/squadron/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep class BackgroundStart|class BackgroundReviewStore|class BackgroundReview\\b|def wait_for_run|def find_marked_comments|def identify_operator|def resolve_locator|def parse_reviewed_marker|def marker_for|def check_judge_options|def post_review|def list_review_threads|def find_marked_threads in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/{cli/background,cli/commands/review*,cli/commands/pr*,pr,codehost,review/reviews_dir.py,review/pr_*.py,config,pipeline/background_review.py,pipeline/run_wait.py}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep pr_app|review_app|import .*pr|from squadron.cli.commands import in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "grep \\(48[2-4]\\)|\\(38[1-9]\\)|\\(39[0-1]\\)|persistence|PR-keyed|external_reviews_dir|reviews-dir in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep review_running|target_not_found|host_failed|start_timeout|missing_credential|classification_failed|start_unconfirmed|git_failed|judge_failed|post_failed|provider_error|nothing_to_review|START_UNCONFIRMED|REVIEW_RUNNING|TARGET_NOT_FOUND|HOST_FAILED|CLASSIFICATION_FAILED|MISSING_CREDENTIAL in /Users/manta/source/repos/manta/squadron/src"
  - "grep NOTHING_TO_REVIEW|nothing_to_review|nothing to review|NothingToReview|empty_scope|EmptyScope in /Users/manta/source/repos/manta/squadron/src"
  - "grep author|login|authorAssociation|__typename|first:|PAGE|_QUERY|def |viewer in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep login|author|__typename|def  in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_parse.py"
  - "grep \\[bot\\]|\"__typename\"|Bot\"|renovate|github-actions in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^class |^    def |^    [a-z_]+:  in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/models.py"
  - "grep def |Protocol in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/protocol.py"
  - "list_files tests/codehost/fixtures/gh/* in /Users/manta/source/repos/manta/squadron"
  - "grep user\\.json|identify_operator|\"user\"|'user'|pr83-resolve|reviewthreads-populated|issue-never-edited|api user in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _resolve_live_head|def _read_operator_summaries|def _write_summary|def _post_inline|login|author|resolve_pull_request|ResolvedPullRequest|get_pull|host\\.[a-z_]+\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_post.py"
  - "grep class Verdict|PASS|FAIL|CONCERNS|BLOCK in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep def resolve_pull_request|def resolve_pull_request_target|def render_code_host_error in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/pr.py"
  - "grep reviewed_marker\\(|REVIEWED_MARKER_PREFIX|parse_reviewed_marker|squadron-reviewed in /Users/manta/source/repos/manta/squadron/src"
  - "grep reviewed in /Users/manta/source/repos/manta/squadron/docs/PR-MARKERS.md"
  - "grep external_reviews_dir|pr_watch|interval|max_reviews|outside in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep submodule|gitmodules|def create_worktree|def add_worktree|worktrees|worktree_path =|create_scratch|def prepare_worktree in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep worktree|judge|fetch_pull_request|changed_paths|def |no_tools|from_file|from_path in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_from.py"
  - "grep ScratchWorktree|worktree|def run_judge|submodule|sweep in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_judge.py"
  - "grep def _exit_on|EXIT|exit_code|Exit\\(code=2|code=2|code=3 in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep _exit_on in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files .gitmodules in /Users/manta/source/repos/manta/squadron"
  - "grep claude-code-review in /Users/manta/source/repos/manta/squadron/src"
  - "grep start_new_session|setsid|preexec_fn|process_group in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background"
  - "grep claude|CLAUDE|command|kind|sdk|cli in /Users/manta/source/repos/manta/squadron/src/squadron/data/recipes"
  - "grep ANTHROPIC_API_KEY|CLAUDE_CODE_OAUTH|oauth|subscription in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk"
  - "grep ANTHROPIC_API_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _API_KEY|api_key_env|ENV|environ in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep class .*Strategy|def is_valid|claude|ANTHROPIC|credentials.json|\\.claude in /Users/manta/source/repos/manta/squadron/src/squadron/providers/auth.py"
  - "grep BackgroundStart\\(|BackgroundStart\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep squadron\\.pr|\"pr\"|pr/|cli|FORBIDDEN|ALLOWED|def test_ in /Users/manta/source/repos/manta/squadron/tests/codehost/test_import_boundaries.py"
  - "grep ^from|^import in /Users/manta/source/repos/manta/squadron/src/squadron/pr"
  - "grep argv|sys.executable|-m in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background/launcher.py"
  - "grep \"--background\"|\"--reviews-dir\"|\"--json\"|\"--no-tools\"|\"--from\"|\"--judge-model\"|\"--judge\"|\"--inline\"|\"--post\"|\"--model\"|\"--cwd\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "list_files {docs/examples/**,docs/AGENT-OVERVIEW.md,docs/COMMANDS.md,docs/PR-MARKERS.md,commands/sq/pr.md,commands/agents/sq-pr/SKILL.md,.github/workflows/*.yml,pyproject.toml,CHANGELOG.md,DEVLOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep ^name = |requires-python|^\\[project\\]|^version in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep \\((482|483|484|385|386)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep BackgroundStart\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep 48[234] in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "list_files project-documents/user/**/*48[234]* in /Users/manta/source/repos/manta/squadron"
  - "grep 231|248 in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep --name=|\"--\"|'--'|\\\"--\\\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def review_body|def review_payload|PASS|verdict in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_reviews.py"
  - "grep def review_body|def _review_body|Squadron review in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"login\"|\"author\" in /Users/manta/source/repos/manta/squadron/tests/codehost/fixtures/gh"
  - "grep PASS in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep Squadron review \u2014 |Squadron review - |## Squadron review in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"author\":\\{\"login\":\"[^\"]*\"\\} in /Users/manta/source/repos/manta/squadron/tests/codehost/fixtures/gh/pr83-resolve.json"
  - "grep jail|allowed_roots|root|def _run|subprocess|env|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/tools/builtin/bash_tool.py"
  - "grep bash|Bash|read_only|READ_ONLY|review_tools|REVIEW_TOOLS in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep allowed_tools|allowedTools|\"bash\"|Bash in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep 0\\.26\\.9|reads only|checkout only|limit reviewers in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep class \\w+\\((CodeHost|Protocol)?\\)?.*CodeHost|: CodeHost = |CodeHost\\)|def identify_operator in /Users/manta/source/repos/manta/squadron"
  - "grep operator_login|other_login|author_login|marked_threads\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep prune in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep prune|BackgroundReviewStore|background-reviews|records_dir|def _prune in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep def read_script|def arm\\(|resolve_script\\(\\)|pr83-resolve|pr_resolve_payload\\( in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "list_files src/squadron/{codehost,pr,cli/background,review}/*.py in ."
  - "list_files src/squadron/cli/commands/{pr,review}*.py in ."
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep 388|watch in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep identify_operator|def find_marked_comments|def list_review_threads|def serves_host|def post_review|def list_|def resolve_locator|def get_pull_request|def find_ in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep class BackgroundStart|class BackgroundReviewStore|class BackgroundReview\\b|def wait_for_run|review_running|target_not_found|host_failed|start_timeout|missing_credential|classification_failed|start_unconfirmed|git_failed|judge_failed|post_failed|provider_error in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep login|__typename|authorAssociation|MAX_DISCUSSION_PAGES|PAGE|author in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep identify_operator|\"user\"|'user'|\\[\"api\", \"user\"|api user|author\\{login\\}|REVIEW_THREADS_QUERY|PR_QUERY|DELETED_AUTHOR_LOGIN|\\[deleted account\\] in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _rest|def _json_list|def _json\\b|def _run_gh|def _graphql|graphql in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep identify_operator|\"user\"|api user|author\\{login\\}|REVIEW_THREADS_QUERY|PR_QUERY|deleted account|DELETED_AUTHOR_LOGIN in /Users/manta/source/repos/manta/squadron/tests/codehost"
  - "grep identify_operator|OperatorIdentity|\"user\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"user\"|api user|viewer|\\buser\\b.*login|login.*\\buser\\b in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep reviews-dir|reviews_dir|--cwd|--no-tools|--from|--json|--judge-model|--model|--post|--inline|--judge\\b|exit|Exit\\(|typer.Exit|EXIT in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep def _exit_on|def run_judge|ScratchWorktree\\(|def post_review\\b|def post_review\\(|def post_saved_review|def check_judge_options|def resolve_locator|def parse_reviewed_marker|def marker_for|def check_from_options|def resolve_reviews_dir|def assemble_pr_metadata|def fetch_pull_request|def review_start|\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _resolve_live_head|def _read_operator_summaries|author|def compose_summary|def _would_line|def _post_inline|def _write_summary in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_post.py"
  - "grep author|def compose_summary|def _heading|Squadron review|PASS|Not an approval|def _model_line|def _verdict_heading|blocking findings in /Users/manta/source/repos/manta/squadron/src/squadron/review/pr_comment.py"
  - "grep Squadron review \u2014 |Squadron review \u2014|## Squadron review|reviewed marker|verdict=PASS|reviewed_marker|marker_for\\(|parse_reviewed_marker in /Users/manta/source/repos/manta/squadron/tests"
  - "grep author|login|operator in /Users/manta/source/repos/manta/squadron/tests/cli/pr_post_support.py"
  - "grep author|login in /Users/manta/source/repos/manta/squadron/tests/cli/pr_inline_support.py"
  - "grep \"login\" in /Users/manta/source/repos/manta/squadron/tests/codehost/fixtures/gh/user.json"
  - "grep PASS in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_judge_new.py"
  - "grep ecorkran|mikemikimike|OPERATOR\\s*=|def judged_diff|def arm\\b|def arm\\(|def read_script|def _pr_fixture|def pr_view in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep pr_post_support|pr_inline_support|pr_judge_support|def patched_host|def summary_write|def posted_summary in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep submodule|squadron/worktrees|worktrees\"|def data_dir|worktree_root|WORKTREE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 0\\.26\\.9|0\\.26\\.8|can already see|author could|sees only|only what in /Users/manta/source/repos/manta/squadron"
  - "grep CODE_REVIEW_MODEL|CODE_REVIEW_RECIPE|PR_JUDGE_MODEL|claude-code-review|def code_review_model|claude-code in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/data/recipes/*.yaml in ."
  - "grep command|reviewer|name:|CLAUDE|claude in /Users/manta/source/repos/manta/squadron/src/squadron/data/recipes"
  - "grep sandbox in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sandbox_mode|danger-full-access|workspace-write|read-only.*sandbox|sandbox.*warn|warn.*sandbox|wider|sandbox profile|codex.*sandbox|sandbox.*codex in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep pr_app|review_app|import.*commands\\.(pr|review_pr)|commands import pr|commands\\.pr_|pr_create in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "list_files tests/**/test_import*.py in ."
  - "grep pr_app|review_app in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep squadron\\.(pr|cli|review|codehost|pipeline)|FORBIDDEN|forbidden|must never|PACKAGES|def test_ in /Users/manta/source/repos/manta/squadron/tests/codehost/test_import_boundaries.py"
  - "grep identify_operator\\(|def list_unresolved_discussions|def list_marked_threads|class \\w+\\(.*CodeHost|class Fake\\w*Host|class \\w*Host\\w*\\( in /Users/manta/source/repos/manta/squadron"
  - "grep external_reviews_dir|pr_watch|review\\.pr_judge_model|\"review\\.|def get_config|KEYS|class .*Key in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "list_files {docs/examples/**,docs/AGENT-OVERVIEW.md,docs/PR-MARKERS.md,docs/COMMANDS.md,commands/sq/pr.md,commands/agents/sq-pr/SKILL.md,.github/workflows/*.yml} in ."
  - "grep ^name\\s*=|^\\[project\\] in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep def empty_scope_kind|EMPTY_SCOPE|NOTHING_TO_REVIEW|nothing to review|nothing_to_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep def get_positive_int_config|def get_nonnegative|def get_non_negative|def get_int_config|background-reviews|BackgroundReviewStore\\(|def prune|def sweep in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/slices/{38[1-9],48[0-9],39[0-9]}-*.md in ."
  - "grep 483|482|384|--reviews-dir|background in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background/launcher.py"
  - "grep \"--\"|'--'|=\\{|f\"--\\{|--\\{|argv in /Users/manta/source/repos/manta/squadron/src/squadron/mcp_server"
  - "grep ^#|^##|sq review pr|--name|argv|=value in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/483-slice.mcp-server-for-pipelines.md"
  - "grep dry.run|dry_run|retry.failed|retry_failed in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/388-slice.watch-and-review-open-prs.md"
  - "grep list_marked_threads|author_login|operator_login|mine_threads|\\.author_login ==|author_login != in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep list_marked_threads|list_unresolved_discussions in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def marked_threads|def _marked|startswith|casefold|author in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_reviews.py"
  - "grep 231|248|critical|high.*Skip|Skip.*high in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep Block|Fix.*Skip|Skip.*Drop|bugs in in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261224-martian/RESULTS.md"
  - "list_files project-documents/user/reference/review-recall-results/*martian*/RESULTS.md in ."
  - "grep 231|248|Skip|critical in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep BackgroundStart\\( in /Users/manta/source/repos/manta/squadron"
  - "grep def pr_resolve_payload|OpenPullRequest|list_open_pull_requests|class ReviewedMarker|def watch|pr_watch in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^interfaces:|^dependencies: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep PASS in|resolve_script|pr_resolve_payload|arm\\(|from tests.cli.pr_inline_support import|OPERATOR in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_from.py"
  - "grep PASS in|def resolve_script|pr_resolve_payload\\( in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_judge_from.py"
turns: 193
promptTokens: 17358942
cachedTokens: 16795413
cacheWriteTokens: 563321
completionTokens: 361402
durationSeconds: 1502.2
costUsd: 1.978702
runId: run-20261227-p4-822e54db
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: fail
    category: security
    summary: "D7 leaves submodules that a fork PR inherits from the base"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:280-292"
  - id: F002
    severity: concern
    category: tests
    summary: "The D8 `identify_operator` change breaks scripted tests and the 484 stand-in"
    location: "tests/cli/background/stand_in_gh.py:27"
  - id: F003
    severity: concern
    category: tests
    summary: "D6 changes PASS headings that existing tests pin"
    location: "tests/cli/test_review_pr_judge_new.py:162"
  - id: F004
    severity: concern
    category: under-specification
    summary: "D6 says `post_review` already has the PR author, but it discards it"
    location: "src/squadron/cli/commands/review_pr_post.py:44-58"
  - id: F005
    severity: concern
    category: correctness
    summary: "`--dry-run` would settle a running review, which can wait and write"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:128-129"
  - id: F006
    severity: concern
    category: error-handling
    summary: "The wait for a review has no bound, and most of its outcomes are unmapped"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:226-227"
  - id: F007
    severity: concern
    category: integration
    summary: "Dependencies and Consumes omit 383, 384, 482 and 483"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:81-89"
  - id: F008
    severity: concern
    category: correctness
    summary: "The `viewer` login is not normalized, so the operator match can fail"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:301-303"
  - id: F009
    severity: concern
    category: performance
    summary: "\"An idle pass is one host call\" is false; untried heads cost a lookup every pass"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:199"
  - id: F010
    severity: concern
    category: correctness
    summary: "The attempt is keyed to the listed head, but the review covers the head it resolves later"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:133-134"
  - id: F011
    severity: concern
    category: error-handling
    summary: "The state file's write and lock are unspecified, so a killed write can block every later start"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:144-146"
  - id: F012
    severity: concern
    category: error-handling
    summary: "Failure rows lack the WARNING line and the test the architecture requires"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:236-242"
  - id: F013
    severity: concern
    category: correctness
    summary: "A missing Claude login never stops the watcher on the default reviewer"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:238-240"
  - id: F014
    severity: concern
    category: under-specification
    summary: "The example workflow has no install or setup step, and the package name is missing"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:316-325"
  - id: F015
    severity: concern
    category: architecture
    summary: "D11 applies the architecture's rule to the watcher only"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:346-351"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F016
    severity: concern
    category: proportionality
    summary: "The design restates itself, and D7 is heavier than it needs to be"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:407-435"
  - id: F017
    severity: concern
    category: existing-code
    summary: "\"One function reads an author's login, for all queries\" collides with an existing deleted-account convention"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:302-303"
  - id: F018
    severity: concern
    category: integration
    summary: "The watcher cannot call `start_review` as written"
    location: "src/squadron/cli/commands/review_background.py:121-136"
  - id: F019
    severity: concern
    category: scope
    summary: "The submodule refusal departs from the plan's decision and the architecture's worktree invariant"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:288-292"
    conflictsWith: "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - id: F020
    severity: concern
    category: alignment
    summary: "The CI path posts as a bot, against the architecture's attribution rule"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:297-308"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F021
    severity: concern
    category: integration
    summary: "`KillMode=mixed` does not keep the review alive as D10 requires"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:342-344"
  - id: F022
    severity: concern
    category: security
    summary: "An unattended run accepts a Codex profile that can read beyond the checkout"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:524-526"
  - id: F023
    severity: concern
    category: error-handling
    summary: "The first run has no defined state, and no test covers it"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:229-230"
  - id: F024
    severity: concern
    category: verification
    summary: "Verification step 7 contradicts itself and depends on an unrelated pull request"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:481-487"
  - id: F025
    severity: concern
    category: proportionality
    summary: "The design is heavier than the slice needs, and cuts can be named"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md"
  - id: F026
    severity: note
    category: integration
    summary: "`_start` needs a Typer context the watcher does not have"
    location: "src/squadron/cli/commands/review_background.py:152-161"
  - id: F027
    severity: note
    category: error-handling
    summary: "The window between the worker's receipt and the state write"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:133-134"
  - id: F028
    severity: note
    category: under-specification
    summary: "The author login has three readers today"
    location: "src/squadron/codehost/github_parse.py:82-90"
  - id: F029
    severity: note
    category: under-specification
    summary: "The credential is named in two incompatible ways"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:88-89"
  - id: F030
    severity: note
    category: under-specification
    summary: "Stream rule for the failure line"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:376-388"
  - id: F031
    severity: pass
    category: verification
    summary: "The start mechanics that D1 and D4 describe exist as described"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:153-160"
  - id: F032
    severity: pass
    category: verification
    summary: "The flags, config keys and marker parsing that D2, D3 and D5 use exist"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:172-178"
  - id: F033
    severity: note
    category: sequencing
    summary: "A kill between the start and the state write leaves a failed head open to a retry"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:134"
  - id: F034
    severity: note
    category: existing-code
    summary: "The zero-allowed outside limit needs a config reader the codebase lacks"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:254"
  - id: F035
    severity: note
    category: error-handling
    summary: "`--once` exit codes leave two outcomes unmapped"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:366-368"
  - id: F036
    severity: note
    category: error-handling
    summary: "Loop errors have no exit code, against the architecture's failure-mode rule"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:366-368"
  - id: F037
    severity: note
    category: nfr
    summary: "\"An idle pass is one host call\" holds only for up to 100 open pull requests"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:197-199"
  - id: F038
    severity: note
    category: alignment
    summary: "The money bound is per repository, so it grows with the number of repositories watched"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:252-254"
  - id: F039
    severity: note
    category: existing-code
    summary: "The watcher's `--reviews-dir` gives its reviews a different file name from a manual review in the same folder"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:175-178"
  - id: F040
    severity: note
    category: integration
    summary: "D7's check runs before a judge that may make no worktree"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:289-292"
  - id: F041
    severity: note
    category: documentation
    summary: "The live Actions run needs a key and a package name the design leaves out"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:492-493"
  - id: F042
    severity: pass
    category: existing-code
    summary: "D8's central claim holds: the comment lookup and the thread lookup use different login forms"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:301-303"
  - id: F043
    severity: pass
    category: existing-code
    summary: "The `BackgroundStart` change is needed, as the design says"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:112"
  - id: F044
    severity: pass
    category: existing-code
    summary: "D2's resolution order and the `--reviews-dir` flag match the code"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:175-178"
  - id: F045
    severity: pass
    category: existing-code
    summary: "D9's exit code 2 is the FAIL verdict"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:325"
  - id: F046
    severity: pass
    category: existing-code
    summary: "D7's three worktree paths are as described"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:289-291"
  - id: F047
    severity: pass
    category: existing-code
    summary: "Every failure kind and interface the design names exists"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:236-242"
  - id: F048
    severity: pass
    category: alignment
    summary: "D6 matches the plan and the architecture"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:262-278"
  - id: F049
    severity: pass
    category: existing-code
    summary: "The 390 numbers match the recorded results"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:169-170"
---

# Review: slice — slice 388

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $1.0867 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 33 findings | $0.8868 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 25 findings | $0.0052 |

## Findings

### [FAIL] D7 leaves submodules that a fork PR inherits from the base

D7 refuses a fork PR only when its changed files include `.gitmodules`. A fork's head tree carries the base repository's `.gitmodules` unless the PR changes it. The scratch worktree runs `git submodule update --init --recursive` (`src/squadron/codehost/worktree.py:336-341`) with the operator's git credentials, using the URLs in the head's `.gitmodules`. So a fork PR that leaves submodules alone still gets the operator's private submodule checked out in the worktree. The reviewer reads that worktree (`CHANGELOG.md:23`, 0.26.9 says a PR can ask for a private file and `--post` publishes the answer). D3 has the watcher post outside PRs unattended, so the private content reaches a public comment. D7's own rule ("a reviewer sees only what the pull request's author could already see") does not hold for any repository with a submodule. This repository's `.gitmodules` is empty, so squadron itself is not exposed. The slice plan's line (388 entry, lines 301-302) has the same narrowing, so the PM should confirm before the rule is widened.

Fix: for a fork PR, refuse when the head tree's `.gitmodules` has any submodule entry, or skip submodule init for forks, with the same message. This also removes the case-insensitive changed-file check. Add a test: a fork PR that leaves `.gitmodules` alone, in a repository whose base declares a submodule, is refused before the worktree exists. Test Cases line 516 covers only the changed-file case.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D7 describes a different command and a narrower check than the code runs" (src/squadron/codehost/worktree.py:339)

The design says the worktree runs `git submodule update --init` and that the threat is the URLs in the pull request's own `.gitmodules` (283-284). The code runs `git submodule update --init --recursive` (worktree.py:339), so nested `.gitmodules` at each pinned gitlink also drive fetches with the operator's credentials. A fork's head can pin a submodule to a commit whose own `.gitmodules` names another repository, and the check at 288-289 does not see it. The design should say whether a fork's gitlink change is refused, or whether init is non-recursive for fork pull requests. It also paraphrases the 0.26.9 rule as "sees only what the pull request's author could already see" (285-286). The CHANGELOG says "A Claude or Codex reviewer reads only the checkout it reviews" (CHANGELOG.md:23). The design should quote that.

### [CONCERN] The D8 `identify_operator` change breaks scripted tests and the 484 stand-in

`identify_operator` is `gh api user` today (`src/squadron/codehost/github_cli.py:425-427`). Nine files script that argv: `tests/cli/pr_create_support.py:92,107`, `tests/cli/pr_inline_support.py:96`, `tests/cli/test_pr_create.py:159-160`, `tests/cli/test_pr_create_failures.py:39-49,148-149`, `tests/cli/test_pr_create_push.py:47`, `tests/cli/test_review_pr_judge_new.py:315`, `tests/cli/test_review_pr_post.py` (about a dozen, e.g. `:108`), `tests/cli/test_review_pr_post_failures.py:61-74,142,169`, and `tests/cli/background/stand_in_gh.py:27,67-68`. These are ordered scripts, so one extra GraphQL call shifts every later response. The stand-in classifies any GraphQL call that is neither `reviewThreads` nor `headRefName` as `resolve` (`stand_in_gh.py:19-22`). The `viewer` answer and the open-PR listing would therefore come back in the wrong shape, and the criterion "one pass through the real worker with 484's stand-in" cannot pass as written. `sq pr create` (385) also calls `identify_operator`. The design's Development Approach (lines 540-541) mentions only `BackgroundStart`'s arguments.

Fix: name these files and the stand-in's new operations, and add a `viewer` fixture captured from `gh`, as `tests/codehost/fixtures/gh/README.md` requires.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Changing `identify_operator` to GraphQL breaks about twenty pinned call sites and `sq pr create`" (src/squadron/codehost/github_cli.py:425-434)

`identify_operator` calls `_rest(hostname, "user")` (line 427). Tests pin that argv exactly: tests/codehost/test_github_cli.py:161, plus around twenty `["gh","api","user"]` fakes in tests/cli/test_review_pr_post.py, test_review_pr_post_failures.py, test_review_pr_judge_new.py:315, pr_inline_support.py:96, pr_create_support.py:107, test_pr_create.py:160 (the 401 case) and test_pr_create_push.py:47. The 484 stand-in that the design's test at line 432 uses answers `user` (tests/cli/background/stand_in_gh.py:27, 67), so it must also answer `viewer`. `sq pr create` calls `identify_operator` too (src/squadron/cli/commands/pr.py:346), and the design's Integration Points never mention it. The design should list these fixture changes and the effect on `sq pr create`.

### [CONCERN] D6 changes PASS headings that existing tests pin

The operator is `ecorkran` (`tests/codehost/fixtures/gh/user.json`). The PR 83 fixture's author is `mikemikimike` (`tests/codehost/fixtures/gh/pr83-resolve.json`, `tests/cli/pr_post_support.py:86`). Under D6, every such PASS post gets "no blocking findings" and the not-an-approval line. These existing assertions will fail: `test_review_pr_judge_new.py:162`, `tests/cli/test_review_pr_from.py:176`, `tests/cli/test_review_pr_judge_from.py:150`, and any other PASS assertion on the PR 83 fixture. The design's only test statement (line 420) covers the operator's own PR, so these tests are not accounted for.

Fix: list the tests whose expected heading changes, and say whether each moves to an operator-owned PR or asserts the new heading.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D6 changes the PASS heading on fixtures that existing tests pin" (tests/cli/test_review_pr_judge_new.py:162)

The heading rule applies to any post whose author is not the operator. The shared PR fixture is authored by `mikemikimike` (tests/cli/pr_post_support.py:86), and the operator is `ecorkran` (tests/cli/pr_inline_support.py:32; tests/codehost/fixtures/gh/user.json). So `## Squadron review — PASS` at line 162 becomes "no blocking findings". The same applies to the PASS assertion at tests/cli/test_review_pr_from.py:176, which uses `read_script()` (line 110), and to tests/review/test_pr_sorted_summary.py:127, which calls `compose_summary` directly, so the signature change reaches it. Success criterion lines 419-420 cover only the operator's own PRs. The design should name these tests to update, or give them an operator-authored fixture and add a test for the outside case.

### [CONCERN] D6 says `post_review` already has the PR author, but it discards it

Lines 273-274 say `post_review` "already reads the pull request again before it posts, and that answer has the author." The host call does return `ResolvedPullRequest.author_login`, but `_resolve_live_head` returns only `resolved.record.head_sha` (line 58). `post_review` (line 175) and `_summary_body` (`review_pr_inline.py:55-66`) take no author or own flag, and `compose_summary` (`review/pr_comment.py:56`) cannot tell the summary whose PR it is. The design lists only "tells the summary whose pull request it is" (line 114) and does not show the threading.

Fix: state the change: `_resolve_live_head` returns the author, the post path carries an own-PR flag, and `compose_summary` takes it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D6's "that answer has the author" is false for the code as it stands" (src/squadron/cli/commands/review_pr_post.py:44-58)

The design says `post_review` re-reads the pull request and "that answer has the author" (273-274). `_resolve_live_head` returns only `resolved.record.head_sha` (line 58). `ResolvedPullRequest.author_login` exists (src/squadron/codehost/models.py:91), but nothing passes it to `post_review` (review_pr_post.py:175-184) or to `_post_inline`. The author has to be threaded through, either from `resolved` in review_pr.py:395 and review_pr_from.py:102, or by changing `_resolve_live_head`'s return. The design should say which.

### [CONCERN] `--dry-run` would settle a running review, which can wait and write

The start sequence includes "settle an attempt left `running`", which reads the review record, waits if it still runs, and records its end (D4, lines 226-227). Line 231 says `--dry-run` "takes no lock and writes nothing", and criterion line 423 says it "changes no file." Settling writes the state file, and the wait can take minutes, so a dry run during a review either writes or blocks.

Fix: dry run skips settling and reports a `running` head as in progress.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`--dry-run` promises no writes, but the design's own sequence writes" (project-documents/user/slices/388-slice.watch-and-review-open-prs.md:231)

Line 231 says `--dry-run` "takes no lock and writes nothing", and line 365 says it "makes one pass that only reads". But the start sequence (line 129) settles a `running` attempt, which per lines 226-227 waits for a live review and records its end. `--retry-failed` (224-225) rewrites every `failed` to `released` "before the first pass". Both happen in a dry run as written, and the settle can block for minutes. Success criterion line 423 ("changes no file") cannot hold. The design should say what a dry run prints for a pending settle or release, and keep it from writing or waiting.

### [CONCERN] The wait for a review has no bound, and most of its outcomes are unmapped

D1 says the watcher "waits for the record to end" (line 154), and D4 says "waits for it if it still runs" (line 227). Neither names a timeout. `wait_for_run` (`src/squadron/pipeline/run_wait.py:88-100`) requires a `timeout` argument, and `None` waits indefinitely. It returns eight outcomes, and the design maps only "failed or posted." Unmapped: ORPHANED (the worker died and the record stays `running`), NOT_FOUND (the record was pruned, and `sq runs prune` removes review records, `src/squadron/cli/commands/runs.py:231-234`), UNREADABLE, UNKNOWN_STATUS, and TIMED_OUT. A STALE heartbeat is only logged while the wait continues (`run_wait.py:172-180`), so a wedged review holds the single-threaded watcher and every other open PR indefinitely. No Test Case covers these.

Fix: name the timeout and what happens when it expires. Map each `WaitOutcome` to an attempt outcome and a line. Add Test Case lines for ORPHANED and NOT_FOUND.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A `running` attempt has no defined end for orphaned, pruned or unreadable records" (project-documents/user/slices/388-slice.watch-and-review-open-prs.md:226-227)

`wait_for_run` returns `ORPHANED`, `NOT_FOUND`, `UNREADABLE` and `UNKNOWN_STATUS` (src/squadron/pipeline/run_wait.py:43-46, 148), and none appears in the outcome table (214-220). Records can disappear: `sq runs prune --kind review`, or prune by id, plans removal of review records (src/squadron/cli/commands/runs.py:231-247). The `failed` row's "any other end" would cover these, but the `failed` line needs a kind, a message and a log (223), and a pruned record has none. The 24-hour drop keeps an attempt at the current head (228), and `--retry-failed` only releases `failed`. So an unsettled `running` at head stays until the state file is edited or the PR moves. Each outcome needs a row and a failure kind.

### [CONCERN] Dependencies and Consumes omit 383, 384, 482 and 483

The design uses 383's `--reviews-dir` and `review.external_reviews_dir` (`src/squadron/review/reviews_dir.py:81-118`, `src/squadron/config/keys.py:385`) and splits its last two rules (D2). It uses 384's `identify_operator`, `find_marked_comments`, `marker_for` (`src/squadron/review/pr_comment.py:39`) and the D6 wording. It builds on 482's `BackgroundStart` (`src/squadron/cli/background/start.py`) and 483's command shape (`src/squadron/mcp_server/start_tools.py:236`). None of 383, 384, 482 or 483 is listed in Dependencies (lines 81-89) or Consumes (lines 401-405). 385 (`sq pr create`) also shares `identify_operator`, and D8 changes it.

Fix: add these with what each provides and what changes for each.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The frontmatter dependency list omits three shipped slices the design relies on" (project-documents/user/slices/388-slice.watch-and-review-open-prs.md:6-12)

The design uses 383's `--reviews-dir`, `resolve_reviews_dir` and the `review.external_reviews_dir` key (D2; src/squadron/review/reviews_dir.py:81-118). It uses 384's `find_marked_comments`, `post_review` and `marker_for`, which Interfaces Required lists (93-94). It uses 482's `BackgroundStart` (D1; src/squadron/cli/background/start.py). None of 383, 384 or 482 is in `dependencies`. If the watcher shares the argv builder of 483 (src/squadron/mcp_server/start_tools.py:231-236; see line 165), 483 belongs there too. Slice 387's frontmatter lists its dependencies this way.

### [CONCERN] The `viewer` login is not normalized, so the operator match can fail

D8 adds `[bot]` for GraphQL authors that carry `__typename`, and says `viewer { login }` answers `github-actions[bot]`. The component list (line 104) puts `__typename` "beside every author" and does not cover `viewer`. If the viewer answers the bare GraphQL form (`github-actions`), `identify_operator` returns it unchanged. REST comments and normalized thread authors carry `github-actions[bot]`. The comparison in `src/squadron/cli/commands/review_pr_inline.py:105` (`mine`) then matches nothing, so every thread is posted again, which is the failure D8 exists to prevent. The same mismatch hits `review_pr_post.py:88` for the summary. The fallback at lines 306-308 (keep `identify_operator`, use a PAT) does not address this case.

Fix: `VIEWER_QUERY` reads `__typename`, and `identify_operator` applies the same bot rule. State that in D8 and test it with the captured bare-form response.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "An idle pass is one host call" is false; untried heads cost a lookup every pass

Line 133 says a head the watcher has not tried is looked up on the host. D4 records only attempts, so a PR that was reviewed by hand, or has another login's marker, is looked up on every pass and every `--dry-run`. `find_marked_comments` (`src/squadron/codehost/github_cli.py:307-335`) pages through all issue comments on each call. A watcher started on a repository with 50 already-reviewed PRs makes about 50 paginated REST calls every 300 seconds, roughly 600 an hour before paging, against GitHub's 5,000-per-hour REST limit. The slice plan names host rate limits as a risk (388 entry, Risk line).

Fix: record the lookup result, for example an `already_reviewed` attempt at that head that does not count for D5. Otherwise state the cost. Then correct line 199.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The attempt is keyed to the listed head, but the review covers the head it resolves later

The pass lists a PR at head H1 (line 132). The review resolves the PR again when it starts (`src/squadron/cli/commands/review_pr_start.py:29-49`, `review_pr.py:395`). If the PR moves to H2 in between, the review covers H2, but the attempt (line 134) is recorded at H1. If the review fails at H2, H2 is left untried, and the next pass starts a second review of H2. That breaks "a failure is final for that head" (line 222). The Test Case at lines 500-501 expects the next pass to find H2's marker, which holds only for a success.

Fix: refuse the review when its resolved head differs from the listed head, using the check `review_pr_from.py:111-116` already has, or record the head the review actually covers. Say which.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The state file's write and lock are unspecified, so a killed write can block every later start

"Written whole after each change, beside a lock file" says neither that the write is atomic nor what the lock is. A kill during an in-place write leaves a truncated file. D4 (lines 229-230) then stops every later start with exit 1 until a person edits or deletes the file, and deleting it forgets the limits, which is the design's own reason for not starting empty. A PID-file lock has the same effect after a crash. The codebase already has both pieces: `lock_exclusive_within` (`src/squadron/core/file_lock.py`, used at `src/squadron/pipeline/background_review.py:204`) releases when the process dies, and `_write_whole` (`background_review.py:284-291`) writes a temporary file and replaces the target.

Fix: name both. Add Test Case lines: a watcher killed mid-write leaves the previous file intact, and a killed watcher's lock does not block the next start.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Failure rows lack the WARNING line and the test the architecture requires

The architecture (`380-arch.pull-request-workflow.md:141-148`, "Failure modes are enumerated and observable") requires each named failure to have a WARNING-or-higher log line and a test that asserts it. The D4 failure table and the state-file, second-watcher and host-error rows give exit codes and stdout text only. No Test Case asserts a log line for any of them.

Fix: add the log level to each row and one Test Case line per row.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A missing Claude login never stops the watcher on the default reviewer

D4 treats `missing_credential` as a start failure that exits the watcher, because waiting does not fix it. The default reviewer, `sonnet-high`, uses an SDK profile with session auth (`src/squadron/providers/profiles.py:79-85`). `_SessionStrategy.is_valid()` always returns True (`src/squadron/providers/auth.py:221-222`), so `check_profile` (`src/squadron/cli/background/credentials.py:12-29`) cannot fail. With no Claude login, every open PR gets a per-review failure (probably `provider_error`), each becomes final at its head (line 222), and nothing is retried until `--retry-failed`.

Fix: check the login once before the first pass, or classify a provider authentication failure as watcher-level. Add a Test Case line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The example workflow has no install or setup step, and the package name is missing

The D9 table covers trigger, guard, checkout, permissions, credential and command. It has no step that sets up Python, installs squadron, or names the package. The walkthrough says the workflow "installs squadron from PyPI" (line 492). The PyPI name is `squadron-ai` (`pyproject.toml:2`), requiring Python 3.12 (line 7), and no version is named. As written, a person cannot produce a workflow that runs.

Fix: add the setup and install rows, name the package, and say which version (the released one, since D8 depends on a release).

Reviewer: haiku-xhigh, run 1

### [CONCERN] D11 applies the architecture's rule to the watcher only

The architecture (lines 270-277) says every convention input the review injects comes from the checkout, and "the rule is general." `claude-code-review` runs `command: code-review`, which reads CLAUDE.md from the working directory (`src/squadron/data/recipes/claude-code-review.yaml:1-10`). In a PR review that directory is the PR's worktree, so the recipe breaks the rule. D11 refuses it only in `sq pr watch`. `sq review pr --post --model claude-code-review` on the same PR still reads the PR's CLAUDE.md.

Fix: either extend the refusal to `sq review pr`, which changes the command contract of 382 and 957, or amend the architecture to name the recipe as an exception. The design should choose one.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design restates itself, and D7 is heavier than it needs to be

The eleven decisions match the plan's scope, so the size is acceptable. The duplication and one mechanism are the cuts:
- The functional and technical success criteria (lines 409-435) restate Test Cases (498-516) and the walkthrough (437-496). Keep one list.
- Walkthrough step 7 (lines 481-487) uses a third-party PR 251 in squadron. The header (line 439) says to run from the scratch clone, and the design says the PR may be closed. D3's tests already cover it, so drop the step.
- Interfaces Required (lines 93-95) repeats Component Structure (lines 99-120).
- D7's changed-file check, with case folding and three call sites, is heavier than "refuse a fork PR whose head tree has `.gitmodules` entries." That simpler rule also closes the gap in the FAIL finding.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "One function reads an author's login, for all queries" collides with an existing deleted-account convention

Deleted-author logins are already read two ways. Issue comments map a null author to `DELETED_AUTHOR_LOGIN` = "[deleted account]" (src/squadron/codehost/github_parse.py:81-82, 191), which tests/codehost/test_github_issue.py:105 pins. Review discussions and PR authors map it to "" (github_parse.py:121, 157). Thread authors are read separately (src/squadron/codehost/github_reviews.py:57). One function has to choose one value. That either changes the pinned issue test or keeps two paths, and the design does neither.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The watcher cannot call `start_review` as written

The design says "the start of a review becomes a function the watcher also calls" (line 113). The existing `start_review(review_type, ctx)` reads `ctx.params` and `was_passed(ctx, ...)`, takes the target from the typer context (168-173), and ends in `print_start`, which prints JSON and raises `typer.Exit` (src/squadron/cli/background/start.py:212-226). A watcher has no typer context, must not print or exit per review, and needs the `Attempt`. The design should say the new function takes plain values and returns the `Attempt`. It should also name the second `BackgroundStart` caller, src/squadron/cli/commands/run_background.py:176, which is missing from the component list (111-113).

Reviewer: haiku-xhigh, run 2

### [CONCERN] The submodule refusal departs from the plan's decision and the architecture's worktree invariant

The plan's decision for 388 is that "submodules that a fork's pull request changed are never fetched" (plan 301-302). The design refuses the whole review when `.gitmodules` is among the changed files (288-289). That is a different outcome, since the review does not run without those submodules, and a different trigger, since it keys on `.gitmodules` rather than on the submodules. The check lives in `sq review pr` (382), so it changes that command for every caller. The architecture requires the worktree to be complete and to fail by name for an unfetchable submodule (380-arch 246-248). The design should either keep the plan's outcome or amend the plan and architecture, and say which.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The CI path posts as a bot, against the architecture's attribution rule

Under D8 the example workflow posts as `github-actions[bot]` (305). The architecture says what squadron posts "is attributed to the operator, who asked for it" (93-95), and that "the comment is attributed to the operator's login because it is posted with their credentials" (302-304). It also defers GitHub over the API directly, for CI and runs without `gh`, until "a CI consumer exists" (86-92). The example workflow is that consumer, and it authenticates with a token from the environment. The design does not acknowledge either departure. It should say the Actions path posts as the workflow's identity and amend the architecture's attribution sentence, or narrow the workflow.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `KillMode=mixed` does not keep the review alive as D10 requires

Per systemd.kill(5), `KillMode=mixed` sends SIGTERM only to the main process and SIGKILL to the rest of the unit's processes at the end of the stop. The default `TimeoutStopSec` is 90 seconds, and a review takes minutes, so the worker would be killed at the timeout. A second signal, which exits the watcher at once (338-340), would kill it immediately. `KillMode=process` signals only the main process, which leaves the worker running as D10 intends. I have not run this under systemd. Verify the setting before the docs ship, and name it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An unattended run accepts a Codex profile that can read beyond the checkout

D11 refuses a recipe that runs a Claude Code command, because it reads instructions from the checkout. A Codex profile that pins a sandbox other than read-only is allowed. The code only logs that case at WARNING (src/squadron/providers/codex/agent.py:47-50, 275-284). That profile lets the reviewer read past the checkout, which 0.26.9 rules out (CHANGELOG.md:23), and the watcher posts what it says. The design's mitigation is documentation only (529-531). The watcher should refuse such a profile before the first pass, as D11 does for Claude Code.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The first run has no defined state, and no test covers it

The only rule is "a file that cannot be read stops the watcher" (229-230). A missing file is the normal first run, and it is not covered. The state should start empty with zero counts, but the Test Cases list (498-516) has no line for it. Add: "state file absent → created on the first attempt; counts start at zero; exit 0."

Reviewer: haiku-xhigh, run 2

### [CONCERN] Verification step 7 contradicts itself and depends on an unrelated pull request

Step 7 says pull request 251 "must not be reviewed here", then shows `would review` for it. D3 makes outside pull requests due unless `--author` or `--label` filters them (186-188). The expected output is the correct one. The step also depends on PR 251 staying open in another repository, and line 487 allows for it being closed. Change the expectation to `would review (outside)`, or show an `--author` filter, and use a scratch-repository pull request.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The design is heavier than the slice needs, and cuts can be named

1. D10's wait and second-signal rule (338-340). The plan asks only that signals "stop the loop between reviews and leave no scratch worktree behind" (plan 311). D1 makes the worker detached and self-finishing, and D4 settles it on the next watcher. The first signal can end the watcher at once.
2. D8's `__typename` on every author query (302-303). The only comparison of a GraphQL login with the operator's login is the thread filter at src/squadron/cli/commands/review_pr_inline.py:105. Narrow to that, or say what the other queries need.
3. The `pr_watch.interval_s` key (118, 364) duplicates `--interval`. Keep one.
4. Development Approach (535-544) restates the task order that the task breakdown owns.

Reviewer: haiku-xhigh, run 2

### [NOTE] `_start` needs a Typer context the watcher does not have

D1 (line 112) says "the start of a review becomes a function the watcher also calls," but `_start` (lines 176-182) runs `_check_options(ctx)` (lines 152-161), which reads `ctx.params` and `was_passed`. The watcher has no Typer context. The design should say which checks the watcher runs itself and which move into a function that takes the arguments.

Reviewer: haiku-xhigh, run 1

### [NOTE] The window between the worker's receipt and the state write

The attempt is recorded after the start returns. A watcher killed between the receipt and the write leaves a review the state does not know about. The next start sees no `running` attempt, and a later failure of that review is not counted for D5. Writing the attempt, keyed to the listed head, before the start and filling in the review id after closes the window. The likelihood is low, but D5's "also over a restart" criterion covers it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The author login has three readers today

`_nested_str` returns "" for a null author (lines 85-90). `DELETED_AUTHOR_LOGIN`, "[deleted account]" (line 82), is the sentinel for issue comments (line 191), and `issue_text.py:34` renders that login. `_nested_login` (`github_cli.py:111-116`) reads REST logins. D8's "one function reads an author's login" (line 105) must choose one absent-author value and keep the issue-snapshot behavior, or change that output. The design should say which.

Reviewer: haiku-xhigh, run 1

### [NOTE] The credential is named in two incompatible ways

The prerequisites name "the Claude subscription" for the live run. D9 (line 323) and walkthrough step 9 (line 493) need an `ANTHROPIC_API_KEY` secret. The default SDK profile uses the session login and names no key, and no `ANTHROPIC_API_KEY` appears in `src`. The design should name the credential the Actions run uses, and state that squadron does not check it (see the credential finding above).

Reviewer: haiku-xhigh, run 1

### [NOTE] Stream rule for the failure line

Line 376 says events go to stdout and "refusals and errors go to stderr." The example's `#14 failed: judge_failed` is an error line by that rule, but the example does not show a stream. The design should say which stream the failure line uses.

Reviewer: haiku-xhigh, run 1

### [PASS] The start mechanics that D1 and D4 describe exist as described

`BackgroundStart` has two callers, `review_background.py:182` and `run_background.py:176`, as D1 says. It builds the worker from `sys.argv[1:]` (`start.py:127`), so the argument change is needed. `start_new_session=True` (`launcher.py:97`) gives the session D10 relies on. `review_running`, `start_unconfirmed` (which carries a run id, `start.py:137-139`), `judge_failed`, `post_failed`, `provider_error` and `nothing_to_review` all exist (`start_failure_kind.py:27-43`, `review_job.py:30-37`). `nothing_to_review` is raised after `mark_started` (`review_pr.py:417`, `439-441`), so it is a recorded review outcome, as D4's table says.

Reviewer: haiku-xhigh, run 1

### [PASS] The flags, config keys and marker parsing that D2, D3 and D5 use exist

`--reviews-dir`, `--judge`, `--inline`, `--judge-model` and `--background` exist on `sq review pr` (`review_pr.py:289-347`). `review.external_reviews_dir` is a shipped key (`config/keys.py:385`). `resolve_reviews_dir` has the rules D2 names (`reviews_dir.py:81-118`). `parse_reviewed_marker` returns `verdict=None` for a 0.26.0 marker (`review/pr_markers.py:119-128`), matching the Test Case. `check_judge_options` takes `judge`, `judge_model` and `checkout_cwd` (`review_pr_judge.py:76-78`). `pr_app` and `resolve_locator` exist (`cli/commands/pr.py:46-77`). The 390 measurement of 231 of 248 is recorded (`project-documents/user/tasks/390-tasks.sort-pr-findings-into-block-fix-skip-and-drop.md:328`).

Reviewer: haiku-xhigh, run 1

### [NOTE] A kill between the start and the state write leaves a failed head open to a retry

The attempt is recorded after the start returns (134). If the watcher dies in that gap, the review still runs, and the next watcher gets `review_running` (238). That leaves the PR for the next pass without recording an outcome. When the review fails, nothing marks the head as tried, so it is retried. The window is small. Record the review id as soon as the start returns, or let a `review_running` answer adopt the running record.

Reviewer: haiku-xhigh, run 2

### [NOTE] The zero-allowed outside limit needs a config reader the codebase lacks

The design says `pr_watch.max_outside_reviews_per_day` can be `0` (254). The existing int readers are `get_positive_int_config` (src/squadron/config/manager.py:162-164) and a unit-interval reader, and neither accepts zero. Add a non-negative reader, or define the zero case explicitly.

Reviewer: haiku-xhigh, run 2

### [NOTE] `--once` exit codes leave two outcomes unmapped

`--once` returns 0 for "reviewed or held" and 1 for "a review failed or the pass could not finish" (366-368). A PR left for the next pass on `review_running` or `target_not_found` (238) fits neither. An UNKNOWN verdict exits 1 from `_exit_on` (src/squadron/cli/commands/review.py:533-553), and the design does not say whether that counts as failed. Name both.

Reviewer: haiku-xhigh, run 2

### [NOTE] Loop errors have no exit code, against the architecture's failure-mode rule

The architecture says each named failure is a WARNING-or-higher log line and a non-zero exit (380-arch 141-145). The loop logs a host failure and carries on, and it exits 0 on a signal (368). That is a reasonable choice for a long-running loop, but the design should say so: loop errors are logged at WARNING, and only `--once` carries the exit code. Test line 512 has no exit to assert.

Reviewer: haiku-xhigh, run 2

### [NOTE] "An idle pass is one host call" holds only for up to 100 open pull requests

The listing shares the thread listing's page bound of `MAX_DISCUSSION_PAGES` (src/squadron/codehost/github_cli.py:91), so it pages in groups of 100. The design should restate the timeout bound for the new calls, as the architecture's every-call-bounded rule requires (380-arch 141-148), and the poll rate the plan lists as a risk (plan 317).

Reviewer: haiku-xhigh, run 2

### [NOTE] The money bound is per repository, so it grows with the number of repositories watched

The state file and both limits are per repository (71, 144). An operator who watches ten repositories has ten times the daily bound. The plan asks for "a bound" on spend (plan 295-296). The design should say the bound is per watcher, and state the total with N repositories.

Reviewer: haiku-xhigh, run 2

### [NOTE] The watcher's `--reviews-dir` gives its reviews a different file name from a manual review in the same folder

Passing the default folder as `--reviews-dir` makes the rule `FLAG`, which is not repository-scoped (src/squadron/review/reviews_dir.py:40-60). So the artifact name gets the owner-and-repo qualifier (src/squadron/cli/commands/review_pr.py:516). A manual review in the same repository, using the default rule, gets no qualifier. The design should say which name the watcher's reviews get, or pass the default rule through.

Reviewer: haiku-xhigh, run 2

### [NOTE] D7's check runs before a judge that may make no worktree

`run_judge` returns before creating a worktree when there are no judged findings (src/squadron/cli/commands/review_pr_judge.py:125-126). The refusal as written fires on a fork's `.gitmodules` change even where no worktree would be made. Either accept the stricter refusal and say so, or check where the worktree is actually created.

Reviewer: haiku-xhigh, run 2

### [NOTE] The live Actions run needs a key and a package name the design leaves out

Step 9 says the workflow "installs squadron from PyPI", but the distribution is `squadron-ai` (pyproject.toml:2), and `pip install squadron` would be wrong. The live run also needs `ANTHROPIC_API_KEY` (493), which the "For the live run" line (88-89) does not mention. That line names the Claude subscription instead.

Reviewer: haiku-xhigh, run 2

### [PASS] D8's central claim holds: the comment lookup and the thread lookup use different login forms

The comment lookup is REST and gives `github-actions[bot]`. The thread query is GraphQL with `author{login}` (src/squadron/codehost/github_queries.py:45) and gives `github-actions`. The thread filter compares exactly (src/squadron/cli/commands/review_pr_inline.py:105), so a second post would repeat the threads, as the design says.

Reviewer: haiku-xhigh, run 2

### [PASS] The `BackgroundStart` change is needed, as the design says

`BackgroundStart._attempt` starts the worker with `sys.argv[1:]` (src/squadron/cli/background/start.py:127), so the watcher's own command line would be what runs. The change to take the worker's arguments is needed.

Reviewer: haiku-xhigh, run 2

### [PASS] D2's resolution order and the `--reviews-dir` flag match the code

`resolve_reviews_dir` applies the flag, then the checkout's folder, then `review.external_reviews_dir`, then `~/.config/squadron/reviews/<host>/<owner>/<repo>/` (src/squadron/review/reviews_dir.py:81-118; key at src/squadron/config/keys.py:385-397). The flag exists (src/squadron/cli/commands/review_pr.py:287).

Reviewer: haiku-xhigh, run 2

### [PASS] D9's exit code 2 is the FAIL verdict

`_exit_on` exits 2 for FAIL and 1 for UNKNOWN or an unsaved review (src/squadron/cli/commands/review.py:533-553). The workflow's rule that exit 2 counts as success matches.

Reviewer: haiku-xhigh, run 2

### [PASS] D7's three worktree paths are as described

The scratch worktree for tools is made in review_pr.py (583-604). For a judge without a worktree, `run_judge` makes one (review_pr_judge.py:144-156), and `post_saved_review` calls `run_judge` for `--from --judge` (review_pr_from.py:125-132). The check can sit after the fetch in each path.

Reviewer: haiku-xhigh, run 2

### [PASS] Every failure kind and interface the design names exists

`review_running`, `target_not_found`, `host_failed`, `start_timeout`, `missing_credential`, `classification_failed`, `start_unconfirmed` and `git_failed` are in src/squadron/pipeline/start_failure_kind.py:27-42. `judge_failed`, `post_failed` and `provider_error` are in src/squadron/pipeline/review_job.py:35-37. The Interfaces Required names (`check_judge_options`, `resolve_locator`, `parse_reviewed_marker`, `marker_for`, `find_marked_comments`, `identify_operator`, `wait_for_run`, `BackgroundStart`, `BackgroundReviewStore`, `BackgroundReview`) all exist.

Reviewer: haiku-xhigh, run 2

### [PASS] D6 matches the plan and the architecture

The heading change, the "Not an approval" line, the hidden marker keeping `PASS`, and "every `--post`" match the plan (300-301) and the architecture (305-308). The findings above concern how the code supplies the author, not the rule.

Reviewer: haiku-xhigh, run 2

### [PASS] The 390 numbers match the recorded results

The results record 231 of 248 bugs in Block or Fix, and no critical or high bug in Skip or Drop (project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md:719). That is a single run for each arm (line 721).

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 38392 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 193
- Tokens — prompt / cached / cache write / completion / reasoning: 17358942 / 16795413 / 563321 / 361402 / not computed
- Duration: 1502.2 s
- Cost: $1.98
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
