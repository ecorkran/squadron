---
docType: review
layer: project
reviewType: tasks
slice: watch-and-review-open-prs
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: eed0ec67ecf8464959acc55951a54ea657759e9f
reviewedBlob: 7ebaed491e0861d966619e32b1fe76683b77715c
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md"
    chars: 33632
    sha256: da0e3f7cba5c9dca9fe2bebfd9ad01348e3de2d69f558b9cd1bf43c868176a9e
    whole: true
  - key: against
    path: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md"
    chars: 35282
    sha256: 77f53bd9d3a06f4c695bd5c31f21364fbf6fc298c8d95ab503c92e9fe07dd199
    whole: true
filesRead:
  - "src/squadron/cli/background/start.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/review/pr_comment.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/pipeline/background_review.py"
  - "src/squadron/cli/commands/review_progress.py"
  - "src/squadron/pipeline/start_failure_kind.py"
  - "tests/codehost/test_import_boundaries.py"
  - "tests/cli/pr_judge_support.py"
  - "src/squadron/review/pr_markers.py"
  - "docs/PR-MARKERS.md"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/review/reviews_dir.py"
  - "src/squadron/cli/commands/pr.py"
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/codehost/models.py"
  - "src/squadron/codehost/github_parse.py"
  - "src/squadron/codehost/github_queries.py"
  - "src/squadron/cli/background/worker.py"
  - "src/squadron/cli/background/start_hook.py"
  - "src/squadron/cli/commands/refusal.py"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/codehost/protocol.py"
  - "src/squadron/codehost/github_cli.py"
  - "src/squadron/cli/commands/run_background.py"
  - "src/squadron/cli/commands/review_pr_inline.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "tests/cli/pr_inline_support.py"
  - "tests/cli/test_review_pr_inline.py"
  - "tests/review/test_pr_sorted_summary.py"
  - "tests/cli/test_review_pr_sorted_post.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/config/keys.py"
  - "tests/config/test_keys.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/core/file_lock.py"
searches:
  - "list_files src/squadron/**/pr/**/*.py in ."
  - "grep ScratchWorktree\\(|run_judge\\( in ."
  - "grep BackgroundStart\\b|start_worker\\(|check_platform\\( in ."
  - "grep compose_summary|compose_comment|_resolve_live_head|build_inline_plan|_post_inline|_summary_body in ."
  - "grep resolve_reviews_dir|ReviewStart\\b|review_start\\(|mark_started|reviewed_sha in ."
  - "grep compose_summary|compose_comment|_resolve_live_head|build_inline_plan|_post_inline|_summary_body|def post_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep compose_summary|compose_comment|_resolve_live_head|build_inline_plan|_post_inline|_summary_body|post_review\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ScratchWorktree|submodule|\\.gitmodules in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/worktree.py"
  - "grep class ResolvedPullRequest|is_cross_repository|author_login|class PullRequestRecord|class HostComment|class OpenPullRequest|author_is_member|class FetchedRange in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep resolved\\b|ScratchWorktree|run_judge|resolve_pull_request|is_cross_repository in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_from.py"
  - "grep ScratchWorktree|run_judge|is_cross_repository|resolve_pull_request\\(|reviews_dir|_resolve_live_head|post_review\\(|record\\.head_sha|BackgroundReview|start_review|def  in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep ScratchWorktree|run_judge|is_cross_repository|def |resolve_pull_request\\(|checkout_cwd in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr_judge.py"
  - "grep class BackgroundReview\\b|class BackgroundReview\\(|schema_version|class ReviewStart|def review_start|def mark_started|reviewed_sha|def has_record|class BackgroundReviewStore|def wait_for_run|def load|def records_dir|def pruned|lock_exclusive_nowait in /Users/manta/source/repos/manta/squadron/src"
  - "grep review_start\\(|ReviewStart\\(|mark_started\\(|start_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def wait_for_run|def code_host_kind|def resolve_locator|def render_code_host_error|def code_host_logging|def refuse\\b|def identify_operator|def _next_page|MAX_DISCUSSION_PAGES\\s*=|def find_marked_comments|def parse_reviewed_marker|def resolve_head|def resolve_reviewer|def code_review_model|def calle\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep def parse_example|def find_marked_comments|def parse_reviewed_marker|def review_record|REVIEW_RECORD|class .*Support|def make_record|def write_record|def record_for in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/codehost/fixtures/gh/** in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files .github/workflows/* in /Users/manta/source/repos/manta/squadron"
  - "grep MAX_DISCUSSION_PAGES|_next_page\\(|NOT_FOUND|headRefOid|returncode == 4|exit_code == 4|== 4\\b in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep load|pytest|test-parallel|tests/ in /Users/manta/source/repos/manta/squadron/.github/workflows/ci.yml"
  - "grep load|testpaths|markers|addopts|-m  in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep load|pytest|-m|tests/ in /Users/manta/source/repos/manta/squadron/scripts"
  - "grep returncode|exit_code|GhExit|exit=|gh exit|GH_AUTH|not logged|auth login in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep mikemikimike|ecorkran|isCrossRepository|is_cross|def |author in /Users/manta/source/repos/manta/squadron/tests/cli/pr_post_support.py"
  - "grep ScratchWorktree|FakeScratchWorktree|class JudgeHarness|def worktree|run_judge|submodule in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep ^## |^### |^####  in /Users/manta/source/repos/manta/squadron/docs/PR-MARKERS.md"
  - "grep submodule in /Users/manta/source/repos/manta/squadron/tests"
  - "grep no blocking findings|Squadron review \u2014 PASS|## Squadron review \u2014  in /Users/manta/source/repos/manta/squadron/tests"
  - "grep submodule|isCrossRepository|cross|fork|headRepository|def test_|\\.gitmodules in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_worktree.py"
  - "grep submodule|isCrossRepository|is_cross|headRepository|gitmodules|mikemikimike|ecorkran in /Users/manta/source/repos/manta/squadron/tests/codehost/test_worktree.py"
  - "grep mikemikimike|pr_post_support|def posted_summary|author|operator|ecorkran in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_from.py"
  - "grep \\*\\*Model:\\*\\*|Reviewed:\\*\\*|splitlines\\(\\)\\[|lines\\[\\d|== body|== summary|== expected_body|Not an approval|verdict=PASS|verdict=\\{|'PASS'|\"PASS\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep OperatorIdentity\\(|login=|def identify in /Users/manta/source/repos/manta/squadron/tests/cli/pr_post_support.py"
  - "grep PASS|Model:|Reviewed:|== body|== summary in /Users/manta/source/repos/manta/squadron/tests"
  - "grep 1260|1_260|split\\(\\)|words|def test_ in /Users/manta/source/repos/manta/squadron/tests/docs/test_agent_overview_page.py"
  - "grep len\\(|pr_watch|review\\.external_reviews_dir|KEYS|def test_ in /Users/manta/source/repos/manta/squadron/tests/config/test_keys.py"
  - "grep pr\\.md|sq-pr|SKILL|subcommand|pr_app|def test_|\"pr\"|capability in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_surface.py"
  - "grep uses:|astral|checkout@|setup-uv@|python-version in /Users/manta/source/repos/manta/squadron/.github/workflows/ci.yml"
  - "list_files {commands/sq/pr.md,commands/agents/sq-pr/SKILL.md,docs/examples/*,tests/pr/**,tests/cli/test_review_background*.py,tests/cli/background/**,src/squadron/config/keys.py,src/squadron/review/reviews_dir.py,tests/review/test_reviews_dir.py,tests/docs/test_background_doc.py,tests/cli/test_review_pr_judge_\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files **/stand_in_gh*.py in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^name = |^version = |squadron-ai in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep ^## \\[?Unreleased|^## \\[ in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep external_reviews_dir|pr_watch|max_reviews|max_outside in /Users/manta/source/repos/manta/squadron/src"
  - "grep def has_command|sandbox:|sandbox\\b.*=|class ProviderProfile|class ResolvedReviewer|profiles:|claude-code-review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def resolve_reviewer|def check_judge_options|def code_review_model|def caller_gave_rules|resolve_reviewer\\(|check_judge_options\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def has_command|class ProviderProfile|class ResolvedReviewer|claude-code-review|def profiles|sandbox: str \\| None in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep receipt|go_sent|def ready_blocking|def ready\\b|def ready\\(|\"go\"|GO\\b|sends go|ready in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background"
  - "grep \"wait\"|def wait|runs_app|@runs_app in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep operation|Operation|six|five|four|seven in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/protocol.py"
  - "grep \\(CodeHost\\)|CodeHost\\):|runtime_checkable|class CodeHost|Thirteen|len\\(.*CodeHost|dir\\(CodeHost|__protocol_attrs__|inspect\\.getmembers in /Users/manta/source/repos/manta/squadron"
  - "grep _unused_id|review_background\\._start|_start\\(|import _|from squadron\\.cli\\.commands\\.review_background import in /Users/manta/source/repos/manta/squadron/tests"
  - "grep mark\\.timing|pytestmark|< 1|under a second|elapsed|monotonic\\(\\) - in /Users/manta/source/repos/manta/squadron/tests/load"
  - "grep pr_app\\s*=|NOTHING_TO_REVIEW|nothing_to_review in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep BaseException|except SystemExit|raise$ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background/launcher.py"
  - "grep warning|WARNING in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_wait.py"
  - "grep heartbeat_at|CONFIG_KEYS\\)|for .* in CONFIG_KEYS|sorted\\(CONFIG_KEYS|keys\\(\\)\\) ==|model_dump\\(\\) ==|== \\{\"schema_version\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review_start_checks|EmptyScope|empty_scope|NOTHING_TO_REVIEW in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep ^def |def check_profile in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep def check_profile in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def reports_start_failure|hook\\.failed|except StartFailure|def _report in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background/start_hook.py"
  - "list_files **/{codehost/github_queries.py,codehost/models.py,codehost/github_parse.py,codehost/protocol.py,codehost/github_cli.py,codehost/worktree.py,review/pr_comment.py,review/reviews_dir.py,config/keys.py,cli/background/start.py,cli/commands/review_background.py,cli/commands/run_background.py,pipeline/back\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{pr,pr/__init__.py} in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^(def |class |    def )?(_resolve_live_head|post_review|_post_inline|build_inline_plan|_summary_body|compose_summary|compose_comment|run_judge|start_review|check_platform|resolve_reviews_dir|find_marked_comments|marker_for|parse_reviewed_marker|wait_for_run|code_host_kind|check_judge_options|resolve\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep MAX_DISCUSSION_PAGES|_next_page|authorAssociation|OWNER|COLLABORATOR|def list_|def _list|labels|headRefOid|isDraft|class PullRequestRecord|class HostComment|class CodeHost\\b|operations|protocol in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep ScratchWorktree\\(|run_judge\\(|BackgroundStart\\(|start_review\\(|compose_summary\\(|compose_comment\\(|_resolve_live_head\\(|_summary_body\\(|build_inline_plan\\(|_post_inline\\(|check_platform\\(|external_reviews_dir|resolve_reviews_dir\\( in /Users/manta/source/repos/manta/squadron"
  - "grep def start_worker|argv|class StartInterruptedError|except BaseException|raise$|def _launch|sys.executable|squadron in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background/launcher.py"
  - "grep class FakeScratchWorktree|def worktree|ScratchWorktree|def __init__|def __enter__ in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "list_files {tests/codehost/fixtures/gh/*,tests/codehost/test_import_boundaries.py,tests/load/*.py,tests/pr/*.py,tests/cli/pr_post_support.py,tests/docs/doc_examples.py,tests/pipeline/review_record_support.py,tests/cli/background/*.py,tests/cli/test_command_surface.py,tests/review/test_pr_markers_doc.py,tests/c\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep review \u2014 PASS|review \u2014 \\{|Squadron review \u2014 |\"PASS\"|verdict=PASS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep mikemikimike|ecorkran|OPERATOR|AUTHOR|author_login=|login= in /Users/manta/source/repos/manta/squadron/tests/cli/pr_post_support.py"
  - "grep Squadron review|no blocking findings|_Generated by squadron|posted_summary\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\*\\*Model:\\*\\*|Not an approval|Stale:|author|AUTHOR|\"login\"|OPERATOR|operator_login|\\\"ecorkran\\\"|\\\"mikemikimike\\\" in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep (summary|body|comment|posted|visible)\\s*==\\s*|==\\s*(summary|body|visible|posted)\\b|startswith\\(visible|in body\\b.*Squadron|split\\(\"\\\\n\"\\)\\[1\\]|lines\\[[0-3]\\] in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review_running|target_not_found|host_failed|start_timeout|start_failed|start_unconfirmed|missing_credential|classification_failed|nothing_to_review|orphaned|not_found|unreadable|unknown_status|timed_out|paused|judge_failed|post_failed|provider_error|UNSUPPORTED_PLATFORM|unsupported in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ReviewStart\\b|def review_start\\b|def mark_started|ReviewStart\\(|review_start\\(|mark_started\\(|reviewed_sha|head_sha in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep NOTHING_TO_REVIEW|nothing_to_review|background_review\\(|BackgroundStart|--background|background:|def review_pr\\b|def review_pr_command|@review_app|resolve_locator\\(|def _pr_identity in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep class ResolvedReviewer|def profiles|def has_command|class Recipe\\b|class ProviderProfile|sandbox:|def code_review_model|def caller_gave_rules|def resolve_reviewer|def check_profile|def with_judge|def check_judge_options|class ReviewerInputs in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep pr_app|review_pr|import in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "grep ^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep def |sandbox in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background/credentials.py"
  - "grep def resolve_model_alias|def stage_model|def model_allows_tools|def code_review_model|def caller_gave_rules|def _resolve_model_and_profile in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class StageModel|profile|sandbox in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/stage_config.py"
  - "list_files {scripts/test-parallel,DEVLOG.md,CHANGELOG.md,docs/examples,commands/sq/pr.md,commands/agents/sq-pr/SKILL.md,docs/PR-MARKERS.md,docs/AGENT-OVERVIEW.md,docs/COMMANDS.md,README.md,tests/load/test_background_start.py,tests/load/test_worktree_concurrency.py,tests/cli/test_review_pr_judge_new.py,tests/cl\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep split_words|word|1260|1_260|MAX_WORDS|len\\(.*split\\(\\) in /Users/manta/source/repos/manta/squadron/tests/docs/test_agent_overview_page.py"
  - "grep pr|PR|def test_|_COMMANDS|SUBCOMMANDS|= \\[|= \\(|= \\{ in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_surface.py"
  - "grep section|Section|## |def test_|verdict=|PASS in /Users/manta/source/repos/manta/squadron/tests/review/test_pr_markers_doc.py"
  - "grep squadron\\.pr|\"pr|squadron\\.cli|typer|def test_|FORBIDDEN|_PACKAGES|BAN|review|codehost\\b in /Users/manta/source/repos/manta/squadron/tests/codehost/test_import_boundaries.py"
  - "grep external_reviews_dir|len\\(KEYS|len\\(CONFIG|len\\(_KEYS|len\\(registry|len\\(ALL|REGISTRY|_REGISTRY|ConfigKey\\( in /Users/manta/source/repos/manta/squadron"
  - "grep COMMANDS\\.md|README\\.md|CHANGELOG|DEVLOG|AGENT-OVERVIEW|examples|\\.yml|workflow in /Users/manta/source/repos/manta/squadron/tests"
  - "grep CONFIG_KEYS|pr_app|registered_commands|list_commands|\\.registered_groups|subcommands in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^def |^class  in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep class Call|LIST|pullRequests|states:|pull_request\\.json|comments|def |argv|me\\b|PATCH|POST in /Users/manta/source/repos/manta/squadron/tests/cli/background"
  - "grep def _graphql|def _rest|_GRAPHQL_NULL|\"-F\"|\"-f\"|cursor in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/github_cli.py"
  - "grep ^#{1,4} |verdict in /Users/manta/source/repos/manta/squadron/docs/PR-MARKERS.md"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep def _graphql|def _rest|def _gh\\b|def _run_gh|def _gh_call in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep BackgroundStart|start_worker|sys\\.argv|check_platform|_unused_id|start_review\\b.*import|from squadron\\.cli\\.commands\\.review_background|from squadron\\.cli\\.background\\.start import|resume_command|continue_command in /Users/manta/source/repos/manta/squadron/tests"
  - "grep typer\\.Option\\(|\"--[a-z-]+\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "grep def parse_example|def [a-z_]+\\(|^def |^class  in /Users/manta/source/repos/manta/squadron/tests/docs/doc_examples.py"
  - "grep ^def |^class |start_worker|scripted in /Users/manta/source/repos/manta/squadron/tests/pipeline/review_record_support.py"
  - "grep submodule in /Users/manta/source/repos/manta/squadron/tests"
  - "grep isCrossRepository|cross|fork|headRepository|populated|submodule|def test_|gitmodules in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_worktree.py"
  - "grep isCrossRepository|is_cross_repository|cross_repo|headRepository in /Users/manta/source/repos/manta/squadron/tests"
  - "grep uses: (actions/checkout|astral-sh/setup-uv)@|setup-uv|checkout@ in /Users/manta/source/repos/manta/squadron/.github"
  - "grep ^##  in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep def resolve_head in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
  - "grep load|pytest|test-parallel|-m  in /Users/manta/source/repos/manta/squadron"
  - "grep mark\\.timing|pytestmark|mark\\.load in /Users/manta/source/repos/manta/squadron/tests/load"
  - "grep autouse|HOME|Path\\.home|setenv\\(\"HOME\"|patch_config_paths|monkeypatch\\.setattr\\(Path, \"home\" in /Users/manta/source/repos/manta/squadron/tests/conftest.py"
  - "grep CODE_REVIEW_RECIPE|CODE_REVIEW_MODEL|claude-code-review|claude_code|command in /Users/manta/source/repos/manta/squadron/src/squadron/review/default_reviewer.py"
  - "grep claude-code-review in /Users/manta/source/repos/manta/squadron"
  - "grep review_start|Thirteen|dir\\(GitHubCli|model_dump\\(\\)\\s*==|\"project_root\"|\"heartbeat_at\"|mark_started in /Users/manta/source/repos/manta/squadron/tests"
  - "grep provider_error|PROVIDER_ERROR|class FailureKind|JUDGE_FAILED = |POST_FAILED = |judge_failed in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \"login\"|several|more than one|ambiguous|remote names in /Users/manta/source/repos/manta/squadron/tests/codehost/fixtures/gh/user.json"
  - "grep def select_remote|Ambiguous|ambiguous|remote_names|names the|several in /Users/manta/source/repos/manta/squadron/src/squadron/codehost"
turns: 182
promptTokens: 15831773
cachedTokens: 15215531
cacheWriteTokens: 616068
completionTokens: 327333
durationSeconds: 1311.1
costUsd: 1.941918
runId: run-20261228-p56-73714da9
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`BackgroundStart.arguments` has no stated place in the dataclass, and the positional caller would misbind"
    location: "src/squadron/cli/background/start.py:71-76"
  - id: F002
    severity: concern
    category: test-strategy
    summary: "Task 11.3 asserts a sub-second bound with no timing marker, no CI wiring, and a threshold the design does not state"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:416-419"
  - id: F003
    severity: concern
    category: process
    summary: "Task 15 pushes the workflow to `main` of the scratch repository, which nothing authorizes"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:476"
  - id: F004
    severity: concern
    category: proportionality
    summary: "`pr/watch_loop.py` would hold four jobs; the design's size target needs a split"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:293-327"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "Two Test Cases name exit codes that no task asserts"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md:569-572"
  - id: F006
    severity: concern
    category: correctness
    summary: "A start that comes back as `Attempt.failure` is not mapped; the plan covers only a raised `StartFailure`"
    location: "src/squadron/cli/background/start.py:128-140"
  - id: F007
    severity: concern
    category: correctness
    summary: "The non-inline `--post` path calls `compose_summary` directly, and Task 3.1 does not name it"
    location: "src/squadron/cli/commands/review_pr_post.py:216"
  - id: F008
    severity: concern
    category: process
    summary: "Eighteen commit markers for sixteen tasks: nearly every task ends with a commit"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:127-492"
  - id: F009
    severity: concern
    category: existing-code
    summary: "The outside limit of 0 cannot be read with the existing config helpers"
    location: "src/squadron/config/manager.py:155-164"
  - id: F010
    severity: concern
    category: test-coverage
    summary: "Task 3.2 would update one test's expected body with the wrong value"
    location: "tests/cli/test_review_pr_inline.py:98-102"
  - id: F011
    severity: concern
    category: test-coverage
    summary: "Refusals are not asserted to log one WARNING with the kind"
    location: "src/squadron/cli/commands/refusal.py:17-25"
  - id: F012
    severity: concern
    category: error-handling
    summary: "Task 9.1 silently falls back to the listed head when the record cannot be read"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:348"
  - id: F013
    severity: concern
    category: proportionality
    summary: "The load test is not required by the slice, and its threshold is invented"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:416"
  - id: F014
    severity: note
    category: test-coverage
    summary: "Refusals log the message at WARNING, not the kind"
    location: "src/squadron/cli/commands/refusal.py:17-25"
  - id: F015
    severity: note
    category: scope
    summary: "Task 2.1 does not name `review_pr_judge.py`, which owns `run_judge`"
    location: "src/squadron/cli/commands/review_pr_judge.py:110-147"
  - id: F016
    severity: note
    category: correctness
    summary: "\"(a link counts too)\" is ambiguous"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:133"
  - id: F017
    severity: note
    category: correctness
    summary: "A Facts claim is incomplete: `_attempt` also turns `OSError` into an answer"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:70-71"
  - id: F018
    severity: note
    category: correctness
    summary: "`ResolvedReviewer.profiles` holds profile names, so Task 9.1 needs the lookup named"
    location: "src/squadron/cli/commands/review.py:906"
  - id: F019
    severity: pass
    category: test-coverage
    summary: "D6's PASS-heading assertions are all named"
    location: "tests/cli/test_review_pr_judge_new.py:162"
  - id: F020
    severity: pass
    category: correctness
    summary: "Every `ScratchWorktree` and `run_judge` call site is named"
    location: "src/squadron/cli/commands/review_pr.py:592"
  - id: F021
    severity: pass
    category: sequencing
    summary: "The head Task 8.3 reads from the record exists by the time the receipt arrives"
    location: "src/squadron/cli/commands/review_progress.py:137"
  - id: F022
    severity: pass
    category: correctness
    summary: "The listing query carries every field `PullRequestRecord` needs, and old records still load"
    location: "src/squadron/codehost/models.py:42-52"
  - id: F023
    severity: note
    category: existing-code
    summary: "`_attempt` also turns an OSError into an answer"
    location: "src/squadron/cli/background/start.py:128-132"
  - id: F024
    severity: note
    category: docs
    summary: "`ReviewStart`, `review_start` and `mark_started` live in a file the task does not name"
    location: "src/squadron/cli/commands/review_progress.py:55-95"
  - id: F025
    severity: note
    category: docs
    summary: "`Call.LIST` does not exist yet"
    location: "tests/cli/background/code_host.py:32-40"
  - id: F026
    severity: note
    category: process
    summary: "The fixture capture depends on a public repository the agent cannot choose"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:108"
  - id: F027
    severity: note
    category: docs
    summary: "Task 9.1 leaves out how the reviewer is resolved"
    location: "src/squadron/cli/commands/review_pr.py:386"
  - id: F028
    severity: note
    category: error-handling
    summary: "`check_platform` raises StartFailure, not `refuse()`"
    location: "src/squadron/cli/background/start.py:38-45"
  - id: F029
    severity: note
    category: process
    summary: "The slice file has uncommitted edits that the Decided list depends on"
    location: "project-documents/user/slices/388-slice.watch-and-review-open-prs.md"
  - id: F030
    severity: note
    category: proportionality
    summary: "Test 9.2 tests every combination of the optional values"
    location: "project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:357"
---

# Review: tasks — slice 388

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.8979 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $1.0416 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 18 → 13 findings | $0.0024 |

## Findings

### [CONCERN] `BackgroundStart.arguments` has no stated place in the dataclass, and the positional caller would misbind

Task 4.1 (line 182) adds a required `arguments: Sequence[str]` and does not say where. The class ends with `continue_command: … = None` (start.py:76). Appended after it, the dataclass raises TypeError at import. Inserted before it, the positional call at `src/squadron/cli/commands/run_background.py:176` (`BackgroundStart(manager, manager.runs_dir, resume_command)`) binds `resume_command` to `arguments`. `continue_command` then becomes None and the "To continue it:" hint disappears (start.py:157-158). The task should place `arguments` before `continue_command`, pass `continue_command=` by keyword at run_background.py:176, and update `tests/cli/background/test_start.py:137-148` as well.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "BackgroundStart's required `arguments` field conflicts with the defaulted `continue_command`" (src/squadron/cli/background/start.py:70-76)

Task 4.1 (388-tasks line 182) asks for a required `arguments: Sequence[str]` field. `continue_command` at start.py:76 already has a default. A required field declared after it is a TypeError at import. If the field goes before it, the positional call at `run_background.py:176`, `BackgroundStart(manager, manager.runs_dir, resume_command)`, silently binds the resume function to `arguments`, and the error only appears when `start_worker` iterates it. The task should make the field keyword-only and update the calls in `run_background.py:176` and `review_background.py:182` to use keywords.

### [CONCERN] Task 11.3 asserts a sub-second bound with no timing marker, no CI wiring, and a threshold the design does not state

- The bound "under a second" appears nowhere in the slice design. The design's only performance statement is the call count, "one call for every 100 open pull requests" (slice lines 218-219). The bound is new and has no requirement behind it, which is scope creep.
- Load tests that assert a time bound carry `pytestmark = pytest.mark.timing`, for example `tests/load/test_diff_judge_load.py:26`, `test_fix_context_blocking.py:29`, `test_github_issue_paging.py:28` and `test_grep_timeout.py:23`. `pyproject.toml:109` says such tests need an idle machine, and `scripts/test-parallel:17-19` runs them alone. Without the marker the test runs under `-n auto` in the default CI job (`.github/workflows/ci.yml:31`) and can flake.
- The task adds a load test with no CI wiring task, which the rule requires. The default run does pick up `tests/load`, but that gate is implicit.
- "Makes one listing" is ambiguous. At 100 per page and `MAX_DISCUSSION_PAGES = 10` (`src/squadron/codehost/github_cli.py:91`), 1,000 open pull requests take 10 calls. Assert the call count, as D3 does.

The fix is to drop the bound or take it from the design, add `pytestmark = pytest.mark.timing`, add an explicit CI note, and count pages.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 11.3's timing test has no `timing` marker and no explicit CI gate" (pyproject.toml:109)

Task 11.3 (lines 416-417) asserts the pass takes "under a second". The repo marks such tests `timing`, and `scripts/test-parallel:17-19` runs them alone. Existing timing load tests use `pytestmark = pytest.mark.timing` (tests/load/test_github_issue_paging.py:28). Without the marker, the test runs under `-n auto` and can flake. CI runs the whole suite through `scripts/test-parallel` (.github/workflows/ci.yml:31), so the task should name the marker and say that CI picks the test up.

### [CONCERN] Task 15 pushes the workflow to `main` of the scratch repository, which nothing authorizes

The slice authorizes a live run in `ecorkran/review-agent-scratch` (slice lines 96-97, 491-492). It does not authorize a push to `main`, which the rules place under BLOCKED. A `pull_request` run takes its workflow file from the PR's merge commit, which includes the head branch's copy. So the file can live on `watch-388-workflow` alone, and step 8 can delete that branch without a push to `main`. The task should say "on branch `watch-388-workflow`" in place of "on `main`."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 15 puts the example workflow on the scratch repo's `main`" (project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:476)

A push to `main` needs authorization, and the slice does not give it. Design step 7 (slice lines 546-549) needs only a pull request. A `pull_request` run uses the workflow file from the pull request's merge commit, so the unchanged file can sit on a throwaway branch such as `watch-388-workflow`. The task should push that branch, open the pull request from it, and in step 8 close the pull request and delete the branch.

### [CONCERN] `pr/watch_loop.py` would hold four jobs; the design's size target needs a split

Tasks 8.3 and 8.5 put into one module the reviews Protocol, one pass, both D4 tables, held-line bookkeeping, the failed-start path, the settle step (lines 320-321), and the loop with `provider_error` counting and the exit mapping (lines 322-325). The design says the module must stay "near 300 lines" (slice lines 62-63), and the general rule caps source files near 300 (task line 98). The task names no split. Move the two D4 tables into a pure `pr/watch_outcome.py`, the same way `watch_plan` is pure, and put settle and loop counting into `pr/watch_settle.py`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 8 is too large, and `watch_loop.py` is set up to exceed the size the plan itself sets" (project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:280)

The Decided list says `watch_loop.py` must stay near 300 lines (lines 62-63). Tasks 8.3 and 8.5 (lines 293-327) put the pass, settling, the loop, both D4 outcome tables, the held line and a Protocol in that module, with Effort 4 and 3. Task 8 also spans seven sub-items and two commits. Move the settling and the two tables into a new `pr/watch_settle.py`, or split Task 8 into 8.1-8.2 and 8.3-8.7.

### [CONCERN] Two Test Cases name exit codes that no task asserts

Test Case lines 569-570: a `review_running` start leaves the pull request for the next pass, its attempt is gone, and `--once` exits 1. Line 572: documentation only gives `nothing to review`, exit 0, and no limit used. Task 8.4 (lines 311-312) names both cases without the exit code. Task 10.3 (line 393) names exit 0 for a posted FAIL, nothing due and held, and exit 1 for a failed review. It does not name `review_running` (exit 1 per slice lines 430-432) or `nothing_to_review` (exit 0). Add both to 10.3.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No task asserts the `--once` exit code for a due pull request left for the next pass" (project-documents/user/tasks/388-tasks.watch-and-review-open-prs.md:393)

Slice Test Cases (slice lines 569-570) require that a `review_running` start leaves the pull request for the next pass, drops its attempt, and makes `--once` exit 1. The Decided list (task lines 53-54) adds the same exit rule. Task 8.4 (line 311) asserts the outcome only. Task 10.3's exit-code bullet (line 393) covers a posted FAIL, nothing due, held, and a failed review, not this case.

### [CONCERN] A start that comes back as `Attempt.failure` is not mapped; the plan covers only a raised `StartFailure`

Task 8.3 (lines 294-296) makes "starting" raise a typed error. Task 9.1 (lines 347-349) says only that "a `StartFailure` that is raised is a failed start." But `BackgroundStart._attempt` does not raise a worker's failure. It returns `Attempt(failure=…)` (start.py:131-140, `start_failure` at 182-196). A `review_running` raised inside the worker (`src/squadron/cli/commands/review_progress.py:143-149`) is reported through `reports_start_failure`, which calls `hook.failed` (`start_hook.py:109-111`). The watcher receives it as a returned failure dict with `run_id` None. Only `review_background.py:132-133` turns a raised StartFailure into an Attempt. Nothing says to read `attempt.failure["kind"]` and map it through D4's start table (slice lines 280-284). An implementer who follows 4.2 ("it can raise StartFailure") could treat the failure as a started review and wait for a record that does not exist. The task should state that `attempt.failure` set with no `run_id` is a failed start whose kind goes through that table, and that `start_unconfirmed` with a `run_id` counts as started.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The non-inline `--post` path calls `compose_summary` directly, and Task 3.1 does not name it

Task 3.1 (lines 158-160) routes the result through `_post_inline`, `build_inline_plan` and `_summary_body`. `post_review` also calls `compose_summary(review, record, live_head_sha=live_head_sha)` directly when `--inline` is off (review_pr_post.py:216). The new keyword is required (line 154-155), so that call raises TypeError until it is updated. The "without `--inline` too" test (lines 170-171) cannot pass. The task should name this call. `post_review` already holds `operator_login` (review_pr_post.py:193), and `ResolvedPullRequest.author_login` exists (`src/squadron/codehost/models.py:91`), so the flag can be computed once in `post_review` for both paths.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Eighteen commit markers for sixteen tasks: nearly every task ends with a commit

The rule places markers at working, tested points, not after every task. The file has 18 markers, at lines 127, 149, 177, 198, 210, 224, 253, 278, 317, 339, 366, 398, 419, 434, 449, 467, 482 and 492. Candidates to fold: 224 (Task 5, not used until Task 10) into 253; 366 (Task 9, "Nothing uses this module until Task 10", line 364) into 398; 449 and 467 into 492; 482 into 492. That brings it to about 12.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The outside limit of 0 cannot be read with the existing config helpers

Task 5.2 (line 220) and Task 10.1 (line 372) say the outside limit must be "at least 0" without naming a reader. `check_positive_int` and `get_positive_int_config` reject 0. The design needs 0 as a valid setting that makes outside pull requests never due (slice lines 303-305). A junior who reuses the positive helper will refuse the documented value. The task should name a non-negative check with a message naming the key, and Task 5.2 should test the 0 case.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 3.2 would update one test's expected body with the wrong value

The test builds `visible` with `compose_summary(...)` and asserts `body.startswith(visible)`. Its pull request is by `mikemikimike`, not the operator `ecorkran` (tests/cli/pr_post_support.py:86), so the posted body carries D6's line. Task 3.2 (lines 164-165) and the design's Development Approach table (slice line 618) both call these the operator's own bodies, which leads to passing `own_pull_request=True` and a failing test. The file needs an explicit value of False here, and the reversal list should name it, because D6 changes the body for every verdict, not only the PASS heading.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Refusals are not asserted to log one WARNING with the kind

Slice line 292-293 requires one WARNING with the pull request and the kind for every failure, including a refused second watcher and an unreadable state file. Test Cases line 561 says the same. `refuse()` logs only the message at line 23, and Task 10.3 (lines 390-391) lists these refusals with no assertion on a WARNING or a kind. The refusal message needs to carry the kind, or the kind needs to be logged, and Task 10.3 should assert it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 9.1 silently falls back to the listed head when the record cannot be read

The task says "the head from the record, or the listed one when it cannot be read". The design takes the attempt's head from the record (slice lines 249-251). The general rules forbid silent fallback values. If the record is unreadable after a receipt, the attempt should be recorded as failed with a WARNING, or the watcher should stop. It should not write a substitute head.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The load test is not required by the slice, and its threshold is invented

The slice's Technical Requirements (slice lines 494-499) have no performance requirement. D3 asks only for a listing-only idle pass, one call per 100 pull requests (slice lines 218-219). Task 8.4 (line 314) already tests that call count. The "under a second" threshold on 1,000 pull requests is new. Cut Task 11.3, or fold its call-count assertion into 8.4.

Reviewer: haiku-xhigh, run 2

### [NOTE] Refusals log the message at WARNING, not the kind

The slice asks for one WARNING with the kind for a second watcher and a bad state file (slice line 561, and D4's last paragraph at lines 292-293). `refuse()` logs the message only (refusal.py:23), and the kind goes into the exit object (line 25). Task 10.1 (lines 374-376) says "through `refuse()`." Either name the kind in the message or assert it in 10.3. The exit code and the stderr line are already correct.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2.1 does not name `review_pr_judge.py`, which owns `run_judge`

Task 2.1 (lines 135-137) names `review_pr.py` and `review_pr_from.py`. The slice's component list (slice line 123) also names `review_pr_judge.py`, and `run_judge` lives there with its `ScratchWorktree(...)` call at line 147. The change is required in that file, so name it.

Reviewer: haiku-xhigh, run 1

### [NOTE] "(a link counts too)" is ambiguous

It is unclear whether a symlink named `.gitmodules` counts, or only a submodule entry. `Path.exists()` follows links and returns False for a dangling one, so the check needs `is_symlink()` or `lexists()`. State which.

Reviewer: haiku-xhigh, run 1

### [NOTE] A Facts claim is incomplete: `_attempt` also turns `OSError` into an answer

Lines 70-71 say `_attempt` turns only `StartInterruptedError` into an answer. `src/squadron/cli/background/start.py:131-132` also turns `OSError` into `Attempt(failure=…)`. The SystemExit conclusion still holds. The sentence should name both.

Reviewer: haiku-xhigh, run 1

### [NOTE] `ResolvedReviewer.profiles` holds profile names, so Task 9.1 needs the lookup named

The field is `tuple[tuple[str | None, str], ...]`: names, not `ProviderProfile` objects. `sandbox` lives on `ProviderProfile` (`src/squadron/providers/profiles.py:41`). Task 9.1 (lines 352-354) should name `get_profile(name)` (profiles.py:171).

Reviewer: haiku-xhigh, run 1

### [PASS] D6's PASS-heading assertions are all named

Every `## Squadron review — PASS` assertion is listed: test_review_pr_from.py:176, test_review_pr_judge_from.py:150, test_review_pr_judge_new.py:162, test_review_pr_sorted_post.py:157 (parametrized), and test_pr_sorted_summary.py:127 (the operator's own, mechanical). Task 3.2 (lines 164-167) covers them. No other PR test asserts a PASS summary body.

Reviewer: haiku-xhigh, run 1

### [PASS] Every `ScratchWorktree` and `run_judge` call site is named

Call sites: review_pr.py:571 and 592, review_pr_judge.py:147, review_pr_from.py:125, `tests/codehost/test_worktree.py` (many), `tests/load/test_worktree_concurrency.py:117,231`, `tests/cli/test_review_pr_judge_run.py:141`, and `tests/cli/conftest.py:322`, which uses `JudgeHarness.worktree` (`tests/cli/pr_judge_support.py:215`). Task 2.2 (lines 141-142) covers them. `tests/cli/test_review_pr_worktree.py` makes no submodule assertion, so D7 leaves it alone.

Reviewer: haiku-xhigh, run 1

### [PASS] The head Task 8.3 reads from the record exists by the time the receipt arrives

`mark_started` writes the record (line 116) and only then calls `started()` (line 137). The launcher accepts a receipt only when `STARTED` arrives after `GO` (`src/squadron/cli/background/launcher.py:145`). So "the head from the record" is readable at receipt time, and the fallback to the listed head in 9.1 is needed only when the record cannot be read.

Reviewer: haiku-xhigh, run 1

### [PASS] The listing query carries every field `PullRequestRecord` needs, and old records still load

`PullRequestRecord` needs number, base ref, head ref, head sha and url. The query in Task 1.1 fetches `baseRefName`, `headRefName`, `headRefOid`, `url` and `number`. `reviewed_sha: str | None = None` (Task 4.4) loads as None from an existing record (`src/squadron/pipeline/background_review.py:98, 275-281`), and the schema version stays at 1.

Reviewer: haiku-xhigh, run 1

### [NOTE] `_attempt` also turns an OSError into an answer

The Facts section (task lines 70-71) says `_attempt` turns only `StartInterruptedError` into an answer. `OSError` also becomes a failure answer at start.py:131-132. The SystemExit conclusion still holds, because `SystemExit` is not caught.

Reviewer: haiku-xhigh, run 2

### [NOTE] `ReviewStart`, `review_start` and `mark_started` live in a file the task does not name

Task 4.4 (lines 203-204) says these take `reviewed_sha`, but not that they are in `cli/commands/review_progress.py`. `mark_started` builds the record at lines 116-133, so the field has to be added there.

Reviewer: haiku-xhigh, run 2

### [NOTE] `Call.LIST` does not exist yet

Task 11.1 (line 403) names `Call.LIST` as if it exists. The enum has COMMENTS and POST, and no LIST. The task should say to add it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The fixture capture depends on a public repository the agent cannot choose

Task 1.1 (lines 108-109) needs a public repository that has a draft, a labelled pull request and an outside author at the same time. The agent cannot pick or guarantee one. Name a repository, or let the agent build the fixture from the schema.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 9.1 leaves out how the reviewer is resolved

`resolve_reviewer` needs `load_all_templates()` and `get_template("code")` first (review_pr.py:386-387, 407-416). Profile names become `ProviderProfile` objects through `get_profile` (src/squadron/providers/profiles.py:171). The task should mention both steps.

Reviewer: haiku-xhigh, run 2

### [NOTE] `check_platform` raises StartFailure, not `refuse()`

Task 10.1 (lines 375-376) says every refusal goes through `refuse()`. `check_platform` raises a `StartFailure`. The conversion is not stated.

Reviewer: haiku-xhigh, run 2

### [NOTE] The slice file has uncommitted edits that the Decided list depends on

`git status` shows the slice as modified and uncommitted. The Decided list (task lines 50-64) says the design was updated to match. Those edits should land in the design's commit.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test 9.2 tests every combination of the optional values

The four optional values give 16 combinations, each parsed. Testing whether `--model` and `--judge-model` are present, and their order, is enough to hold the built line to `review pr`.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 19385 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 182
- Tokens — prompt / cached / cache write / completion / reasoning: 15831773 / 15215531 / 616068 / 327333 / not computed
- Duration: 1311.1 s
- Cost: $1.94
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- Finding 1 (`arguments` in `BackgroundStart`): changed. Task 4.1 places the field before `continue_command`, and `run_background.py` passes `continue_command` by keyword.
- Finding 2 (sub-second bound of the load test): changed. Task 11.3 is cut. The call count of an idle pass stays in Task 8.4.
- Finding 3 (push to `main` of the scratch repository): changed. The workflow file is only on the branch `watch-388-workflow`, and goes away with it.
- Finding 4 (`watch_loop.py` has four jobs): changed. `pr/watch_outcome.py` has D4's two tables and the protocol, `pr/watch_pass.py` one pass, and `pr/watch_loop.py` settling and the loop. The design's component list has them.
- Finding 5 (two exit codes without a test): changed. Task 10.3 asserts exit 0 for `nothing to review` and exit 1 for `review_running`.
- Finding 6 (failure returned in `Attempt.failure`): changed. Task 9.1 says that an `Attempt` without a `run_id` is a failed start whose kind goes through D4's table, and that one with a `run_id` is started. Task 9.2 tests both.
- Finding 7 (`compose_summary` without `--inline`): changed. Task 3.1 has `post_review` work the answer out once and names its own call.
- Finding 8 (number of commit markers): rejected. The task breakdown guide asks for one marker after each task or group of closely related tasks, together with its tests. Each marker here is a tested point, also those of Tasks 5 and 9, whose code is used later.
- Finding 9 (an outside limit of 0): changed. Task 5.2 adds `check_non_negative_int` with tests for 0, -1 and `true`, and Task 10.1 uses it.
- Finding 10 (expected body in `test_review_pr_inline.py`): changed. Task 3.2 and the design's table say that this test composes its body as that of someone else's pull request.
- Finding 11 (WARNING with the kind for refusals): changed. D4 names three kinds for the state file, the errors of Task 6.1 carry them, Task 10.1 logs them and the kind of a host error, and Task 10.3 asserts them.
- Finding 12 (fallback to the listed head): changed. Without a readable record the start gives no head, the attempt keeps the one it was written with, and the wait ends it as `failed` with a WARNING. Task 9.2 tests it.
- Finding 13 (load test not required): changed. Task 11.3 is cut, as for finding 2.
- Finding 14 (note, refusals log no kind): changed with finding 11.
- Finding 15 (note, `review_pr_judge.py` not named): no change. The task names `run_judge`, which is defined once.
- Finding 16 (note, "a link counts too"): changed. The words are removed.
- Finding 17 (note, `OSError` in `_attempt`): changed. The fact names both.
- Finding 18 (note, `profiles` has names): changed. The fact says that it holds the names of the profiles.
- Findings 19 to 22 (pass): no change needed.
- Finding 23 (note, `OSError` in `_attempt`): changed, as finding 17.
- Finding 24 (note, file of `review_start`): no change. The design's component list names `review_progress.py`.
- Finding 25 (note, `Call.LIST` does not exist yet): no change. Task 11.1 is the step that adds it.
- Finding 26 (note, public repository for the fixture): no change. Any public repository with such pull requests will do, and the implementer can search for one.
- Finding 27 (note, how the reviewer is resolved): no change. Task 9.1 says to do it as `review_pr` does, which shows both steps.
- Finding 28 (note, `check_platform` raises `StartFailure`): no change of its own. The sentence in Task 10.1 was rewritten for finding 11 and names the platform refusal.
- Finding 29 (note, uncommitted design edits): no change needed. They were committed with the task file in d3c109d4.
- Finding 30 (note, every combination of the optional values): changed. Task 9.2 tests with and without `--model` and `--judge-model`.
